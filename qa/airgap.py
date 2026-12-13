"""Check the rigid red bead against both lettering mechanisms.

Work in Blender space. Outer spheres for the bead and for each plate, a
capped segment for each rod, the polyline for every wire inflated by the
circumradius of its four-sided cross section. The organ pipes are split by
radius. Compare at the three actual shutter samples in A04, A05 and D03
and at the central exposure of A06. Never confuse a negative lower bound
with a triangle collision.
"""
from pathlib import Path
import sys,json
import numpy as np
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent/'src'),str(here)]
import stage
from worlds import voice,returning
from scribe import mat,data
from cut import FPS,frames
from exposure import OPEN
def length(z):
    return np.sqrt(np.einsum('...i,...i->...',z,z))
def closure(body):
    return dict(zip(body.__code__.co_freevars,(c.cell_contents for c in body.__closure__)))
def points(mesh,attr='co'):
    dest=np.empty((len(mesh.vertices),3),'f')
    if attr=='co':mesh.vertices.foreach_get('co',dest.ravel())
    else:mesh.attributes[attr].data.foreach_get('vector',dest.ravel())
    return dest.astype(float)
def pipe_bounds(inst):
    v,f=data(inst.src)
    tri=v[f]
    # The whole triangle is inside the cylinder bounding its three vertices.
    height=np.abs(tri[:,:,2]).max(axis=1)
    width=length(tri[:,:,:2]).max(axis=1)
    groups=[]
    for stop in (4.7,7.25,10.5,14.):
        use=height<=stop
        if use.any():groups.append((float(height[use].max()),float(width[use].max())))
        height=height[~use];width=width[~use]
    assert not len(height)
    return groups
def axis_dist(q,z,lo,hi):
    d=q.copy();d[:,z]+=np.clip(-d[:,z],lo,hi)
    return length(d)
def work(k,step=1):
    scene=stage.start(3840,4,0,6)
    draw=returning.home(k) if k=='D03' else voice.answer(k)
    info=closure(draw)
    if k=='D03':
        bead=info['relic'].ember
        letter=info['shards']
    else:
        bead=info['core']
        letter=info['graphite']
    pipes=closure(info['retract'])['pipes']
    bounds=pipe_bounds(pipes)
    head=letter.leaves;rod=letter.rods;light=letter.sound
    v=data(bead)[0];outer=float(length(v).max())
    plate=np.abs(data(head.src)[0]).max(axis=0)
    rod0=data(rod.src)[0]
    rdy=rod0[:,1];rad=length(rod0[:,[0,2]]).max()
    light0=length(data(light.src)[0]).max()
    minima={}
    cone=[]
    count=0
    def measure(name,x):
        index=int(np.argmin(x))
        record=[round(float(np.ravel(x)[index]),6),n,dt,index]
        if name not in minima or record<minima[name]:minima[name]=record
    samples=[-.5*OPEN[k],0.,.5*OPEN[k]] if k in OPEN else [0.]
    for n in range(0,frames(k),step):
        for dt in samples:
            count+=1
            draw((n+dt)/FPS,(n+dt)/frames(k))
            assert bead.parent is None
            centre=np.array(bead.location)
            radius=outer*max(bead.scale)
            def locate(obj):
                M=np.array(mat(obj))
                s=M[0,0]
                assert np.allclose(M[:3,:3],np.eye(3)*s) and s>0
                return points(obj.data)*s+M[:3,3],s
            q,s=locate(head.ob)
            r=length(points(head.me,'scl')*plate)*s
            measure('plate',length(q-centre)-r-radius)
            if k=='A04':
                # Signed distance to the cone of tangents from the centre of
                # the lens. Only plates on the near side could obscure the
                # bead. A negative bound here need not indicate contact.
                eye=np.array(scene.camera.location)
                axis=centre-eye; depth=np.linalg.norm(axis);axis/=depth
                ss=radius/depth;cc=np.sqrt(1.-ss*ss)
                view=q-eye
                axial=view@axis
                tangent=length(view-axial[:,None]*axis)*cc-axial*ss-r
                near=(axial+r>0.)&(axial-r<=depth+radius)
                if near.any():
                    cone.append([round(float(tangent[near].min()),6),n,dt,int((tangent[near]<0).sum())])
            tip,m=locate(rod.ob)
            assert not np.any(points(rod.me,'rot'))
            axis=points(rod.me,'scl')*m
            rr=rad*np.maximum(axis[:,0],axis[:,2])
            measure('rod',axis_dist(tip-centre,1,axis[:,1]*rdy.min(),axis[:,1]*rdy.max())-radius-rr)
            spark,l=locate(light.ob)
            lit=points(light.me,'scl').max(axis=1)*light0*l
            measure('spark',length(spark-centre)-lit-radius)
            wire,_=locate(letter.root)
            v0=wire.reshape(190,24,4,3)
            path=v0.mean(axis=2)
            coil=length(v0-path[:,:,None,:]).max(axis=(1,2))
            a=path[:,:-1]-centre;ab=path[:,1:]-path[:,:-1]
            t=np.clip(-np.sum(ab*a,axis=-1)/np.sum(ab*ab,axis=-1),0.,1.)
            measure('filament',(length(a+t[:,:,None]*ab)-coil[:,None]-radius).min(axis=1))
            pos,zs=locate(pipes.ob)
            scl=points(pipes.me,'scl')*zs
            assert not np.any(points(pipes.me,'rot'))
            for j,(half,width) in enumerate(bounds):
                rpipe=np.maximum(scl[:,0],scl[:,1])*width
                measure('pipe'+str(j),axis_dist(pos-centre,2,-half*scl[:,2],half*scl[:,2])-rpipe-radius)
            if k=='D03':
                # The back of the orb is closer to the camera in Y than any
                # element of the inscription. Check projection at the one
                # seat used to read it, separately from the real moving camera.
                back=centre[1]+radius
                measure('bodyBeforeType',np.array([(q[:,1]-r).min(),(tip[:,1]-rr).min(),
                        (spark[:,1]-lit).min(),wire[:,1].min()])-back)
                measure('cameraBeforeBody',np.array([centre[1]-radius-scene.camera.location.y]))
                def fixed(x):
                    return (3840*45.682/36.)*x[:,[0,2]]/(x[:,1:2]+letter.d)
                drift=length(fixed(points(head.me))-fixed(q))
                measure('negativeProjectionError',-drift)
            if k in ('A04','A05') and n%12==0:
                assert np.max(abs(tip-q[letter.ids]))<2.e-5
    record={'positions':count,'plates':head.n,'rods':rod.n,'filaments':len(path),
            'pipes':pipes.n,'scale':round(float(s),7),'gap':minima}
    if cone:
        record['cone']={'closest':min(cone),'possibleOcclusions':sum(x[3]>0 for x in cone),
                        'samplesWithNearPlates':len(cone)}
    if k=='D03':
        error=minima.pop('negativeProjectionError')
        record['worstProjectionPx']=[-error[0],*error[1:]]
    print('OPEN',k,count,minima,flush=True)
    return record
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    dest=Path(args[0]) if args else here/'airgap.json'
    doc={'columns':['lower bound in scene units','local frame','shutter offset','element index'],
         'scope':'Bead incl. metal ring vs plates, pins, signal points, wires and organ pipes. Y separation and ideal-view projection of all plate centres also checked in D03.',
         'unit':'scene length, except worstProjectionPx at 3840 width, 45.682mm and a 36mm gate'}
    keys=[k for k in ('A04','A05','A06','D03') if len(args)<=1 or k in args]
    for k in keys:doc[k]=work(k,4 if '--quick' in args else 1)
    dest.write_text(json.dumps(doc,indent=2)+'\n',encoding='utf8')
