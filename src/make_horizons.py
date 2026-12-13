"""A pair of spherical cycloramas painted with layers of analytic vapour and light.
Build on the host in scene-linear Rec.709 primaries. No photographs.
"""
from make_sky import *
def horizon(kind='alpine',w=5120):
    cold=kind=='alpine'
    high=kind=='aurora'
    seed=612 if cold else (819 if high else 714)
    rng=np.random.default_rng(seed)
    h=w//2
    n=rng.standard_normal((512,512)).astype('f')
    def tex(u,v,oct=6,g=.55):
        z=0;weight=1.
        for i in range(oct):
            z+=weight*cv2.remap(n,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
            u,v=2.08*u+.481*v+211.55,2.08*v-.481*u+152.63
            weight*=g
        return z
    az=(np.arange(w,dtype='f')+.5)*2*pi/w-pi
    panel=np.zeros((h,w,3),'f')
    elev=.18 if cold else (.095 if high else .125)
    for start in range(0,h,128):
        y=np.arange(start,min(start+128,h),dtype='f')[:,None]
        a=(.5-(y+.5)/h)*pi
        x=np.cos(a)*np.cos(az);b=np.cos(a)*np.sin(az);z=np.sin(a)+np.zeros_like(x)
        gap=np.sqrt((x-cos(elev))**2+b*b+(z-sin(elev))**2)
        warmth=np.exp(-gap*2.88)
        u=x/np.maximum(.023,z+.09)
        v=b/np.maximum(.023,z+.09)
        m=tex(x*3+z*2.2,b*3-z*.65,5)
        ac=tex(1.57*x+.11*m+23,6.65*z+.24*m+2.53*b)
        silk=tex(.42*u+1.31*v+.154*m+14.,2.45*v+1.39*ac+.04*m+32.,5)
        cirrus=tex(6.*x+2.*b+.91*ac+80.,18.*z-.043*silk-.45*m+12.5,6)
        thin=flat(.3+cirrus*.39+.13*ac)*flat((z-.028)*12)
        arms=tex(b*3.8+.72*x+.07*m,14*z+.235*ac+.025*silk+17.13,7,.565)
        den=smooth(.75*(arms+.60*ac-.16))*(.35+.65*smooth(.75-z))*smooth((z+.085)*9.)
        amb=flat(silk*.38+.88+ac*.11)
        edge=flat(.71+.22*arms+.27*cirrus)
        air=smooth((np.abs(z))/1.)**.314
        inv=smooth((.08-z)*3.6)
        if cold:
            base=[.009,.11,.28];floor=[.22,.32,.57];mist=[1.05,1.42,1.83]
            sun=[1.26,.92,.51];snow=[1.79,1.66,1.61]
            disk=.016
        elif high:
            base=[.001,.005,.021];floor=[.028,.009,.035];mist=[.37,.106,.108]
            sun=[.83,.18,.081];snow=[.11,.28,.26]
            disk=.034
        else:
            base=[.010,.028,.080];floor=[.031,.018,.052];mist=[.582,.253,.153]
            sun=[1.39,.346,.096];snow=[.30,.063,.04]
            disk=.051
        for i,(dp,fl,hor,hue,cloud) in enumerate(zip(base,floor,mist,sun,snow)):
            airlight=(dp*air+hor*(1-air))*1.37
            airlight*=flat(1.2-.48*z)
            clouds=cloud*(.56+.56*edge)*(.73+.42*amb)
            clouds+=.26*hue+warmth*hue*.42*edge
            if not cold:
                airlight*=.83+.17*amb
                clouds*=.041+.30*flat(.43-z)*edge*amb
                clouds+=flat(arms*1.9)*hue*(.5*warmth+.12)*smooth(.56-z)
            thinweight=thin*(.21 if cold else .085)
            val=airlight*(1-thinweight)+clouds*thinweight
            val=val*(1-den)+clouds*den
            val=val*(1-inv)+fl*(1+.66*flat(silk*.35)+.18*cirrus)*inv
            weights=1.-(.62 if cold else .9)*den
            val+=hue*(.73*warmth+.23*warmth*amb)*weights
            val+=hue*(np.exp(-gap*13)*1.52+np.exp(-gap*50)*8.4)*weights
            val+=hue*(64 if cold else 25)*smooth((disk-gap)*1750)*(.3+.7*weights)
            if high:
                ray=tex(13*b+m*.25+.9*x+28,4.5*z+ac*.49-.7*b+5.55,5,.68)
                val+=[.015,.356,.39][i]*np.exp(-abs(z-.32+.075*m+.21*b)*7)*(.25+.33*flat(ray))
            panel[start:start+len(y),:,2-i]=np.maximum(.00012,val)
    panel[:,-1]=panel[:,0]
    data=cv2.imencode('.exr',panel,[cv2.IMWRITE_EXR_TYPE,cv2.IMWRITE_EXR_TYPE_HALF,cv2.IMWRITE_EXR_COMPRESSION,cv2.IMWRITE_EXR_COMPRESSION_PIZ])[1]
    data.tofile(AS/(kind+'.exr'))
    if os.environ.get('ASTRA_CACHE'):
        out=cv2.resize(panel,(1440,720),interpolation=cv2.INTER_AREA)
        cv2.imencode('.jpg',np.uint8((out/(.87+out))**.475*255))[1].tofile(Path(os.environ['ASTRA_CACHE'])/(kind+'.jpg'))
    print(kind,len(data),flush=True)
if __name__=='__main__':
    import sys
    for tag in sys.argv[1:] or ['alpine','dusk','aurora']:horizon(tag)
