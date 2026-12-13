"""The listening room. One sample clock, two loudspeakers, three perspectives."""
import os,math,time
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy import signal as sg
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d
from locations import VAULT
from cut import cut
RATE=48000
TAU=math.tau
DRY=VAULT/'desk'
LENGTH=218
FAMILIES=('orchestra','machinery','air','word')
CUES={'A':(0,32),'B':(32,74),'R':(74,138),'C':(138,190),'D':(190,218)}
def origin(key):return max(0,CUES[key][0]-4)
def extent(key):return min(CUES[key][1]+9,LENGTH)-origin(key)
def tick(sec):return round(RATE*float(sec))
def ramp(t,a,b):
    u=np.clip((t-a)/(b-a),0.,1.)
    return u*u*(3.-2.*u)
def db(x):return 10.**(x*.05)
def ndb(f):return 20*np.log10(np.maximum(1.e-10,f))
def hz(n):return 440*2**((np.float64(n)-69)/12)
def note(c):
    if isinstance(c,str):
        return 12*(int(c[-1])+1)+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[c[0]]+c.count('#')-c.count('b')
    return c
def tune(c):return hz(note(c))
def phase(f):return np.float32(TAU/RATE*np.cumsum(f,dtype=np.float64))
def sec(d):return np.arange(tick(d),dtype='f')/RATE
def stereo(y):return np.column_stack([y,y]) if y.ndim==1 else y
def peak(x,k=1):return np.float32(x*(k/(1.e-12+np.max(np.abs(x)))))
def rms(x,t=0):
    if t:
        a=np.float64(x[:tick(t)])
    else:a=np.float64(x)
    return math.sqrt(np.mean(a*a)+1.e-20)
def level(x,k=1.,t=0):return np.float32(x*(k/rms(x,t)))
def rmsdb(x):return ndb(rms(x))
def flt(y,lo=None,hi=None,order=2,fs=RATE):
    if not lo and not hi:return y
    if lo and hi:k='bandpass';b=(lo,hi)
    else:k='highpass' if lo else 'lowpass';b=lo or hi
    sos=sg.butter(order,b,k,output='sos',fs=fs)
    return np.float32(sg.sosfilt(sos,y,axis=0))
def reson(y,f,q=7.):
    b,a=sg.iirpeak(f,q,fs=RATE)
    return np.float32(sg.lfilter(b,a,y,axis=0))
def whiten(rng,n):return rng.standard_normal(n,dtype='f')
def haze(rng,t,lo=180,hi=6800,order=2):
    return level(flt(whiten(rng,t.shape),lo,hi,order))
def smooth_noise(rng,n,speed=8.,bias=0.,amp=1.):
    length=n/RATE; m=max(3,round(length*speed)+1)
    t=np.linspace(0.,m-1,n,dtype='f')
    i=np.minimum(m-2,t.astype('i'))
    x=ramp(t-i,0.,1.)
    v=whiten(rng,m)*amp+bias
    return np.float32(v[i]*(1.-x)+v[i+1]*x)
def add(dst,start,src,gain=1.):
    lo=max(0,-start);hi=min(len(src),len(dst)-start)
    if hi>lo:
        v=gain
        if isinstance(gain,np.ndarray) and gain.ndim>0 and len(gain)==len(src):v=gain[lo:hi]
        dst[start+lo:start+hi]+=v*src[lo:hi]
def balance(src,pan,width=1.0):
    if src.ndim==2:
        a=src[:,0];b=src[:,1]
        if width!=1:
            m=(a+b)*.5;s=(a-b)*(.5*width)
            a=m+s;b=m-s
    else:a=b=src
    # Constant power, including moving sources.
    p=np.clip(pan,-.999,.999)
    return np.column_stack((np.sqrt(1.-p)*a,np.sqrt(1.+p)*b)).astype('f')
def respeed(src,speed):
    n=int(len(src)/speed)
    idx=np.arange(n)*speed
    k=np.arange(len(src))
    return np.float32(np.interp(idx,k,src))
def env(t,marks):
    k,v=zip(*marks)
    return np.float32(np.interp(t,k,v))
def digest(path,data):
    path.parent.mkdir(exist_ok=True,parents=True)
    tmp=path.with_suffix('.new.wav')
    wavfile.write(tmp,RATE,np.float32(data))
    os.replace(tmp,path)
def retrieve(path):
    r,x=wavfile.read(path)
    assert r==RATE and np.isfinite(x).all()
    return np.float32(x)
def audition(path,x,gain=.88):
    DRY.mkdir(parents=True,exist_ok=True)
    wavfile.write(DRY/path,RATE,np.int16(32767*peak(x,gain)))

@lru_cache(4)
def iris(room):
    # Synthetic impulse responses. Different carpets of early reflections and
    # different losses at each frequency. Two independent ears share the walls.
    rng=np.random.default_rng([742,391,1963][room])
    rt,pre,spread,last=[(1.31,.0095,.056,.161),(6.85,.042,.123,.431),(3.7,.019,.196,.221)][room]
    t=sec(rt*1.16)
    y=np.zeros((len(t),2),'f')
    for f0,f1,d,a in [(75,295,.90,.39),(220,1630,1.0,1.),(1250,5900,.69,.676),(4350,12500,.442,.222)]:
        b=np.exp((-6.90776/(rt*d))*t)
        mono=haze(rng,t,f0,f1)
        corr=.47 if f0<200 else .214
        for i in range(2):
            y[:,i]+=a*b*(haze(rng,t,f0,f1)+corr*mono)
    attack=ramp(t,pre,pre+spread*.67)
    y*=attack[:,None]
    skip=np.zeros_like(y)
    for v in range(31):
        onset=pre+rng.random()**1.63*last
        sign=rng.choice([-1.,1.])
        pan=rng.uniform(-.941,.941)
        a=sign*math.exp(-(onset-pre)/spread)
        for i in [0,1]:
            side=(-1 if i==0 else 1)*pan
            skip[tick(onset+.00036*(1.-side)),i]+=a*(1.+side)
    skip=flt(skip,120,8510,1)
    def scale(u):
        return np.float32(u/(np.sqrt((u*u).sum(axis=0,keepdims=True))+1.e-9))
    return scale(scale(y)+[1.17,.43,.72][room]*scale(skip))

def reverb(src,room):
    response=iris(room)
    # Very small opposite-channel injection in the diffuse tail.
    combined=src+.207*src[:,::-1]
    return np.stack([sg.oaconvolve(response[:,k],combined[:,k])[:len(src)] for k in [0,1]],axis=1).astype('f')
def place_gain(t0,arr,curve):
    if not curve:return
    nt=np.arange(len(arr))/RATE+t0
    c=np.array(curve)
    gain=np.float32(np.interp(nt,c[:,0],c[:,1]))
    arr*=gain[:,None]
class Desk:
    def __init__(self,key,family,seed):
        self.key=key;self.bus=family;self.origin=origin(key)
        self.size=tick(extent(key));self.rng=np.random.default_rng(seed)
        self.dry=np.zeros((self.size,2),'f')
        self.close=np.zeros_like(self.dry)
        self.distant=np.zeros_like(self.dry)
        self.count=0
    def index(self,t):return tick(t)-tick(self.origin)
    def put(self,t,x,a=1.,pan=0.,hall=.35,room=.21,width=1.):
        if not len(x):return
        y=balance(x,pan,width)
        if isinstance(a,np.ndarray) and a.ndim:a=a[:,None]
        y*=a
        start=self.index(t)
        add(self.dry,start,y)
        if hall:add(self.distant,start,y,hall)
        if room:add(self.close,start,y,room)
        self.count+=1
    def print(self,curve=None,wet=1.,alt=False):
        y=self.dry.copy()
        if np.max(abs(self.close))>1.e-8:y+=reverb(self.close,0)*(.533*wet)
        if np.max(abs(self.distant))>1.e-8:y+=reverb(self.distant,2 if alt else 1)*(.491*wet)
        place_gain(self.origin,y,curve)
        y=flt(y,24,None)
        if not np.isfinite(y).all():raise ValueError(self.key)
        return y
    def take(self,name,curve=None,wet=1.,alt=False):
        y=self.print(curve,wet,alt)
        f=DRY/name/f'{self.key}_{self.bus}.wav'
        digest(f,y)
        print(f'{f.stem}: {self.count} sources, {rmsdb(y):.2f} dB RMS, {ndb(abs(y).max()):.2f} peak',flush=True)
        return f
