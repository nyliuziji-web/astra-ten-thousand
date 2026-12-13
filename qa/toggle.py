"""The pearl is threaded with a cable, which may move inside two ferrules.
Test the ferrules at motion samples; the core is a fixed-to-cable element.
"""
import sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from resonance import *
from stage import B
from worlds.throat import question
def run(fast=False):
    sc=stage.start(3840,4,0,6)
    draw=question(lightboxes())
    actors=B.data.objects
    wire=actors['The breathing string']
    strand,tri=data(wire)
    parts=[(q,*data(q)) for q in actors if q.name.startswith('First toggle') or q.name.startswith('Sonic comb')]
    heart=actors['The hearer']
    parts.append((heart,*data(heart)))
    hits={};checks=0;axis=[]
    center=np.flatnonzero(abs(strand[:,0])<.007)
    assert len(center) and len(parts)==4
    for n in range(frames('A01')):
        for dt in ([0.] if fast else [-.5*OPEN['A01'],0.,.5*OPEN['A01']]):
            draw((n+dt)/24,(n+dt)/frames('A01'))
            wire.data.vertices.foreach_get('co',strand.ravel())
            ready=[]
            for q,v,f in parts:
                p=moved(v,mat(q));low=p.min(axis=0)-.029;high=p.max(axis=0)+.029
                for q0,p0,f0 in ready:
                    if np.any(p0.max(axis=0)<low) or np.any(p0.min(axis=0)>high):continue
                    checks+=1
                    h=tree(p,f).overlap(tree(p0,f0))
                    if h:hits.setdefault(q.name+' x '+q0.name,[]).append([n,dt,len(h)])
                ready.append((q,p,f))
                if q==heart:
                    # The wire is meant to run through the ruby sphere.
                    origin=mat(heart).translation
                    d=np.linalg.norm(strand[center]-np.asarray(origin),axis=1)
                    axis.append([n,dt,*[round(float(v),6) for v in (d.min(),d.mean(),d.max())]])
                    continue
                a=within(strand,tri,low,high)
                if a is None:continue
                checks+=1
                h=a.overlap(tree(p,f))
                if h:hits.setdefault(q.name,[]).append([n,dt,len(h)])
    print('GROUPS',[o.name for o,v,f in parts],checks,flush=True)
    for q,r in hits.items():
        print(q,len(r),min(r),max(r),max(r,key=lambda x:x[2]),flush=True)
    measure=dict(samples=len(axis),checks=checks,hits=hits,
        thread=dict(radius=round(heart.scale.x,5),midsectionPoints=len(center),
            farthestMean=max(axis,key=lambda s:s[3]),farthestEdge=max(axis,key=lambda s:s[4]),
            outside=sum(s[4]>heart.scale.x for s in axis)))
    print('FERRULES',measure['thread'],flush=True)
    (here/'toggle.json').write_text(json.dumps(measure,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':run('--fast' in sys.argv)
