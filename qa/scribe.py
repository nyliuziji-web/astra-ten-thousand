
"""Test hands approaching the escapement in the astronomical dial.
Work in the dial's local space. Check the model at the optical samples.
The dial ornament and luminous trace are separate from the mechanism.
This is a triangle-contact test at discrete times, not a dynamics simulation.
"""
import sys,os,json,math
from pathlib import Path
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent/'src'),str(here)]
from stage import *
from cut import cut,frames,FPS
from choir_score import section,take_offset
from exposure import OPEN
from worlds.planetary import Compass
from worlds.stone import colours
from locations import CACHE

def mat(o):
    z=o.rotation_quaternion if o.rotation_mode=='QUATERNION' else o.rotation_euler
    m=Matrix.LocRotScale(o.location,z,o.scale)
    if o.parent is not None:m=mat(o.parent)@o.matrix_parent_inverse@m
    return m

def data(o):
    me=o.data
    xyz=np.empty((len(me.vertices),3),'f')
    me.vertices.foreach_get('co',xyz.ravel())
    me.calc_loop_triangles()
    tri=np.empty((len(me.loop_triangles),3),'i')
    me.loop_triangles.foreach_get('vertices',tri.ravel())
    return xyz,tri
def run(k,aperture):
    start(3840,4,0,6)
    p=colours();p.rim=p.soot;p.ink=p.coal
    c=Compass(p,k)
    parts=dict(arm=c.arm,tip=c.tip,ring=c.ring,gears=c.gear,lever=c.lever,
               brake=c.bell,balance=c.balance,crown=c.crown,hub=c.hub,**{'fork'+str(i):q for i,q in enumerate(c.locks)})
    import itertools
    watch=list(itertools.combinations(parts,2))
    if k=='C06':
        from worlds.carrier import Carrier
        from worlds.moth import Luna
        moth=Luna(p)
        traveller=Carrier(moth,c.crown,p)
    result={}
    objects={key:data(o) for key,o in parts.items()}
    samples=0;checked=0
    dims={};near={}
    for n in range(frames(k)):
        if k=='C05' and section(n)!='wheel':continue
        shutter=OPEN[k]*.5
        for delta in ([-shutter,0.,shutter] if aperture else [0.]):
            t=(n+delta+take_offset(k,n))/24+cut[k][0]-138
            c.set(t)
            if k=='C06':
                hub=V((0.,0.,c.crown.location.z))
                moth.lift(t,hub)
                traveller.turn(t,hub)
            samples+=1
            r=math.hypot(c.tip.location.x,c.tip.location.y)
            if r<near.get('r',9):near=dict(n=n,delta=delta,r=r)
            vv={};trees={};bounds={}
            for key,obj in parts.items():
                pts,tri=objects[key]
                m=np.asarray(mat(obj),dtype='f');v=pts@m[:3,:3].T+m[:3,3]
                vv[key]=v
                low,high=v.min(axis=0),v.max(axis=0)
                bounds[key]=(low,high)
                if key not in dims:dims[key]=[float(low[2]),float(high[2])]
            def tree(name):
                if name not in trees:
                    trees[name]=BVHTree.FromPolygons(vv[name].tolist(),objects[name][1].tolist(),all_triangles=True)
                return trees[name]
            for a,b in watch:
                if np.any(bounds[a][1]<bounds[b][0]) or np.any(bounds[b][1]<bounds[a][0]):continue
                checked+=1
                ix=tree(a).overlap(tree(b))
                if ix:
                    report=result.setdefault(a+'-'+b,{'count':0,'poses':{},'max':0})
                    report['poses'][n]=max(report['poses'].get(n,0),len(ix))
                    report['count']+=1
                    report['max']=max(report['max'],len(ix))
    print(k,samples,checked,near,flush=True)
    for pair,item in result.items():
        f=list(item['poses'])
        print(pair,len(f),f[:8],item['max'],flush=True)
    return dict(samples=samples,closest=near,parts=list(parts),pairs=len(watch),overlap=result,
                boxTests=len(watch)*samples,treeTests=checked,zStart=dims)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    out=Path(args[0]) if args else here/'scribe.json'
    out.parent.mkdir(exist_ok=True,parents=True)
    report={k:run(k,(not args) or '--shutter' in args) for k in ['C03','C05','C06']}
    out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
