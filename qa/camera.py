"""Run after qa/route.py -- A B R C D and qa/twins.py inside Blender.
Use each camera's rotation and focal length, skipping intercut boundaries.
The original take is optional. Its position measurements live in the local
review archive, outside the portable production.
"""
from pathlib import Path
import sys,json,math,os
import numpy as np
from scipy.spatial.transform import Rotation
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from cut import cut,frames,FPS
from locations import CACHE
def read(src):return json.loads(src.read_text(encoding='utf-8'))
def camera(k):
    d=read(CACHE/'lenses'/(k+'.json'))
    assert len(d)==frames(k)
    r=Rotation.from_quat(np.roll(np.array([s[1] for s in d]),-1,axis=1))
    qual=r[:-1].inv()*r[1:]
    u=qual.as_quat()
    u*=np.sign(u[:,3:4])
    dz=qual.apply([0.,0.,1.])
    a=np.rad2deg(qual.magnitude())
    b=np.rad2deg(2.*np.abs(np.arctan2(u[:,2],u[:,3])))
    c=np.rad2deg(np.arctan2(np.linalg.norm(dz[:,:2],axis=1),dz[:,2]))
    l=np.array([q[2] for q in d])
    valid=np.array([v[-1]==w[-1] for v,w in zip(d,d[1:])])
    def peak(vals):
        i=np.argmax(np.where(valid,vals,-1))
        return [int(i+1),round(float(vals[i]),6)]
    return dict(count=len(d),compared=int(valid.sum()),turn=peak(a),roll=peak(b),swing=peak(c),focalPercent=peak(100*np.abs(l[:-1]/l[1:]-1.)))
def seam(a,b):
    dx=(b[0]-a[-1])-.5*((b[1]-b[0])+(a[-1]-a[-2]))
    return dict(previous=a[-2:].round(4).tolist(),following=b[:2].round(4).tolist(),error=np.linalg.norm(dx,axis=1).round(3).tolist())
def bridge(first,second,src=CACHE/'lenses'):
    # One action split into two production reels. Use a grid of stationary
    # marks at focus distance to evaluate the reversal through the join.
    data=read(src/(first+'.json'))[-4:]+read(src/(second+'.json'))[:5]
    def decode(camera):
        e,r,l,y,x,fo,_=camera
        return np.array(e),Rotation.from_quat(np.roll(r,-1)),l/36.,np.array([x,y]),fo
    p,r,l,s,f=decode(data[3])
    grid=np.array([[x,y] for x in [-.37,0.,.37] for y in [-.15,0.,.15]])
    tar=r.apply(np.column_stack([(grid+s)/l,-np.ones(len(grid))]))*f+p
    xx=[]
    for row in data:
        p,r,l,s,f=decode(row)
        q=r.inv().apply(tar-p)
        assert (q[:,2]<0).all()
        xx.append((-q[:,:2]/q[:,2:3]*l-s)*3840.)
    v=np.diff(xx,axis=0)
    speed=np.linalg.norm(v,axis=2).max(axis=1)
    accel=np.linalg.norm(np.diff(v,axis=0),axis=2).max(axis=1)
    return dict(last=first,first=second,grid=9,centre=v[:,4].round(2).tolist(),
            maxChange=round(float(accel[2:4].max()),3),stride=speed.round(3).tolist(),secondDiff=accel.round(3).tolist())
def eyes(path):
    b=read(path)
    j,k,l=[np.asarray(b[x]) for x in ('a','b','c')]
    previous=seam(j,k[:,:1])
    nextcut=seam(k[:-1],l)
    assert b['first']==previous['error'] and b['second']==nextcut['error']
    return dict(single=previous,pair=nextcut,arrival=np.linalg.norm(k[-1]-l[0],axis=1).round(6).tolist())
if __name__=='__main__':
    results={k:camera(k) for k in cut if k!='D04'}
    output=dict(rate=FPS,raster=[3840,1600],omitted=['D04'],measure='index, peak degrees per frame or focal length in percent',peaks=results,
         splice='pixel delta minus mean delta before and after the splice',current=eyes(CACHE/'twinsAfter.json'))
    output['bridges']=[bridge(*pair) for pair in [('B06','B07'),('D01','D02'),('D02','D03')]]
    print('joins at the focus plane',[(q['last'],q['maxChange']) for q in output['bridges']])
    if (CACHE/'twinsBefore.json').is_file():output['previous']=eyes(CACHE/'twinsBefore.json')
    print('frames',sum(r['count'] for r in results.values()),'measures',sum(r['compared'] for r in results.values()))
    for q in ['turn','roll','swing','focalPercent']:
        print(q,sorted([(s[q][1],k,s[q][0]) for k,s in results.items()],reverse=True)[:3])
    print('pair',output['current']['pair']['error'])
    assert max(output['current']['pair']['error'])<1.
    (root/'qa/camera.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
