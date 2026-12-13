"""Sub-frame water motion for C02.

The 512 grid is Eulerian at each mid-exposure. While the shutter is
open, dye travels on the surface with the measured in-plane velocity.
The velocity is local to a frame. Never advect by a whole frame again.
No interpolation of colours or blend of photographs.
"""
from functools import lru_cache
import numpy as np

@lru_cache(3)
def surface(path):
    with np.load(path) as data:
        d=data['dye'].astype('f')/65535
        p=data['flow'].astype('f')
        h=data['ripple'].astype('f')
        w=data['w'].astype('f')
        ux=data['ux'].astype('f');uy=data['uy'].astype('f')
    depth=h*.632+.106*p**1.66-.0077*np.abs(w)+.027*d.reshape(512,3,512,3).mean(axis=(1,3))
    return d,p,ux,uy,depth

@lru_cache(1)
def inserts(fps):
    # The lake appears twice in the eight-shot medley. Use one-sided
    # height derivatives at its boundaries. Never sample over an edit.
    from choir_score import section,handles
    return frozenset(28*fps+i+handles(i) for i in range(8*fps) if section(i)=='tide')

def slope(frame,t,fps,full=True):
    n=round(t*fps)
    if full:
        start=max(n-1,7*fps);end=min(n+1,14*fps-1)
    else:
        window=inserts(fps)
        start=n-1 if n-1 in window else n
        end=n+1 if n+1 in window else n
        assert n in window and end>start
    a=surface(frame(start/fps))[4]
    b=surface(frame(end/fps))[4]
    return (b-a)*(fps/(end-start))

def transport(x,y,height,taper,ux,uy,dt,length):
    # Material derivative = derivative at a fixed grid point plus
    # transport up the two local slopes. The central height is already
    # evaluated at the shutter time, including the analytic bow wave.
    gx=ux*taper*dt;gy=uy*taper*dt
    dy,dx=np.gradient(height,length/len(ux))
    return x+gx,y+gy,height+gx*dx+gy*dy

def ages(phase,life,t,rate):
    mid=round(t*rate)/rate
    u=np.mod(phase+mid/life,1.)
    return u+(t-mid)/life,u
