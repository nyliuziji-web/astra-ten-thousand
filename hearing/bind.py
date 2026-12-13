"""Bind locally-made stills and the four listening prints to a single offline page.

The picture itself is linked from the same folder. Never replace the WAV prints
with this preview. Run with --guide work/... during assembly, --publish after HD.
"""
import argparse,base64,hashlib,json,os,shutil,subprocess as sp,sys
from pathlib import Path
import cv2 as cv
import numpy as np
from scipy.io import wavfile
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'src'))
from cut import FPS,cut,shots
from locations import ROOT,CACHE
from master import TITLE,HD,names,MUSIC,DIR,digest,LENGTH,RATE
cv.setNumThreads(2)
WORK=CACHE/'ear'
BINS=WORK/'stems'
QA=ROOT/'qa'
BPS='240k'
POSTER=DIR/'海报'/(TITLE+'_横版.jpg')
UPRIGHT=DIR/'海报'/(TITLE+'_竖版.jpg')
NAME='听片室.html'
# Contact sheet exposures, local time within each shot. Do not simply grab
# the first frame, which often belongs to a moving transition.
exposure=[
  3.31,2.05,1.75,3.1,3.42,1.84,
  2.88,3.93,4.05,1.93,2.64,2.29,2.65,1.35,1.37,
  3.09,4.49,3.80,3.79,4.26,4.24,10.16,6.63,
  4.85,5.20,4.20,2.63,6.04,2.76,6.12,
  .65,2.07,2.3,3.05]
def b64(data):return base64.b64encode(data).decode('ascii')
def output(*args):return sp.check_output(list(map(str,args)))
def dumps(data):return json.dumps(data,separators=(',',':'),ensure_ascii=False)
def prints():
    BINS.mkdir(exist_ok=True,parents=True)
    tracks=[];meta=[]
    # Check all stereo pairs after gapless decoding and measure how closely
    # the audition signal tracks the real 32-bit prints.
    for code,name in names.items():
        src=MUSIC/'分轨'/(name+'.wav')
        sha=digest(src)
        path=BINS/(code+'.'+BPS+'.'+sha[:16]+'.opus')
        if not path.is_file():
            print('Encoding',code,flush=True)
            bits=output('ffmpeg','-nostdin','-v','error','-i',src,'-vn','-map_metadata','-1','-c:a','libopus',
               '-b:a',BPS,'-application','audio','-vbr','on','-frame_duration',20,'-ar',RATE,'-ac',2,
               '-fflags','+bitexact','-flags:a','+bitexact','-f','ogg','pipe:1')
            path.write_bytes(bits)
        bits=path.read_bytes()
        sr,x=wavfile.read(src,mmap=True)
        assert sr==RATE and x.shape==(RATE*LENGTH,2) and np.issubdtype(x.dtype,np.floating)
        dry=x.reshape(LENGTH*FPS,RATE//FPS,2)
        # Absolute peaks per eye of the stereo image, with one pair per frame.
        pk=np.maximum(-dry.min(axis=1),dry.max(axis=1))
        curve=np.rint(255*np.minimum(pk,1)**.40).astype('u1')
        stereo=np.frombuffer(output('ffmpeg','-nostdin','-hide_banner','-loglevel','error','-xerror',
            '-i',path,'-f','f32le','-c:a','pcm_f32le','pipe:1'),dtype='<f4').reshape(-1,2)
        assert stereo.shape==x.shape and np.isfinite(stereo).all()
        norm=np.sqrt((x*x).sum(axis=0,dtype='d')*(stereo*stereo).sum(axis=0,dtype='d'))
        corr=np.sum(x*stereo,axis=0,dtype='d')/norm
        assert np.min(corr)>.94,(code,corr)
        item=dict(title=name,code=code,bytes=len(bits),sha256=digest(path),source=sha,rate=sr,
           count=len(stereo),peak=float(abs(stereo).max()),correlation=corr.round(6).tolist())
        meta.append(item)
        print(code,len(bits),len(stereo),'r',item['correlation'],flush=True)
        tracks.append(dict(code=code,name=name[3:],ink=b64(curve),bits=b64(bits)))
        del x,dry,stereo
    return tracks,meta
def image(im,w,q):
    h=round(im.shape[0]*w/im.shape[1])
    im=cv.resize(im,(w,h),interpolation=cv.INTER_AREA)
    return 'data:image/jpeg;base64,'+b64(cv.imencode('.jpg',im,[cv.IMWRITE_JPEG_QUALITY,q])[1])
def contacts(src,release=False):
    assert len(exposure)==len(cut)==34
    film=cv.VideoCapture(str(src),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,4])
    if not film.isOpened():raise OSError(src)
    try:
        dim=(round(film.get(3)),round(film.get(4)))
        assert dim[0]*5==dim[1]*12 and film.get(cv.CAP_PROP_FPS)==FPS and film.get(cv.CAP_PROP_FRAME_COUNT)==LENGTH*FPS
        if release:assert dim==(1920,800)
        data=[]
        # Decode in order. Unselected frames come through the decoder, but
        # need neither a second RGB conversion nor a second decoding pass.
        todo={round((t+dt)*FPS):(key,t,label) for dt,(key,t,label,_) in zip(exposure,shots)}
        for i in range(LENGTH*FPS):
            if not film.grab():raise EOFError(i)
            if i not in todo:continue
            key,start,title=todo[i];end=cut[key][1]
            assert start*FPS<=i<end*FPS
            ok,frame=film.retrieve()
            if not ok:raise EOFError(i)
            data.append(dict(key=key,start=start,end=end,title=title,frame=i,photo=image(frame,408,88)))
        assert not film.grab() and len(data)==34
        return data
    finally:film.release()
def produce(source,here,write_audit):
    here.mkdir(exist_ok=True,parents=True)
    if not write_audit:
        draft=here/HD.name
        if not draft.is_file() or digest(draft)!=digest(source):shutil.copyfile(source,draft)
    else:assert source==HD
    tracks,meta=prints()
    print('Contact print',source.name,flush=True)
    stills=contacts(source,write_audit)
    jacket=image(cv.imdecode(np.fromfile(POSTER,'u1'),cv.IMREAD_COLOR),2304,95)
    tall=image(cv.imdecode(np.fromfile(UPRIGHT,'u1'),cv.IMREAD_COLOR),1152,94)
    html=(HERE/'room.html').read_text(encoding='utf8')
    # Leave large packets as plain text outside the JS source so they do not
    # have to be compiled. Their nodes are freed as soon as decoded.
    packets=''.join('<script type="application/octet-stream" id="stem'+str(i)+'">'+s.pop('bits')+'</script>\n' for i,s in enumerate(tracks))
    for key,val in [('TAPE',packets),('STILLS',dumps(stills)),('VOICE',dumps(tracks)),('JACKET',jacket),('UPRIGHT',tall),
                    ('STYLE',(HERE/'room.css').read_text(encoding='utf8')),('SCRIPT',(HERE/'room.js').read_text(encoding='utf8')),
                    ('MOVIE',HD.name),('RATE',str(RATE)),('FPS',str(FPS)),('LENGTH',str(LENGTH))]:
        token='@@'+key+'@@'
        assert token in html,token
        html=html.replace(token,val)
    assert '@@' not in html
    dest=here/NAME;tmp=dest.with_suffix('.tmp')
    tmp.write_text(html,encoding='utf8',newline='\n');os.replace(tmp,dest)
    audit=dict(sha256=digest(dest),bytes=dest.stat().st_size,source=digest(source),poster=digest(POSTER),tall=digest(UPRIGHT),
               original=source.name,shots={k['key']:k['frame'] for k in stills},prints=meta)
    if write_audit:QA.mkdir(exist_ok=True)
    q=(QA if write_audit else here)/'hearing.json'
    q.write_text(json.dumps(audit,indent=2,ensure_ascii=False),encoding='utf8')
    print(dest.name,audit['bytes'],audit['sha256'])
if __name__=='__main__':
    p=argparse.ArgumentParser()
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--stems',action='store_true')
    group.add_argument('--guide',type=Path)
    group.add_argument('--publish',action='store_true')
    a=p.parse_args()
    if a.stems:prints()
    elif a.guide:produce(a.guide,WORK/'rough',False)
    else:produce(HD,DIR,True)
