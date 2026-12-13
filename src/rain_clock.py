"""Causal timing learner used by the rain field.

Times are seconds. Surface cells receive impact time only, never the weather clock.
After a missed drop the learned frequency is left running with no new correction.
"""
import numpy as np
from math import pi

def seeded(x,y):
    return np.mod(np.sin(x*11.53+y*19.63+.345)*42758.589,1.)
def rain(x,y):
    """A wave train radiating from a source in a shallow, faceted basin."""
    n=len(x);dist=np.hypot(x,y)
    k=np.arange(25)
    th=np.arctan2(y,x)
    wrinkle=np.minimum(dist*.24,1)*(.33*np.sin(3*th+dist*.25)+.058*np.sin(x*1.7-y*.19))
    phase=.118*dist+wrinkle+seeded(x,y)*.060
    first=72.69+.024*np.minimum(dist,72)+phase
    # New fronts, with variation in speed and modest wind noise.
    t=first[:,None]+k*1.86+np.sin(.49*k)*.13+np.cos(.21*y[:,None]+k*.28)*.14
    t+=.065*(seeded(x[:,None]+k,y[:,None]-k*.1)-.5)
    t[t>108.48]=np.inf
    return t
def model(hits,horizon=161):
    n,r=hits.shape
    # Running normal equations of an affine clock fit, with ordinal and intercept.
    sum_t=np.zeros(n);sum_kt=np.zeros(n);count=np.zeros(n)
    guess=np.full((n,54),np.inf)
    accepted=np.zeros(n,bool);period=np.zeros(n)
    for k in range(r):
        valid=np.isfinite(hits[:,k])
        t=np.where(valid,hits[:,k],0.)
        sum_t+=t;sum_kt+=k*t;count+=valid
        if k<2:continue
        mean=(count-1)*.5
        slope=(sum_kt-mean*sum_t)/np.maximum(count*(count**2-1)/12,.00001)
        fit=sum_t/np.maximum(count,1)+slope*(k+1-mean)
        # Keep the measured period, reset phase toward the most recent pulse.
        fit=.17*fit+.83*(t+slope)
        usable=valid&(slope>1.)&(slope<3.)&(fit-t>1.01)
        accepted|=usable;period[usable]=slope[usable]
        guess[usable,k+1]=fit[usable]
    for k in range(4,guess.shape[1]):
        missing=(~np.isfinite(guess[:,k]))&accepted&np.isfinite(guess[:,k-1])
        guess[missing,k]=guess[missing,k-1]+period[missing]
    guess[guess>horizon]=np.inf
    return guess,period

def bend(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
class Basin:
    def __init__(self,x,y):
        self.x=x;self.y=y
        self.rain=rain(x,y);self.forecasts,self.period=model(self.rain)
        # The first three events train the organ before it can anticipate.
        self.wake=np.concatenate([self.rain[:,:3]+.13, self.forecasts[:,3:]-.84],axis=1)
    def response(self,t):
        # One recent strike, one falling drop, one active aperture. No looking ahead
        # in the mechanism. Column indices for events that have not started are masked.
        i=np.arange(len(self.x))
        j=np.sum(self.rain<=t,axis=1)
        k=np.sum(self.wake<=t,axis=1)
        elapsed=np.where(k>0,t-self.wake[i,np.maximum(k-1,0)],100.)
        age=np.where(j>0,t-self.rain[i,np.maximum(j-1,0)],100.)
        next_rain=np.minimum(self.rain[i,np.minimum(j,self.rain.shape[1]-1)]-t,50.)
        ready=k>=4
        openness=bend(elapsed/np.where(ready,.64,.38))*(1-bend((elapsed-np.where(ready,1.072,.62))/.66))
        press=np.sin(age*20)*np.exp(-age*5.5)
        return openness,press,age,next_rain,elapsed,ready

def test():
    x,y=np.meshgrid(np.arange(-18,19)*2.12,np.arange(-18,19)*1.836)
    b=Basin(x.ravel(),y.ravel());g=b.forecasts[:,:b.rain.shape[1]];m=(b.rain>=90)&np.isfinite(b.rain)&np.isfinite(g)
    err=g[m]-b.rain[m]
    q=b.response(115.)
    assert np.max(np.abs(err))<.37 and np.all(q[3]==50.) and np.any(q[0]>.95)
    test_g=b.rain.copy();test_g[:,11:]+=np.arange(14)*.052
    test_pred=model(test_g)[0]
    assert np.array_equal(test_pred[:,:12],b.forecasts[:,:12])
    print('basin cells',len(b.x),'predictions scored',err.size,'mean absolute error',round(float(np.mean(np.abs(err))),4),'p95 abs',round(float(np.percentile(abs(err),95)),4))
    print('at 115s: open >.95',int(sum(q[0]>.95)),'actual countdowns',int(sum(q[3]<50)),'causal prefix test passed')
if __name__=='__main__':test()
