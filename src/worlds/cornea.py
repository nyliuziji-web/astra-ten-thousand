"""No human eye. A free-swimming, mineral photoreceptor and its colony."""
from stage import *
from worlds.abbey import seed,lightboxes

def deep():
    p=lightboxes()
    p.ink=metal('Sepia','2D2831',.43,.203,.35,'04020F',.001,21)
    p.pearl=metal('Folded nacre','FCE7CA',.29,.27,.55,[(.22,'584E71'),(.38,'A27B94'),(.5,'E6CBB7'),(.634,'E3ECDB'),(.8,'EECAA8')],.0027,11,aniso=.56)
    p.white=metal('Flooded ivory','FFF1D9',.14,.225,.52,'927C93',.0013,7.1,('FFC690',.043))
    p.phosphor=emission('Pale anemones','94EDFF',3.41)
    p.dawn=emission('Bioluminant','FFE2BE',4.96)
    p.spot=metal('Mottled vitreous','EAE0E5',.991,.2,.02,'636878',.0017,7)
    p.velvet=metal('Dusk','473955',.15,.36,.14,'181132',.001,5)
    p.iris=metal('Boreal fire','6FAAA6',.7,.259,.38,[(.11,'230F39'),(.34,'171E46'),(.427,'303962'),(.489,'137479'),(.56,'65E4CF'),(.66,'F4B66C'),(.79,'FCEEB6')],.0016,6.2,aniso=.48)
    p.wine=metal('Coagulation','A43441',.38,.28,.47,'2A163C',.0021,16)
    p.droplet=water('Mucus','F1F1FF',ior=1.137,rough=.037)
    p.quartz=metal('Opal foil','AFEBDD',.33,.206,.43,'6D6AAF',.00136,12.,('4268A9',.017),aniso=.38)
    p.bell=metal('Medusa','B688B1',.42,.236,.441,'2E2A4A',.00142,16.,('A85EAB',.053))
    return p
def watercolumn(p,seed_n=80,floor=-10.,mult=1.):
    w=sky('1F2447','334375','050811',.134)
    m,t,out=shade('Clouds in the water')
    a=node(t,'ShaderNodeTexCoord').outputs['Generated']
    va=node(t,'ShaderNodeVectorMath',operation='MULTIPLY');assign(t,va,0,a);assign(t,va,1,(.57,2.7,1.2))
    n=noise(t,4.1,.47,8,.595,va.outputs[0])
    col=ramp(t,n,[(.18,'03071A'),(.346,'0C132F'),(.461,'121535'),(.525,'2B2850'),(.598,'16445B'),(.716,'46A1A6'),(.88,'BA92BF')])
    q=node(t,'ShaderNodeEmission');q.inputs[1].default_value=.56*mult
    link(t,col.node,0,q,0);link(t,q,0,out,0)
    m.cycles.emission_sampling='NONE'
    if seed_n in (419,211,245):
        ball('An endless night',m,(0,0,0),42.,72,37).rotation_euler=(.29,.05,.742)
    else:
        box('The undersurface',m,(0,0,floor),(89,88,.02)).rotation_euler[2]=.742
    # Background eddies set at different distances.
    rng=np.random.default_rng(seed_n)
    g=Geo()
    for j in range(9):
        pts=[]
        for k in range(46):
            u=k/45;ang=j*.07+u*2.21
            pts.append(polar(ang,1.+.006*j+.036*sin(j*.8+u*5.1),.062*j+.84*sin(2*u)))
        g.tube(p.quartz if j%4 else p.white,pts,.0028,3)
    count=72
    vort=Instances('Floating traces',g,count)
    vort.set(arr(count,rng.uniform(-11.,11.,count),rng.uniform(-10.,10.,count),rng.uniform(floor+.5,floor*.34,count)),
             rng.random((count,3))*TAU,rng.uniform(.46,2.94,count))
    high=area('Ice window',(-3.4,1.56,3.4),(0,0,.05),'B2E4FF',170*mult,3.41,1.16)
    edge=area('Lost sunlight',(3.27,-.944,1.16),(0,0,.04),'FFBB79',121*mult,3.27,.86)
    blue=area('Shallow sea',(-.79,2.41,-1.21),(0,0,0),'83F4FD',280*mult,2.68,.6)
    pink=area('Oldest layer',(-2.1,-2.615,.351),(0,0,-.06),'D383EB',71*mult,2.1,.19)
    area('Submerged moon',(2.,-.36,-3.),(0,.14,0),'F99962',105*mult,2.74,.93)
    dust=halo('Sea snow',p.phosphor,.26,9.4,0,0,-5.,8.5,3486,(.00038,.00527),seed=seed_n)
    return q,dust
def spur(p,short=False):
    # The windward face is lacquered in bands. Gold pores are open to the other side.
    g=Geo()
    mat=p.iris if short else p.pearl
    def f(t,s):
        r=t*(.468 if short else 1.083)
        w=(.044+.052*sin(t*pi))*(1-.91*t**4)
        u=.074*t+.128*t*t
        return V((r,u+w*s,.207*t-.332*t*t+.166*t**4+.019*(s*s)*sin(t*pi)))
    n=23;m=7
    g.grid(mat,n,m,lambda i,j:f(i/(n-1),-1+2*j/(m-1)))
    g.grid(p.velvet,n,m,lambda i,j:f(i/(n-1),-1+2*j/(m-1))+V((0.,0.,-.015)),flip=True)
    for s in [-1,1]:
        g.tube(p.silk,[f(t,s) for t in np.linspace(0,1,n)],.0072,5)
        for j in range(9):
            t=j/13+.08
            g.tube(p.brass if j%4 else p.wine,[f(t+.147*v,s*(.09+.79*v)) for v in np.linspace(0,1,7)],np.linspace(.006,.002,7),4)
            g.ball(p.ink if j%3 else p.red,f(t+.126,s*.63),(.012,.019,.004),10,5)
    g.tube(p.gold,[f(t,0) for t in np.linspace(0,1,n)],np.linspace(.01,.006,n),6)
    g.ball(p.phosphor,f(1.,0),.015,11,7)
    g.disk(p.silk,.044,-.063,.063,.013,12,.005,rot(pi/2,'X'))
    return g
def corolla(p,low=False):
    g=Geo()
    nn=90 if not low else 18
    g.lathe(p.velvet,[(.074,-.416),(.373,-.381),(.682,-.258),(.873,-.137),(.849,-.026),(.772,.019),(.587,.053),(.291,.074),(.124,.066)],nn)
    g.hoop(p.silk,.831,-.042,.024,nn,5)
    g.hoop(p.pearl,.784,.02,.047,nn,5)
    g.hoop(p.silk,.742,.059,.019,nn,5)
    g.hoop(p.ink,.627,.072,.055,nn,6)
    g.hoop(p.iris,.535,.11,.089,nn,6)
    if low:
        g.disk(p.ink,.498,.068,.113,.123,nn)
        g.ball(p.ruby,(0,0,.143),(.162,.162,.175),14,7)
        g.hoop(p.silk,.176,.112,.019,nn,5)
        return g
    for j in range(63):
        a=TAU*j/63
        g.M=rot(a)
        g.box(p.brass,(.687,0,.082),(.107,.019,.024))
        g.ball(p.pearl,(.768,0,.038),(.058,.037,.04),10,5)
        g.ball(p.dawn if j%6==0 else p.iris,(.754,0,.074),.012,8,5)
        g.tube(p.wine,[(.48,0,-.297),(.661,.073,-.245),(.861,.086,-.122),(.953,.017,-.07)],.012,5)
        if j%3==0:
            g.ball(p.silk,(.838,0,-.046),.038,10,6)
            g.tube(p.silk,[V((.654+.21*t,sin(t*pi)*.037,.11-.047*t)) for t in np.linspace(0,1,9)],.006,5)
    g.M=Matrix.Identity(4)
    g.ball(p.ink,(0,0,-.036),(.565,.565,.236),84,32)
    return g
def ray(p,n=29):
    # A bowed needle in the radial array, flanked by two striated fibres.
    g=Geo()
    def fn(t,v):
        w=.011+.023*sin(pi*t)
        return V((.27+t*.415,.114*t**1.82+v*w,.183-.112*t*t+.026*sin(pi*t)+.007*v*v))
    g.grid(p.iris,n,5,lambda i,j:fn(i/(n-1),j*.5-1))
    for sign,m in [(-.89,p.brass),(.83,p.silk)]:
        g.tube(m,[fn(t,sign) for t in np.linspace(0,1,n)],.0043,4)
    g.tube(p.quartz,[fn(t,.066) for t in np.linspace(0,1,n)],.0094,5)
    g.ball(p.gold,fn(.114,0),(.019,.013,.02),9,6)
    g.ball(p.phosphor,fn(.684,0),.0051,9,4)
    return g
def hair(p):
    g=Geo()
    def f(t):
        return V((.875*t,.013*sin(pi*t*6)*t+.18*t**2,.49*t**2-.31*t**5+.03*sin(t*8.52)))
    g.tube(p.pearl,[f(t) for t in np.linspace(0,1,30)],np.linspace(.013,.003,30),5)
    g.ball(p.dawn,f(.97),(.023,.012,.013),9,6)
    for i in range(7):
        start=.29+.084*i
        g.tube(p.silk,[f(start+u*.102)+V((.138*u,.053*u,.058*sin(pi*u))) for u in np.linspace(0,1,8)],np.linspace(.005,.001,8),4)
    return g
class Organ:
    def __init__(self,p,seed_n=76,small=False):
        self.p=p
        self.r=parent('Ectoderm')
        g=corolla(p)
        self.ring=g.build('Clear body',par=self.r)
        self.ruby=seed(p).build('An inherited point',par=self.r)
        self.ruby.scale=(.177,)*3;self.ruby.location=(0,0,.181)
        self.ruby.rotation_euler.x=1.08
        self.rad=Instances('Iris fibres',ray(p),94,self.r)
        self.brows=Instances('Lanterns',spur(p),33,self.r)
        self.fringe=Instances('Cilia',hair(p),137,self.r)
        self.spurs=Instances('Lids',spur(p,True),26,self.r)
        g=Geo()
        mat=p.droplet
        surface=[]
        for u in np.linspace(0,1,36):
            surface.append((max(.0001,.685*sin(u*pi*.5)),.126+.335*cos(u*pi*.5)))
        g.lathe(mat,[*[(x,z-.009) for x,z in surface],*surface[::-1]],96)
        self.cap=g.build('Cell window',par=self.r)
        g=Geo()
        g.hoop(p.silk,.312,.195,.013,86,6)
        g.hoop(p.silk,.293,.197,.006,87,6)
        for i in range(61):
            g.M=rot(i*TAU/61)
            g.box(p.dawn if i%5==0 else p.jade,(.286,0,.206),(.016,.013,.013))
        self.dial=g.build('Pupil',par=self.r)
        rng=np.random.default_rng(seed_n)
        self.lengths=rng.uniform(.461,1.387,137)
        self.gap=rng.random(137)
    def animate(self,t,bloom,blink=0.,phase=0.):
        n=94;a=np.arange(n)*TAU/n+.29*t+.11*sin(t*2.1)
        wave=np.sin(a*5.+2.*t)
        rad=.051-.075*bloom+.011*wave
        self.rad.set(arr(n,rad*np.cos(a),rad*np.sin(a),.012+.011*wave),
                     arr(n,.63*(1-bloom)+.14*wave,.029*wave,a),arr(n,1.016+.046*wave,.98,1.))
        self.dial.rotation_euler.z=-t*1.819
        self.dial.scale=(1.174-.23*bloom+.039*sin(5.3*t),)*2+(1.,)
        self.ruby.rotation_euler.y=.43*sin(t*1.93)+.18*phase
        self.ruby.rotation_euler.z=.23+.48*cos(t*2.349+phase)
        self.ruby.location=(.052*sin(t*1.136+phase),.029*cos(t*1.754+phase),.179)
        self.ring.rotation_euler.z=t*.15
        n=33;a=np.arange(n)*TAU/n+.051*t+phase
        wave=np.sin(a*5.-2.71*t);wag=np.sin(a*3.+1.93*t)
        extension=np.clip(bloom+.051*wave,0,1)
        b=-2.503+2.968*extension+.21*wave*extension+.097*wag
        r=.825
        self.brows.set(arr(n,r*np.cos(a),r*np.sin(a),-.032+.053*wag),
                       arr(n,-.21+.11*wag,b,a),arr(n,.831+.167*wave,1.,1.))
        n=137;a=np.arange(n)*TAU/n+.051*t+phase
        wave=np.sin(a*6.-t*3.1+self.gap*.52)
        b=-1.56+1.494*bloom+.423*wave+.342*self.gap
        r=.841+.083*bloom
        v=.001+(.11+.89*bloom)*self.lengths
        self.fringe.set(arr(n,r*np.cos(a),r*np.sin(a),-.115+.176*wave),
                        arr(n,-.43+.625*np.sin(a*4+t*2.3),b,a+.185*wave),v)
        n=26;a=np.arange(n)*TAU/n-.144*t
        move=1.-max(1.-bloom,blink)
        b=-2.496+3.102*move+.157*np.sin(3*a+2.41*t)*move
        offset=.492+.217*move
        self.spurs.set(arr(n,offset*np.cos(a),offset*np.sin(a),.434-.341*move),
                       arr(n,.623-.232*move,b,a),arr(n,1.21-.04*move,.63+.44*move,1.0))

def stamp(g,src,T):
    k=len(g.v)
    g.v.extend(tuple(T@V(v)) for v in src.v)
    g.f.extend(tuple(i+k for i in f) for f in src.f)
    remap=[g.mat(m) for m in src.m]
    g.ids.extend(remap[j] for j in src.ids)
    g.sm.extend(src.sm)
def fossil(p):
    """Cast from the high-detail study. Instances all share one cut shell."""
    base=corolla(p)
    stamp(base,seed(p,0),pos(0,0,.184)@rot(1.26,'X')@sca(.174))
    spine=ray(p,10)
    for j in range(77):
        a=j*TAU/77.
        stamp(base,spine,rot(a)@pos(-.014,0,.031)@rot(.127*sin(a*5),'X'))
    vanes=Geo()
    needle=hair(p);plume=spur(p);veil=spur(p,True)
    for j in range(30):
        a=TAU*j/30
        stamp(vanes,plume,rot(a)@pos(.812,0,-.024)@rot(.43+.194*sin(a*5),'Y')@rot(-.21,'X')@sca(.87+.151*cos(j*4.71),1.03,1))
        stamp(vanes,veil,rot(a+.091)@pos(.705,0,.037)@rot(.61+.157*sin(3*a),'Y')@rot(.331,'X'))
        for k in range(2):
            stamp(vanes,needle,rot(a+.117*k)@pos(.867,0,-.03)@rot(.49*sin(a*6+.32*k),'Y')@sca(.93+.32*sin(a*3+j+4.2*k)))
    return base,vanes

