"""Check live vertices against the ellipsoid at landing and departure.
Run from Blender. Times in seconds relative to D01.
"""
import numpy as np
import sys,math,json,os
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'src'))
from stage import *
from worlds.abbey import lightboxes
from worlds.garden import lacquer
from worlds.relic import Relic
def xyz(mesh):
    x=np.empty((len(mesh.vertices),3),'f')
    mesh.vertices.foreach_get('co',x.ravel())
    return x
def cells(mesh,legs=False):
    mesh.calc_loop_triangles()
    abc=np.empty((len(mesh.loop_triangles),3),'i')
    mesh.loop_triangles.foreach_get('vertices',abc.ravel())
    # Remove only the last taper where each toe actually touches the water.
    if legs:abc=abc[np.all(abc%54<48,axis=1)]
    return abc.T.copy()
def sq(a):return np.einsum('ij,ij->i',a,a)
def radial_bound(p,idx):
    """For x=sum(b_i * p_i), b the three barycentric weights,
    |x|^2 = sum(b_i*|p_i|^2)-sum_{i<j} b_i*b_j |p_i-p_j|^2.
    sum of the pair weights is no larger than 1/3.
    """
    r=sq(p)
    floor=np.minimum(np.minimum(r[idx[0]],r[idx[1]]),r[idx[2]])
    a,b,c=(p[i] for i in idx)
    worst=np.maximum(np.maximum(sq(a-b),sq(b-c)),sq(c-a))
    return math.sqrt(max(0.,float((floor-worst/3).min())))-1.
def run(label='alight',rate=96):
    sc=start(3840,4,0,7)
    relic=Relic(lacquer(lightboxes()))
    luna=relic.luna
    axis=np.asarray(relic.axis)
    rig=luna.front
    seedbase=(np.asarray(rig.rotation_euler.to_matrix())@(xyz(rig.data)*np.asarray(rig.scale)).T).T+np.asarray(rig.location)
    groups=['body','clock','wings','legs','toes','rotor','spindle']
    wheel=relic.crown
    spindle=[B.data.objects[name] for name in ('End stone','Axle of the traveller','Seat of the axle')]
    tri={o:cells(o.data,o==luna.limbs.ob) for o in [luna.body,rig,*(q[0] for q in luna.wings),luna.limbs.ob,wheel,*spindle]}
    rows=[]
    for i in range(round(5.875*rate),round(10.625*rate)+1):
        t=i/rate
        relic.draw(t)
        rot=np.asarray(luna.root.rotation_quaternion.to_matrix())
        m=(axis.T@rot)*luna.root.scale.x
        h=axis.T@np.asarray(luna.root.location-relic.bound)
        ax=np.asarray(relic.dew.scale)
        def radial(local,obj=None):
            profile=(np.dot(local,m.T)+h)/ax
            if obj is not None:return radial_bound(profile,tri[obj])*min(ax)
            return (np.sqrt(np.einsum('ij,ij->i',profile,profile))-1.)*min(ax)
        body=radial(xyz(luna.body.data),luna.body)
        jewel=radial(seedbase,rig)
        wing=min(radial(xyz(o.data),o) for o,*_ in luna.wings)
        tip=radial(np.array([np.asarray(o.location) for o in luna.foot]))
        legs=radial(xyz(luna.limbs.me),luna.limbs.ob)
        R=np.array(wheel.rotation_quaternion.to_matrix())
        c=xyz(wheel.data)*np.asarray(wheel.scale)@R.T+np.asarray(wheel.location-relic.bound)
        rotor=radial_bound((c@axis)/ax,tri[wheel])*min(ax)
        bearing=min(radial(xyz(o.data)*np.asarray(o.scale)+np.asarray(o.location),o) for o in spindle)
        rows.append([t,body,jewel,wing,legs,tip.min(),rotor,bearing,abs(tip).max()])
    allp=np.array(rows)
    state=(allp[:,0]>=7.201)&(allp[:,0]<=8.39)
    report={'startFromD01':float(allp[0,0]),'end':float(allp[-1,0]),'rate':rate,'states':len(allp),
            'clearanceMetric':'(norm(coordinates in unit ellipsoid)-1) * min(semi-axes)',
            'method':'barycentric lower bound over body, four wings, jewel, back rotor, spindle and leg tubes except the toe segment. Toe centre evaluated separately.',
            'triangles':sum(int(v.shape[1]) for v in tri.values()),
            'fullRestToeSets':int(state.sum()),'maxRestToeError':float(allp[state,-1].max())}
    for j,name in enumerate(groups):
        v=allp[:,j+1];n=np.argmin(v)
        bad=np.where(v<-.0001)[0]
        windows=[[float(allp[a[0],0]),float(allp[a[-1],0])] for a in np.split(bad,np.flatnonzero(np.diff(bad)>1)+1) if len(a)]
        report[name]=dict(min=float(v[n]),when=float(allp[n,0]),intrusions=windows)
        print(name,report[name],flush=True)
    print('TOES',report['maxRestToeError'],flush=True)
    np.savetxt(CACHE/(label+'.csv'),allp,fmt='%.9f',delimiter=',',header='time,'+','.join(groups)+',maxAbsToe')
    (HERE/(label+'.json')).write_text(json.dumps(report,indent=2)+'\n','utf8')
if __name__=='__main__':run()
