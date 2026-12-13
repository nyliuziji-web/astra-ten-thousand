"""Four clocks across the cut.

Units: radians, seconds.  A slowly responding mutual torque at the fundamental
and a weaker overtone.  The wheel is the sole clock whose escapement changes
after the initial entrainment.  Sync isn't looked up in an animation curve.
The 5-lobed relation between the two arms of each instrument is by design.
"""
from functools import lru_cache
from math import pi, sin, cos, sqrt
import numpy as np
TAU=2*pi
TICK=240
RAD=.716
# A rotation of one full turn gives five distinct returns of the needle.
MODES=('lens','tide','wheel','birds')
NATIVE=.245+(np.array([.299,.173,.263,.225])-.24)*.55
PLAIN=(0,1,3)
G=2
def smooth(a,b,t):
    x=min(1.,max(0.,(t-a)/(b-a)));return x*x*(3-2*x)
def derivative(t,y,perturb=True,exchange=True):
    span=smooth(12.,23.,t) if exchange else 0.
    change=smooth(37.32,38.52,t) if perturb else 0.
    omega=NATIVE.copy()
    omega[G]+=.258*change
    # Identical weak interactions before & after the gear is unshipped.
    u=y[:4]
    a,b,c,d=u
    s=np.sin(u);v=np.cos(u)
    link=(np.sum(s)*v-np.sum(v)*s)*.25
    h,j,l=sin(2*a-c),sin(2*b-c),sin(2*d-c)
    harmonics=np.array([-.19*h,-.19*j,(h+j+l)/3,-.19*l])
    force=span*(1.15*link+.31*harmonics)
    return np.r_[TAU*omega+y[4:],(force-y[4:])/1.32]
@lru_cache(None)
def run(perturb=True,exchange=True):
    times=np.arange(0,57*TICK+1)/TICK
    states=np.zeros((len(times),8))
    states[0,:4]=[.24,3.34,2.42,5.32]
    h=1/TICK
    # midpoint RK2, with 10 integration steps per exposure
    for i,t in enumerate(times[:-1]):
        y=states[i]
        dy=derivative(t,y,perturb,exchange)
        states[i+1]=y+h*derivative(t+h/2,y+dy*(h/2),perturb,exchange)
    return times,states[:,:4]
def angle(t,voice):
    v=MODES.index(voice) if isinstance(voice,str) else voice
    times,states=run()
    return np.interp(t,times,states[:,v])
def trace(t,voice,ratio=RAD):
    p=angle(t,voice)
    return np.exp(1j*p)+ratio*np.exp(-4j*p)
def section_id(f):
    return min(7,(f//36 if f<144 else 4+(f-144)//12))
def handles(f):
    # Slip the real takes in the edit by a few frames to follow the point of
    # the pen across worlds. This has no effect on the clocks themselves.
    return (5,0,1,-2,4,1,-2,0)[section_id(f)]
# Lead the entrance with two more frames from the same flight.
LEAD_IN=2
def take_offset(key,f):
    return handles(f) if key=='C05' else (LEAD_IN if key=='C04' else 0)
def section(f):
    # The eight edits return on four accented notes, then in double diminution.
    return ('tide','wheel','birds','lens','tide','birds','lens','wheel')[section_id(f)]
def report(drive=True,exchange=True):
    ts,w=run(drive,exchange)
    root=np.abs(np.exp(1j*w).mean(axis=1))
    print('changed',drive,'coupled',exchange)
    for a,b in [(1,10),(21,26),(28,36),(38.5,42),(43,47),(47,52)]:
        m=(ts>=a)&(ts<b)
        phi=w[m]
        hz=(phi[-1]-phi[0])/TAU/(ts[m][-1]-ts[m][0])
        def match(k):
            return np.abs(np.exp(1j*(k*phi[:,PLAIN]-phi[:,G,None])).mean(axis=0)).mean()
        print('%4g-%g  hz'% (a,b),('%.3f '*4)%tuple(hz),'R %.3f, phase lock 1:1 %.3f / 2:1 %.3f'%(root[m].mean(),match(1),match(2)))
if __name__=='__main__':
    report();report(False);report(True,False)
