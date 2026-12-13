"""Photochemical finishing. Scene-linear radiance in, 16 bit display RGB out.

Uses the AgX transforms shipped with Blender. All the lens work is in
scene-referred light; each glint bleeds its own colour into the surrounding air.
"""
import os,sys,math,time,functools
from pathlib import Path
os.environ.setdefault('OPENCV_IO_ENABLE_OPENEXR','1')
import cv2 as cv
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from cut import *
from locations import framepath
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(os.getenv('ASTRA_CACHE',ROOT/'cache'))
sys.path.insert(0,str(CACHE/'py'))
wheel=ROOT/'.runtime'/f'py{sys.version_info.major}{sys.version_info.minor}'
if wheel.is_dir():sys.path.insert(0,str(wheel))
cv.setNumThreads(3)
cv.ocl.setUseOpenCL(False)
pool=ThreadPoolExecutor(4)

@functools.lru_cache(None)
def filmstock(look='AgX - Medium High Contrast'):
    import PyOpenColorIO as ocio
    path=Path(os.environ['BLENDER']).parent/'4.5/datafiles/colormanagement/config.ocio'
    config=ocio.Config.CreateFromFile(str(path))
    trans=ocio.LookTransform(src='Linear Rec.709',dst='AgX Base sRGB',looks=look)
    return config.getProcessor(trans).getDefaultCPUProcessor()

def agx(rgb,look='AgX - Medium High Contrast'):
    cpu=filmstock(look)
    if not rgb.flags.c_contiguous:rgb=np.ascontiguousarray(rgb)
    for _ in pool.map(cpu.applyRGB,np.array_split(rgb,4)):pass
    return rgb

def take(f):
    a=cv.imdecode(np.fromfile(f,'u1'),cv.IMREAD_UNCHANGED)
    if a is None or a.shape[2]!=3 or a.dtype!=np.float32:raise RuntimeError(str(f))
    return cv.cvtColor(a,cv.COLOR_BGR2RGB)
def read(k,n,tag='neg1'):
    return take(framepath(k,tag)/f'{n:05d}.exr')
def save(fname,rgb,quality=96):
    f=Path(fname);f.parent.mkdir(exist_ok=True,parents=True)
    img=cv.cvtColor(rgb,cv.COLOR_RGB2BGR)
    if img.dtype==np.float32:img=np.uint16(np.clip(img*65535+.5,0,65535))
    if f.suffix.lower()=='.jpg' and img.dtype==np.uint16:img=(img>>8).astype('u1')
    opts=[cv.IMWRITE_JPEG_QUALITY,quality] if f.suffix.lower()=='.jpg' else [cv.IMWRITE_PNG_COMPRESSION,3]
    cv.imencode(f.suffix,img,opts)[1].tofile(f)

def soft(a,x,y=None):
    if y is None:y=x
    return cv.GaussianBlur(a,(0,0),x,sigmaY=y,borderType=cv.BORDER_REPLICATE)
@functools.lru_cache(4)
def corner(h,w):
    x=np.linspace(-1,1,w,dtype='f'); y=np.linspace(-1,1,h,dtype='f')[:,None]
    d=x*x+.59*y*y
    return np.minimum(1.35,d**1.46)
def lens(a,ev=0.,iris=1.,glow=1.,streak=1.,ceiling=20.):
    h,w=a.shape[:2];a*=2**ev
    # Small negative values can appear in the denoiser around saturated glints.
    np.maximum(a,0.,out=a)
    if not cv.checkRange(a,quiet=True)[0]:raise ArithmeticError('Invalid pixel')
    screen=cv.resize(a,(w//2,h//2),interpolation=cv.INTER_AREA)
    luma=cv.transform(screen,np.array([[.27,.63,.10]],'f'))
    screen*=(np.minimum(1.,ceiling/(luma+.05))*(.15+.85*luma/(luma+.89)))[:,:,None]
    near=soft(screen,1.62)
    far=cv.resize(screen,(w//8,h//8),interpolation=cv.INTER_AREA)
    inner=soft(far,1.98)
    mid=soft(far,5.7)
    cloud=cv.resize(far,(w//24,h//24),interpolation=cv.INTER_AREA)
    veil=soft(cloud,6.1)
    # Elliptical stop, just a trace of gold where warm light strikes the emulsion.
    band=np.maximum(far-1.85,0)
    line=soft(band,13.7,.76)+soft(band,48.,.60)*.34
    far=inner*.096+mid*.063+cv.resize(veil,(far.shape[1],far.shape[0]))*.044
    far+=line*np.array([.102,.08,.056],'f')*streak
    far*=np.array([1.15,.97,.89],'f')*glow
    near*=.115*glow
    near+=cv.resize(far,(w//2,h//2))
    # Use a point spread function whose brightest 93 percent is unscattered.
    a*=1.-.074*glow
    a+=cv.resize(near,(w,h))
    if iris:a*=(1-.225*iris*corner(h,w))[:,:,None]
    return a
def stock_noise(a,frame,strength=.95):
    # One moving grain, with a fixed tiny chromatic bias in its response.
    h,w=a.shape[:2];rng=np.random.default_rng(123456789+frame)
    z=rng.standard_normal((h,w),dtype='f')
    z=1.07*z+.37*soft(z,.74)
    a+=(z*(.00265*strength))[:,:,None]
    return a
def settings(k,f):
    # Printer lights, in linear stops before the display transform. Continuous
    # shots across cut boundaries share a stop and a point spread function.
    t=f/FPS
    def ramp(a,b):
        u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)
    if k=='A01':return dict(ev=.125+.74*ramp(.42,1.32)-.912*ramp(2.31,2.96)+.319*ramp(3.21,4.46),
                             glow=.93,streak=.879,iris=.897)
    if k=='A03':return dict(ev=-.55,glow=.74,streak=.69)
    if k=='B03':return dict(ev=.05+.668*ramp(.12,2.11)-.134*ramp(4.54,5.87),glow=1.-.158*ramp(.21,1.8))
    if k=='R01':return dict(ev=.08+.12*ramp(.6,4.4),glow=.91)
    if k=='R02':return dict(ev=.17,glow=.91)
    if k=='R03':return dict(ev=.16+.49*ramp(.4,5.89),glow=.853)
    if k=='R04':return dict(glow=.96,streak=.89)
    if k=='R05':return dict(ev=.688*ramp(5.852,7.99),glow=.854,streak=.82)
    if k=='R06':return dict(ev=-.39+.34*ramp(.0,2.36)-.186*ramp(2.5,6.35),glow=.859,iris=.76)
    if k=='R07':return dict(ev=-.140+.18*ramp(.27,2.66),glow=.849,streak=.743,iris=.765)
    if k=='R08':return dict(ev=.04+.26*ramp(1.51,5.9)-.3*ramp(6.42,8.41),glow=.849+.27*ramp(6.,8.7),streak=.743,iris=.765)
    if k=='C01':return dict(ev=-.147*ramp(.37,.97),glow=.75,iris=.764,streak=.743)
    if k=='C02':return dict(ev=.027,glow=.907,streak=.931)
    if k=='C03':return dict(ev=-.148+.231*ramp(3.8,6.576),glow=.852)
    if k=='C04':
        # Keep the sunset bright but let the pen read as it passes over
        # the disc. Limit only the light scattered by the lens. The pen's
        # colour and silhouette still come from the original exposure.
        return dict(ev=-.461-.421*ramp(1.7,6.73),glow=.73,iris=.881,
                    ceiling=20.-17.47*ramp(4.43,6.18))
    if k=='C05':
        from choir_score import section
        stop,light={'tide':(.68,.971),'wheel':(-.036,.914),'birds':(-.984,.58),'lens':(-.381,.851)}[section(f)]
        return dict(ev=stop,glow=light,streak=.792,iris=.83)
    if k=='C06':return dict(ev=-.036-.137*ramp(3.6,6.8),glow=.915,streak=.811,iris=.83)
    if k=='C07':return dict(ev=.114+.301*ramp(3.21,5.68)-.315*ramp(6.38,8.842),glow=.838,iris=.87)
    if k=='D01':return dict(ev=.10+.358*ramp(.36,2.72)-.178*ramp(4.92,6.81),glow=.856,iris=.864)
    if k=='D02':return dict(ev=.28+.13*ramp(1.77,3.74)-.233*ramp(5.2,6.93),glow=.856,iris=.864)
    if k=='D03':return dict(ev=.177+.215*ramp(2.7,5.161),glow=.847+.22*ramp(4.6,6.68),iris=.864)
    if k=='D04':return dict(ev=.449,glow=1.12)
    return {}
def lightshaft(out,f):
    """Deepen the midtones in the crossed shafts of light, without keying the bead."""
    def drift(lo,hi):
        t=min(1.,max(0.,(f-lo)/(hi-lo)))
        return t*t*(3.-2.*t)
    mix=drift(35,100)*(1.-drift(122,160))
    if not mix:return out
    u=1.-out
    out*=1.-(.37*u*u+.11*u)*mix
    y=cv.cvtColor(out,cv.COLOR_RGB2GRAY)
    return out+(out-y[:,:,None])*(.148*mix)
def glints(out):
    # Unresolved caustics as a fast lens rim crosses other, defocused glass.
    # Suppress isolated high spatial frequencies only where they dominate
    # edges. Use the display-referred values, before adding film grain.
    g=cv.cvtColor(out,cv.COLOR_RGB2GRAY)
    lap=soft(g,.88)
    noise=soft(cv.absdiff(g,lap),1.93)
    detail=soft(cv.absdiff(lap,soft(g,2.22)),2.13)
    x=np.clip((noise-.61*detail-.0032)*59.,0.,1.)
    w=x*x*(3.-2.*x)
    v=cv.absdiff(g,soft(g,1.43))
    weight=np.minimum(1.,(2.1*noise+.079)/(v+.0001))*w
    return out+(soft(out,1.03)-out)*weight[:,:,None]*.824

def grade(k,f,a,noise=1.,variant=None,curve=True):
    st=settings(k,f)
    st.update(variant or {})
    a=lens(a,**st)
    out=agx(a)
    # Restrained toe and specular roll-off with no secondary orange/teal split.
    out=cv.transform(out,np.array([[1.046,-.046,-.003],[-.015,1.027,-.012],[-.013,-.031,1.038]],'f'))
    if curve and k=='A03':out=lightshaft(out,f)
    if k=='C01' and out.shape[1]>=3000:out=glints(out)
    if noise:stock_noise(out,f+round(cut[k][0]*FPS),noise)
    return np.clip(out,0,1,out=out)
def integer(a):
    return (np.clip(a,0,1)*65535.+.5).astype(np.uint16)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('key')
    p.add_argument('frames',type=int,nargs='+')
    p.add_argument('--tag',default='neg1')
    p.add_argument('--ev',type=float,default=0.)
    p.add_argument('--glow',type=float,default=1.)
    p.add_argument('--iris',type=float,default=1.)
    p.add_argument('--width',type=int,default=1440)
    p.add_argument('--compare',action='store_true')
    p.add_argument('--out',default='scope')
    a=p.parse_args()
    directory=CACHE/'frames'/a.out/a.key
    for f in a.frames:
        t=time.monotonic()
        frame=read(a.key,f,a.tag)
        t0=time.monotonic()
        q=grade(a.key,f,frame.copy(),variant=dict(ev=a.ev,iris=a.iris,glow=a.glow))
        t1=time.monotonic()
        avg=cv.mean(q);extreme=cv.countNonZero(np.uint8(q[:,:,1]>.99))/(q.shape[0]*q.shape[1])
        print(a.key,f,'io %.2fs grade %.2fs rgb %.3f %.3f %.3f sat %.5f'%(t0-t,t1-t0,*avg[:3],extreme))
        if a.compare:q=np.concatenate([agx(frame),q])
        if a.width:q=cv.resize(q,(a.width,round(a.width*q.shape[0]/q.shape[1])),interpolation=cv.INTER_AREA)
        save(directory/f'{f:05d}.jpg',q)
