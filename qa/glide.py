"""Detect steps in camera motion during a single exposure.

For each centered physical shutter, put a world-space grid on the plane of
focus at the sample midpoint. Project the same points at each end. A smooth
move has very little second difference over a fraction of a frame. This
measures only camera motion, not the subject, bokeh or exposure.
"""
from pathlib import Path
import sys,os,time,importlib,json
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'src'))
import stage
from cut import frames,cut,FPS
from exposure import OPEN
from choir_score import section
from locations import CACHE
marks=np.asarray([(x,y) for x in (-.42,0.,.42) for y in (-.17,0.,.17)])
def camera(sc):
    o=sc.camera;c=o.data
    assert c.sensor_fit=='AUTO' and c.sensor_width==36
    return (np.asarray(o.location),np.array(o.rotation_quaternion.to_matrix()),c.lens/36.,
            np.array([c.shift_x,c.shift_y]),c.dof.focus_distance)
def screen(cam,target):
    eye,r,f,shift,depth=cam
    p=(target-eye)@r
    assert (p[:,2]<0).all()
    return -(p[:,:2]/p[:,2,None]*f+shift)*3840
def measure(a,b,c):
    eye,r,f,shift,depth=b
    target=np.column_stack(((marks+shift)/f,-np.ones(len(marks))))@r.T*depth+eye
    u,x,v=[screen(cam,target) for cam in (a,b,c)]
    def lag(z):return np.linalg.norm(z,axis=1).max()
    return [lag(u-x),lag(v-x),lag(u-v),lag(u-2*x+v)]
def work(k,edges=False):
    starts=time.monotonic()
    block={}
    for i in range(frames(k)):
        which=section(i) if k=='C05' else None
        if edges and i>3 and i<frames(k)-4:continue
        block.setdefault(which,[]).append(i)
    nums=[]
    for which,ids in block.items():
        s=stage.start(3840,4,0,6)
        mod=importlib.import_module('worlds.'+dict(A='voice',B='fission',R='rain',C='choir',D='returning')[k[0]])
        draw=mod.build(k,which) if which else mod.build(k)
        for i in ids:
            views=[]
            s.frame_set(i)
            for dt in [-.5*OPEN[k],0.,.5*OPEN[k]]:
                f=i+dt;draw(f/FPS,f/frames(k))
                views.append(camera(s))
            nums.append([i,*measure(*views)])
        del draw
    a=np.asarray(sorted(nums))
    ind=a[:,4].argmax()
    result=dict(positions=len(a)*3,exposures=len(a),peakTravel=round(float(a[:,3].max()),4),
                worst=int(a[ind,0]),opening=round(float(a[ind,1]),4),closing=round(float(a[ind,2]),4),
                curvature=round(float(a[ind,4]),4),first=a[0,1:].round(4).tolist(),last=a[-1,1:].round(4).tolist(),
                above1px=a[a[:,4]>1,0].astype(int).tolist())
    print(k,result,round(time.monotonic()-starts,2),flush=True)
    return result
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    dest=Path(args[0]) if args else here/'glide.json'
    picks=[k for k in OPEN if len(args)<2 or any(k.startswith(key) for key in args[1:])]
    doc={k:work(k,'--edges' in args) for k in picks}
    assert doc and all(np.isfinite(row['curvature']) for row in doc.values())
    dest.write_text(json.dumps(doc,indent=2)+'\n',encoding='utf8')
