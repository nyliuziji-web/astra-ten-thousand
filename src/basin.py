"""Incompressible shallow ink, with a separate forced ripple field.

A periodic box of advected vorticity. Velocity comes from solving for a stream
function in Fourier space. Pigment rides the velocity on a denser grid with
a limited predictor-corrector. Height is an expressive surface composed from
the capillary wave equation, speed and vorticity. This is not a 3D fluid solver.
All integration times are measured from the start of REUNION.
"""
from __future__ import annotations
from pathlib import Path
import os,math,time,sys
import numpy as np,cv2 as cv
from scipy import fft
from choir_score import RAD,angle,TAU,smooth,trace,section
from choir_score import handles
from cut import *
cv.setNumThreads(3);cv.ocl.setUseOpenCL(False)
ROOT=Path(__file__).resolve().parent.parent
VAULT=Path(os.getenv('ASTRA_VAULT',os.getenv('ASTRA_CACHE',ROOT/'cache')))
L=6.4
def cloud(x,y,a,b,r):
    return np.exp(-((x-a)**2+(y-b)**2)*(1./r**2))
def frame(t):
    return VAULT/'salt_v2'/f'{round(t*24):05d}.npz'
def wrap(a):return np.concatenate((a[-1:],a,a[:1]))
def advect(a,i,j):
    b=cv.remap(a,i,j,cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP)
    return b
def coordinate(n):
    y,x=np.mgrid[:n,:n].astype('f')
    return x,y,(x/n-.5)*L,(y/n-.5)*L
def compress(x,k=1):
    return np.float16(x/k)
def tidepath(t):
    c=1j*trace(t,'tide');return float(c.real),float(c.imag)
def times():
    yield from range(7*24,14*24)
    for f in range(192):
        if section(f)=='tide':yield 28*24+f+handles(f)
class Sea:
    def __init__(self,n=512,m=1536):
        self.n=n;self.m=m
        rng=np.random.default_rng(1804)
        self.i,self.j,x,y=coordinate(n)
        self.x,self.y=x,y
        self.p,self.q,X,Y=coordinate(m)
        self.dx=L/n
        kx=fft.rfftfreq(n,d=L/n).astype('f')[None]*TAU
        ky=fft.fftfreq(n,d=L/n).astype('f')[:,None]*TAU
        k2=kx**2+ky**2
        k2[0,0]=100000.
        self.hx=1j*ky/k2
        self.hy=-1j*kx/k2
        # ignore the DC velocity; no external drift.
        self.decay=np.exp(-.000021*k2/48)
        self.decay[0,0]=0.
        v=np.zeros_like(x)
        for j in range(124):
            a,b=rng.uniform(-2.88,2.88,2)
            v+=rng.uniform(-5.,5.)*cloud(x,y,a,b,rng.uniform(.054,.25))
        self.w=v;self.eta=np.zeros_like(v);self.eta_out=np.zeros_like(v)
        self.pigment=np.zeros_like(X)
        for i,(r,h) in enumerate(((5,.245),(8,.117),(31,.056),(81,.038),(194,.021),(433,.018),(792,.008))):
            t=rng.standard_normal((r,r)).astype('f')*h
            self.pigment+=cv.resize(t,(m,m),interpolation=cv.INTER_CUBIC)
        self.pigment+=.472+.071*np.sin(X*52+6*np.sin(2*Y)+17*np.cos(2*X))
        self.pigment=np.clip(self.pigment,0.,1.)
        self.kernel=np.ones((3,3),'u1')
        self.sol=np.zeros_like(self.w)
        self.peak=0.
    def step(self,t,inks=True):
        n,m=self.n,self.m
        x,y=self.x,self.y
        dt=1./48
        # A narrow moving dipole and several fixed eddies stir the ink.
        a,b=tidepath(t);u,v=tidepath(t-.007)
        p=a-u;q=b-v;norm=math.hypot(p,q)+.0000001
        p*=.094/norm;q*=.094/norm
        fore=cloud(x,y,a-q,b+p,.147);aft=cloud(x,y,a+q,b-p,.147)
        self.w+=dt*62.*(fore-aft)
        twist=angle(t,'tide')
        for j in range(5):
            th=TAU*j/5+.65
            r=.629+.087*math.sin(t*1.6+th)
            self.w+=dt*(3.6+1.63*math.cos(t*2.1+th))*cloud(x,y,r*math.cos(th),r*math.sin(th),.155)
        # Solve -Laplacian(psi)=w, with v=(psi_y,-psi_x).
        spec=fft.rfft2(self.w,workers=2)*self.decay
        vx,vy=fft.irfft2(np.stack([spec*self.hx,spec*self.hy]),workers=3)
        self.peak=max(self.peak,float(np.max(vx*vx+vy*vy))**.5)
        ii=self.i-vx*(dt/(2*self.dx));jj=self.j-vy*(dt/(2*self.dx))
        dx=advect(vx,ii,jj)*(dt/self.dx);dy=advect(vy,ii,jj)*(dt/self.dx)
        # midpoint backtrace and damped correction
        old=self.w
        fw=advect(old,self.i-dx,self.j-dy)
        rev=advect(fw,self.i+dx,self.j+dy)
        self.w=(fw+.39*(old-rev))*.993
        self.w=cv.GaussianBlur(self.w,(3,3),.38)
        self.top=np.hypot(vx,vy)
        self.ux=vx;self.uy=vy
        # CFL for the wave step: (tau/dx)*.631=.526, below the 2D limit.
        for sub in range(2):
            a0,b0=tidepath(t+dt*sub*.5)
            drop=cloud(x,y,a0,b0,.088)
            f=.0037*drop*math.cos(20.*t)+.0012*(fore-aft)
            lap=cv.Laplacian(self.eta,cv.CV_32F,borderType=cv.BORDER_REFLECT_101)
            new=self.eta+.983*(self.eta-self.eta_out)+(.631*dt*.5/self.dx)**2*lap+f
            self.eta_out,self.eta=self.eta,new
        if inks:
            # MacCormack/BFECC with a local maximum principle.
            u2=cv.resize(dx,(m,m),interpolation=cv.INTER_CUBIC)*(m/n)
            v2=cv.resize(dy,(m,m),interpolation=cv.INTER_CUBIC)*(m/n)
            raw=self.pigment
            fw=advect(raw,self.p-u2,self.q-v2)
            back=advect(fw,self.p+u2,self.q+v2)
            new=fw+.455*(raw-back)
            bounds=cv.dilate(fw,self.kernel)
            np.minimum(new,bounds,out=new)
            np.maximum(new,cv.erode(fw,self.kernel),out=new)
            self.pigment=new
            # Two slightly different filaments are fed beside the moving point.
            I=int(m*(.5+a/L));J=int(m*(.5+b/L));r0=int(.43*m/L)
            sl=np.s_[J-r0:J+r0,I-r0:I+r0]
            sx=(self.p[sl]-I)*(L/m);sy=(self.q[sl]-J)*(L/m)
            w=cloud(sx,sy,0.,0.,.122)
            trail=.53+.41*np.sin((p*sy-q*sx)*1980+t*6.)
            self.pigment[sl]+=.657*w*(trail-self.pigment[sl])
    def save(self,t):
        fname=frame(t);fname.parent.mkdir(parents=True,exist_ok=True)
        top=compress(self.top);eta=compress(self.eta);w=compress(self.w)
        grain=np.uint16(np.clip(self.pigment,0,1)*65535.)
        with fname.with_suffix('.tmp').open('wb') as f:
            np.savez(f,dye=grain,flow=top,w=w,ripple=eta,ux=compress(self.ux),uy=compress(self.uy))
        os.replace(fname.with_suffix('.tmp'),fname)
    def check(self,t):
        dvx=(np.roll(self.ux,-1,1)-np.roll(self.ux,1,1))*.5/self.dx
        dvy=(np.roll(self.uy,-1,0)-np.roll(self.uy,1,0))*.5/self.dx
        relative=np.std(dvx+dvy)/(np.std(self.w)+1e-7)
        print(f'time={t:5.2f}  Vmax {self.peak:4.2f}  w_rms {np.std(self.w):.3f}   ripple {self.eta.min():.3f} / {self.eta.max():.3f}  pigment {self.pigment.std():.3f}   div/curl {relative:.5f}',flush=True)
        if not math.isfinite(relative) or self.peak>100:raise ValueError('Divergence')
def bake():
    want=set(times())
    t0=time.monotonic()
    sea=Sea()
    for j in range(round(3*48),max(want)*2+1):
        t=j/48
        sea.step(t)
        if j%144==0:
            sea.check(t)
            print('elapsed',round(time.monotonic()-t0,1),flush=True)
        if j%2==0 and j//2 in want:sea.save(t)
    sea.check(t);print('salt complete',len(want),round(time.monotonic()-t0,1))
if __name__=='__main__':bake()
