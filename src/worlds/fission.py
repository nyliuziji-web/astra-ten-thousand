"""Fission, repeated one hundred by one hundred. Bodies diverge."""
from stage import *
from worlds.cornea import *
from cut import cut

class Ties:
    """Drawn threads of ectoplasm spanning the two poles. A caustic neck parts
    in the middle, then retracts asymmetrically toward either side."""
    def __init__(self,p):
        g=Geo();n=98;h=120
        g.grid(p.quartz,n,h,lambda i,j:polar(i*TAU/n,1.,j),loop=True,flip=True)
        self.sheet=g.build('String of pearls')
        self.n=n;self.h=h
        rng=np.random.default_rng(108)
        self.threads=[]
        for j in range(36):
            g=Geo()
            r=rng.uniform(.002,.024)
            t0=rng.uniform(3.35,4.73);a=rng.uniform(-pi,pi)
            g.grid(p.silk if j%4 else p.droplet,6,48,lambda i,j:polar(i*TAU/6,r,j),loop=True)
            fibre=g.build('A hair')
            g2=Geo()
            g2.ball(p.phosphor if j%4 else p.ruby,(0,0,0),1.,9,5)
            drops=Instances('Broken fluid',g2,16)
            self.threads.append((fibre,drops,t0,r,a))
    def draw(self,t,d):
        n=self.n;h=self.h
        x=np.linspace(-1,1,h)[:,None]*(d+.802)
        a=TAU*np.arange(n)[None,:]/n
        delta=(np.sqrt(x*x+.014)-d)
        h1=.795**2-delta**2
        h2=.28*exp(-.87*max(0,d-.41))*np.exp(-(x/(d+.016))**2)
        radius=np.sqrt(np.maximum(h2**2*(1-smoother(3.2,3.98,t)),h1))
        radius*=1-smoother(3.64,4.51,t)
        theta=a+.23*np.sin(.54*x*t)
        y=radius*np.cos(theta)
        z=-.282+radius*.374*np.sin(theta)
        place(self.sheet.data,np.stack([x+np.zeros_like(a),y,z],axis=2))
        self.sheet.hide_render=t>4.52 or t<.402
        a=TAU*np.arange(6)[None,:]/6
        for i,(q,b,t0,r,phi) in enumerate(self.threads):
            v=np.linspace(-1,1,48)[:,None]
            part=smoother(t0,t0+.31,t)
            tip=np.sign(v)*(abs(v)+(1-abs(v))*part)
            # Self-similar taper into droplets, then hide the straight waist.
            rad=r*(1.22+np.cos(v*4*TAU)*.29)*(1-part**.5)
            rad*=smooth(.53,1.7,t)
            yy=.515*sin(phi)+.118*np.cos(t*2.1+phi+tip*3.421)
            zz=.215*cos(phi)+.274*np.sin(pi*tip+phi+t)
            reach=max(.005,d-.093)
            place(q.data,np.stack([tip*reach+np.zeros_like(a),yy+rad*np.cos(a),zz+rad*np.sin(a)],axis=2))
            q.hide_render=part>.015 or t<.611
            dt=(t-t0)
            r2=np.linspace(-1,1,16)
            xr=reach*(r2+(np.sign(r2)-r2)*part)
            sr=r*(.5+np.cos(31*r2)**2)*1.83*bend((dt+.025)/.07)*bend((.52-dt)/.18)
            b.set(arr(16,xr,.515*sin(phi)+.118*np.cos(t*2.1+phi+r2*3.421)+r2*dt*.126,
                      .215*cos(phi)+.274*np.sin(pi*r2+phi+t)+.191*r2*dt-.18*dt*dt),
                      scl=np.maximum(.000001,sr))

# Camera marks on a 3840 by 1600 gate. The camera, not the finished raster,
# follows the inherited points through two cuts and two changes of rig.
# Quintic Beziers store their positions, velocities and accelerations.
INGRESS=np.array([[1908.02376,754.56629],[1901.95905,761.61585],[1897.96355,770.37760],
                  [1865.61635,767.17533],[1867.24448,771.56929],[1869.32121,773.92769]])
TWINS=np.array([[741.95681,675.89483,2921.53999,834.28931],
                [830.73419,579.93188,2909.43322,955.76872],
                [940.25063,507.36210,2862.95841,1065.29035],
                [881.42963,876.79976,2746.97021,857.34269],
                [964.52578,791.78047,2744.13066,858.20618],
                [1089.83688,712.97493,2729.50150,877.41075]])
def mark(poly,x):
    for _ in range(len(poly)-1):poly=(1.-x)*poly[:-1]+x*poly[1:]
    return poly[0]
def match_in(camera,f,left,right):
    lens=camera.data
    lens.shift_x=0.
    if 14.-1.e-4<=f<=113.+1.e-4:return
    mid=np.array([1920.,800.])
    def pin(a):
        x=a.r.location+a.r.rotation_euler.to_matrix()@(a.r.scale*a.ruby.location)
        d=camera.rotation_quaternion.inverted()@(x-camera.location)
        return (3840.*lens.lens/36./-d.z)*np.array([d.x,-d.y])
    L=pin(left)
    if f<14.:
        offset=mark(INGRESS,max(0.,f/14.))-mid-L
    else:
        R=pin(right)
        p,q=mark(TWINS,min(1.,(f-113.)/31.)).reshape(2,2)-mid
        # Solve the similarity in the camera plane with a physical rotation
        # about the view direction, focal length and off-axis film back.
        g=complex(*(q-p))/complex(*(R-L))
        camera.rotation_quaternion=camera.rotation_quaternion@Quaternion((0,0,1),atan2(g.imag,g.real))
        lens.lens*=abs(g)
        r=g*complex(*L)
        offset=p-np.array([r.real,r.imag])
    lens.shift_x=-offset[0]/3840.
    lens.shift_y=offset[1]/3840.
def double(key):
    p=deep();back,dust=watercolumn(p)
    bg=B.context.scene.world.node_tree
    lights=[(d,d.energy) for d in B.data.lights]
    listener=Organ(p)
    if key=='B02':
        echo=Organ(p,124)
        cable=Ties(p)
    if key=='B08':
        pass
    orb=point((0,0,.593),'FF390B',1.,.11)
    def draw(t,u):
        start=key=='B01'
        v=t if start else (6+t if key=='B02' else 10+t)
        if key=='B08':v=11.1+t
        dust(v,.037,-.053)
        wake=smoother(.37,2.692,t) if start else 1.
        slide=.667*smoother(.25,4.33,t)+.333*u
        if key=='B08':wake=1-smoother(1.48,4.22,t)
        for l,w in lights:l.energy=w*wake
        back.inputs[1].default_value=.47*wake
        B.context.scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.134*wake
        for m,w in [(p.candle,3.1),(p.dawn,4.946),(p.phosphor,3.401),(p.white,.042),(p.bell,.051),(p.quartz,.017),(p.hair,.021)]:
            emitpower(m,w*wake)
        emitpower(p.ruby,(.81+.17*sin(5.12*v))*(.054+.946*wake))
        orb.data.energy=(.182+.347*cos(v*6.)**2)*wake
        if key=='B01':
            opening=smoother(.48,3.21,t)
            bloom=.75*opening+.25*smoother(2.99,5.72,t)
            listener.r.rotation_euler=(.236*sin(v*1.21)*bloom,-.233*cos(v+1.34)*bloom,.619*v)
            listener.animate(v,bloom)
            h=2.317-.573*smoother(.11,1.727,t)+4.862*smoother(2.41,6.62,t)
            eye=V((-.138*sin(t*2.17)*bloom-.636*smoother(3.43,5.91,t),-.112-1.288*smoother(1.75,5.85,t),h))
            aim=V((0,0,.584*(1-opening)))
            shoot(eye,aim,43+14.22*(1-opening)-4.3*slide,.864+.71*opening,focus=V((0,0,.703-.48*opening)),
                  roll=-9.+31.*smoother(0.,5.86,t),stretch=1.13)
        if key=='B02':
            d=.042+1.941*(.91*smoother(-.1,5.48,t)+.09*u)
            cable.draw(t,d)
            split=smoother(0.,3.73,t)
            listener.r.location=(-d,.22*sin(t*1.54)*split,.169*sin(t*1.03)*split)
            listener.r.rotation_euler=(.236*sin(v*1.21)-.284*split,-.233*cos(v+1.34)-.27*split,.619*v)
            orb.location=listener.r.location+V((0,0,.541))
            echo.r.location=(d,-.25*sin(t*1.412)*split,-.621+.732*split)
            echo.r.rotation_euler=(-.23*sin(t*1.25)+.238*split,.265*cos(v)+.326*split,-.817*v)
            echo.r.scale=(max(.0001,smoother(.321,3.91,t)),)*3
            listener.animate(v,1.-.39*sin(u*pi)**2)
            echo.animate(v+.13,.217+.78*split,phase=1.51)
            peak=sin(u*pi)
            eye=(-.724*(1-u)+1.21*peak, -1.401-2.347*peak+1.016*u,6.5-.87*peak+3.914*smoother(2.11,6.81,t))
            tgt=(-.28*sin(t*1.2)*peak,0,.01)
            camera=shoot(eye,tgt,38.7+7.8*peak+2.89*u,.997,roll=22.-36.*peak-15.*u,stretch=1.13)
            match_in(camera,t*FPS,listener,echo)
        if key=='B08':
            close=smoother(.61,3.48,t)
            listener.r.rotation_euler=(-.27*(1-close),-.16*(1-close),4.016+.472*t)
            listener.animate(v,1.-close,close)
            eye=(.89*(1-close),-1.54*(1-close)-.04,5.11-3.14*close)
            shoot(eye,(0,0,.177+.525*close),47.+21*close,1.23,roll=-24.+36.*close)
    return draw
def build(key):
    if key in ('B01','B02','B08'):return double(key)
    if key=='B03':return myriad(key)
    from worlds.variations import variation
    return variation(key)

def myriad(key):
    from colony import state
    p=deep()
    sky('4A494F','4D738B','0A0A18',.316)
    rng=np.random.default_rng(112)
    n=10000
    i,j=np.meshgrid(np.arange(100),np.arange(100));i=i.ravel();j=j.ravel()
    geom=corolla(p,True)
    for l in range(13):
        geom.M=rot(TAU*l/13)
        col=p.pearl if l%3 else p.iris
        geom.lathe(col,[(.152,.159),(.561,.128),(.473,.213),(.198,.186)],3,start=.076,sweep=.318)
        geom.lathe(p.silk,[(.159,.162),(.544,.143)],1,start=.41,sweep=.03)
    life,limbs=fossil(p)
    mask=(i%8==0)&(j%8==0)
    body=Instances('Ten thousand chambers',geom,n)
    fore=Instances('Inherited detail',life,int(mask.sum()))
    sail=Instances('The first tenants',limbs,int(mask.sum()))
    # Slim cast silhouettes at a distance, detail reserved for the near twins.
    g=Geo()
    for l in range(24):
        g.M=rot(TAU*l/24)
        g.grid(p.pearl if l%2 else p.white,6,3,
             lambda k,h:V((.771+.984*k/5.,(h-1)*(.089-.081*(k/5.)**4)+.195*(k/5.)**2,.052*sin(pi*k/5.)-.145*(k/5.)**2)))
        g.tube(p.silk,[(.781,0,.02),(1.184,.054,.07),(1.787,.202,-.079)],.017,3)
        if l%3==0:g.ball(p.dawn,(1.759,.19,-.064),.045,6,4)
    fin=Instances('Taking wing',g,n)
    spot=Geo();spot.ball(p.alive,(0,0,0),.181,11,7)
    signals=Instances('First responses',spot,n)
    # Down the blue vault. The long-distance palette shifts towards ivory.
    m,t,out=shade('Sediment');u=node(t,'ShaderNodeTexCoord')
    v=noise(t,4.6,.61,7,.615,u.outputs['Generated'])
    col=ramp(t,v,[(.14,'131A32'),(.36,'11142B'),(.58,'1A1A3A'),(.71,'1B5267'),(.87,'A787B4')])
    emitter=node(t,'ShaderNodeEmission');assign(t,emitter,'Color',col);emitter.inputs[1].default_value=.47;link(t,emitter,0,out,0)
    m.cycles.emission_sampling='NONE'
    box('A birth sea',m,(0,0,-24.),(1590,1590,.01))
    sun((-4,4,3),'B9E4FA',1.894,6.1)
    sun((3,-6,1),'FDB479',1.321,13.5)
    area('Day behind',(-4,.5,5),(0,0,0),'ABF4FF',222,3.62,1.)
    area('Under',(1.,2.,-2.41),(0,0,0),'C780AF',342,5.3,1.62)
    idx=rng.uniform(0,TAU,n)
    buoy=halo('Diatom shells',p.phosphor,.8,166,0,0,-7.,18.,1637,(.016,.039))
    gel=halo('In solution',p.dawn,.35,9.,0.,0.,-5.,6.,760,(.001,.0056))
    # In the last revolution every one of the ten thousand eyes
    # contributes a facet to a much larger eye.
    pupil=seed(p).build('All of us at once')
    cavity=ball('What is seen',p.ink,(0,0,0),1.,84,42)
    def bloom(t,u):
        x,y,z,s,ph,m=state(i,j,t)
        buoy(t,.135,.14);gel(t,.06,.102)
        fold=smoother(2.63,5.826,t)
        grid=50.**m
        aa=np.clip(x/(3.87*grid),-1.,1.);bb=np.clip(y/(3.75*grid),-1.,1.)
        sx=aa*np.sqrt(1.-bb*bb*.5);sy=bb*np.sqrt(1.-aa*aa*.5)
        rho=np.minimum(1.,np.hypot(sx,sy))
        angle=np.arctan2(sy,sx)
        shell=.277+.736*rho
        spin=angle+fold*(1.06-1.24*rho)+.137*t*smooth(2.63,5.72,t)
        radius=grid*3.93
        x=(1.-fold)*x+fold*radius*shell*np.cos(spin)
        y=(1.-fold)*y+fold*radius*shell*np.sin(spin)
        z=z+fold*radius*(.195-.325*shell**2+.0133*np.cos(8*spin+7.*shell))
        s*=1.+.28*fold*(1-rho)
        pupil.location=(0,0,radius*(.087+.055*fold))
        pupil.rotation_euler=(1.14,.54*sin(t),-.23+t*.21)
        pupil.scale=(.000001+radius*.147*fold**1.8,)*3
        cavity.scale=(.000001+radius*.297*fold**1.63,)*3
        cavity.location=(0,0,-.125*radius)
        ax=.157*np.sin(ph*1.29+idx*.26)+.231*np.cos(y*.361-t*1.53)
        ay=.184*np.sin(ph+t*.58)+.204*np.sin(x*.337)
        rot=arr(n,ax,ay,idx+.91*t)
        hidden=s<.0001
        z[hidden]=-130.+j[hidden]*.051
        x[hidden]=i[hidden]*2.;y[hidden]=j[hidden]*2.
        loc=arr(n,x,y,z)
        active=np.where(mask,.000001,s)
        body.set(loc,rot,np.maximum(.000001,active))
        fore.set(loc[mask],rot[mask],np.maximum(.000001,s[mask]))
        h=.91+.118*np.cos(ph*1.91)
        fins=arr(n,ax,ay,idx*.37-.892*t)
        fin.set(loc,fins,np.maximum(.000001,arr(n,active*h,active*h,active)))
        sail.set(loc[mask],fins[mask],np.maximum(.000001,arr(n,s*h,s*h,s)[mask]))
        signals.set(arr(n,x,y,z+.221*s),scl=np.maximum(.000001,s*(.166+.923*bend((np.sin(ph*1.94+spin*5*fold)-.27)/.55))*smooth(.94,2.44,t)))
        # With every new generation the camera has to climb twice as far.
        width=(8.79*math.exp(3.837*m)+.21)*(1.+.37*fold)
        lens=40.52-8.74*m
        dist=width*lens/36.
        tilt=.045+.743*smooth(.54,3.63,t)-.58*smooth(3.8,5.953,t)
        tgt=V((-.034*width*sin(t*1.44)*(1.-fold),-.064*width*sin(u*pi),.094*radius*fold))
        eye=tgt+V((0,-dist*sin(tilt),dist*cos(tilt)))
        shoot(eye,tgt,lens,.975,roll=7.+27.*sin(u*pi*.95)+26.*m,stretch=1.17)
    return bloom

