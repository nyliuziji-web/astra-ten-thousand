"""Small grid of possible tunings for the mechanisms.
The loss rewards (i) first unison, (ii) distinct speed and (iii) steady octave.
The response is integrated from t=0 for each candidate. No edited phase.
"""
import numpy as np
from itertools import product
from choir_score import smooth,TAU
A=list(product((.36,.55,.74,.9),(.83,1.,1.15,1.27,1.38,1.47,1.6),(.31,.47,.62,.75,.87,1.,1.25),(.18,.35,.52,.69,.88,1.13,1.32),(.206,.229,.258)))
d,k,q,tau,delta=np.transpose(A)[:,:,None]
native=.245+(np.array([.299,.173,.263,.225])-.24)*d
Y=np.zeros((len(A),8))
Y[:,:4]=[.24,3.34,2.42,5.32]
def rate(t,y):
    spin=smooth(12.,23.,t)
    g=.5*smooth(37.32,38.52,t)
    hz=native.copy()
    hz[:,2]+=delta[:,0]*2*g
    u=y[:,:4]
    v=np.cos(u);s=np.sin(u)
    link=(np.sum(s,axis=1,keepdims=True)*v-np.sum(v,axis=1,keepdims=True)*s)*.25
    diff=np.sin(2*u-u[:,2,None]);diff[:,2]=0
    harm=diff*(-.19);harm[:,2]=diff.sum(axis=1)/3.
    return np.c_[TAU*hz+y[:,4:],(spin*(k*link+q*harm)-y[:,4:])/tau]
u=[];v=[];speed=[]
for i in range(52*30):
    t=i/30
    Y+=rate(t+1/60,Y+rate(t,Y)/60)/30
    if i%3:continue
    if 28<=t<36:u.append(Y[:,:4].copy())
    if 45<=t<52:v.append(Y[:,:4].copy())
    if 40<=t<45:speed.append(Y[:,:4].copy())
u=np.array(u);v=np.array(v);speed=np.array(speed)
def slip(s,n):
    rel=s[:,:,2,None]-n*s[:,:,[0,1,3]]
    return np.abs(np.exp(1j*rel).mean(axis=0)).mean(axis=-1)
U=np.abs(np.exp(1j*u).mean(axis=-1)).mean(axis=0)
V=np.abs(np.exp(1j*v[:,:,[0,1,3]]).mean(axis=-1)).mean(axis=0)
h0=slip(u,1);h1=slip(v,2)
dev=np.abs(((v[-1]-v[0])/TAU/6.9)-np.array([.245,.245,.49,.245])).sum(axis=-1)
loss=1-U+.33*(1-V)+.5*(1-h0)+.6*(1-h1)+.41*dev+(.55-d[:,0])*.012
for i in np.argsort(loss)[:10]:
    print(A[i],np.round([loss[i],U[i],V[i],h0[i],h1[i],dev[i]],4))
