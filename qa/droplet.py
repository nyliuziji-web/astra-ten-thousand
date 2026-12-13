"""Measure a flight in the actual set, independent of the motion filter.
Run from the project root using Blender in background mode. Does not render.
"""
from pathlib import Path
import json,sys
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'src'))
import bpy,stage
from cut import frames,FPS,cut
from worlds.garden import coords
from worlds.rain import build
from rain_clock import Basin

s=stage.start(960,4)
key='R06'
draw=build(key)
uv,xy=coords(26)
x,y=xy.T
b=Basin(x,y)
origin=62+cut[key][0]-cut['R01'][0]
j=np.flatnonzero(np.all(uv==(-1,-3),axis=1)).item()
impact=float(b.rain[j,np.argmin(abs(b.rain[j]-100.))])
me=bpy.data.objects['Drops'].data
xyz=np.empty((len(uv),3),dtype='f')
scale=np.empty_like(xyz)
def read(t):
    draw(t,t/(frames(key)/FPS))
    me.vertices.foreach_get('co',xyz.ravel())
    me.attributes['scl'].data.foreach_get('vector',scale.ravel())
    return np.array(s.camera.location)
change=[]
before=[];after=[]
for i in range(frames(key)):
    t=i/FPS;s.frame_set(i)
    cam=read(t)
    due=b.response(origin+t)[3]
    h=np.minimum(due,3.5)
    ref=np.stack([x+.063*h,y-.133*h,xyz[:,2]],axis=1)
    diff=np.linalg.norm(xyz-ref,axis=1)
    changed=np.flatnonzero(diff>1.e-5)
    if len(changed):
        assert changed.tolist()==[j]
        assert abs(origin+t+due[j]-impact)<1.e-7
        change.append(i)
    for data,out in [(ref,before),(xyz,after)]:
        d=np.linalg.norm(data-cam,axis=1)
        pick=np.argmin(np.where(scale[:,0]>.001,d,np.inf))
        out.append([float(d[pick]),i,int(pick)])
assert change==list(range(4,49)),change
assert min(before)[1:]==[15,j] and min(after)[0]>.56
# Sample the last 10 microseconds before the next flight replaces this one.
cam=read(impact-origin-.00001)
miss=float(np.linalg.norm(xyz[j,:2]-xy[j]))
assert miss<1e-5
res=dict(shot=key,frames=frames(key),site=uv[j].tolist(),index=int(j),
    changed=[min(change),max(change)],changedCount=len(change),impactAt=round(impact-origin+cut[key][0],6),
    distanceBefore=min(before),distanceAfter=min(after),lateralErrorAt10Microseconds=miss)
(here/'droplet.json').write_text(json.dumps(res,indent=2)+'\n',encoding='utf8')
print('FLIGHT',res,flush=True)
