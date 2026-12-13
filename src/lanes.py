"""Plan clear flight lanes around the two soloists of the murmuration.

The flock integrator supplies the original positions. Here, trajectories
near the watch moth or the pen find a short detour. A correction has to be
continuous across neighbouring frames as well as at shutter endpoints.
All coordinates here are in the air volume (x, height, towards camera).
"""
from pathlib import Path
from math import sin,cos,exp
import numpy as np
from cut import frames,FPS
from choir_score import take_offset,section,trace,smooth
from locations import VAULT
HERO=45
def smoother(a,b,t):
    u=min(1.,max(0.,(t-a)/(b-a)))
    return u*u*u*(10-15*u+6*u*u)
def night_centre(f):
    # In stage space.
    retreat=smoother(.77,4.37,f)
    hero=smoother(.06,3.12,f)
    lift=smoother(1.81,5.8,f)
    anchor=np.array([.39*sin(1.7*f),-.83+.37*retreat,.12*sin(4.3*f)+.22*hero])*(1.-lift)
    return np.array([0.,-1.05,0.])*(1.-hero)+anchor*hero
def night_size(f):
    retreat=smoother(.77,4.37,f)
    opening=1.-smoother(0.,1.24,f)
    home=smoother(7.94,8.98,f)
    a=.671*(1.-.22*retreat)
    a+=(.67101-a)*opening
    return a+(.523-a)*home
def approach(p,t):
    p[:,1]-=2.14*(1.-smoother(-.22,1.357,t-43.))
    p[:,2]-=1.6*(1.-smoother(-.16,2.82,t-43.))
def focus(f):
    return .137-.114*smooth(.84,2.87,f)
def pen(t,f,bird=None):
    z=1j*trace(t,'birds')
    if bird is None:return np.array((z.real,z.imag,.214)),.132
    u=smoother(4.061,7.45,f)
    # Pass in front, then regain the plane of the five-lobed trace.
    over=.235*exp(-((f-5.876)/.37)**2)
    p=bird*(1.-u)+np.array((z.real,z.imag,.16+over))*u
    return p,1.e-7+(.0003+.102*u)*smoother(4.516,4.88,f)
def solve(pos,radii,axes):
    """Alternate a time fairing operation with an outward projection.
    Radius buffers include travel within the short open shutter. Each
    character gets an individual correction. No optical-flow warp.
    """
    constraints=[]
    for center,radius in axes:
        local=pos-center[:,None,:]
        d=np.einsum('ijk,ijk->ij',local,local)**.5
        required=radius[:,None]+radii[None,:]
        ix,iy=np.where((d<required+.48)&(required>0.))
        constraints.append((ix,iy,local[ix,iy],required[ix,iy]))
    out=np.zeros_like(pos)
    for i in range(42):
        if i:
            # No extrapolation across edits. The swarm has a few frames
            # either side of each encounter in which to start banking.
            partial=out*.492
            partial[1:]+=out[:-1]*.249
            partial[:-1]+=out[1:]*.249
            partial[0]+=out[0]*.249;partial[-1]+=out[-1]*.249
            out=partial
        for ix,iy,local,needed in constraints:
            sep=local+out[ix,iy]
            d=np.maximum(np.einsum('ij,ij->i',sep,sep)**.5,1.e-8)
            step=np.maximum(0.,needed/d-1.)
            out[ix,iy]+=step[:,None]*sep
    return out
class Passage:
    def __init__(self,k,size):
        ids=[f for f in range(frames(k)) if k!='C05' or section(f)=='birds']
        self.values={}
        for group in np.split(ids,np.flatnonzero(np.diff(ids)>1)+1):
            raw=[];main=[];scale=[];beads=[];diam=[]
            for i in group:
                f=i/FPS
                stamp={'C04':21,'C05':28,'C07':43}[k]*FPS+i+take_offset(k,i)
                t=stamp/FPS
                with np.load(VAULT/'murmur_v1'/f'{stamp:05d}.npz') as data:
                    p=data['p']
                if k=='C07':
                    a,b,c=night_centre(f)
                    approach(p,t)
                    main.append([a,c,-b]);scale.append(1.365*night_size(f)+.035)
                if k=='C04':
                    main.append(p[HERO]);scale.append(1.365*focus(f)+.010)
                if k!='C07':
                    centre,r=pen(t,f,p[HERO] if k=='C04' else None)
                    beads.append(centre)
                    diam.append(1.20*r+.017 if r>1.e-6 else -1.)
                raw.append(p)
            radii=1.265*size*(1.21 if k=='C07' else 1.75)
            if k=='C04':
                # Member 45 is rendered with a fully articulated body.
                radii[HERO]=-1.
            axes=[(np.asarray(x,'f'),np.asarray(y,'f')) for x,y in ((main,scale),(beads,diam)) if x]
            U=solve(np.asarray(raw),radii,axes)
            V=np.gradient(U,axis=0)*FPS
            A=np.gradient(V,axis=0)*FPS
            for i,u,v,a in zip(group,U,V,A):
                self.values[i]=(u,v,a)
    def guide(self,p,v,a,f):
        i=round(f*FPS)
        dt=f-i/FPS
        u,d,dd=self.values[i]
        p+=u+d*dt+.5*dd*dt*dt
        v+=d+dd*dt
        a+=dd