"""Guided flight in three dimensions. Positions at t=0 are never projected into
formation. A moving, clock-fed guide provides a broad direction. Every insect
steers, aligns with its nearest neighbours and avoids very close ones.
The second guide is the trace left by TWO clocks with a physical change of ratio.
"""
from pathlib import Path
from math import pi
import numpy as np
import os,sys,time
from scipy.spatial import cKDTree
from choir_score import smooth,angle,trace,section,RAD,TAU
ROOT=Path(__file__).resolve().parent.parent
VAULT=Path(os.getenv('ASTRA_VAULT',os.getenv('ASTRA_CACHE',ROOT/'cache')))
N=8064
DT=1/48
def frame(t):
    return VAULT/'murmur_v1'/f'{round(t*24):05d}.npz'
from choir_score import handles,LEAD_IN
def frames():
    yield from range(21*24,28*24+LEAD_IN)
    for f in range(192):
        if section(f)=='birds':yield 28*24+f+handles(f)
    yield from range(43*24,52*24)
def asxyz(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def unit(a):
    return a/np.sqrt(np.maximum((a*a).sum(axis=-1,keepdims=True),1.e-10))
def rose(phi):return 1j*(np.exp(1j*phi)+RAD*np.exp(-4j*phi))
def blend(a,b,t):
    return (1.-t)*a+t*b
def sat(x):
    a=np.clip(x,0.,1.);return a*a*(3-2*a)
def span(t):
    # A visible echo of the recent flight, not an idealized sine at 2x.
    a=angle(t,3);b=angle(t,2)
    # Reflected between the two halves of the body.
    return asxyz(3.64*np.sin(a),1.32*np.sin(b-.227),.85*np.cos(a)+.13*np.cos(b))
class School:
    def __init__(self,n=N):
        self.n=n
        r=np.random.default_rng(917)
        self.order=r.random(n)
        self.school=r.integers(0,18,n)
        self.bundle=self.school/18*TAU
        self.omega=r.uniform(.75,1.28,n)
        self.flutter=r.random(n)*TAU
        self.noise=r.normal(0.,1.,(n,3)).clip(-2.7,2.7)
        self.delay=r.uniform(-.5,.5,n)*.49
        self.wing=r.uniform(.69,1.27,n)
        self.size=(r.lognormal(-4.08,.28,n)*(.86+.31*np.cos(self.bundle))).clip(.008,.037)
        self.brightness=r.uniform(.5,1.35,n)
        self.species=self.school%3
        self.u=np.linspace(0,TAU,5001)
        dist=np.abs(np.diff(rose(self.u)))
        self.arclen=np.r_[0.,np.cumsum(dist)]/dist.sum()
        self.memory=r.uniform(.15,.4,n)
        self.p=self.guide(18)+r.normal(0.,.15,(n,3))
        self.v=(self.guide(18.+DT)-self.guide(18.))/DT
        self.last=self.guide(18)
        self.acc=np.zeros_like(self.v)
        self.maxspd=0.
    def guide(self,t):
        j=self.order;g=self.bundle;m=self.flutter
        lead=angle(t,3)
        sin,cos=np.sin,np.cos
        # Before the voices lock, two clouds breathe and stream past each other.
        if t<27.5:
            phase=lead*.46+TAU*(j+.06*sin(j*TAU+g))
            h=t-21.
            k=phase
            a=(3.86+.61*sin(3*k-.44*h)+.21*cos(g+.82*h))*cos(k)
            b=1.26*sin(2*k+.41*h+.22*sin(g))+.36*sin(3*k-.93*h)+.34*sin(k+g+h)
            c=2.41*sin(k+.19*sin(g))+.48*cos(3*k+g+1.13*h)
            tide=asxyz(a,b,c)+self.noise*(.147+.13*cos(k+h*.34)**2)[:,None]
            if t<22.8:return tide
        if t<42:
            # Equal arclength guide avoids a pile-up on the tight petals.
            u=(j+(lead*.52)/TAU+.069*sin(2*j*TAU+.4*t)*.4)%1.
            phase=np.interp(u,self.arclen,self.u)
            z=rose(phase)
            tng=-np.exp(1j*phase)+4.*RAD*np.exp(-4j*phase);tng/=np.abs(tng)
            ribbon=.055*np.sin(5*phase+g+1.04*t)+.031*np.cos(13*phase-1.42*t+g)
            z+=1j*tng*ribbon
            a0=asxyz(z.real,z.imag,.072*sin(5*phase)+.076*sin(g+3*phase-1.4*t))
            a0+=self.noise*np.array([.036,.036,.055])
            if t<27.5:return blend(tide,a0,sat((t-22.8+self.delay)/4.46)[:,None])
            if t<37.6:return a0
        if t<47.:
            k=TAU*j+lead*.75
            y=np.sin(2*k+g*.15+t*.41)*1.11+.65*np.sin(3*k+t*.78+g*.37)+.61*np.cos(2*k+.58*t)
            wild=asxyz(4.96*np.cos(k+.15*sin(g)),y,1.22*cos(g+t*.51)+1.61*sin(2*k))
            wild+=self.noise*np.array([.21,.26,.3])
            if t<42:return blend(a0,wild,sat((t-37.6+self.delay)/3.7)[:,None])
            if t<43.42:return wild
        # A delay line driven in X by moth time, in Y by machine time.
        then=t-4.08*j
        strand=span(then)
        a=angle(then,3)
        detail=np.sin(5*a+g+2.27*t)
        roll=np.sin(a*3+g-1.58*t)
        # Separate channels entwine close to the crossing.
        strand[:,1]+=.214*detail*(.47+np.sin(a)**2)+.088*np.sin(g+.22*t)
        strand[:,2]+=.34*roll
        strand+=self.noise*np.array([.066,.072,.091])
        if t<47.:return blend(wild,strand,sat((t-43.42+self.delay)/3.21)[:,None])
        return strand
    def step(self,t):
        guide=self.guide(t)
        vel=(guide-self.last)/DT
        self.last=guide
        tree=cKDTree(self.p)
        d,index=tree.query(self.p,k=7,workers=3)
        d=d[:,1:];index=index[:,1:]
        rel=self.p[:,None,:]-self.p[index]
        align=np.mean(self.v[index],axis=1)-self.v
        close=self.size[:,None]+self.size[index]
        avoid=np.sum(unit(rel)*np.maximum(1.-d/(close*1.41),0.)[:,:,None],axis=1)
        # Semi-implicit spring, with a small phase-dependent wing force.
        # finite response and neighbours round off even a cusped guide.
        turn=smooth(23.,27.,t)*smooth(40.,38.,t)
        k=(1./self.omega)[:,None]
        error=guide-self.p
        wish=np.clip(vel,-10.,10.)
        attract=error*(61.+74.*turn)*k
        thrust=(wish-self.v)*(11.5+3.6*turn)
        quiver=asxyz(np.sin(13.*t+self.bundle),np.cos(22.*t*self.wing+self.flutter),np.sin(16.*t+self.flutter))*1.62
        acc=attract+thrust+15.2*avoid+2.21*align+quiver
        speed=np.linalg.norm(acc,axis=1,keepdims=True)
        acc*=np.minimum(1.,108./(speed+.0001))
        self.v+=DT*acc
        mag=np.linalg.norm(self.v,axis=1,keepdims=True)
        self.v*=np.minimum(1.,10.74/(mag+.00001))
        self.p+=self.v*DT
        self.acc=acc
        self.maxspd=max(self.maxspd,float(mag.max()))
        self.near=d[:,0].mean()
        self.error=np.mean(np.sqrt((error*error).sum(axis=1)))
    def save(self,t):
        file=frame(t);file.parent.mkdir(parents=True,exist_ok=True)
        with file.with_suffix('.tmp').open('wb') as f:
            np.savez(f,p=self.p.astype('f'),v=self.v.astype('f'),a=self.acc.astype('f'),
                     size=self.size.astype('f'),w=self.wing.astype('f'),phi=self.flutter.astype('f'),kind=self.species.astype('u1'))
        os.replace(file.with_suffix('.tmp'),file)
def bake():
    t0=time.monotonic()
    want=set(frames());flock=School()
    for i in range(round(18./DT)+1,max(want)*2+1):
        t=DT*i;flock.step(t)
        if i%144==0:
            print(round(t,2),'maxspeed %.3f, mean nearest %.4f, mean tracking error %.4f elapsed %.1f'%(flock.maxspd,flock.near,flock.error,time.monotonic()-t0),flush=True)
            assert np.isfinite(flock.p).all()
        if i%2==0 and (i//2 in want):flock.save(t)
    print('FLIGHT',len(want),round(time.monotonic()-t0,2))
if __name__=='__main__':bake()
