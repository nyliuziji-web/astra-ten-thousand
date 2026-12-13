"""The same bead passes to the receiving cup on the first frame after contact.

Use the impact clock, a collapsing ellipsoid, a radial sheet and a short
ballistic flight for the finest spray. These are analytic models.
"""
from stage import *

class Catch:
    def __init__(self,field,p,fluid,bead):
        self.x,self.y=field.x,field.y
        self.n=n=field.n
        self.film=Instances('The foot of the drop',bead,n)
        self.phi=field.phase
        # Two surfaces joined at the outer, scalloped edge. A low lip
        # spreads over the small ruby before one of the coronets rises.
        g=Geo()
        steps=64
        profile=[(.16,.072),(.39,.053),(.55,.079),(.76,.186),(.83,.39),(.974,.914),
                 (.949,1.),(.912,.911),(.787,.423),(.685,.31),(.51,.24),(.36,.203),(.16,.192),(.16,.072)]
        def sample(i,j):
            a=i*TAU/steps
            r,h=profile[j]
            spike=(.5+.5*sin(9*a+.77*sin(3*a)+.41*cos(4*a)))**2
            wave=.074*sin(4*a+.39)+.084*sin(7*a)
            z=h*(.82+h*(wave+spike*.574-.164))
            return polar(a,r*(1+h*(.061*cos(7*a)-.060*sin(9*a)+wave)),z)
        g.grid(fluid,steps,len(profile),sample,loop=True)
        self.corona=Instances('Scattering',g,n)
        # Spray large enough to resolve up close. Each satellite is tracked
        # separately. Its descent stops on the inside of the cup.
        rows=np.flatnonzero(np.hypot(field.x,field.y+2.1)<20.)
        count=13
        self.index=idx=np.repeat(rows,count);self.m=m=len(idx)
        rng=np.random.default_rng(19094)
        angle=np.tile(np.arange(count)*TAU/count,len(rows))+self.phi[idx]+rng.uniform(-.113,.113,m)
        self.c,self.s=np.cos(angle),np.sin(angle)
        self.delay=rng.uniform(.011,.073,m)
        self.v=rng.uniform(.53,1.76,m)
        self.w=rng.uniform(.918,2.49,m)
        self.foot=rng.uniform(.122,.23,m)
        self.radius=rng.uniform(.0084,.0276,m)
        self.azimuth=angle
        g=Geo();g.ball(fluid,(0.,0.,0.),1.,10,6)
        g.ball(p.tin,(-.17,-.62,.638),.213,6,4)
        self.spray=Instances('Flung water',g,m)

    def move(self,age,z,diam,finished):
        n=self.n;x=self.x;y=self.y
        # 'age' changes only within a single event while the lens is open.
        a=np.minimum(.84,age)
        q=bend(a/.066)
        h=1.+1.29*q
        fold=bend((.139-a)/.096)
        lateral=diam*h*fold
        tall=diam/(h*h)*fold
        rise=z+.226+1.52*tall-6.85*np.minimum(0.,a)-.065*q
        self.film.set(arr(n,x,y,rise),scl=np.maximum(1.e-6,arr(n,lateral,lateral,tall)))
        u=bend((a+.006)/.159)
        visible=bend((a+.004)/.037)*bend((.385-a)/.181)
        radial=diam*(1.211+2.56*np.sqrt(u)+.451*bend(a/.38))*visible
        height=diam*(.921+1.362*np.sin(pi*bend(a/.295)))*visible
        z0=z+.171-.114*bend(a/.27)
        self.corona.set(arr(n,x,y,z0),arr(n,0.,0.,self.phi),
                np.maximum(1.e-6,arr(n,radial,radial,height)))
        idx=self.index
        dt=a[idx]-self.delay
        sec=np.clip(dt,0.,.594)
        az=self.azimuth
        m=self.m
        # Take-off points sit just outside the ring of stamens.
        radial=self.foot+self.v*sec
        accel=12.82
        alt=.092+self.w*sec-.5*accel*sec*sec
        height=z[idx]+.226+alt
        size=self.radius*bend(dt/.029)*bend((alt+.192)/.119)
        pitch=np.arctan2(self.v,self.w-accel*sec)
        coords=arr(m,x[idx]+self.c*radial,y[idx]+self.s*radial,height)
        self.spray.set(coords,arr(m,0.,pitch,az),np.maximum(1.e-6,arr(m,size,size,size*(1.+.51*np.exp(-sec*9.)))))
        for s in [self.film,self.corona,self.spray]:
            s.ob.hide_render=finished
        if finished:
            assert not np.any(size) and not np.any(lateral) and not np.any(visible)
