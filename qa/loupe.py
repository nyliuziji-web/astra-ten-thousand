"""Check final cuts against the conformed working edit, not just container tags.

Portraits and titles are *expected* to hold. We rank suspect instants for
viewing rather than equating motion with quality. Motion test uses opposing
warps from the middle image to its two neighbours, in display luma space.
"""
from pathlib import Path
import sys,os,subprocess,math,json,csv,argparse,time
from collections import deque
import numpy as np,cv2 as cv
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'src'))
from locations import ROOT,CACHE
from cut import FPS,frames,at,cut
from choir_score import section
from lines import verse
cv.setNumThreads(2);cv.ocl.setUseOpenCL(False)
W,H=528,220
Y,X=np.mgrid[:H,:W].astype('f')
grid=cv.merge((X,Y))
flow=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_ULTRAFAST)
flow.setFinestScale(1)
def stamp(k,i):
    return k if k!='C05' else k+'_'+section(i)
def projection(path,seconds=0,trim=None):
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','5']
    if seconds:cmd+=['-ss',str(seconds)]
    if trim:cmd+=['-t',str(trim)]
    cmd+=['-i',str(path),'-an','-sn','-filter_threads','2','-vf',
         'scale=%d:%d:flags=area:in_range=tv:out_range=pc,format=gray'%(W,H),
          '-fps_mode','passthrough','-f','rawvideo','pipe:1']
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as vid:
        try:
            while True:
                z=vid.stdout.read(W*H)
                if not z:break
                if len(z)!=W*H:raise ValueError('short projection')
                yield np.frombuffer(z,'u1').reshape(H,W)
        finally:vid.stdout.close()
        if vid.wait()!=0:raise RuntimeError(str(path))
def feature(frame):
    thumb=cv.resize(frame,(96,40),interpolation=cv.INTER_AREA).astype('f')
    thumb=thumb.ravel();thumb-=thumb.mean()
    norm=math.sqrt(float(thumb@thumb))
    return thumb/max(norm,1e-8)
def align(x,y):
    diff=flow.calc(x,y,None)
    p=cv.remap(y,diff+grid,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    return p.astype('i2')-x,diff
def qc(a):
    start=cut[a.start][0];stop=cut[a.end][1]
    path=a.file
    n=round((stop-start)*FPS)
    idx=int(start*FPS)
    data=CACHE/'checks'/a.name
    data.mkdir(exist_ok=True,parents=True)
    if a.guide:
        comp=np.stack([feature(p) for p in projection(a.guide,start,stop-start)])
        assert len(comp)==n,(len(comp),n)
    rec=[]
    que=deque(maxlen=3);rect=[];scenes=[]
    t0=time.monotonic()
    for i,p in enumerate(projection(path)):
        k=at((i+idx)/FPS);f=int(i+idx-cut[k][0]*FPS)
        tag=stamp(k,f)
        if not scenes or tag!=scenes[-1]:
            que.clear()
            if not f:print(k,i,round(time.monotonic()-t0,2),flush=True)
        scenes.append(tag)
        avg,sigma=cv.meanStdDev(p)
        dq=float(cv.mean(cv.absdiff(p,que[-1]))[0]) if que else 0.
        rec.append([k,f,(i+idx)/FPS,avg.item(),sigma.item(),dq,0.,0.,0.,0.,0.,1.,0.,0.])
        if a.guide and sigma.item()>4:
            m0=max(0,i-6);m1=min(n,i+7)
            similarity=comp[m0:m1]@feature(p)
            ref=float(similarity[i-m0]);best=int(similarity.argmax())+m0
            rec[-1][11:]=[ref,best-i,float(np.max(similarity)-ref)]
        que.append(p)
        if len(que)==3:
            L,M,R=que
            e,u=align(M,L)
            d,v=align(M,R)
            # a single bad exposure appears as an error of the same sign
            # on both sides, even with the actors' motion removed.
            q=np.maximum(0,np.maximum(np.minimum(e,d),np.minimum(-e,-d)))
            flick=float(np.mean(q>35))
            speed=cv.magnitude(v[:,:,0],v[:,:,1])
            back=u+v
            acceleration=cv.magnitude(back[:,:,0],back[:,:,1])
            peak=float(np.mean(q))
            clump=float(cv.blur(q.astype('f'),(12,12)).max())
            rec[-2][6:11]=[peak,flick,clump,float(np.mean(speed)),float(np.mean(acceleration))]
    assert len(rec)==n,(len(rec),n)
    with (data/'motion.csv').open('w',encoding='utf8',newline='') as h:
        w=csv.writer(h);w.writerow(['shot','frame','time','mean','stddev','difference','outlier','flash_area','cluster','speed','acceleration','match','shift','gain'])
        for row in rec:w.writerow([row[0]]+[round(float(z),6) for z in row[1:]])
    summary=[]
    for key in cut:
        block=[r for r in rec if r[0]==key]
        if not block:continue
        y=np.array([r[1:] for r in block])
        hi=int(y[:,5].argmax());lo=int(y[:,10].argmin());sp=int(y[:,12].argmax())
        unexpected=np.flatnonzero((y[:,4]<.09)&(y[:,3]>6)&(y[:,0]>0))
        repeated=[int(f) for f in unexpected if stamp(key,int(f))==stamp(key,int(f)-1)]
        summary.append(dict(shot=key,count=len(block),peakAt=hi,anomaly=round(float(y[hi,5]),4),
              maxArea=round(float(y[:,6].max()),5),staticFrames=repeated,
              worstGuide=round(float(y[lo,10]),5),worstGuideAt=lo,maxShiftAt=sp,shiftBy=int(y[sp,11]),
              shiftGain=round(float(y[sp,12]),5),medianGuide=round(float(np.median(y[:,10])),5)))
    report=dict(file=path.name,guide=a.guide.name if a.guide else None,seconds=time.monotonic()-t0,dimensions=[W,H],
        checkedFrames=n,shots=summary)
    (data/'comparison.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
    if a.save:(HERE/a.save).write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    for s in summary:
        print(s['shot'],s['count'],'motion',s['peakAt'],s['anomaly'],'area',s['maxArea'],
          'still',len(s['staticFrames']),'guide',s['medianGuide'],'min',s['worstGuide'],'@',s['worstGuideAt'],
          'best shift',s['shiftGain'],'@',s['maxShiftAt'],s['shiftBy'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('file',type=Path)
    p.add_argument('name');p.add_argument('--guide',type=Path)
    p.add_argument('--start',default='A01');p.add_argument('--end',default='D04')
    p.add_argument('--save')
    qc(p.parse_args())
