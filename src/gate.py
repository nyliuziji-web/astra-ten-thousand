"""Watch a print at release speed and preserve a log of every frame.

This is a technical screening. It does not substitute for seeing the staging,
the cut points, the multichannel audio and the motion in context.
"""
from pathlib import Path
import time,json,os,argparse,subprocess as sp,wave
import cv2 as cv
import numpy as np
from cut import *
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(os.environ.get('ASTRA_CACHE',ROOT/'cache'))
cv.setNumThreads(1)
def preview(f,label,start='A01',realtime=True,actual=0,scope=0):
    t0=time.monotonic()
    W,H=576,240
    off=cut[start][0]
    begin=round(off*FPS)
    cmd=['ffmpeg','-v','error','-xerror','-nostdin','-threads','6']
    if realtime:cmd+=['-re']
    cmd+=['-i',str(f),'-an','-filter_threads','2','-vf',f'scale={W}:{H}:flags=area,format=bgr24','-fps_mode','passthrough','-f','rawvideo','pipe:1']
    i=0;last=None;rows=[];lastshot=''
    out=CACHE/'checks'/label
    out.mkdir(parents=True,exist_ok=True)
    with sp.Popen(cmd,stdout=sp.PIPE) as movie:
        while True:
            data=movie.stdout.read(W*H*3)
            if not data:break
            if len(data)!=W*H*3:raise RuntimeError('Short read')
            rgb=np.frombuffer(data,dtype='u1').reshape(H,W,3)
            luma=cv.cvtColor(rgb,cv.COLOR_BGR2GRAY)
            k=at((begin+i)/FPS)
            diff=cv.absdiff(luma,last) if last is not None else np.zeros_like(luma)
            row=[float(luma.mean()),float(luma.std()),float(diff.mean()),float(np.mean(luma<4)),float(np.mean(luma>=251)),float(np.mean(rgb[:,:,2]>189)),float(np.mean(diff>49))]
            rows.append(row)
            if scope and (i%scope==0 or k!=lastshot):
                cv.imencode('.jpg',rgb,[cv.IMWRITE_JPEG_QUALITY,93])[1].tofile(out/f'{i:05d}.jpg')
            if lastshot!=k and lastshot:print('screened',lastshot,i,round(time.monotonic()-t0,2),flush=True)
            last=luma;lastshot=k;i+=1
    if movie.returncode or not i:raise RuntimeError(f'Bad play {movie.returncode}')
    if actual:assert actual==i,(actual,i)
    elapsed=time.monotonic()-t0
    arr=np.array(rows)
    np.savetxt(out/'frames.csv',arr,delimiter=',',header='mean,std,frame_diff,near_black,near_ceiling,red,rapid',fmt='%.5f')
    daily=dict(file=str(Path(f).name),frames=i,fps=FPS,rate=round(i/FPS/elapsed,4),seconds=round(elapsed,2),realtime=realtime)
    print('screening',daily)
    stats={}
    for k,(l,r) in cut.items():
        lo=max(0,round((l-off)*FPS));hi=min(i,round((r-off)*FPS))
        if lo>=hi:continue
        x=arr[lo:hi];peak=int(x[1:,2].argmax())+1
        info=dict(cut=round(float(x[0,2]),2),mean=round(float(x[:,0].mean()),2),near_zero=int(np.sum(x[:,0]<1.5)),ceiling=round(float(x[:,4].max()),4),
                  peak_frame=peak,peak_diff=round(float(x[peak,2]),2),mean_motion=round(float(np.mean(x[1:,2])),2),
                  stuck=int(np.sum(x[1:,2]<.10)),max_flicker=round(float(np.max(np.abs(np.diff(x[:,0])))),2))
        stats[k]=info
        print(k,'in',info['cut'],'avg',info['mean'],'black',info['near_zero'],'peakdelta',info['peak_diff'],'at',peak,'motion',info['mean_motion'],'stuck',info['stuck'])
    daily['shots']=stats
    (out/'stats.json').write_text(json.dumps(daily,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('file');p.add_argument('label');p.add_argument('--start',default='A01')
    p.add_argument('--fast',action='store_true');p.add_argument('--frames',type=int,default=0)
    p.add_argument('--scope',type=int,default=0)
    a=p.parse_args()
    preview(a.file,a.label,a.start,not a.fast,a.frames,a.scope)
