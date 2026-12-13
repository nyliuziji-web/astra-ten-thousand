"""Set a light on each completed negative without encoding the whole reel."""
from glass import *
from cut import *
import argparse
def study(a):
    for k in cut:
        if not any(k.startswith(v) for v in a.keys):continue
        ids=a.which
        if not ids:ids=np.linspace(0,frames(k)-1,a.count).round().astype(int)
        for n in ids:
            n=n+frames(k) if n<0 else n
            src=framepath(k,a.tag)/f'{n:05d}.exr'
            if not src.is_file():continue
            dest=CACHE/'frames'/a.out/k/f'{n:05d}.jpg'
            if a.resume and dest.is_file():continue
            start=time.monotonic();shot=read(k,n,a.tag)
            h,w=shot.shape[:2];small=(a.width,round(h*a.width/w))
            opt={}
            for item in a.options:
                name,value=item.split('=');opt[name]=float(value)
            img=grade(k,n,shot,noise=a.noise,variant=opt)
            if a.titles:
                from libretto import titles
                titles(img,k,n)
            if a.width:img=cv.resize(img,small,interpolation=cv.INTER_AREA)
            save(dest,img)
            pr=np.quantile(cv.cvtColor(img,cv.COLOR_RGB2GRAY),[.02,.5,.94,.998])
            print(k,n,'%3.1f s'%(time.monotonic()-start),np.round(pr,3),'REEL',a.tag,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('keys',nargs='+')
    p.add_argument('--tag',default='neg1');p.add_argument('--out',default='try')
    p.add_argument('-f','--which',nargs='*',type=int)
    p.add_argument('--count',type=int,default=5)
    p.add_argument('-w','--width',type=int,default=1152)
    p.add_argument('-o','--options',nargs='*',default=[])
    p.add_argument('--noise',type=float,default=.84)
    p.add_argument('--titles',action='store_true')
    p.add_argument('--resume',action='store_true')
    study(p.parse_args())
