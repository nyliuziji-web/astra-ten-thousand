"""The swarm's sky. Spherical dusk, wind-sheared clouds, a double band of aurora."""
from make_sky import *
def sky(night=False,w=6144):
    rng=np.random.default_rng(214)
    h=w//2
    n=rng.standard_normal((1024,1024)).astype('f')
    def fbm(u,v,f=.514,oct=7):
        acc=np.zeros_like(u)
        for j in range(oct):
            acc+=f**j*cv2.remap(n,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
            u,v=1.953*u+.699*v+147.53,1.953*v-.699*u+97.15
        return acc
    sunz=.111 if not night else .143
    az=(np.arange(w,dtype='f')+.5)*2*pi/w-pi
    out=np.zeros((h,w,3),'f')
    for start in range(0,h,96):
        y=np.arange(start,min(start+96,h),dtype='f')[:,None]
        el=(.5-(y+.5)/h)*pi
        x=np.cos(az)*np.cos(el);b=np.sin(az)*np.cos(el);z=np.sin(el)+np.zeros_like(x)
        g=np.sqrt((x-cos(sunz))**2+b*b+(z-sin(sunz))**2)
        falloff=smooth((z+.054)/.679)
        # Ripples in correlated bands. The projection tightens near the horizon.
        p=fbm(b*2.9+x*1.12,z*3.-b*1.13,.54)
        q=fbm(b*2.132+z*1.2+p*.064,x*1.64+z*8.51+p*.121)
        v=(z+.037)*8.53+q*.171-p*.08+.278*b
        u=b*1.89+x*.7+.15*q
        r=fbm(u,v+31,.593)
        xx=(x+.06*p)/(.111+np.abs(z+.001))
        yy=(b+.035*q)/(.192+np.abs(z))
        d=fbm(xx+45,yy*.927+13.56,.613)
        f=fbm(u*4.76+r*.24,v*5.19+d*.48,.54)
        fog=smooth(.24*q+.29*p+.37*d+.24*r+.065*f+.05)
        shadow=smooth((p-.123*r-.26*q+.16)*.77)
        high=smooth((z-.043)/.66)
        beam=np.exp(-g*2.86)
        cloudshade=flat(.36+.24*f+.47*p+.31*r)
        cirrus=flat(.38+.43*r+.24*q+.17*d)
        # In the new order the rays bend upwards into a band of sea green light.
        curtain=fbm((b+x*.23)*19.+p*.51+.31*q+44.,3.6*z+1.15*x+.93*r+147.3,.616)
        edge=.348-.073*np.cos(3.76*b-.52*x)+.23*b+.061*p+.019*r
        stream=np.exp(-np.abs(z-edge)*10.6)*(.23+.94*flat(.54-.32*curtain))
        stream+=.47*np.exp(-np.abs(z-edge-.116-.035*f)*9.1)
        air=smooth((z+.007)*10.)
        if not night:
            zen=[.017,.037,.135]
            middle=[.29,.105,.162]
            hor=[1.2,.457,.182]
            scl=[1.91,.626,.136]
            floor=[.163,.054,.052]
            light=[1.3,.51,.174]
            cloud=[.121,.034,.078]
        else:
            zen=[.003,.007,.03]
            middle=[.022,.012,.095]
            hor=[.55,.142,.101]
            scl=[1.77,.397,.136]
            floor=[.027,.039,.105]
            light=[.43,.117,.063]
            cloud=[.055,.023,.084]
        for i,(zz,m,hue,hot,deep,back,shade) in enumerate(zip(zen,middle,hor,scl,floor,light,cloud)):
            val=m*(1.-falloff)+zz*falloff
            val=val*air+hue*(1-air)
            val=val*(1.-smooth(-z*7.1))+deep*smooth(-z*7.1)
            val+=back*beam*(.57+.12*q+.18*cloudshade)
            val+=.31*back*cirrus*(1.-high)*(.7+beam*.62)*air
            relief=shade*(.41+.82*shadow)+back*beam*cloudshade*.36
            val=val*(1.-fog*.81)+relief*fog*.81
            val+=hot*(.98*np.exp(-g*6.)+1.19*np.exp(-g*24.))*(1-fog*.46)
            if night:
                val+=stream*[.064,.333,.54][i]*air
                val+=np.exp(-np.abs(z-edge+.016)*39)*[.08,.31,.17][i]*flat(.9-.29*d)*air
                val+=flat(.18+.44*curtain)*[.041,.102,.131][i]*high
                val*=.67
            disc=.039 if night else .056
            val+=hot*.34*np.exp(-np.abs(g-disc)*72)
            val+=[64.,24.,10.][i]*smooth((disc-g)*890.)*(1.-fog*.54)*(1. if not night else .158)
            out[start:start+len(y),:,2-i]=np.maximum(val,.00012)
    out[:,-1]=out[:,0]
    basename='plumes' if night else 'amber'
    packed=cv2.imencode('.exr',out,[cv2.IMWRITE_EXR_TYPE,cv2.IMWRITE_EXR_TYPE_HALF,cv2.IMWRITE_EXR_COMPRESSION,cv2.IMWRITE_EXR_COMPRESSION_PIZ])[1]
    packed.tofile(AS/(basename+'.exr'))
    print(basename,len(packed),flush=True)
if __name__=='__main__':
    sky();sky(True)
