"""Paint the sky dome by mapping warped bands of water vapour on a sphere. Linear HDR."""
import os
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
from pathlib import Path
import numpy as np,cv2
from math import pi,cos,sin
cv2.setNumThreads(4)
AS=Path(__file__).resolve().parent.parent/'assets'
def flat(x):return np.minimum(np.maximum(x,0.),1.)
def smooth(x):
    a=flat(x)
    return a*a*(3-2*a)
def continuous(field,a,b):
    # The fast cubic sampler rounds to 32 phases in each dimension.
    # On the wide swing, low octaves displace much higher octaves.
    # Interpolate between adjacent table entries BEFORE applying the warp.
    scale=np.float32(32)
    x=np.float32(a);y=np.float32(b)
    i=np.floor(x*scale);j=np.floor(y*scale)
    dx=x*scale-i;dy=y*scale-j
    def pick(u,v):
        return cv2.remap(field,u/scale,v/scale,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
    def row(v):
        left=pick(i,v)
        return left+dx*(pick(i+1,v)-left)
    lo=row(j)
    return lo+dy*(row(j+1)-lo)
def dome(pixels=6144,seed=141,output='sky',refine=False):
    rng=np.random.default_rng(seed)
    w=pixels;h=w//2
    # Incremental in latitude bands to keep the working set small.
    def noise2(n):
        field=rng.standard_normal((n,n)).astype('f')
        if refine:return lambda a,b:continuous(field,a,b)
        return lambda a,b:cv2.remap(field,a.astype('f'),b.astype('f'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
    noise=noise2(1024)
    def fbm(u,v,start,n,rough):
        r=0
        for i in range(n):
            f=start*2.08**i
            r+=rough**i*noise(u*f+i*312,v*f+i*81)
        return r
    theta=(np.arange(w,dtype='f')+.5)*2*pi/w-pi
    panel=np.zeros((h,w,3),'f')
    elev=.29
    for start in range(0,h,128):
        y=np.arange(start,min(start+128,h),dtype='f')[:,None]
        a=(.5-(y+.5)/h)*pi
        x=np.cos(a)*np.cos(theta)
        b=np.cos(a)*np.sin(theta)
        z=np.sin(a)+np.zeros_like(x)
        gap=np.sqrt((x-cos(elev))**2+b*b+(z-sin(elev))**2)
        air=smooth((z+.032)/.60)**.59
        inv=flat((-z+.06)*2.7)**.4
        veil=fbm(x,b,3,6,.5)*.01
        f=fbm(x/(.38+abs(z)),b/(.38+abs(z)),1,5,.58)
        u=b*2.3+.063*f+7.7*veil
        v=(z+.053*f+.60*veil)*5.2+x
        rho=fbm(u+3,v+5,2.3,7,.557)
        silk=fbm(b*1.6+2*x+veil*4,z*13+veil*7+rho*.093,2.,6,.54)
        density=flat(.64+.50*rho+.54*silk)
        density*=flat((1.-z*1.9+.27*f))*smooth(z*13+.3)
        warm=np.exp(-gap*2.8)
        tint=smooth(.44+f*.22)
        for i,(d,hor,deep,sun,dust) in enumerate(zip([.315,.32,.384],[1.21,1.27,1.16],[.023,.183,.355],[1.25,.61,.117],[.39,.46,.455])):
            val=deep*air+hor*(1-air)
            val=val*(1-inv)+d*inv
            cloud=dust*(.87+.4*tint)+sun*warm*1.2+.12
            val=val*(1-density*.83)+cloud*density*.83
            val+=sun*warm*(.95+flat(rho)*.48)
            val+=sun*(np.exp(-gap*11)*2.1+np.exp(-gap*52)*11)
            val+=sun*31*flat((.034-gap)*3200)
            val+=.014*silk*flat(1-abs(z*1.55))
            panel[start:start+len(y),:,2-i]=np.maximum(.0001,val)
    # Fade the invisible back seam at the anti-solar meridian.
    panel[:,-1]=panel[:,0]
    data=cv2.imencode('.exr',panel,[cv2.IMWRITE_EXR_TYPE,cv2.IMWRITE_EXR_TYPE_HALF,cv2.IMWRITE_EXR_COMPRESSION,cv2.IMWRITE_EXR_COMPRESSION_PIZ])[1]
    data.tofile(AS/(output+'.exr'))
if __name__=='__main__':
    dome()
    dome(8192,output='air',refine=True)
