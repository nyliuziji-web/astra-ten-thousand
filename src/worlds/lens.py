"""The observatory without a ground. Everything that moves is also glass."""
from stage import *
from worlds.abbey import seed
from filaments import Strands
from worlds.choir import figure,xy,headon
from choir_score import angle,trace,RAD

def spectrum():
    p=palette()
    p.frame=metal('Palladium','C8DDF8',.94,.121,.28,'6B7478',.00013,48.)
    p.rim=metal('Graphite and salt','243244',.67,.269,.22,'030911',.0018,18.)
    p.ink=metal('Enamel and glass','081425',.42,.187,.42)
    p.rose=metal('Chased rose gold','FFB479',.9,.195,.31,'77482C',.0006,25.,aniso=.45)
    p.ether=water('Melted quartz','DDF7FC',1.51,.009)
    p.violet=water('Violet glass','ACD8FC',1.38,.017)
    p.aura=emission('Point of the focus','FFDF9C',6.6)
    p.red=emission('The long wave','FF1B00',4.7)
    p.lap=emission('The short wave','009EFF',7.)
    p.glass=metal('Sapphire-fluoride coating','AEF2FF',0,.027,.12,ior=1.58,glass=.992)
    t=p.glass.node_tree
    ob=next(u for u in t.nodes if u.type=='BSDF_PRINCIPLED')
    if 'Thin Film Thickness' in ob.inputs:
        sep=node(t,'ShaderNodeLayerWeight');face=sep.outputs['Facing']
        m=mathnode(t,'MULTIPLY_ADD',face,1555.)
        m.node.inputs[2].default_value=312.
        assign(t,ob,'Thin Film Thickness',m)
        assign(t,ob,'Thin Film IOR',2.17)
    return p

def lens(g,p,r=1.,m=None,depth=.28,n=128,k=14):
    q=np.linspace(.0001,1,k)
    c=np.sqrt((1.78**2-q*q)/(1.78**2))-sqrt(1.-1./1.78**2)
    z=(depth*c/(1-sqrt(1.-1./1.78**2))+.027)*r
    prof=list(zip(r*q,-z))+list(zip(r*q[::-1],z[::-1]))
    g.lathe(m or p.glass,prof,n)
def bank(p,detail=1,m=None):
    g=Geo()
    n=128 if detail else 28
    lens(g,p,.912,m,.273,n,22 if detail else 5)
    g.disk(p.rim,1.015,-.078,.078,.896,n,.013)
    g.hoop(p.frame,.983,.069,.017,n,9 if detail else 4)
    g.hoop(p.rose,.944,-.061,.025,n,8 if detail else 4)
    if not detail:return g
    g.disk(p.rose,.922,.028,.098,.894,n,.006)
    g.disk(p.ink,.979,.059,.084,.913,n,.008)
    g.hoop(p.frame,.925,.082,.005,n,6)
    g.hoop(p.rose,1.014,.002,.01,n,6)
    g.hoop(p.frame,1.011,-.061,.007,n,6)
    # Radial ruling, divided like a navigator's sextant. Shutter tabs pivot on the edge.
    for i in range(360):
        a=TAU*i/360;g.M=rot(a)
        length=.026 if i%5 else (.044 if i%15 else .062)
        g.box(p.gold if i%15 else p.tin,(.989-length*.5,0,.086),(length,.004,.0029))
        if not i%3:g.box(p.ink,(1.013,0,.031),(.01,.012,.035))
        if not i%15:
            g.ball(p.rose,(1.014,0,-.023),.021,10,6)
            g.ball(p.aura,(.908,0,.094),.0064,8,5)
        if not i%60:
            g.box(p.rim,(1.028,0,0.),(.108,.079,.115))
            g.disk(p.rose,.04,-.067,.067,.021,16,.005,pos(1.052,0.,0))
            g.ball(p.ruby,(1.052,0,.005),(.029,.029,.057),14,7)
    g.M=Matrix.Identity(4)
    return g

def gyre(p,r=1.1,marks=180):
    g=Geo()
    g.disk(p.frame,r,-.013,.013,r-.019,168,.0031)
    g.hoop(p.rose,r,.0,.0028,168,5)
    g.hoop(p.rim,r-.043,0,.0032,168,6)
    for i in range(marks):
        a=i*TAU/marks;g.M=rot(a)
        g.box(p.ink,(r-.007,0,.012),(.01,.0033,.0033))
        if not i%9:g.box(p.rose,(r-.04,0,0.),(.064,.0062,.0062))
        if not i%45:
            g.disk(p.gold,.056,-.026,.026,.022,24,.005,pos(r-.043,0,0))
            g.ball(p.ether,(r-.043,0,0),.033,14,8)
    return g
def scarp(p):
    # Lean towers of ice below the moving lenses.
    g=Geo();n=7
    for i in range(n):
        g.M=rot(i*2.4)@pos(sqrt(i/n)*.47,0,-.02*i)@rot(.021*i,'Y')
        r=(1.-i/n)*.41+.08
        g.lathe(p.frost,[(.65*r,-1.),(.83*r,-.51),(r,-.19),(1.01*r,-.079),(.68*r,-.04),(.13*r,.024),(.005*r,.045)],6,sm=False)
        if i>0:g.lathe(p.snow,[(r,-.08),(.71*r,-.03),(.07*r,.037)],6,sm=False)
    return g

def terrain(p,z=-3.):
    p.frost=metal('Phototropic mineral','6180A7',.31,.47,.1,'141D3A',.006,1.26)
    p.snow=metal('Ice cap','F4F5FC',.17,.28,.2,'B7C4D7',.004,6.)
    r=np.random.default_rng(831)
    n=2230;a=r.random(n)*TAU;d=7.8+68*r.random(n)**1.72
    x=d*np.cos(a);y=d*np.sin(a)
    h=z+.041*d+.023*d*np.cos(7*a+.17*d)+.066*d*r.random(n)-.137*d*r.random(n)**1.8
    height=r.uniform(3.,9.,n)
    ridge=Instances('Prismatic range',scarp(p),n)
    h+=.45*np.sin(d*.57+5*a)
    ridge.set(arr(n,x,y,h),arr(n,r.normal(0,.04,n),r.normal(.03,.04,n),a),arr(n,d*.043,d*.047,height))

def fleet(p):
    g=bank(p,0,p.violet);rng=np.random.default_rng(96)
    n=415
    az=rng.random(n)*TAU;d=rng.uniform(11,58,n);h=rng.uniform(-.62,.54,n)*d
    x=np.cos(az)*d;y=np.sin(az)*d
    sz=rng.uniform(.081,.74,n)**1.6
    # Clear a space in the middle distance.
    sz*=.32+.68*bend((np.hypot(x,h)/d-.14)/.15)
    cloud=Instances('The distant district',g,n)
    def draw(t):
        cloud.set(arr(n,x,y,h+.24*np.sin(x+.4*t)),arr(n,1.57+.82*np.sin(.6*h-t*.66),.28*np.cos(x*.7+.4*t),az+1.3+.81*np.sin(x*.32+t*.38)),sz)
    return draw

def daylight(p):
    bg,mp=skydome(ROOT/'assets/alpine.exr',.472,az=-2.77)
    sun((-.43,.78,1.),'FFF2D8',4.15,2.)
    area('Twenty feet of frost',(-3.,-1.,4.),(0,0,0),'FFFFFF',240,7,.23)
    area('Knife',(.32,3.,-.7),(0,0,0),'FFDCA5',190,1.2,.07)
    area('Sidelong blue',(4.,-3.,.5),(0,0,0),'86CBFF',130,4.,.38)
    from worlds.alps import ridged
    ridged(p)
    mist('8BB7E7',9.4,56.,.429,power=.71)
    return bg,mp

def suntrack(p,par):
    # The family lives on the same two-rotation curve as the pen in the machine.
    n=375
    lenslets=Instances('Ground crystal',bank(p,0,p.glass),n,par)
    n2=1536
    g=Geo();g.ball(p.rose,(0,0,0),1.,8,4)
    satellites=Instances('Turning screws',g,n2,par)
    sockets=Strands('Hollow spine',p.rim,3,n2+1,7,par)
    fingers=Strands('Seams in the glass',p.frame,4,n2+1,5,par)
    needle=Strands('A reflected beam',p.aura,1,261,7,par)
    ruby=seed(p).build('Carrier',par=par)
    lit=point((0,0,0),'FF541D',.71,.09,par)
    dt=np.arange(n2+1)/n2*TAU
    d=figure(dt)
    phase=dt*5
    size=.015+.0046*np.cos(phase)
    tangent=-(np.exp(1j*dt)-4*RAD*np.exp(-4j*dt))
    normal=1j*tangent/np.abs(tangent)
    thin=np.arange(n)*TAU/n
    axes=figure(thin)
    turn=np.angle(-(np.exp(1j*thin)-4*RAD*np.exp(-4j*thin)))
    width=.031+.009*np.sin(thin*2.5)**2
    def move(t):
        a=angle(t,'lens')
        braid=.066*np.sin(phase)
        swell=.039*np.cos(9*dt-5*a)
        p0=xy(d,braid+swell)
        nid=xy(normal*(size*2.75),0)
        sockets.set(np.array([p0,p0+nid,p0-nid]),size*.914)
        b=16*dt-3*a
        q=xy(.074*np.cos(b)*normal,.074*np.sin(b))
        s=xy(.074*np.sin(b)*normal,-.074*np.cos(b))
        fingers.set(np.array([p0+q,p0-q,p0+s,p0-s]),.003)
        satellites.set((p0+q)[:-1],scl=.005+.003*np.cos(phase[:-1]))
        tilt=1.15*np.sin(10*thin-5*a)
        lenslets.set(xy(axes,.066*np.sin(5*thin)+.039*np.cos(9*thin-5*a)+.018),
                     arr(n,tilt,.17*np.cos(thin*3+a),turn),width)
        sta=np.linspace(a-1.26,a,261)
        trail=xy(figure(sta),.066*np.sin(5*sta)+.039*np.cos(9*sta-5*a)+.092)
        needle.set(trail[None],.022*np.linspace(.002,1,261)**.78)
        lit.location=trail[-1]+np.array([0,0,.057])
        ruby.location=trail[-1];ruby.scale=(.102,)*3
        ruby.rotation_euler=(.89,.22*sin(a),a)
    return move

def caul(body):
    # The last light in the plain and the first light around the glass
    # are the same warm source. See the bead emerge through its limb.
    m,t,out=shade('Surface of the vanishing sun')
    m.cycles.emission_sampling='NONE'
    g=node(t,'ShaderNodeNewGeometry')
    d=node(t,'ShaderNodeVectorMath',operation='DOT_PRODUCT')
    link(t,g,'Normal',d,0);link(t,g,'Incoming',d,1)
    limb=mathnode(t,'SUBTRACT',1.,d.outputs[1])
    limb=mathnode(t,'MAXIMUM',0.,limb)
    band=mathnode(t,'POWER',limb,2.03)
    w=mathnode(t,'MINIMUM',1.,mathnode(t,'MULTIPLY',3.47,d.outputs[1]))
    band=mathnode(t,'MULTIPLY',band,w)
    r=mathnode(t,'MULTIPLY',band,1.)
    core=mathnode(t,'ADD',r,0.)
    warm=node(t,'ShaderNodeEmission')
    warm.inputs[0].default_value=(1.,.60351,.22696,1.)
    assign(t,warm,1,core)
    clear=node(t,'ShaderNodeBsdfTransparent')
    ray=node(t,'ShaderNodeBsdfTransparent')
    add=node(t,'ShaderNodeAddShader')
    link(t,warm,0,add,0);link(t,ray,0,add,1)
    mx=node(t,'ShaderNodeMixShader')
    link(t,g,'Backfacing',mx,0);link(t,add,0,mx,1);link(t,clear,0,mx,2)
    link(t,mx,0,out,0)
    old=body.data.materials[0]
    def use(time):
        if time*FPS>=10.55:
            body.data.materials[0]=old
            return
        body.data.materials[0]=m
        f=time*FPS
        body.scale=(.363*exp(-.156*f)+.080,)*3
        x=smoother(0.,10.6/24.,time)
        r.node.inputs[1].default_value=4.89*max(0.,sin(x*pi))**.74
        core.node.inputs[1].default_value=5.*(1.-x)**2.22
        ray.inputs[0].default_value=(x**.76,)*3+(1.,)
    return use

def theatre(p):
    # Thick flint doublets. Pairs of frames turn at right angles to one another.
    root=parent('A wandering optical bench')
    n=33
    tpl=bank(p).build('Observer 0',par=root)
    hold=gyre(p,1.19).build('Seconds 0',par=root)
    small=gyre(p,1.11,90).build('Minutes 0',par=root)
    far=bank(p,0,p.ether).build('Collimator 0',par=root)
    offsets=(np.arange(n)-2)*1.069
    def spine(y,s):
        return np.stack(np.broadcast_arrays(1.84*np.sin(.412*y+.37*s),y,.815*np.cos(y*.642-.357*s)+.37*np.sin(y*.32+s*.6)),axis=-1)
    m=[]
    for j,d in enumerate(offsets):
        rotator=parent('Focus unit',root)
        frame=[]
        for q in [tpl,hold,small,far]:
            unit=copy(q,par=rotator) if j else q;unit.parent=rotator;frame.append(unit)
        m.append((rotator,*frame))
    # Point of light turns into a red lens bead when the camera leaves it.
    ruby=seed(p).build('Pinned sun')
    orbit=ball('Sunglint',p.aura,(0,0,0),1,72,40)
    pulse=caul(orbit)
    light=point((0,0,0),'FF7721',4,.14)
    paths=np.linspace(-3.99,34.,1042)
    cable=Strands('Nerves of a telescope',p.frame,8,len(paths),5)
    groups=[Strands('Chromatic aberration',q,2,len(paths),5) for q in (p.red,p.sun,p.aura,p.lap)]
    def aim(t):
        # The reference axis traces an undulating line through the suspension.
        a=angle(t,'lens')
        xyz=spine(offsets,t)
        for j,(rotator,unit,ring,ring2,coll) in enumerate(m):
            y=offsets[j];u=TAU*j/n
            rotator.location=xyz[j]
            rotator.rotation_euler=(pi*.5+.17*cos(.51*y-a),.11*sin(.32*y+a),-.47*cos(.412*y+t*.37))
            w=.88+.22*cos(y+.6*a)
            rotator.scale=(w,)*3
            phase=y*.46-.94*a
            unit.rotation_euler=(1.4*sin(phase),.31*cos(phase),-.28*a)
            ring.rotation_euler=(.07*sin(.3*a),.69*sin(phase+.6),a+.28*y)
            ring2.rotation_euler=(1.4*sin(phase),.38*cos(phase),-.79*a-.14*y)
            coll.location=(0,0,-.46)
            coll.scale=(.53,.53,.46);coll.rotation_euler=(.3*cos(phase),.4*sin(phase),0)
        x=spine(paths,t)
        # Glass spiders and long rigging pass the camera very close to the edge.
        z=paths[None,:]*.27+a*.26+np.arange(8)[:,None]*pi*.25
        cable.set(x+xy(1.39*np.exp(1j*z))[:,:,[0,2,1]],.0031,(.71,0,1))
        ang=paths[None,:]*TAU*.19-a*.62+np.arange(2)[:,None]*pi
        width=.29+.213*np.cos(paths*TAU/1.069)
        for j,stroke in enumerate(groups):
            w=width*(1+.22*j)
            q=xy(w*np.exp(1j*(ang+.063*j)))[:,:,[0,2,1]]
            stroke.set(x+q,.00389 if j!=2 else .0061,(.17,.03,1.))
        btime=smoother(0.,8.01,t)
        depth=-3.12+18.6*btime
        loc=spine(depth,t)+np.array([.21*cos(t*1.3),0,.19*sin(t*1.3)])
        ruby.location=loc;ruby.rotation_euler=(0,.34*sin(a),a)
        ruby.scale=(.142,)*3
        r=smooth(-.021,.64,t)
        orbit.location=loc
        orbit.scale=(mix(.70,.001,r),)*3
        pulse(t)
        light.location=loc+np.array([.13,-.26,.22])
        light.data.energy=.72+12.4*(1-r)
        # Arc round and fly past the moving line of lenses.
        orbit_t=smooth(.0,4.7,t)
        away=smoother(1.84,6.11,t)
        eye=loc+np.array([.09+4.75*orbit_t+1.8*sin(pi*away),-.86-2.28*smooth(.4,2.32,t)+3.95*away,.035+.96*sin(.87*t)-.75*away])
        aimpos=loc*(1-.46*away)+spine(depth+2.4,t)*(.46*away)
        aimpos[2]+=.13*away
        gather=smoother(5.34,7.77,t)
        aimpos=aimpos*(1.-gather)+loc*gather
        eye=eye*(1.-gather)+(loc+np.array([2.55,-.12,.85]))*gather
        ruby.scale=(.142+gather*.049,)*3
        shoot(eye,aimpos,49.5-21.*orbit_t+11.2*gather,.281+.08*away,loc,roll=-21.*sin(t*.89)+13.*away-14.*gather,stretch=1.18)
    return aim

def build(k):
    p=spectrum()
    bg,mp=daylight(p)
    field=fleet(p)
    mote=halo('Limestone in the wind',p.aura,1,15,0,6,-3,9,489,(.0006,.004))
    if k=='C05':
        mp.inputs['Rotation'].default_value[2]=-1.115
        anchor=parent('The common topology');anchor.rotation_euler.x=pi/2
        movement=suntrack(p,anchor)
        frame=gyre(p,1.97).build('Declination',par=anchor)
        frame2=gyre(p,1.823).build('Elevation',par=anchor)
        def action(t):
            a=angle(t,'lens')
            movement(t)
            frame.rotation_euler=(.71*sin(a+.31),.43*sin(2*a),a)
            frame2.rotation_euler=(-.54*sin(a+.31),.09*cos(2*a),-.71*a)
            frame.location.z=-1.
            frame2.location.z=-.84
            headon(t,True)
    else:
        action=theatre(p)
    def draw(t,f,u):
        field(t);mote(f,.29,.19)
        action(t)
    return draw

