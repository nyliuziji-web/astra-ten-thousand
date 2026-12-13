"""Develop EXR sequences to 10-bit, high bit rate film reels."""
import time,sys,os,json,subprocess as sp,hashlib,argparse,shutil
from glass import *
from cut import *
from pathlib import Path
from collections import Counter
from exposure import integrated

def view(a):
    h,w=a.shape[:2]
    x=cv.resize(a,(864,360),interpolation=cv.INTER_AREA)
    y=cv.cvtColor(x,cv.COLOR_RGB2GRAY)
    # Compress highlights as a film would so the solver can see the dark wires.
    return np.uint8(np.sqrt(np.clip(1.11*y/(y+.24),0,1))*255)
@functools.lru_cache(2)
def lattice(h,w):
    yy,xx=np.mgrid[:h,:w].astype('f');return cv.merge((xx,yy))
def shutter(x,a,b,fraction=.375):
    if fraction<.01 or a is None or b is None:return x
    h,w=x.shape[:2]
    f=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
    f.setFinestScale(1)
    v=f.calc(a,b,None)
    radius=cv.magnitude(v[:,:,0],v[:,:,1])
    # At a cut, motion estimates have no meaning.
    if np.median(cv.absdiff(a,b))>42 or np.median(radius)>30:return x
    v=soft(v,1.03)
    v*=np.minimum(1.,(10.9/(radius+.0001)))[:,:,None]*(w/b.shape[1])*fraction
    n=1+2*min(6,int(np.percentile(np.linalg.norm(v,axis=2),96)/2.35+.45))
    if n==1:return x
    v=cv.resize(v,(w,h),interpolation=cv.INTER_LINEAR)
    dst=x.copy()
    for i in range(1,n//2+1):
        # Symmetric sample pairs, each strictly within the opening.
        scale=i/n
        for k in (-scale,scale):
            xy=cv.addWeighted(lattice(h,w),1.,v,k,0.)
            dst+=cv.remap(x,xy,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    return dst*(1./n)
# A very fast continuous pan can look like a cut to a one-sided solver.
# Two adjacent exposures give a centred motion estimate. Shorten the opening
# on the staccato keys to keep the bead readable through the fastest strikes.
TRAVEL={'A01':(20.,27,1.),'A02':(15.5,21,.825)}
def estimate_travel(a,b,c,w,k,fraction=.345):
    limit,count,weight=TRAVEL[k]
    fraction*=weight
    def solve(q):
        f=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
        f.setFinestScale(1)
        return f.calc(a,q,None)
    v=solve(b)
    if c is not None:
        other=-solve(c)
        v=np.float32(.5)*(v+other)
    v=soft(v,1.14)
    radius=cv.magnitude(v[:,:,0],v[:,:,1])
    v*=np.minimum(1.,(limit/(radius+.0001)))[:,:,None]*(w/a.shape[1])*fraction
    n=1+2*min(count//2,int(np.percentile(cv.magnitude(v[:,:,0],v[:,:,1]),96)/2.76+.6))
    return v,n
def traverse(x,a,b,c,k,fraction=.345):
    if fraction<.01 or b is None or a is None:return x
    h,w=x.shape[:2]
    v,n=estimate_travel(a,b,c,w,k,fraction)
    if n==1:return x
    v=cv.resize(v,(w,h),interpolation=cv.INTER_LINEAR)
    dst=x.copy();total=1.
    for i in range(1,n//2+1):
        d=i/n;weight=1.-.45*(2*d)**4
        for k in (-d,d):
            xy=cv.addWeighted(lattice(h,w),1.,v,k,0.)
            b=cv.remap(x,xy,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
            cv.accumulateWeighted(b,dst,weight/(total+weight))
            total+=weight
    return dst
def movie_writer(dest,w,h,cq=14,engine='nvenc'):
    pix='p010le' if engine=='nvenc' else 'yuv420p10le'
    meta=['-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv']
    if engine=='nvenc':
        vid=['-c:v','hevc_nvenc','-preset','p7','-tune','hq','-rc','vbr','-cq',str(cq),'-b:v','0','-maxrate:v','150M','-bufsize:v','192M',
             '-g','48','-bf','3','-b_ref_mode','middle','-rc-lookahead','24','-spatial-aq','1','-aq-strength','5','-no-scenecut','1','-profile:v','main10']
    else:
        vid=['-c:v','libx265','-preset','medium','-crf',str(cq),'-x265-params','pools=8:log-level=error:keyint=48:no-open-gop=1']
    vf='scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=bicubic+accurate_rnd+full_chroma_int,format='+pix
    cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb48le','-s',f'{w}x{h}','-r','24','-i','pipe:0',
         '-an','-filter_threads','3','-vf',vf,*vid,*meta,'-tag:v','hvc1','-video_track_timescale','24000','-movflags','+faststart',str(dest)]
    return sp.Popen(cmd,stdin=sp.PIPE)
def probe(f):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(f)]).decode())
def ck(f):
    stats=probe(f);s=stats['streams'][0]
    return int(s['nb_frames']),s['width'],s['height'],s.get('pix_fmt'),s['r_frame_rate'],s.get('color_space')
def develop(a,k):
    t0=time.monotonic()
    from lines import verse
    haswords=any(u<cut[k][1] and v>cut[k][0] for u,v,_,_ in verse)
    if a.clean and not haswords:return
    lo=a.start;end=min(a.end,frames(k))
    count=end-lo
    out=CACHE/a.out;out.mkdir(parents=True,exist_ok=True)
    tmp=out/(k+'.wip.mp4');target=out/(k+'.mp4')
    outputs=[(tmp,target)]
    if a.pair and haswords:
        quiet=CACHE/a.pair
        quiet.mkdir(parents=True,exist_ok=True)
        outputs.append((quiet/(k+'.wip.mp4'),quiet/(k+'.mp4')))
    if a.resume and all(f.exists() and ck(f)[0]==count for _,f in outputs):
        print('already printed',target);return
    if shutil.disk_usage(out).free<12*2**30:raise RuntimeError('Reserve 12 GiB')
    src=framepath(k,a.tag)
    on_film=integrated(k,a.tag)
    if not (src/f'{end-1:05d}.exr').exists():raise FileNotFoundError(str(src))
    nbytes=sum((src/f'{i:05d}.exr').stat().st_size for i in range(lo,end))
    a0=read(k,lo,a.tag)
    if np.amin(a0)<-3 or np.amax(a0)>65504:raise ValueError('questionable dynamic range')
    h,w=a0.shape[:2]
    writers=[];codes=[]
    last=None
    ahead=a0;nextproxy=None
    try:
        for tname,_ in outputs:writers.append(movie_writer(tname,w,h,a.cq,a.encoder))
        for i in range(lo,end):
            x=ahead if ahead is not None else read(k,i,a.tag)
            if x.shape!=(h,w,3):raise ValueError((i,x.shape))
            proxy=nextproxy if nextproxy is not None else view(x)
            ahead=nextproxy=None
            if k=='C05':
                from choir_score import section
                if i==0 or section(i)!=section(i-1):last=None
            if on_film:bar=x
            elif k in TRAVEL:
                if i+1<end:
                    ahead=read(k,i+1,a.tag)
                    nextproxy=view(ahead)
                bar=traverse(x,proxy,last,nextproxy,k,a.shutter)
            else:
                bar=shutter(x,proxy,last,a.shutter)
            last=proxy
            frame=grade(k,i,bar,noise=.84)
            if len(writers)>1:
                bare=integer(frame)
                writers[1].stdin.write(memoryview(bare).cast('B'))
                del bare
            if not a.silent:
                from libretto import titles
                titles(frame,k,i,timed=not a.clean)
            pic=integer(frame)
            if a.scope and ((i-lo)%a.scope==0 or i==end-1):
                save(CACHE/'frames'/('dev_'+a.out)/k/f'{i:05d}.jpg',cv.resize(pic,(1344,560),interpolation=cv.INTER_AREA))
            writers[0].stdin.write(memoryview(pic).cast('B'))
            if (i-lo)%20==0:
                print('PRINTED',k,i,round(time.monotonic()-t0,2),'s',flush=True)
    finally:
        for vid in writers:
            try:vid.stdin.close()
            except BrokenPipeError:pass
            codes.append(vid.wait())
    if any(codes):raise RuntimeError('Encoder failed')
    for src,dst in outputs:
        assert ck(src)==(count,w,h,'yuv420p10le','24/1','bt709'),ck(src)
        sp.check_call(['ffmpeg','-nostdin','-v','error','-xerror','-threads','6','-i',str(src),'-f','null','-'])
    for src,dst in outputs:
        os.replace(src,dst)
        print('DEVELOPED',dst.parent.name,k,ck(dst),nbytes,dst.stat().st_size,'total',round(time.monotonic()-t0,2),'s',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('keys',nargs='+')
    p.add_argument('--tag',default='neg1');p.add_argument('--out',default='rush')
    p.add_argument('--start',type=int,default=0);p.add_argument('--end',type=int,default=99999)
    p.add_argument('--shutter',type=float,default=.345);p.add_argument('--cq',type=int,default=14)
    p.add_argument('--scope',type=int,default=12)
    p.add_argument('--encoder',choices=['nvenc','x265'],default='nvenc')
    p.add_argument('--resume',action='store_true');p.add_argument('--silent',action='store_true')
    p.add_argument('--clean',action='store_true',help='Only the shots that carried verse, without it. Reuse the rest unchanged.')
    p.add_argument('--pair',help='Produce the clean shots with the captioned reels in a single pass.')
    arg=p.parse_args()
    if arg.pair and (arg.silent or arg.clean or arg.pair==arg.out):p.error('--pair needs a distinct folder and timed captions.')
    if arg.clean and arg.out=="rush":p.error("Use a separate --out directory for clean shots.")
    for key in arg.keys:
        for k in cut:
            if k.startswith(key):develop(arg,k)
