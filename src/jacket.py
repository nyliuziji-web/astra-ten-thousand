"""Optical lettering for the two theatrical plates. All type stays editable."""
from glass import *
import libretto as text
import argparse,hashlib,struct
from PIL import Image,ImageCms
from master import TITLE
path=CACHE/'portrait'
def press_profile(vertical):
    # Reuse the approved plates' original sRGB profiles. LittleCMS normally
    # changes the profile's own date at each call. Only reuse that field
    # if every other byte (including the profile ID) is exactly the same.
    data=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
    other=hashlib.sha256(data[:24]+data[36:]).hexdigest()
    if other=='6eb3df8b09387263383eca98646e073191ce6481d633bc70f8776bf6ef902d61':
        stamp=struct.pack('>6H',2026,12,12,12,58,40 if vertical else 37)
        data=data[:24]+stamp+data[36:]
    return data
def filigree(a,cx,cy,span,colour,opacity=.68):
    # A pair of tapered gilt rules. Values are fractions of plate width.
    h,w=a.shape[:2]
    length=round(span*w)
    width=max(9,round(w*.0023))
    y,x=np.mgrid[-width:width+1,0:length].astype('f')
    k=(x+.5)/length
    fall=np.minimum(1,k**.51*1.04)
    alpha=np.exp(-np.square(y/(w*.000267+.065)))*opacity*fall
    for s in (-1.,1.):
        region=text.roi(a,alpha,cx+s*span*.5,cy)
        t=(alpha if s<0 else alpha[:,::-1])[:,:,None]
        region*=1.-t
        region+=colour*t
def line(a,s,x,y,height,track,weight,colour,opacity=.97):
    h,w=a.shape[:2]
    cap=round(3840.*height,4)
    A,K,F,D=text.letters(w,s,cap,track,weight)
    patch=text.roi(a,A,x,y)
    amt=(opacity*A)[:,:,None]
    patch*=1.-amt
    patch+=colour*amt+.147*F[:,:,None]*colour
    return A.shape[1]/w
def wordmark(a,x,y,w):
    W=a.shape[1]
    size=round(W*w/.596)
    ink,col,spec,theta,off,halo=text.foil(size)
    # Gilded ink is lit by the same pair of opposing soft strips as the hero.
    gleam=.153*np.exp(-31.*(theta+.031-.274)**2)+.184*np.exp(-64.*(theta-.636)**2)
    mx=max(0,math.ceil(ink.shape[1]/2-W*min(x,1.-x)+2))
    if mx:
        ink,col,spec,theta,off,halo,gleam=[b[:,mx:-mx] for b in (ink,col,spec,theta,off,halo,gleam)]
    area=text.roi(a,ink,x,y)
    density=ink[:,:,None]
    area*=1.-density
    area+=density*col*np.array([1.037,1.05,1.102],'f')
    area+=(spec*gleam*ink)[:,:,None]*np.array([.618,.898,1.233],'f')
    area+=((.319+gleam*.72)*halo)[:,:,None]*text.summer
def compose(a,aspect,design=0):
    h,w=a.shape[:2]
    tall=aspect=='tall'
    x=.5 if tall else .26
    y=.152 if tall else .387
    W=.859 if tall else .424
    factor=W/.596
    H=factor*w/h
    copper=np.array([.941,.723,.506],'f')
    if design==1:
        y-=H*.027
        x=.5 if tall else .269
        W=.847 if tall else .467
    if design==2:
        W=.905 if tall else .472
        y=.154 if tall else .34
    # A very gentle fall of natural light behind the writing. No opaque panel.
    px=np.arange(w,dtype='f')/w
    py=np.arange(h,dtype='f')[:,None]/h
    blanket=np.exp(-np.power((px-x)/(.495*W),4)-np.power((py-y)/(.105*H),4))
    a*=(1.-.46*blanket)[:,:,None]
    wordmark(a,x,y,W)
    top=y-H*(.066 if tall else .069)
    bottom=y+H*(.066 if tall else .069)
    big=.0169*factor
    if design==2:
        big=.0179*factor
        bottom=y+H*.08
    label=line(a,'ASTRA',x,top,big,.493,479,text.cream,.963)
    small=.01681*factor
    if design!=2:
        line(a,'一个人工智能的自画像',x,bottom,small,.354,455,text.cream,.947)
    else:
        line(a,'TEN THOUSAND WAYS TO BE ME',x,bottom,small*.876,.195,441,text.cream,.926)
    if design!=1:
        for sign in (-1,1):
            filigree(a,x+sign*(label*.5+.035*factor),top,.018*factor,copper,.811)
    np.clip(a,0.,1.,out=a)
    return a
def printing(tag,variant,orientation,preview,design,publish):
    upright=orientation=='tall'
    key=tag+'_'+orientation+str(variant)
    if preview:
        f=path/(key+'.jpg')
        a=cv.cvtColor(cv.imdecode(np.fromfile(f,'u1'),1),cv.COLOR_BGR2RGB).astype('f')/255.
        a=cv.resize(a,None,fx=2.,fy=2.,interpolation=cv.INTER_CUBIC)
    else:
        f=path/(key+'.exr')
        frame=take(f)
        h,w=frame.shape[:2]
        # The lens formula in the motion picture is radial in screen units.
        # Correct for the upright camera here.
        a=lens(frame,ev=.103 if upright else .091,streak=.593,iris=.19 if upright else .511,glow=.857)
        a=agx(a)
        a=cv.transform(a,np.array([[1.028,-.023,-.005],[-.008,1.016,-.008],[-.021,-.021,1.042]],'f'))
        stock_noise(a,2381,.856)
    out=compose(a,orientation,design)
    if publish:
        assert not preview
        folder=ROOT/'film'/'海报'
        folder.mkdir(exist_ok=True,parents=True)
        name=TITLE+('_竖版' if upright else '_横版')
        img=Image.fromarray(np.uint8(out*255+.5))
        fields=press_profile(upright)
        img.save(folder/(name+'.jpg'),quality=98,subsampling=0,icc_profile=fields,dpi=(300,300))
    w1=682 if upright else 1280
    thumb=cv.resize(out,(w1,round(out.shape[0]/out.shape[1]*w1)),interpolation=cv.INTER_AREA)
    save(path/('jacket_'+key+'_'+str(design)+'.jpg'),thumb,97)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('tag')
    p.add_argument('-v',type=int,default=8)
    p.add_argument('--preview',action='store_true')
    p.add_argument('--publish',action='store_true')
    p.add_argument('--views',nargs='+',default=['wide','tall'])
    p.add_argument('--design',nargs='+',type=int,default=[0])
    a=p.parse_args()
    for ori in a.views:
        for v in a.design:
            printing(a.tag,a.v,ori,a.preview,v,a.publish)
            text.foil.cache_clear()
if __name__=='__main__':main()
