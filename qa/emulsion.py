"""Measure post-encode fidelity at the camera's native 10-bit resolution.
One sample per shot at its listening-room contact frame, two shots chosen
from actual packet sizes, and one at each of the eight shorter match cuts.
No 4K screenshots are involved in this metric. Uses the real EXR sources.
"""
from pathlib import Path
import json,sys,os,math,time,hashlib,subprocess as sp
import numpy as np,cv2 as cv
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'hearing')]
from locations import CACHE
from cut import cut,shots,frames,FPS
from finish import integer,save
from libretto import titles
from bind import exposure
W,H=3840,1600
OUT=CACHE/'emulsion'
from portfolio import tag,develop
def raw(data,*args):
    return sp.run(['ffmpeg','-v','error','-nostdin','-xerror',*map(str,args),'-frames:v','1',
                   '-f','rawvideo','-pix_fmt','yuv420p10le','pipe:1'],
                   input=data,stdout=sp.PIPE,check=True).stdout
def flat16(pixels):
    return np.frombuffer(pixels,'<u2').reshape(-1)
def original(x):
    # p010le is the paired UV encoder input. Convert only packing, avoiding
    # intermediate RGB or an 8-bit display transform.
    vf='scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=bicubic+accurate_rnd+full_chroma_int,format=p010le'
    return flat16(raw(memoryview(x).cast('B'),'-f','rawvideo','-s',f'{W}x{H}','-pix_fmt','rgb48le',
                     '-framerate','24','-i','pipe:0','-filter_threads','3','-vf',vf))
def release(file,n):
    return flat16(raw(None,'-threads','5','-ss',f'{n/24.:.8f}','-i',file,'-an','-sn','-filter_threads','1'))
def useful(a):
    return [a[:W*H],a[W*H:W*H*5//4],a[W*H*5//4:]]
def measure(a,b):
    score=[];rms=[]
    for i,(p,q) in enumerate(zip(useful(a),useful(b))):
        z=np.float32(p)-q
        t=math.sqrt(float(np.mean(z*z,dtype='d')))
        db=20.*math.log10((896 if i else 876)/max(1.e-8,t))
        rms.append(round(t,4));score.append(round(db,3))
    return score,rms
def target(k,src):
    packets=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts,size,flags',
                                '-of','json',str(src)]))['packets']
    # Exclude keyframes in order to test demanding predictive coding.
    heavy=sorted([(int(p['size']),int(p['pts'])//1000) for p in packets if 'K' not in p['flags']],reverse=True)
    count=frames(k)
    n=round(exposure[list(cut).index(k)]*FPS)
    chosen={n:'contact'}
    for _,f in heavy:
        if len(chosen)>=3:break
        if min(abs(f-e) for e in chosen)>count*.20:chosen[f]='dense'
    if k=='C05':
        for f in (0,36,72,108,144,156,168,180):chosen[f]='in'
    return chosen
def validate(k,extras=()):
    base=CACHE/'rush'/(k+'.mp4')
    sha=hashlib.sha256()
    with base.open('rb') as handle:
        for chunk in iter(lambda:handle.read(1048576),b''):sha.update(chunk)
    targetdir=OUT/k;targetdir.mkdir(exist_ok=True,parents=True)
    record=targetdir/'check.json'
    chosen=target(k,base)
    for n in extras:chosen[n]='study'
    summary=dict(file=base.name,sha256=sha.hexdigest(),take=tag(k),size=[W,H],bits=10,points={})
    if extras and record.exists():
        prev=json.loads(record.read_text('utf8'))
        if prev['sha256']==summary['sha256']:summary['points'].update(prev['points'])
    start=time.monotonic()
    for n,reason in sorted(chosen.items()):
        if str(n) in summary['points']:continue
        pic=develop(k,n)
        clean=cv.resize(pic,(1296,540),interpolation=cv.INTER_AREA)
        save(targetdir/f'{n:05d}.jpg',clean,97)
        titles(pic,k,n,timed=True)
        reference=original(integer(pic))
        encoded=release(base,n)
        db,e=measure(reference,encoded)
        summary['points'][str(n)]={'sample':reason,'PSNR':db,'RMS':e}
        print(k,n,reason,db,round(time.monotonic()-start,1),flush=True)
        if db[0]<30:print('check registration',k,n,flush=True)
    record.write_text(json.dumps(summary,indent=2),encoding='utf8')
def report(keys):
    tested=[];table=[]
    def read(h):return json.loads(h.read_text(encoding='utf8'))
    for k in keys:
        s=read(OUT/k/'check.json')
        with open(CACHE/'rush'/s['file'],'rb') as h:
            assert hashlib.file_digest(h,'sha256').hexdigest()==s['sha256']
        tested.append(s)
        for n,r in s['points'].items():table.append((k,n,r['PSNR']))
    allps=np.asarray([t[2] for t in table],float)
    lo=allps.argmin(axis=0)
    audit={'samples':len(table),'shots':len(keys),'planes':['Y','Cb','Cr'],'range':[876,896,896],
           'minimum':allps.min(axis=0).round(3).tolist(),'median':np.median(allps,axis=0).round(3).tolist(),
           'worstAt':[table[i][:2] for i in lo]}
    print(json.dumps(audit))
    if len(keys)==len(cut):
        audit['checked']=tested
        (ROOT/'qa/negative.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('parts',nargs='*')
    p.add_argument('--collect',action='store_true')
    p.add_argument('--extra',nargs='+',type=int,default=[])
    a=p.parse_args()
    keys=[k for k in cut if any(k.startswith(c) for c in a.parts)] if a.parts else list(cut)
    if not a.collect:
        for k in keys:validate(k,a.extra)
    report(keys)
