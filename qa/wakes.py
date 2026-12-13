"""Read the evaluated endpoints inside the ray-traced shutters."""
import sys,os,json
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from cut import FPS,frames
from exposure import Exposure,OPEN
import stage
from worlds import variations,choir,returning,voice,rain

def watch(k):
    s=stage.start(3840,4,0,5)
    draw=({'A':voice.build,'B':variations.variation,'C':choir.build,'D':returning.build,'R':rain.build}[k[0]])(k)
    e=Exposure(s,k,draw,'none',True)
    name,zmin,size,rate=('Sea snow',-5.,8.5,.071) if k=='B05' else ('Silt',-7.,9.7,.081)
    if k=='A01':name,zmin,size,rate='Sound dust',-1.2,2.4,.049
    if k=='A02':name,zmin,size,rate='Ash on the key',.53,2.1,.13
    if k in ('A04','A05'):name,zmin,size,rate='Dancing ash',-6.,13.,.135
    if k=='C01':name,zmin,size,rate='Limestone in the wind',-3.,9.,.19
    if k in ('C03','C06'):name,zmin,size,rate='Pollen and sand',-2.,6.,.135
    if k in ('C04','C07'):name,zmin,size,rate='A little bronze',0.,0.,None
    if k[0]=='D':name,zmin,size,rate='Still breathing',-6.,12.,.13
    if k[0]=='R':name,zmin,size,rate='Harmonic dust',-1.,8.,-.09
    m=stage.B.data.objects[name].data
    n=len(m.vertices)
    extra={}
    if k[0]=='R':
        extra['Virga']=.215
        extra['Drops']=.107
        extra['Tone ring']=1.e-5
        extra['The foot of the drop']=.153
        extra['Scattering']=.062
        extra['Flung water']=.14
    if k=='A01':extra['First displacement']=.10
    if k=='A02':extra['Elastic keycaps']=.025
    if k in ('A04','A05'):
        wire=stage.B.data.objects['Wiring']
        assert wire.get('swept') and wire.cycles.use_deform_motion
        for obj in ('Wiring','A word in seven voices','Returning rods'):
            extra[obj]=.162
    if k=='A01' or k[0]=='D':
        wire=stage.B.data.objects['The breathing string']
        assert wire.get('swept') and wire.cycles.use_deform_motion
        extra[wire.name]=.16
    if k=='D01':extra['Returned sparks']=.57
    if k[0]=='D':extra['Falling amongst receptors']=.7
    if k in ['C04','C06','C07'] or k[0]=='D':
        parts=[o for o in s.objects if o.name.startswith('Flight membrane')]
        assert len(parts)==4 and all(o.get('swept') and o.cycles.use_deform_motion for o in parts)
    def xyz(mesh):
        a=np.empty((len(mesh.vertices),3),'f')
        mesh.vertices.foreach_get('co',a.ravel())
        return a
    other={obj:stage.B.data.objects[obj].data for obj in extra}
    def sample(f):
        base=int(np.floor(f))
        s.frame_set(base,subframe=f-base)
        assert e.visited and e.visited[-1]!=None and abs(e.visited[-1]-f)<5.e-5
        a=xyz(m)
        r=np.empty_like(a)
        m.attributes['scl'].data.foreach_get('vector',r.ravel())
        return a.astype(float),r[:,0],{obj:xyz(mesh) for obj,mesh in other.items()}
    farthest=0.;invalid=0;edge=0;prec=0.;inflight=0.
    res={key:dict(peak=0.,index=0,particles=len(mesh.vertices)) for key,mesh in other.items()}
    for i in range(frames(k)):
        a,v,pre=sample(i-OPEN[k]/2.)
        b,w,post=sample(i+OPEN[k]/2.)
        distance=np.linalg.norm(b-a,axis=1)
        assert np.isfinite(distance).all()
        farthest=max(float(distance.max()),farthest)
        invalid+=int(np.count_nonzero(distance>1.))
        if rate is not None:
            leap=(np.minimum(a[:,2],b[:,2])<zmin)|(np.maximum(a[:,2],b[:,2])>=zmin+size)
            edge+=int(np.count_nonzero(leap))
            if leap.any():inflight=max(inflight,float(v[leap].max()))
            prec=max(prec,float(np.abs((b-a)[:,2]-rate*OPEN[k]/FPS).max()))
            assert max(abs(v-w))<1.e-10
        for item in res:
            d=float(np.linalg.norm(post[item]-pre[item],axis=1).max())
            assert np.isfinite(d)
            if d>res[item]['peak']:res[item].update(peak=d,index=i)
    e.close()
    print('FLOW',k,n,round(farthest,5),invalid,round(prec,9),res,flush=True)
    assert invalid==0 and farthest<(.15 if rate is None else .01) and prec<2e-6 and inflight<1.1e-7
    for key,limit in extra.items():assert res[key]['peak']<limit,(k,key,res[key])
    stats=dict(particles=n,openings=n*frames(k),maxLength=farthest,wrapsInsideExposure=invalid)
    if rate is not None:stats.update(boundaryCases=edge,maxBoundaryRadius=inflight,axialError=prec)
    if res:stats['also']=res
    return stats
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    out={k:watch(k) for k in OPEN if k not in ('C02','C05') and (not args or any(k.startswith(x) for x in args))}
    assert out
    print('WAKES',list(out),flush=True)
    target='wakes.json' if not args else 'partialWakes.json'
    (root/'qa'/target).write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
