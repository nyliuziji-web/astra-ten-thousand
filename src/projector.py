"""Independent tests after the last cut.
Verify the coded HEVC pictures by presentation time, three AAC tracks against
the studio mix, and the 21 optical captions against their unlettered copies.
No need to keep EXRs. The reel hash test also works a sequence at a time.
"""
import subprocess as sp,json,hashlib,functools,time
import numpy as np
import cv2 as cv
from scipy.signal import correlate
from itertools import zip_longest
from cut import cut,frames,FPS
from master import MASTER,CLEAN,HD,QA,MIX,CACHE,LENGTH,has_words
from libretto import verse,step,letters,QUERY,VERSE
cv.setNumThreads(2);cv.ocl.setUseOpenCL(False)
def readpipe(path,*args):
    return sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','5','-i',str(path),*args,'-'])
def vcl(path):
    # Keep only the video coding layer. VUI and container colour tags are
    # standardised at assembly, so the whole packet need not be identical.
    report=readpipe(path,'-an','-sn','-map','0:v:0','-c:v','copy','-bsf:v',
             'hevc_mp4toannexb,filter_units=pass_types=0-31','-f','framehash','-hash','sha256').decode()
    rows=[r.split(',') for r in report.splitlines() if r.startswith('0,')]
    pairs=sorted((int(r[2]),r[-1].strip()) for r in rows)
    assert pairs and all(pts==i*1000 and len(sig)==64 for i,(pts,sig) in enumerate(pairs))
    return [sig for _,sig in pairs]
def digest(values):
    return hashlib.sha256(b''.join(bytes.fromhex(h) for h in values)).hexdigest()
def print_check(master,keys,rush='rush',alt='quiet',clean=None):
    start=time.monotonic()
    movie=vcl(master);other=vcl(clean) if clean else None
    n=0;records=[]
    for k in keys:
        normal=vcl(CACHE/rush/(k+'.mp4'))
        assert len(normal)==frames(k) and movie[n:n+frames(k)]==normal,k
        entry={'shot':k,'count':len(normal),'lettered':digest(normal)}
        if other is not None:
            second=vcl(CACHE/alt/(k+'.mp4')) if has_words(k) else normal
            assert len(second)==frames(k) and other[n:n+frames(k)]==second,k
            entry['unlettered']=digest(second)
        records.append(entry)
        n+=frames(k)
    assert len(movie)==n and (other is None or len(other)==n)
    output=dict(frames=n,movie=digest(movie),clean=digest(other) if other is not None else None,perShot=records)
    print('CODED PICTURES',n,'per edition. Time',round(time.monotonic()-start,2),'s',flush=True)
    return output
def samples(path):
    return np.frombuffer(readpipe(path,'-vn','-sn','-map','0:a:0','-ac','2','-ar','48000','-f','f32le'),'<f4').reshape(-1,2)
def stereo(movie,pcm,start=0,length=LENGTH,siblings=()):
    common=['-vn','-sn','-map','0:a:0','-c:a','copy','-f','adts']
    ref=hashlib.sha256(readpipe(movie,*common)).hexdigest()
    for f in siblings:
        assert ref==hashlib.sha256(readpipe(f,*common)).hexdigest(),f
    align=samples(pcm)[start*48000:(start+length)*48000]
    read=samples(movie)
    end=len(read)-len(align)
    assert len(align)==length*48000 and -1<=end<1024,(length,end)
    read=read[:len(align)]
    assert np.isfinite(read).all()
    with np.errstate(divide='ignore'):
        snr=10*np.log10(np.mean(align**2,axis=0,dtype='d')/np.mean((read-align)**2,axis=0,dtype='d'))
    assert np.all(snr>18),snr
    shifts=[]
    # One central, one-second window of each shot. Estimate delay by normalised
    # cross-correlation in a 1024-sample range, separately on the two sides.
    for k,(a,b) in cut.items():
        if a<start or b>start+length:continue
        centre=(a+b-2*start)*24000
        lo=centre-24000;hi=centre+24000
        for channel in (0,1):
            x=align[lo:hi,channel];y=read[lo-1024:hi+1024,channel]
            if np.std(x)<.00008:continue
            z=correlate(y,x,'valid',method='fft')
            offset=int(z.argmax()-1024)
            shifts.append([k,channel,offset])
    assert shifts
    worst=max(abs(r[-1]) for r in shifts)
    print('AUDIO',len(shifts),'windows. Maximum lag',worst,'samples. SNR',np.round(snr,3),flush=True)
    assert worst<8,shifts
    return dict(aacSHA256=ref,streamsMatched=1+len(siblings),pad=end,
                stereoSNRdB=np.round(snr,4).tolist(),maxAbsLagSamples=worst,readings=shifts)
def luma(path):
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','4','-i',str(path),'-an','-sn',
         '-filter_threads','2','-vf','scale=960:400:flags=area:in_range=tv:out_range=pc,format=gray',
         '-fps_mode','passthrough','-f','rawvideo','pipe:1']
    with sp.Popen(cmd,stdout=sp.PIPE) as proc:
        try:
            while True:
                raw=proc.stdout.read(960*400)
                if not raw:break
                yield np.frombuffer(raw,np.uint8).reshape(400,960)
        finally:proc.stdout.close()
        if proc.wait():raise OSError(path)
@functools.lru_cache(22)
def mask(text):
    question=text=='谁在回答？'
    ink,_,_,_=letters(3840,text,*(QUERY if question else VERSE))
    x=round(1920-ink.shape[1]/2);y=round(1600*(.278 if question else .873)-ink.shape[0]/2)
    plane=np.zeros((1600,3840),'f')
    plane[y:y+ink.shape[0],x:x+ink.shape[1]]=ink
    m=cv.resize(plane,(960,400),interpolation=cv.INTER_AREA)
    yy,xx=np.where(m>.58)
    halo=cv.dilate(m,np.ones((5,5),'u1'))
    surround=(halo>.4)&(m<.08)
    assert len(yy)>90
    return yy,xx,np.where(surround)
def read_letters(movie,bare,small,start=0,length=LENGTH):
    gaps=[];errors=[];score=[];labels=[]
    pattern=np.zeros(length*FPS,dtype='f')
    guides={}
    for l,r,s,_ in verse:
        if l>=start+length or r<=start:continue
        lo=max(0,int(np.ceil((l-start)*24)));hi=min(length*24-1,int((r-start)*24))
        for i in range(lo,hi+1):
            stamp=start+i/FPS
            pattern[i]=step((stamp-l)/(.492 if s=='谁在回答？' else .287))*step((r-stamp)/.326)
            guides[i]=s
        labels.append([lo,hi,s])
    features=[]
    for i,(x,y,z) in enumerate(zip_longest(luma(movie),luma(bare),luma(small))):
        if x is None or y is None or z is None:raise ValueError('Duration mismatch')
        dy=x.astype('i2')-y
        level=float(cv.mean(cv.absdiff(x,y))[0])
        gaps.append(level)
        mse=float(cv.norm(x,z,cv.NORM_L2SQR)/x.size)
        errors.append(mse)
        v=0.
        if i in guides:
            ry,rx,edge=mask(guides[i])
            v=float(np.mean(dy[ry,rx])-np.mean(dy[edge]))
        score.append(v)
        if i%(24*45)==0:print('INSPECTED',i,flush=True)
    assert len(gaps)==length*FPS
    score=np.array(score);gaps=np.array(gaps);mse=np.array(errors)
    clear=gaps[pattern==0]
    for lo,hi,s in labels:
        j=np.arange(lo,hi+1);j=j[pattern[j]>.84]
        if len(j)<1:continue
        m=int(j[np.argmin(score[j])])
        features.append(dict(line=s,fullFrames=len(j),minContrast=round(float(score[m]),3),
                      meanContrast=round(float(np.mean(score[j])),3),weakestFrame=m+start*24))
    summary=dict(frames=len(gaps),resolution=[960,400],cuesRead=len(features),
                 noVerseFrames=len(clear),peakUnletteredMeanError=round(float(max(clear)),5),
                 meanHDPSNR=round(float(10*np.log10(255**2/max(mse.mean(),1e-10))),3),
                 minimumHDPSNR=round(float(10*np.log10(255**2/max(mse.max(),1e-10))),3),
                 worstHD=int(mse.argmax()+start*FPS),cues=features)
    print('LEGIBILITY',summary,flush=True)
    # Do not require perfect identity immediately after a fade. The two
    # encoders still see different references for a short time.
    assert max(clear)<2.7 and summary['minimumHDPSNR']>29.
    assert all(c['meanContrast']>22. and c['minContrast']>7. for c in features)
    return summary
def main():
    result={}
    result['pictures']=print_check(MASTER,list(cut),clean=CLEAN)
    result['audio']=stereo(MASTER,MIX,siblings=[CLEAN,HD])
    result['proof']=read_letters(MASTER,CLEAN,HD)
    assert result['proof']['cuesRead']==len(verse)
    (QA/'continuity.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':main()
