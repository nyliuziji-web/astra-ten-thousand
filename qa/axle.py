"""Look for a rotor crossing the skin while the clock turns into a moth."""
import sys,os,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from alight import xyz,cells,Relic,lightboxes,lacquer
from cut import frames,FPS
from exposure import OPEN
from stage import *
from worlds import choir
def pose(o):
    r=o.rotation_quaternion if o.rotation_mode=='QUATERNION' else o.rotation_euler
    mat=Matrix.LocRotScale(o.location,r,o.scale)
    if o.parent is not None:mat=pose(o.parent)@o.matrix_parent_inverse@mat
    return mat

def verts(obj,mat):
    m=np.asarray(mat,dtype='f')
    return xyz(obj.data)@m[:3,:3].T+m[:3,3]

def study(k,samples=1):
    s=start(3840,4,0,7)
    if k=='D':
        relic=Relic(lacquer(lightboxes()));count=504
        draw=lambda f:relic.draw(f/FPS)
    else:
        count=frames(k);stage=choir.build(k)
        draw=lambda f:stage(f/FPS,f/count)
    o=B.data.objects
    crown=o[{'C06':'Regulator','C07':'One wheel of the city','D':'A small escapement'}[k]]
    actor=o['A clock moth']
    key=lambda q:q.name
    subjects={
       'wings':sorted((q for q in actor.children if q.name.startswith('Flight membrane')),key=key),
       'feet':sorted((q for q in actor.children if q.name.startswith(('Folded struts','Landing struts','At the edge'))),key=key),
       'body':sorted((q for q in actor.children if q.name.startswith(('Body','The clock in a wing'))),key=key)}
    arm=o.get('Axle of the traveller')
    if arm:subjects['axle']=[arm,o['End stone'],o['Seat of the axle']]
    assert len(subjects['wings'])==4 and len(subjects['body'])==2 and subjects['feet']
    tris={ob:cells(ob.data).T.copy() for sub in subjects.values() for ob in sub}
    cog=cells(crown.data).T.tolist()
    matches={p:{} for p in subjects}
    fromFrame=107 if k=='C06' else 0
    seen=0;span=[];offset=[]
    for i in range(fromFrame,count):
        half=OPEN[k if k!='D' else 'D0'+str(1+i//168)]*.5
        for u in ([0.] if samples==1 else [-half,0.,half]):
            f=i+u;draw(f)
            if actor.scale.x<.0003:continue
            seen+=1
            origin=pose(actor).inverted()
            q=verts(crown,origin@pose(crown));lo=q.min(axis=0);hi=q.max(axis=0)
            clock=None
            if arm:
                d=(origin@pose(crown))
                off=d.translation
                center=V((0.,.033,off.z))
                if k!='C06' or f>=112:offset.append((off-center).length)
                span.append(off.z)
            for p in subjects:
                for ob in subjects[p]:
                    v=verts(ob,origin@pose(ob))
                    if np.any(v.max(axis=0)<lo) or np.any(v.min(axis=0)>hi):continue
                    table=tris[ob]
                    a,b,c=(v[table[:,j]] for j in (0,1,2))
                    select=table[((np.minimum(np.minimum(a,b),c)<=hi)&(np.maximum(np.maximum(a,b),c)>=lo)).all(axis=1)]
                    if not len(select):continue
                    if clock is None:clock=BVHTree.FromPolygons(q.tolist(),cog,all_triangles=True)
                    other=BVHTree.FromPolygons(v.tolist(),select.tolist(),all_triangles=True)
                    ix=clock.overlap(other)
                    if ix:matches[p][i]=matches[p].get(i,0)+len(ix)
    summary=dict(samples=seen,samplesPerFrame=samples,contactFrames={p:len(rows) for p,rows in matches.items()},
                 worst={p:max(rows.values(),default=0) for p,rows in matches.items()})
    if offset:summary.update(axialDrift=max(offset),plane=[min(span),max(span)])
    print('ROTATION',k,summary,{p:list(rows)[:8] for p,rows in matches.items()},flush=True)
    return summary,matches
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    name,n,*keys=args or ['axle','3','C06','C07','D']
    block={};out={}
    for k in keys:
        out[k],block[k]=study(k,int(n))
    (CACHE/(name+'-detail.json')).write_text(json.dumps(block,indent=2),encoding='utf8')
    old=CACHE/'ringBefore.json'
    if name=='ringBefore':target=old
    elif name=='axle':
        if old.exists():out['previous']=json.loads(old.read_text(encoding='utf8'))
        target=here/'axle.json'
    else:target=CACHE/(name+'.json')
    target.write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
