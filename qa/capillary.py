"""Measure the animated sheet in C02. Run headless in Blender after baking."""
from pathlib import Path
import sys,json
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from cut import FPS,frames
from exposure import Exposure,OPEN
import stage
from worlds import choir,tide
from meniscus import surface
def xyz(m):
    pos=np.empty((len(m.vertices),3),dtype='f')
    m.vertices.foreach_get('co',pos.ravel())
    return pos
def audit():
    s=stage.start(3840,4,0,6)
    draw=choir.build('C02')
    assert not s.render.use_persistent_data
    e=Exposure(s,'C02',draw,'none',True)
    sea=stage.B.data.objects['La mer']
    salt=stage.B.data.objects['Gold and salt'].data
    assert sea.get('swept') and sea.cycles.use_deform_motion
    n=int(np.sqrt(len(sea.data.vertices)))
    m=(n-512)//2
    d=tide.L/512
    step=OPEN['C02']/2
    def sample(f):
        k=int(np.floor(f))
        s.frame_set(k,subframe=f-k)
        a=xyz(sea.data).reshape(n,n,3)
        b=xyz(salt)
        r=np.empty_like(b)
        salt.attributes['scl'].data.foreach_get('vector',r.ravel())
        assert np.isfinite(a).all() and np.isfinite(b).all()
        return a,b,r
    def bound(z):
        q=z[m-1:-m+1,m-1:-m+1,:2]/d
        dx=q[:,1:]-q[:,:-1]
        dy=q[1:]-q[:-1]
        def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
        # Either diagonal of each patch may be used by the renderer.
        low=100.
        for a in (dx[:-1],dx[1:]):
            for b in (dy[:,:-1],dy[:,1:]):low=min(low,float(cross(a,b).min()))
        return low
    errors=[];limits=[];diam=[];spans=[];jumps=[];areas=0
    q=np.s_[m:-m,m:-m]
    for i in range(frames('C02')):
        a,h,r=sample(i-step);b,k,u=sample(i+step)
        assert np.max(np.abs(u-r))<1.e-7
        limits.append(min(bound(a),bound(b)))
        areas+=513**2*2
        _,_,vx,vy,_=surface(tide.frame(7.+i/FPS))
        flow=np.stack((vx,vy),-1)*(2*step/FPS)
        mid=.5*(a[q]+b[q])
        taper=stage.bend((3.14-np.hypot(mid[:,:,0],mid[:,:,1]))/.8)
        errors.append(float(np.max(np.abs((b[q]-a[q])[...,:2]-flow*taper[...,None]))))
        jumps.append(float(np.max(np.linalg.norm((k-h)[:,:2],axis=1))))
        spans.append(float(np.max(np.linalg.norm(b-a,axis=2))))
        diam.append(float(np.max(np.abs(flow))/d))
        if i%40==0:print('FILM',i,min(limits),max(jumps),max(errors),flush=True)
    e.close()
    assert min(limits)>.8 and max(jumps)<.15 and max(errors)<2.e-6
    return dict(clock=FPS,frames=len(limits),fraction=OPEN['C02'],particles=len(salt.vertices),states=len(limits)*len(salt.vertices),
                maxSprayXY=max(jumps),maxAdvectionError=max(errors),maxAxisFlowCells=max(diam),
                maxMeshMovement=max(spans),endPatches=areas,minOrientedAreaInCells=min(limits),
                tightest=limits.index(min(limits)))
out=audit()
print('TIDE',out)
(root/'qa'/'capillary.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
