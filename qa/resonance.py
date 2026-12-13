"""Projection-independent contact tests for the second question.

Read the actual displaced string mesh, animated ferrules, seed mesh and
instances of the two rows of vanes. The heart of the flower, from which
the red pearl separates, the sparks and the bright travelling signal are
not rigid obstacles. Work in Blender with the same three exposure samples.
"""
from pathlib import Path
import os,sys,json,math
import numpy as np
from mathutils import Matrix,Euler,Vector
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent/'src'),str(here)]
from cut import frames,FPS
from exposure import OPEN
from scribe import data,mat
from worlds.garden import lacquer
from worlds.relic import Relic
from worlds.returning import camera_reprise
from worlds.abbey import lightboxes
import stage
def moved(v,m):
    a=np.array(m,dtype='f')
    return v@a[:3,:3].T+a[:3,3]
def tree(v,tri):
    return BVHTree.FromPolygons(v.tolist(),tri.tolist(),all_triangles=True)
def within(v,tri,lo,hi):
    ids=np.flatnonzero(np.all((v>=lo)&(v<=hi),axis=1))
    if not len(ids):return None
    keep=np.zeros(len(v),bool)
    keep[ids]=True
    small=tri[keep[tri].any(axis=1)]
    if not len(small):return None
    idx,num=np.unique(small.ravel(),return_inverse=True)
    return tree(v[idx],num.reshape(-1,3))
def poses(seed):
    mesh=seed.me
    n=seed.n
    loc=np.empty((n,3),'f');rot=loc.copy();scl=loc.copy()
    mesh.vertices.foreach_get('co',loc.ravel())
    mesh.attributes['rot'].data.foreach_get('vector',rot.ravel())
    mesh.attributes['scl'].data.foreach_get('vector',scl.ravel())
    base=mat(seed.ob)
    for x,q,m in zip(loc,rot,scl):
        yield base@Matrix.LocRotScale(Vector(x),Euler(q.tolist()),Vector(m))
def inspect(take,fast=False):
    scene=stage.start(3840,4,0,6)
    relic=Relic(lacquer(lightboxes()))
    v,ti=data(relic.string)
    pearl,model=data(relic.ember)
    ferrules=[(o,*data(o)) for o in relic.ferrules]
    shells=[(r[0],*data(r[0].src)) for l,h,rings in relic.flower.layers for r in rings]
    wire=np.empty_like(v)
    check=0;hits={}
    def test(a,b,n,id,what):
        nonlocal check
        if b is None:return
        check+=1
        pairs=a.overlap(b)
        if pairs:hits.setdefault(what,[]).append([n,id,len(pairs)])
    history=[]
    framebox=[]
    for n in range(frames('D03')):
        if fast and n>94:break
        for dt in ([0.] if fast else [-.5*OPEN['D03'],0.,.5*OPEN['D03']]):
            t=14+(n+dt)/FPS;relic.draw(t)
            body=moved(pearl,mat(relic.ember))
            centre=np.asarray(relic.ember.location,dtype='f')
            if n<=46:
                # The last question is printed through frame 46. Include
                # the full-width area above the bead, even outside the text.
                camera_reprise(t,relic)
                film=moved(body,mat(scene.camera).inverted())
                assert (film[:,2]<0.).all()
                y=800.+film[:,1]/film[:,2]*(3840*scene.camera.data.lens/36.)
                framebox.append([n,dt,round(float(y.min()),3),round(float(y.max()),3)])
            low=body.min(axis=0);high=body.max(axis=0)
            first=tree(body,model)
            relic.string.data.vertices.foreach_get('co',wire.ravel())
            live=moved(wire,mat(relic.string))
            # Select narrow X intervals only. Edges span at most two rings.
            inf=np.array([-100.,-100.,-100.]);sup=-inf
            p0=inf.copy();p1=sup.copy()
            p0[0]=low[0]-.08;p1[0]=high[0]+.08
            q=live[abs(live[:,0]-centre[0])<.34]
            r=float(np.linalg.norm(q-centre,axis=1).min()-relic.ember.scale.x)
            if r<.11:test(first,within(live,ti,p0,p1),n,dt,'wire')
            for j,(seeds,bud,tr) in enumerate(shells):
                for i,m in enumerate(poses(seeds)):
                    petals=moved(bud,m)
                    if np.any(petals.min(axis=0)>high) or np.any(petals.max(axis=0)<low):continue
                    test(first,tree(petals,tr),n,dt,'petal'+str(j)+'_'+str(i))
            # The string passes through the open bores of two sleeves.
            for i,(s,vs,ts) in enumerate(ferrules):
                w=moved(vs,mat(s))
                p0[0]=w[:,0].min()-.077;p1[0]=w[:,0].max()+.077
                xyz=live[(live[:,0]>=p0[0])&(live[:,0]<=p1[0])]
                ctr=np.array(mat(s).translation)[1:]
                if np.linalg.norm(xyz[:,1:]-ctr,axis=1).max()>.084:
                    test(tree(w,ts),within(live,ti,p0,p1),n,dt,'sleeve'+str(i))
            near=live[abs(live[:,0])<.012]
            history.append([n,dt,round(r,6),round(float(np.mean(near[:,2])-relic.string.location.z-relic.balcony.location.z),6)])
    print('CONTACTS',len(history),check,flush=True)
    issues={}
    for obj,cases in hits.items():
        nums=sorted(set(k[0] for k in cases));peak=max(x[-1] for x in cases)
        print(obj,'affected',len(nums),'first',nums[0],'last',nums[-1],'triangles',peak,flush=True)
        issues[obj]=dict(frames=nums,peak=peak)
    info=dict(samples=len(history),tests=check,vertices=dict(string=len(v),pearl=len(pearl)),contacts=issues,
              gap='approximate min vertex distance to analytic red sphere. Ring included only in triangle tests.',
              columns=['frame','shutter offset','signed gap','middle dz'],
              exposure=[q for q in history if not q[1] and 25<=q[0]<=76],
              closest=min(history,key=lambda v:v[2]))
    info['lettering']=dict(samples=len(framebox),measuredInkY=[395,494],
            highestEdge=min(framebox,key=lambda s:s[2]),lowestEdge=max(framebox,key=lambda s:s[3]))
    print(info['lettering'],flush=True)
    take.write_text(json.dumps(info,indent=2)+'\n',encoding='utf8')
    print(info['closest'],flush=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    inspect(Path(args[0]) if args else here/'resonance.json','--fast' in args)
