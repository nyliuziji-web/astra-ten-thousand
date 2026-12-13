"""blender -b --factory-startup -P src/shoot.py -- R04 -w 1440 -s 12 -f 0 72"""
import sys,time,os,argparse,importlib,traceback,gc
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import stage
from cut import cut,frames,FPS
from locations import framepath
from exposure import Exposure
import bpy as B
ap=argparse.ArgumentParser()
ap.add_argument('keys',nargs='+')
ap.add_argument('-w',type=int,default=1200)
ap.add_argument('-s',type=int,default=8)
ap.add_argument('-f',nargs='+',type=int)
ap.add_argument('--tag',default='study')
ap.add_argument('--step',type=int,default=1)
ap.add_argument('--start',type=int,default=0)
ap.add_argument('--end',type=int,default=999999)
ap.add_argument('--resume',action='store_true')
ap.add_argument('--custom',action='store_true',help='Override the negative recipe when resuming test exposures')
ap.add_argument('--depth',type=int,default=4)
ap.add_argument('--jpg',action='store_true')
ap.add_argument('--sample',type=float,nargs='+')
a=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
def render(k,which=None):
    d=framepath(k,a.tag)
    d.mkdir(parents=True, exist_ok=True)
    ext='.jpg' if a.jpg else '.exr'
    fs=a.f or ([min(frames(k)-1,int(f*frames(k))) for f in a.sample] if a.sample else range(a.start,min(frames(k),a.end),a.step))
    fs=[f if f>=0 else f+frames(k) for f in fs]
    if a.resume:fs=[f for f in fs if not (d/f'{f:05d}{ext}').is_file()]
    if k=='C05':
        from choir_score import section
        if which is None:
            for inst in dict.fromkeys(section(f) for f in fs):render(k,inst)
            return
        fs=[f for f in fs if section(f)==which]
    if not fs:return
    start=time.monotonic()
    # Resumed master negatives use the shot's current preset. This also
    # lets a reel supervisor group takes that use different budgets.
    samples,depth=a.s,a.depth
    if a.tag=='neg1' and a.resume and not (a.jpg or a.custom):
        from reel import film
        _,samples,depth=film(k,a.w)
    s=stage.start(a.w,samples,0,depth)
    optical=k in ('A01','A02','A04','A05','R05','R06','R07','C03','C04','C06','C07','D01','D02','D03') or (k=='C05' and which in ('birds','wheel'))
    if optical and not a.jpg and a.w>=3000:
        s.cycles.denoiser='OPENIMAGEDENOISE'
        s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
        s.cycles.denoising_prefilter='ACCURATE'
        s.cycles.denoising_use_gpu=s.cycles.device=='GPU'
    if a.jpg:
        s.render.image_settings.file_format='JPEG'
        s.render.image_settings.quality=95
        s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    modname='worlds.'+dict(A='voice',B='fission',R='rain',C='choir',D='returning')[k[0]]
    mod=importlib.import_module(modname)
    importlib.reload(mod)
    anim=mod.build(k,which) if which else mod.build(k)
    print('BUILT',k,round(time.monotonic()-start,2),flush=True)
    iris=Exposure(s,k,anim,a.tag,a.jpg)
    try:
        for i,f in enumerate(fs):
            t=time.monotonic();iris.set(f)
            path=d/f'{f:05d}{ext}'
            s.render.filepath=str(d/('expose'+ext))
            B.ops.render.render(write_still=True)
            iris.check(f)
            os.replace(s.render.filepath,path)
            print(f'PRINT {k} {f:04d} {i+1}/{len(fs)} {time.monotonic()-t:.2f}s   total {time.monotonic()-start:.1f}s',flush=True)
    finally:iris.close()
    del anim
    gc.collect()
for k in a.keys:render(k)
print("SHOOT_COMPLETE",flush=True)
