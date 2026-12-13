"""Fifteen photographic prints, one triptych per act.

Run inside the current production after exposure. No compressed frames are
used for any print. --study is an isolated paper proof with guide images.
"""
from pathlib import Path
import argparse,hashlib,time,os,json,binascii,struct
import numpy as np,cv2 as cv
from PIL import Image,ImageDraw
from locations import ROOT,CACHE,framepath
from cut import cut,frames,FPS
from finish import read,view,shutter,traverse,TRAVEL,grade,integer
from libretto import font
from exposure import integrated
from choir_score import section
W,H=3840,1600
sequence=[
  ('A01',104,'弦上'),('A03',85,'直立的城'),('A05',75,'我'),
  ('B03',124,'万有'),('B05',48,'触须'),('B06',94,'昨天'),
  ('R03',132,'雨谱'),('R04',91,'下一滴'),('R08',24,'倒悬'),
  ('C01',120,'透镜'),('C02',86,'潮汐'),('C04',151,'同一朵花'),
  ('D01',28,'归途'),('D02',27,'栖止'),('D03',105,'再问')]
out=ROOT/'film'/'剧照'
def sha(path):
    with path.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()

# This working copy has camera retakes. A clean production has one
# source per shot. Prefer the retake only when all the frames are there.
def tag(k):
    r={'A02':'strike','B02':'twin','B05':'arc2','B06':'arc2','B07':'arc2','R06':'wind','C01':'prism2'}.get(k)
    def complete(name):
        d=framepath(k,name)
        return (d/f'{frames(k)-1:05d}.exr').exists() and all((d/f'{i:05d}.exr').exists() for i in range(frames(k)))
    # Tests and older rolls are kept separate until the whole shot exists.
    extra={'A01':'iris','A02':'iris','C04':'flight2','C05':'flight2','R07':'cloud'}.get(k)
    if k=='A01' and complete('fork'):return 'fork'
    if k in ('A04','A05') and complete('sweep'):return 'sweep'
    if k=='D03' and complete('reprise'):return 'reprise'
    if k in ('R05','R06','R07') and complete('storm'):return 'storm'
    if k in ('B05','B06','B07') and complete('turn'):return 'turn'
    if k in ('C03','C05','C06') and complete('gear'):return 'gear'
    if k in ('D01','D02') and complete('garden'):return 'garden'
    if extra and complete(extra):return extra
    if r and complete(r):return r
    if k=='B05' and complete('bank'):return 'bank'
    return 'neg1'
def develop(k,n,grain=.84):
    src=tag(k)
    q=read(k,n,src)
    h,w=q.shape[:2]
    assert (w,h)==(W,H)
    if integrated(k,src):
        out=grade(k,n,q,noise=grain)
        assert np.isfinite(out).all()
        return out
    last=None if not n or (k=='C05' and section(n)!=section(n-1)) else view(read(k,n-1,src))
    if k in TRAVEL:
        upcoming=view(read(k,n+1,src)) if n+1<frames(k) else None
        q=traverse(q,view(q),last,upcoming,k)
    else:q=shutter(q,view(q),last,.345)
    out=grade(k,n,q,noise=grain)
    assert np.isfinite(out).all()
    return out

def path(i):
    k,f,name=sequence[i];return out/f'{i+1:02d} {name}.png'
def readrgb(file):
    x=cv.imdecode(np.fromfile(file,'u1'),cv.IMREAD_UNCHANGED)
    return cv.cvtColor(x,cv.COLOR_BGR2RGB)
def chunk(key,payload):
    return struct.pack('>I',len(payload))+key+payload+struct.pack('>I',binascii.crc32(key+payload))
def print_image(i):
    k,n,title=sequence[i];pixel=integer(develop(k,n))
    file=path(i);write_png(file,pixel)
    print(file.name,k,n,file.stat().st_size,flush=True)
def write_png(file,pixel):
    ok,raster=cv.imencode('.png',cv.cvtColor(pixel,cv.COLOR_RGB2BGR),[cv.IMWRITE_PNG_COMPRESSION,3])
    assert ok and pixel.dtype==np.uint16 and pixel.shape==(H,W,3)
    # sRGB display transform, no YUV conversion. Specify the rendering intent.
    u=raster.tobytes()
    assert u[12:16]==b'IHDR' and u[24:26]==b'\x10\x02'
    info=chunk(b'sRGB',b'\x00')+chunk(b'pHYs',struct.pack('>IIB',11811,11811,1))
    result=u[:33]+info+u[33:]
    file.parent.mkdir(parents=True,exist_ok=True)
    tmp=file.with_suffix('.part.png');tmp.write_bytes(result)
    assert np.array_equal(readrgb(tmp),pixel)
    os.replace(tmp,file)
def exposure(i):
    k,n,_=sequence[i];m=n+FPS*cut[k][0]
    return m,'%02d′%02d″%02d'%(m//(60*FPS),m//FPS%60,m%FPS)
def letter(draw,where,text,size,fill,space=0,family='roman',weight=500,anchor='l'):
    f=font(family,size,weight)
    x,y=where
    length=sum(f.getlength(c) for c in text)+(len(text)-1)*space
    if anchor=='c':x-=length*.5
    if anchor=='r':x-=length
    for c in text:
        draw.text((round(x),round(y)),c,font=f,anchor='ls',fill=fill)
        x+=f.getlength(c)+space
    return length
def time_of(draw,x,y,i):
    f,tc=exposure(i)
    # Use true Latin figures for the producer's timecode.
    s='%02d  :  %02d  :  %02d'%(f//(60*FPS),f//FPS%60,f%FPS)
    letter(draw,(x,y),s,33,(90,80,70),1.0,anchor='r')
def sheet(study=None):
    cols=3;rows=5;gap=69;sw=1092;sh=455;M=132;pitch=580;top=337
    w=M*2+sw*cols+gap*(cols-1);h=top+pitch*rows+101
    ink=(44,38,34);stamp=(155,53,35);dust=(88,83,75);rule=(163,151,130)
    rng=np.random.default_rng(318)
    tooth=rng.normal(0.,2.50,(h,w)).astype('f')
    for r,v in [(3,1.1),(48,.79),(542,1.18)]:
        tooth+=cv.resize(rng.normal(0.,v,(h//r,w//r)).astype('f'),(w,h),interpolation=cv.INTER_CUBIC)
    paper=np.clip(np.float32([235,229,213])+tooth[:,:,None],0,255).astype('u1')
    # Use the actual titling strokes, including the dry drag of the brush.
    q=np.load(ROOT/'assets/sign.npz')['ink']
    bw=round(w*.388);bh=round(q.shape[0]*bw/q.shape[1])
    a=cv.resize(np.float32(q)/255.,(bw,bh),interpolation=cv.INTER_AREA)
    y0=77;x0=M-7
    patch=paper[y0:y0+bh,x0:x0+bw]
    patch[:]=np.uint8(patch*(1-a[:,:,None])+np.float32(ink)*a[:,:,None])
    board=Image.fromarray(paper);pen=ImageDraw.Draw(board)
    # A small red planet with an inclined brass ring reappears in the margin.
    cx=w-M-82;cy=156
    pen.ellipse((cx-45,cy-45,cx+45,cy+45),fill=stamp)
    theta=np.linspace(0,2*np.pi,181)
    X=91*np.cos(theta);Y=22*np.sin(theta);c,s=np.cos(.51),np.sin(.51)
    line=list(zip(cx+X*c+Y*s,cy-X*s+Y*c))
    pen.line(line,fill=(108,78,45),width=5)
    pen.line(line[:92],fill=(224,181,105),width=5)
    letter(pen,(cx-176,145),'ASTRA',64,ink,16,anchor='r')
    letter(pen,(cx-176,221),'十五次曝光',39,dust,10,'cjk',520,'r')
    pen.line((M,285,w-M,285),fill=ink,width=3)
    # Very short trim marks at the outside, never drawn on the exposures.
    records=[]
    for i,(k,n,title) in enumerate(sequence):
        r=i//cols;col=i%cols
        x=M+col*(gap+sw);y=top+r*pitch
        absolute,code=exposure(i)
        if study:
            f=CACHE/'checks'/study/f'{round(absolute/4)*4:05d}.jpg'
            picture=readrgb(f)
        else:
            f=path(i)
            picture=readrgb(f)
            assert picture.shape==(H,W,3) and picture.dtype==np.uint16
            records.append(dict(file=f.name,hash=sha(f),shot=k,exposure=n,frame=absolute,timecode=code))
        img=cv.resize(picture,(sw,sh),interpolation=cv.INTER_AREA)
        if img.dtype==np.uint16:img=np.uint8(np.rint(np.float32(img)/257.))
        board.paste(Image.fromarray(img),(x,y))
        num=f'{i+1:02d}'
        letter(pen,(x+2,y+sh+60),num,52,stamp,3)
        pen.line((x+80,y+sh+45,x+139,y+sh+45),fill=rule,width=2)
        letter(pen,(x+166,y+sh+59),title,44,ink,9,'cjk',545)
        time_of(pen,x+sw-2,y+sh+56,i)
        if col==0:
            for yy in (y,y+sh-1):pen.line((M-38,yy,M-19,yy),fill=dust,width=2)
        elif col==cols-1:
            for yy in (y,y+sh-1):pen.line((w-M+19,yy,w-M+38,yy),fill=dust,width=2)
        if r==0:
            for xx in (x,x+sw-1):pen.line((xx,y-28,xx,y-14),fill=dust,width=2)
    line=h-124
    pen.line((M,line,w-M,line),fill=rule,width=2)
    letter(pen,(M,h-57),'TEN THOUSAND WAYS TO BE ME',38,dust,5)
    letter(pen,(w-M,h-57),'3840 × 1600     /     24 FPS     /     03 MIN 38 SEC',35,dust,3,anchor='r')
    if study:
        file=CACHE/'printStudy.jpg'
    else:
        file=out/'00 十五次曝光.jpg'
    # One pass of uniform paper tooth across the ink and images.
    v=np.asarray(board)
    a=np.clip(np.float32(v)+tooth[:,:,None]*.29+.5,0,255).astype('u1')
    Image.fromarray(a).save(file,quality=96,subsampling=0,dpi=(300,300))
    if not study:
        audit=dict(space='sRGB',bits=16,size=[W,H],title=file.name,hash=sha(file),pictures=records)
        d=ROOT/'qa';d.mkdir(exist_ok=True)
        (d/'portfolio.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False),encoding='utf8')
    print('CONTACT',file.name,file.stat().st_size,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    g=p.add_mutually_exclusive_group()
    g.add_argument('--study',help='Use 4-frame guide exposures for an unpublished layout proof')
    g.add_argument('--select',type=int,nargs='+',choices=range(1,len(sequence)+1))
    g.add_argument('--index',action='store_true')
    a=p.parse_args()
    assert len(sequence)==15 and all(0<=n<frames(k) for k,n,_ in sequence)
    if a.study:sheet(a.study)
    elif a.select:
        for m in a.select:print_image(m-1)
    else:
        if not a.index:
            for i in range(len(sequence)):print_image(i)
        sheet()

