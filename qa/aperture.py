"""Audit the numerical shutter's decisions on the ORIGINAL radiance rasters."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'src'))
from finish import *
from choir_score import section
import csv
def trace(k,tag,out,force=False):
    src=framepath(k,tag)
    on_film=integrated(k,tag)
    dest=out/(k+'.csv')
    if dest.exists() and not force:return
    last=None;rows=[];T=time.monotonic()
    def rasters():
        for i in range(frames(k)):
            im=read(k,i,tag)
            yield view(im),im.shape[1]
    src=iter(rasters())
    P,w=next(src)
    for i in range(frames(k)):
        ahead,size=next(src,(None,None))
        if k=='C05' and (i==0 or section(i-1)!=section(i)):last=None
        if last is not None:
            f=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
            f.setFinestScale(1)
            v=f.calc(P,last,None)
            r=cv.magnitude(v[:,:,0],v[:,:,1])
            dif=float(np.median(cv.absdiff(P,last)))
            med=float(np.median(r))
            v=soft(v,1.03)
            v*=np.minimum(1.,(10.9/(r+.0001)))[:,:,None]*(w/P.shape[1])*.345
            if on_film:
                p96=0.
                gate=False
                count=1
            elif k in TRAVEL:
                v,count=estimate_travel(P,last,ahead,w,k)
                p96=float(np.percentile(cv.magnitude(v[:,:,0],v[:,:,1]),96))
                gate=False
            else:
                p96=float(np.percentile(np.linalg.norm(v,axis=2),96))
                gate=(dif>42 or med>30)
                count=1+2*min(6,int(p96/2.35+.45))
            rows.append([i,dif,med,p96,int(gate),count,1 if gate else count])
        last=P;P,w=ahead,size
    with dest.open('w',encoding='utf8',newline='') as h:
        w=csv.writer(h);w.writerow(['n','delta','speed','p96','gate','ideal','actual']);w.writerows(rows)
    y=np.asarray(rows)
    print(k,'cycles' if on_film else 'optical','gap',int(y[:,4].sum()),'switch',int(abs(np.diff(y[:,4])).sum()),'hard',int(np.sum(abs(np.diff(y[:,6]))>=7)),
          'max delta/flow',y[:,1].max(),round(y[:,2].max(),1),'elapsed',round(time.monotonic()-T,2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('keys',nargs='+');p.add_argument('--tag',default='neg1');p.add_argument('--force',action='store_true')
    a=p.parse_args()
    d=CACHE/'shutter';d.mkdir(parents=True,exist_ok=True)
    for k in a.keys:
        for key in cut:
            if key.startswith(k):trace(key,a.tag,d,a.force)
