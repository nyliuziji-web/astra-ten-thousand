"""Optical text. The repeated question is printed. The answer is made by hand."""
from pathlib import Path
import os,math
from functools import lru_cache
import numpy as np
import cv2 as cv
from PIL import Image,ImageDraw,ImageFont
from cut import cut,FPS
from lines import verse

ROOT=Path(__file__).resolve().parent.parent
PATH=Path(os.getenv('WINDIR','C:/Windows'))/'Fonts'
STOCK={'cjk':'NotoSerifSC-VF.ttf','roman':'BASKVILL.TTF'}
cream=np.array([.979,.927,.811],dtype='f')
summer=np.array([.968,.763,.499],dtype='f')
def step(u):
    u=np.clip(u,0.,1.)
    return u*u*(3.-2.*u)
def bl(a,d):
    return cv.GaussianBlur(a,(0,0),max(.12,d))
def font(family,size,weight):
    loc=os.getenv('ASTRA_'+family.upper(),str(PATH/STOCK[family]))
    f=ImageFont.truetype(loc,size)
    if family=='cjk':f.set_variation_by_axes([weight])
    return f
@lru_cache(maxsize=48)
def letters(width,text,cap,space,weight):
    # Subpixel tracking. Chinese punctuation gets its own optical sidebearing.
    r=3
    fs=round(width/3840*cap*r)
    han=font('cjk',fs,weight)
    latin=font('roman',round(fs*1.235),weight)
    img=Image.new('L',((len(text)+3)*fs*2,fs*3))
    d=ImageDraw.Draw(img)
    x=.41*fs
    for c in text:
        islatin=c.isascii()
        ty=latin if islatin else han
        baseline=1.85*fs
        if c in '，。':x+=(.127 if 'Astra' in text else -.022)*fs
        d.text((round(x),round(baseline)),c,255,font=ty,anchor='ls',
               stroke_width=(max(0,round(.0061*fs)) if islatin else 0),stroke_fill=255)
        x+=fs*(space if not islatin or text.isascii() else .013)
        if c in ('，','。'):x+=.485*fs
        elif c==' ':x+=.18*fs
        else:x+=ty.getlength(c)
    tx,ty,b,r0=img.getbbox()
    d=math.ceil(fs*.518)
    im=img.crop((tx-d,ty-d,b+d,r0+d))
    geo=(round(im.width/r),round(im.height/r))
    alpha=cv.resize(np.float32(im)/255,geo,interpolation=cv.INTER_AREA)
    key=bl(cv.dilate(alpha,cv.getStructuringElement(cv.MORPH_ELLIPSE,(1+2*round(fs*.044/r),)*2)),fs*.019/r)
    deep=bl(alpha,fs*.097/r)
    behind=np.roll(bl(key,fs*.125/r),max(1,round(.058*fs/r)),axis=0)
    # Let the exposure fall off under the writing, even in the white sun.
    v,u=np.mgrid[:alpha.shape[0],:alpha.shape[1]].astype('f')
    v-=alpha.shape[0]*.5
    u-=alpha.shape[1]*.5
    cuff=step((alpha.shape[1]*.5-abs(u))*r/(fs*.76))*step((alpha.shape[0]*.5-abs(v))*r/(fs*.76))
    behind=behind+(.156*cuff)*(1.-behind)
    return alpha,key,deep,behind
def roi(frame,alpha,cx,cy):
    h,w=frame.shape[:2];V,U=alpha.shape[:2]
    x=round(cx*w-U*.5);y=round(cy*h-V*.5)
    assert x>=0 and y>=0 and x+U<=w and y+V<=h
    return frame[y:y+V,x:x+U]
def inscription(frame,word,cap,space,weight,level,y,col,shadow=.98,glow=.0):
    if level<=0:return
    alpha,key,deep,behind=letters(frame.shape[1],word,cap,space,weight)
    crop=roi(frame,alpha,.5,y)
    if shadow:crop*=((1.-shadow*.837*key*level)*(1.-shadow*.612*behind*level))[:,:,None]
    if glow:crop+=col[None,None,:]*(deep*glow*level)[:,:,None]
    a=alpha[:,:,None]*level
    crop*=(1.-a)
    crop+=a*col
QUERY=(107,.195,389)
VERSE=(90,.066,632)
@lru_cache(maxsize=24)
def footlight(w,line):
    """A second, much softer falloff under the crowded lower register."""
    alpha=letters(w,line,*VERSE)[0]
    radius=max(1,round(16*w/3840))
    kernel=cv.getStructuringElement(cv.MORPH_ELLIPSE,(2*radius+1,)*2)
    light=bl(cv.dilate(alpha,kernel),14.*w/3840)
    y,x=np.mgrid[:light.shape[0],:light.shape[1]].astype('f')
    dx=np.minimum(x,light.shape[1]-1-x)
    dy=np.minimum(y,light.shape[0]-1-y)
    fall=step(np.minimum(dx,dy)/max(1.,12*w/3840))
    return (light*fall*.316)[:,:,None]
def subtitles(frame,k,i):
    t=cut[k][0]+i/FPS
    for l,r,line,_ in verse:
        if l<=t<=r:
            question=(line=='谁在回答？')
            a=step((t-l)/(.492 if question else .287))*step((r-t)/.326)
            if question:
                inscription(frame,line,*QUERY,a,.278,cream,.69,.193)
            else:
                soft=footlight(frame.shape[1],line)
                plate=roi(frame,soft,.5,.873)
                plate*=1.-soft*a
                inscription(frame,line,*VERSE,a,.873,cream,1.01,.049)
@lru_cache(4)
def foil(width):
    f=np.load(ROOT/'assets'/'sign.npz')
    ink=f['ink'].astype('f')/255.
    h,w=ink.shape
    W=round(width*.596)
    H=round(W*h/w)
    sz=(W,H)
    def small(a):return cv.resize(a,sz,interpolation=cv.INTER_AREA)
    mask=small(ink)
    flow=small(f['flow'].astype('f')/255.)
    hand=small(f['glint'].astype('f')/255.)
    offset=int(.069*W)
    z=np.s_[offset:offset+H,offset:offset+W]
    def pad(a):return np.pad(a,offset)
    y,x=np.mgrid[:H,:W].astype('f')
    rng=np.random.default_rng(721)
    dust=rng.standard_normal((H,W),dtype='f')
    crackle=cv.resize(rng.standard_normal((33,300),dtype='f'),(W,H))
    grain=bl(dust,width/6610.)
    edge=bl(mask,width/2700.)
    gradient=cv.Sobel(edge,cv.CV_32F,1,0)*-.033+cv.Sobel(edge,cv.CV_32F,0,1)*.063
    patina=.84+.183*hand+.033*grain+.03*crackle+gradient
    face=pad(mask)
    start=pad(.37*x/W+.142*flow+.037*(y/H))
    angle=pad(.52*x/W+.361*y/H+.06*flow+.03*crackle)
    colour=pad(patina)[:,:,None]*np.array([1.,.798,.558],dtype='f')
    glint=pad(1.07*patina**.72)
    halo=bl(face,width/536.)*.345
    scatter=cv.resize(face,None,fx=.25,fy=.25,interpolation=cv.INTER_AREA)
    scatter=bl(scatter,width/320.)
    halo+=cv.resize(scatter,face.shape[::-1])*.324
    return face,colour,glint,angle,start,halo
def signature(frame,t):
    ink,col,spec,theta,offset,halo=foil(frame.shape[1])
    crop=roi(frame,ink,.5,.458)
    u=step((t-.429-offset)/.85)*step((6.073-t+.216*offset)/.741)
    gleam=np.exp(-18.*(theta+.393-.442*t)**2)*.235
    density=u*ink
    crop*=(1.-density)[:,:,None]
    crop+=density[:,:,None]*col
    crop+=(spec*gleam*density)[:,:,None]*np.array([.692,.821,1.071],'f')
    crop+=(u*(.299+gleam)*halo)[:,:,None]*summer
    fade=step((t-1.185)/.83)*step((6.06-t)/.912)
    inscription(frame,'Astra'.upper(),53,.597,470,fade,.259,cream*.911,0,.286)
    inscription(frame,'一个人工智能的自画像',54,.379,416,fade,.626,cream*.89,0,.268)
def titles(frame,k,i,timed=True):
    if timed:subtitles(frame,k,i)
    if k=='D04':signature(frame,i/FPS)
    return frame
