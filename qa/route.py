"""Local camera report before a long exposure. No rendering or raster resampling."""
from pathlib import Path
import sys,os,json,math,importlib,time,numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import stage
from cut import cut,FPS,frames
from locations import CACHE
from choir_score import section
scope=CACHE/'lenses';scope.mkdir(exist_ok=True)
def watch(key):
    table={}
    acts={}
    for i in range(frames(key)):
        which=section(i) if key=='C05' else None
        acts.setdefault(which,[]).append(i)
    tt=time.monotonic()
    for which,take in acts.items():
        sc=stage.start(3840,4,0,6)
        camera=sc.camera
        mod=importlib.import_module('worlds.'+dict(A='voice',B='fission',R='rain',C='choir',D='returning')[key[0]])
        importlib.reload(mod)
        draw=mod.build(key,which) if which else mod.build(key)
        for i in take:
            sc.frame_set(i);draw(i/FPS,i/frames(key))
            table[i]=[list(camera.location),list(camera.rotation_quaternion),camera.data.lens,camera.data.shift_y,camera.data.shift_x,
                      camera.data.dof.focus_distance,which]
        del draw
    data=[table[i] for i in range(frames(key))]
    (scope/(key+'.json')).write_text(json.dumps(data),encoding='utf8')
    nums=[]
    for i,(u,v) in enumerate(zip(data,data[1:])):
        if u[6]!=v[6]:continue
        p=stage.Quaternion(u[1]);q=stage.Quaternion(v[1])
        r=p.inverted()@q
        if r.w<0:r.negate()
        omega=math.degrees(r.angle);spin=math.degrees(2.*math.atan2(r.z,r.w))
        pan=math.degrees(stage.V((0.,0.,1.)).angle(r@stage.V((0.,0.,1.))))
        nums.append([i+1,omega,abs(spin),pan,100.*abs(u[2]/v[2]-1.),abs(u[3]-v[3]),abs(u[4]-v[4])])
    a=np.asarray(nums)
    print(key,'peak turn, roll, swing, zoom %, filmback',np.round(a.max(axis=0)[1:],3).tolist(),
           'at',a[:,0][a.argmax(axis=0)[1:]].astype(int).tolist(),'time',round(time.monotonic()-tt,2),flush=True)
for k in sys.argv[sys.argv.index('--')+1:]:
    for i in cut:
        if i.startswith(k) and i!='D04':watch(i)
