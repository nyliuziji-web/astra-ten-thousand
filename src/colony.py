"""Seven successive generations along both axes yield 100 times 100 cells."""
from math import pi
import numpy as np
def smooth(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
def layer(i,depth):
    stride=128//(2**depth);count=(99//stride)+1
    return (i//stride-(count-1)*.5),i%stride==0
def axis(i,k,delay):
    k=np.clip(k,0,7)
    a=int(np.floor(k));b=min(7,a+1)
    old,on=layer(i,a);new,then=layer(i,b)
    r=smooth((k-a-.18*delay)/.82)
    return old*(1-r)+new*r,np.where(on,1.,np.where(then,smooth(r*1.5),0.))
def state(i,j,t):
    v=np.clip((t+.066)/5.62,0.,1.)
    m=6.7*v**2-10.8*v**3+5.1*v**4
    # Monotonicity of the dolly is controlled separately from accelerated fission.
    m=.72*smooth(v)+.28*v
    x,bx=axis(i,1+6*m,.5+.45*np.sin(j*.138+i*.055))
    y,by=axis(j,7*m,.5+.45*np.cos(j*.071+i*.196))
    x*=3.876;y*=3.72
    s=bx*by
    r=np.hypot(x,y);a=np.arctan2(y,x)
    ph=t*3.-.14*r+.426*np.sin(a*5.13+.05*r)
    z=.72*m*np.sin(ph)+3.1*m*m*np.cos(.065*x-.081*y+t)
    z+=1.11*np.sin(m*pi)*np.cos(a*2.0+.26*r)
    newx=x+.53*m*np.sin(.271*y+.08*x+2*t)
    newy=y+.461*m*np.cos(.117*y-.159*x+1.61*t)
    s*=1-.126*m*(1.+np.cos(ph))
    return newx,newy,z,s,ph,m
def test():
    i,j=np.meshgrid(np.arange(100),np.arange(100))
    counts=[]
    for at in np.linspace(0,6,145):
        x,y,z,s,ph,m=state(i,j,at)
        assert np.isfinite([x,y,z,s,ph]).all()
        counts.append(int(np.sum(s>.001)))
    print('active every second',counts[::24])
    print('monotonic',np.min(np.diff(counts)))
    assert counts[0]==2 and counts[-1]==10000
if __name__=='__main__':test()
