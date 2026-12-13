"""Check the five returning families throughout the wings' descent.
All distances are measured in stage units along the cathedral's aisle.
"""
import sys,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from axle import pose,verts,cells,xyz,Relic,lacquer,lightboxes
from cut import FPS,frames
from exposure import OPEN
from stage import *
from worlds.compress import streams
import numpy as np
def vecs(ob,key):
    v=np.empty((len(ob.data.vertices),3),'f')
    ob.data.attributes[key].data.foreach_get('vector',v.ravel())
    return v
def parts(o):
    g=B.data.objects[o+' - positive']
    v=xyz(g.data)
    return v,np.linalg.norm(v,axis=1).max(),g
def faces(ob):
    return cells(ob.data).T.tolist()
def check(samples=3,detailed=False):
    start(3840,4,0,7)
    p=lacquer(lightboxes())
    relic=Relic(p)
    draw=streams(p,relic)
    o=B.data.objects;root=o['A clock moth']
    actor=[q for q in root.children_recursive if q.type=='MESH']
    if relic.crown not in actor:actor.append(relic.crown)
    assert sum(q.name.startswith('Flight membrane') for q in actor)==4
    names=('Optical memory','Blind eye','The pen','The petals','A beat','Returned sparks')
    lines=('Five descending voices','A ripple in the light')
    templates={n:parts(n) for n in names}
    tri={q:faces(q) for q in actor} if detailed else {}
    cogs={n:faces(t[-1]) for n,t in templates.items()} if detailed else {}
    mid=[];hi=[];lo=[];hits={};depth={n:[] for n in names+lines}
    for i in range(frames('D01')):
        half=OPEN['D01']*.5
        for dt in ([0.] if samples==1 else [-half,0.,half]):
            t=(i+dt)/FPS
            relic.draw(t);draw(t);mark=relic.flight.y
            pts={m:verts(m,pose(m)) for m in actor}
            base=max(x[:,1].max() for x in pts.values())
            front=min(x[:,1].min() for x in pts.values())
            hi.append(float(base-mark));lo.append(float(front-mark))
            boxes={q:(x.min(axis=0),x.max(axis=0)) for q,x in pts.items()} if detailed else {}
            trees={}
            for n in names:
                src,rad,shape=templates[n]
                points=xyz(o[n].data);scl=vecs(o[n],'scl');rot=vecs(o[n],'rot')
                bound=points[:,1]-scl.max(axis=1)*rad
                depth[n].append(float(bound.min()-base))
                if not detailed or n=='Returned sparks':continue
                for j in np.where((bound<=base)&(scl.max(axis=1)>.003))[0]:
                    p=points[j]
                    matrix=np.asarray(Euler(tuple(rot[j]),'XYZ').to_matrix(),dtype='f')
                    verts2=(src*scl[j])@matrix.T+p
                    a=verts2.min(axis=0);b=verts2.max(axis=0)
                    geo=None
                    for q,(low,high) in boxes.items():
                        if np.any(b<low) or np.any(a>high):continue
                        if q not in trees:trees[q]=BVHTree.FromPolygons(pts[q].tolist(),tri[q],all_triangles=True)
                        if geo is None:geo=BVHTree.FromPolygons(verts2.tolist(),cogs[n],all_triangles=True)
                        ix=trees[q].overlap(geo)
                        if ix:
                            d=hits.setdefault(n,{}).setdefault(i,{})
                            d[q.name]=len(ix)+d.get(q.name,0)
            for n in lines:depth[n].append(float(xyz(o[n].data)[:,1].min()-base))
            mid.append(t)
    out=dict(samples=len(hi),samplesPerFrame=samples,direction='+Y',bounds=[min(lo),max(hi)],
             bodies=len(actor),perFamily={n:min(v) for n,v in depth.items()},minimum=min(map(min,depth.values())))
    if detailed:
        out['contactFrames']={n:len(row) for n,row in hits.items()}
        out['details']=hits
    if samples==1:
        print('UPPER',np.array(hi).round(2)[::8],flush=True)
        for n,v in depth.items():print(n,np.array(v).round(2)[::8],flush=True)
    return out
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    name,count,*options=args or ['descent','3']
    q=check(int(count),'touch' in options)
    print('AISLE', {k:v for k,v in q.items() if k!='details'},flush=True)
    path=here if name=='descent' else CACHE
    (path/(name+'.json')).write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')