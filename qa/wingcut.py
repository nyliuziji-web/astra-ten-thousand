"""Can we follow an individual scale on a wing across two cuts?"""
import os,sys,json
from pathlib import Path
import numpy as np
from mathutils import Matrix
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from cut import FPS,frames
from locations import CACHE
import stage
def pose(obj):
    q=obj.rotation_quaternion if obj.rotation_mode=='QUATERNION' else obj.rotation_euler
    m=Matrix.LocRotScale(obj.location,q,obj.scale)
    if obj.parent is not None:m=pose(obj.parent)@obj.matrix_parent_inverse@m
    return m
def mesh(o):
    x=np.empty((len(o.data.vertices),3),'f')
    o.data.vertices.foreach_get('co',x.ravel())
    return x.astype('d')
def record(k):
    s=stage.start(3840,4,0,6)
    from worlds import choir,returning,birds
    f=birds.frame
    guide=birds.Passage.guide
    if k=='C07':
        # No background is compared. Hold only the distant simulation for
        # one extrapolated pose, to evaluate the local moth at the cut.
        birds.frame=lambda t:f(min(t,52.-1/FPS))
        birds.Passage.guide=lambda self,p,v,a,u:guide(self,p,v,a,min(u,9.-1/FPS))
    draw=returning.build(k) if k=='D01' else choir.build(k)
    clock={'C06':'Regulator','C07':'One wheel of the city','D01':'A small escapement'}[k]
    objects=stage.B.data.objects
    actor=objects['A clock moth']
    parts={'body':[x for x in actor.children if x.name.startswith(('Body','The clock in a wing'))],
           'wings':sorted([x for x in actor.children if x.name.startswith('Flight membrane')],key=lambda x:x.name),
           'regulator':[objects[clock]],
           'axle':[objects[n] for n in ('End stone','Axle of the traveller','Seat of the axle')]}
    assert len(parts['wings'])==4 and len(parts['body'])==2
    top=frames(k)
    ids=([0,1,2] if k=='D01' else ([top-2,top-1,top] if k=='C06' else [0,1,2,top-2,top-1,top]))
    data={}
    for i in ids:
        s.frame_set(i)
        draw(i/FPS,i/frames(k))
        inv=pose(s.camera).inverted()
        def project(o):
            m=np.array(inv@pose(o))
            v=mesh(o)@m[:3,:3].T+m[:3,3]
            return v[:,:2]*(-3840/36*s.camera.data.lens/v[:,2])[:,None]
        def view(o):return np.array((inv@pose(o)).to_quaternion())
        data[i]={part:np.concatenate([project(o) for o in obs]) for part,obs in parts.items()}
        if i==0 or i==top:
            print('BODY',k,i,'dir',np.round(view(actor),5),'distance',
                  round((inv@actor.location).length,6),'scale',actor.scale.x,'lens',s.camera.data.lens,
                  'MACHINE',np.round(view(objects[clock]),5),flush=True)
    birds.frame=f
    birds.Passage.guide=guide
    return data
def measure(a,b):
    k=max(a)
    q={}
    for part in b[0]:
        l,ex,r,n=a[k-1][part],a[k][part],b[0][part],b[1][part]
        error=np.linalg.norm(r-ex,axis=1)
        accel=np.linalg.norm((n-r)-(ex-l),axis=1)
        q[part]=dict(vertices=len(error),errorMaxPx=float(error.max()),errorRmsPx=float(np.mean(error**2)**.5),
                  moveAtCutPx=float(np.linalg.norm(r-l,axis=1).max()),peakSecondDifferencePx=float(accel.max()))
    return q
left=record('C06');mid=record('C07');right=record('D01')
out=dict(raster=[3840,1600],fromWheel=measure(left,mid),toCity=measure(mid,right))
print('HANDOVER',out,flush=True)
edited=(root/'src/worlds/wingcut.py').is_file()
old=CACHE/'earlierFlight.json'
if edited:
    if old.is_file():out['previous']=json.loads(old.read_text(encoding='utf8'))
    target=root/'qa'/'wingcut.json'
else:target=old
target.write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
