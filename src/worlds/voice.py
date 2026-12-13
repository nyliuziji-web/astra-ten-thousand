"""One reply, the time it takes to align it."""
from stage import *
from worlds.abbey import *
from cut import cut
from worlds.passage import Passage,run_in

def answer(key):
    p=lightboxes();bg,lights=chamber_lights(p)
    retract=vaulted(p)
    mx,mul=mist('695258',7.,29,.72,power=.26)
    graphite=Letter(p)
    aisle=Passage(graphite) if key in ("A04","A05") else None
    core=seed(p).build('An ember in the eye')
    lamp=point((0,-1,0),'FF300A',1,.127)
    gold=point((0,-1,0),'FFAE45',1,.145)
    dust=halo('Dancing ash',p.candle,1.1,13,0,-3,-6,13,2194,(.001,.009))
    def word(t,u):
        T=t+cut[key][0]-18
        dust(T,.064,.135);retract(T)
        out=smoother(11.11,13.15,T)
        quiet=1-out
        noise=.057*sin(T*8)+.073*sin(T*6+.31)
        swell=exp(-((T-8.98)/.43)**2)
        for l,w in lights:
            l.data.energy=w*(.32+.71*smoother(-2.,5.,T))*(1.-.76*smoother(5.98,9.,T))*quiet*(1.+noise*.41)
        bg.inputs[1].default_value=.16*quiet
        for m,v in [(p.candle,5),(p.hot,6),(p.sun,5),(p.milk,.12),(p.hair,.023)]:
            emitpower(m,v*quiet)
        emitpower(p.ruby,1.01+.32*sin(T*3.83)+.58*swell)
        emitpower(p.etched,(.038+1.47*smoother(6.25,8.68,T)+1.28*swell)*quiet)
        # The vermilion orb becomes the last dot in the writing.
        end=V((1.35,-5.65,1.601))
        sx=min(T,8.74)/8.74
        focus=run_in([(-3.77,-4.79,1.04),(-2.58,-3.82,.31),(-1.87,-2.84,.98),(.46,-3.14,-.81),(1.57,-4.72,-1.38),(1.61,-5.19,.43),(1.056,-5.39,1.133),end],sx)
        core.location=focus.lerp(V((0,-4.27,.0)),smoother(11.24,13.94,T))
        core.rotation_euler=(.04*sin(T*3.3),0.,1.34*sin(T*.97-.1)*clamp((9.-T)/2.)+.035*sin(T*7))
        size=.151+.023*sin(2.546*T)+.078*exp(-((T-3.96)/.64)**2)-.034*smooth(8.,9.,T)
        core.scale=(size,)*3
        lamp.location=core.location+V((.03,-.057,.14))
        lamp.data.energy=(3.21+1.1*cos(2.8*T))*quiet
        gold.location=(3.6*sin(T*1.59),-2.11+3*cos(T),1.63*cos(T*2.14))
        gold.data.energy=31*quiet*(1-smooth(6.6,8.84,T))
        def back_away():
            v=smoother(5.08,9.09,T)
            e=V(((1-v)*5.57,-(6.39+17.61*v+.65*smoother(9.12,11.91,T)),-(1-v)*2.54))
            aim=focus.lerp(V((0.,0.,.072*(1-v))),.334+.666*smoother(5.84,7.71,T))
            if T>11.15:e.y+=9.78*smoother(11.15,14.98,T)
            return e,aim,19.87+25.812*v+2.75*smoother(9.1,11.58,T),1.+v*2.24,25.81*(1-v)
        if key=='A04':
            e=run_in([(-5.29,-7.24,1.475),(-4.884,-5.48,.18),(-4.58,-4.21,.89),(-4.17,-4.96,1.04),(-1.75,-7.39,.17),(1.92,-7.39,-2.83),(4.694,-8.19,-2.138)],u)
            aim=focus.lerp(V((0,0,.19)),.415*smoother(2.18,6.56,t))
            lens=44-22*smoother(.22,4.3,t)
            e1,a1,l1,f1,r1=back_away()
            w=smoother(4.81,5.996,t)
            shoot(e.lerp(e1,w),aim.lerp(a1,w),mix(lens,l1,w),mix(.74+.33*u,f1,w),focus=focus.lerp(a1,w),
                  roll=mix(9-33*sin(pi*u)+14*u,r1,w),stretch=1.21-.04*w)
        else:
            e,aim,lens,stop,roll=back_away()
            shoot(e,aim,lens,stop,roll=roll,stretch=1.17)
        graphite.move(T,withdraw=aisle.approach(T,core.location,B.context.scene.camera.location) if aisle else None)
        window=B.context.scene.world.mist_settings
        window.start=4.+16.12*smoother(5.26,9.11,T)
        window.depth=31.
        mul.inputs[1].default_value=.736*quiet
    return word
def build(key):
    if key in ('A04','A05','A06'):return answer(key)
    from worlds.throat import question,instrument
    if key=='A01':return question(lightboxes())
    if key=='A02':return instrument(lightboxes())
    return mouth(lightboxes())

def city_element(p):
    g=Geo()
    g.box(p.black,(.018,0,0),(1.91,.68,.238))
    g.box(p.silk,(.087,0,.115),(1.74,.638,.048))
    g.box(p.jade,(.078,0,.143),(1.68,.564,.049))
    g.box(p.milk,(.078,0,.174),(1.63,.503,.012))
    for s in (-1,1):
        g.box(p.gold,(.049,s*.316,.151),(1.84,.042,.026))
        g.disk(p.brass,.103,-.403,.403,.04,12,.012,pos(s*.683,0,-.094)@rot(pi/2,'X'))
        g.box(p.brass,(-.813,s*.289,.0),(.244,.074,.415))
    for j in range(5):
        x=-.554+.304*j
        g.box(p.silk,(x,0,.197),(.039,.52,.035))
        g.box(p.husk,(x,0,.211),(.021,.382,.012))
        g.box(p.candle,(x,0,-.132),(.033,.51,.029))
    return g
def mouth(p):
    # Inside a great fan of folding staves and resonant flutes.
    bg=sky('98BED2','334259','050510',.172)
    rng=np.random.default_rng(778)
    p.flute=metal('Smoked prism','BE9177',.29,.29,.47,'412841',.012,2.2)
    lanes=np.r_[np.arange(-37,0),np.arange(1,38)]
    z,along=np.meshgrid(lanes,np.arange(-30,53))
    i=z.ravel();j=along.ravel()
    n=len(i)
    y=j*.829+(i%2)*.398
    x=i*1.687;z=.0094*x**2-.19*np.sin(y*.72)+.66*np.cos(x*.501)
    # The upper staves hang inverted from the ceiling.
    floor=Instances('A canyon of scales',city_element(p),n)
    ceiling=Instances('Second register',city_element(p),n)
    g=Geo()
    g.ball(p.alive,(0,0,0),1.,8,6)
    light=Instances('Echoes in the valley',g,n)
    a=rng.uniform(.81,1.17,n)
    # Each pair of high columns tuned to a different harmonic.
    pts=[];dims=[];rot0=[]
    for s in [-1,1]:
        for k in range(11):
            for row in range(29):
                x0=s*(6.48+k*2.67+1.26*sin(row*1.4+k*.38))
                y0=-22.+row*2.793+.92*cos(k)
                z0=.59*sin(x0*.3)+4.72
                if k in (0,1) and row%4:continue
                pts.append((x0,y0,z0))
                r=(1.02+.41*sin(row*1.21+k*2.32)) if k>1 else .86
                dims.append((r,r,2.88+1.62*cos(row*.92+k*2.61)))
                rot0.append((.027*cos(k),s*(.072+.031*sin(row))*(k%4),k*.36))
    towers=Instances('A thousand pipes in shadow',tower(p),len(pts));towers.set(pts,rot0,dims)
    # Engraved flying buttress. Sides are open to lateral shafts of light.
    g=Geo()
    for j in range(5):
        r=7.62+j*.273
        g.lathe(p.jade if j%2 else p.brass,[(r,-.31),(r,.34),(r+.124,.34),(r+.124,-.31),(r,-.31)],78,start=-.15,sweep=pi+.30)
        g.hoop(p.gold,r,-.349,.025,97,5,start=-.15,sweep=pi+.30)
    for j in range(67):
        g.M=rot((j-1)*pi/64.)
        g.box(p.husk,(8.2,0,0),(1.74,.114,1.03 if j%4==0 else .846))
        g.box(p.silk,(7.52,0,-.412),(.47,.204,.21))
        if j%4==0:
            g.box(p.red,(7.36,0,-.463),(.24,.207,.218))
            g.box(p.candle,(8.013,0,-.52),(.53,.062,.056))
            g.disk(p.brass,.061,-.09,.09,.028,9,.006,pos(7.336,0,-.58))
    arches=Instances('Weight above',g,11)
    jj=np.arange(11)
    arches.set(arr(11,0,-16.1+5.32*jj,3.83),arr(11,pi/2,0,0))
    # Carved suspension cables and the bright thread running through them.
    g=Geo()
    for j in range(143):
        s=rng.choice([-1.,1.]);x0=s*rng.uniform(.067,4.23)
        amp=rng.uniform(.86,2.15)
        base=-2.51+rng.random()*1.27
        g.tube(p.silk if j%11 else p.candle,[(x0+.64*sin(y*.17),y,base+amp*sin(y*.291+j*.78)) for y in np.linspace(-33,54,126)],rng.uniform(.007,.048),5)
    for j in range(53):
        s=rng.choice([-1.,1.])
        y0=rng.uniform(-18.,36.)
        x0=rng.uniform(4.48,9.25);z0=rng.uniform(9.37,12.)
        g.tube(p.silk if j%4 else p.brass,[(s*x0*v,y0+sin(v*3.271),z0+2.4*v*v) for v in np.linspace(-1,1,43)],rng.uniform(.019,.042),4)
    g.build('Overhead wires')
    box('Lower void',p.coal,(0,0,-16.4),(400,300,.21))
    g=Geo()
    g.disk(p.husk,20.,.48,.54,.2,80,.02)
    for j in range(52):
        r=.46+.215*j
        g.hoop(p.gold if j%4 else p.husk,r,0.,.129 if j%4 else .28,74,6)
        if j%6==1:g.hoop(p.candle,r,-.181,.046,74,5)
    for j in range(56):
        g.box(p.brass,(7.,0,.192),(9.41,.159,.697),rot(j*TAU/56))
    wall=g.build('Beyond the last arch',(0,42.,4.101));wall.rotation_euler.x=-pi/2
    # Gold half-shadows across cold illumination.
    lamp=area('Travel with it',(0,0,2.4),(0,0,0),'FFDDAE',667,6.9,1.9)
    red=point((0,0,3),'FF450D',64,.31)
    area('Transverse',(-5.,11.,7.),(4,21,-1),'73C8FF',4720,2.9,11.)
    area('Removed roof',(6.41,29.,12.),(-3.6,17.,0.),'BDE3FF',4413,5.1,5.)
    area('Over the left shoulder',(-3.,-9.,8.1),(1,-5.,3.7),'FF7E37',928,2.,8.05)
    sun((9.,17.,8.5),'FFF1D8',1.78,2.1)
    area('End of sight',(.62,41.,8.01),(0,10.5,2.11),'FFCF8B',6420,8.9,6.8)
    fog=mist('5A6E9B',4.2,48.,.91,power=.261)
    g=Geo()
    g.hoop(p.silk,1.0,0,.019,42,5,rot(pi/2,'X'))
    g.hoop(p.jade,1.048,0,.031,42,5,rot(pi/2,'X'))
    g.hoop(p.candle,.916,0,.009,42,4,rot(pi/2,'X'))
    track=Instances('Path of the pulse',g,40)
    sect=np.arange(40)
    track.set(arr(40,0,-19.8+sect*1.58,-.98),scl=arr(40,1.094,1,1.621))
    # Fog in low-intensity indirect light, cut by bright diagonal sun slits.
    m,tt,o=shade('Dust in suspension')
    sc=node(tt,'ShaderNodeVolumeScatter')
    sc.inputs['Color'].default_value=rgba('C7E3FF')
    sc.inputs['Density'].default_value=.01091
    sc.inputs['Anisotropy'].default_value=.41
    link(tt,sc,0,o,'Volume')
    box('Through the air',m,(0,9.,4.3),(24.,71.,17.8))
    shafts=[]
    for slit_y in (-6.1,6.41,16.91,26.16):
        l=area('Bright opening',(4.,slit_y+4.84,9.14),(-2.,slit_y,1.),'CBDDFF',1823,.421,5.9,spread=36)
        shafts.append(l)
    p.embers=emission('Little remains','FFBD78',4.)
    dust=halo('Thrown sparks',p.embers,1.,36.,0.,5.,-2.51,15,9404,(.0025,.0167))
    hero=seed(p).build('Evidence')
    def chase(t,u):
        s=smoother(-.79,7.94,t)
        shafts[-1].data.energy=1823*(1.-.963*smoother(5.63,6.97,t))
        y0=-14.+39.61*s
        z0=1.286+1.818*s+.58*sin(t*2.02)
        x0=(.692+.213*u)*sin(t*2.314)
        d0=y-y0+.641*np.abs(x)+.416*np.sin(x*.83)
        # Wake travelling in both directions. The long tips strike brass rails.
        open0=bend((3.0-d0)/4.)*(1-bend((-d0-1.7)/4.3))
        after=np.maximum(0,-d0-.77)
        nod=np.sin(after*4.4)*np.exp(-after*.63)
        ang=np.sign(x)*(.222+1.22*open0+.24*nod)
        lift=.325+2.19*open0+.291*nod+.484*np.cos(y*.612+t*.744)
        floor.set(arr(n,x,y,z+lift-1.239),arr(n,.078*np.sin(y+t),ang,.045*np.sin(x)),arr(n,.85,.989,a))
        ceiling.set(arr(n,x,y,13.911-z-lift),arr(n,pi,-ang,.036*np.sin(x)),arr(n,.831,.99,a))
        beat=.11*np.exp(-.57*d0*d0)+.0024
        light.set(arr(n,x+.64*np.sign(x),y,z+lift-.42),scl=beat)
        lamp.location=(x0,y0+.42,z0+.58);lamp.data.energy=358+50*sin(4*t)
        hero.location=(x0,y0,z0);hero.rotation_euler=(.168*cos(t*3.3),.073*t,-.54+t*1.83)
        hero.scale=(.242+.131*sin(pi*u)+.023*sin(5*t),)*3
        red.location=(x0,y0-.034,z0+.17);red.data.energy=27.1+8.*sin(5.17*t)
        dust(t,.23,.286)
        high=sin(pi*u)**1.47
        eye=V((x0-(.88+.959*u)*sin(5.64*u),y0-2.713-6.21*high-.798*smoother(5.974,7.,t),z0+1.03+3.69*high-.602*u+1.286*exp(-((t-1.56)/.664)**2)))
        aim=hero.location+V((0,2.07*high,.805*high))
        shoot(eye,aim,31.+12.8*cos(TAU*u)-3.9*high,.98,focus=hero.location,roll=-12.22+36.3*sin(u*6.28)+24.87*u,stretch=1.26)
    return chase

