"""Kinematics of the red bead and the escapement for A02. Units in metres.
Every material contact is calculated in the local coordinate system of the head.
"""
import numpy as np,math
def smooth(t):
    u=np.clip(t,0.,1.)
    return u*u*(3.-2.*u)
def times(x):return 1.15+(np.sqrt(np.maximum(0.,1.431**2+.956*.99*x))-1.431)/.478
def tips(t,index):
    dt=t-times(index)
    y=np.maximum(0.,dt)
    reaction=np.sin(24*y)*np.exp(-10.27*y)
    a=-.683+1.179*smooth((dt+.472)/.47)-1.02*smooth((dt-.008)/.495)+reaction*.088
    return np.where(index<0,-.683,a)
def old(t):
    x=np.maximum(-.193,t-1.15)
    k=1.431*x+.239*x*x
    y=np.zeros_like(t)-.218
    X=np.where(t<1.15,-1.047*(1-smooth((t+.3)/1.49)),k*1.023)
    crest=.34*abs(np.sin(math.pi*np.maximum(0,k)))**.88+.086*(1-smooth(t/1.15))
    r=.058+.019*np.cos(k*math.pi*2)
    return X,y,.688+crest,r
def position(t,offset=.298,lip=.012):
    t=np.asarray(t)
    x=np.maximum(0.,t-1.15)
    k=(1.431*x+.239*x*x)/.99
    step=np.floor(k+1.e-11)
    a=times(step);b=times(step+1.)
    elapsed=t-a
    dur=b-a
    # Horizontal momentum survives the bounce. The cap follows a damped sine
    # for 26 ms before the bead leaves it behind.
    hold=.026
    dur0=dur-hold
    phase=np.clip((elapsed-hold)/dur0,0.,1.)
    arc=4.*phase*(1.-phase)
    lead=np.clip((t-.133)/(1.15-.133),0.,1.)
    travel=np.where(t<1.15,-1.+lead*.34+.66*smooth(lead),k)
    r=.0756-.0066*smooth(np.maximum(0.,k-1.)/7.)
    height=.116+.217*(dur0/.596)**1.68
    # A very short arc along the rim. The register keeps a separate depth
    # from the arm. It is nearly, but not quite, an edge-on strike.
    y=-offset-lip*arc
    kick=-.094*math.sin(hold*24.)*math.exp(-10.27*hold)
    h0=-.094*np.sin(24.*elapsed)*np.exp(-10.27*elapsed)
    spring=np.where(elapsed<=hold,h0,kick*(1.-phase)**1.13)
    z=.604+r+height*arc+spring
    z=np.where(t<1.15,.604+r+.204*4*lead*(1.-lead),z)
    return travel*1.023,y,z,r
def separation(t,fun=position):
    t=np.asarray(t)
    x,y,z,r=fun(t)
    head_distance=[]
    points=np.floor(x/1.023).astype(int)
    for n in (points,points+1):
        # The face of the arm is tilted. Transform the centre back to its
        # rest frame before taking the distance to the spun profile.
        a=tips(t,n)
        dx=x-1.023*n
        dy=np.cos(a)*(y-.919)+np.sin(a)*(z-1.398)+1.09
        dz=-np.sin(a)*(y-.919)+np.cos(a)*(z-1.398)
        radial=np.hypot(dx,dy)
        def disk(radius,low,high):
            edge=radial-radius
            plane=np.maximum(low-dz,dz-high)
            return np.hypot(np.maximum(edge,0.),np.maximum(plane,0.))+np.minimum(0.,np.maximum(edge,plane))
        # The ball is bounded by a sphere including its raised orbit. The
        # rounded porcelain at the striking end is inside a sphere of radius .164.
        dist=np.minimum.reduce((disk(.19,-.091,.116),disk(.193,-.077,-.038),
                       disk(.174,.102,.147),disk(.118,.146,.16),
                       np.hypot(radial,dz-.147)-.083,np.hypot(radial,dz+.093)-.164))
        head_distance.append(dist-r*1.19)
    return np.minimum(*head_distance)
def report(fun):
    t=np.arange(0.,6.,1./2400.)
    k=separation(t,fun);n=np.argmin(k)
    print('min gap',round(k[n],4),'time',round(t[n],5),'at frame',round(t[n]*24,2))
    print('unsafe exposures',np.where(k[::100]<0.)[0])
    for i,v in enumerate(times(np.arange(14))):
        if v>=6:break
        band=(abs(t-v)<.156)
        local=k[band].min()
        exposure=round(v*24)
        print('  %2d @ %.3f (%3d)  min %.3f'%(i,v,exposure,local))
    return k.min()
if __name__=='__main__':
    print('Original')
    report(old)
    print('New')
    report(position)
