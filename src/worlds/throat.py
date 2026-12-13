"""The first sound touches a string, a key and a city."""
from stage import *
from worlds.abbey import *

class Cable:
    """A twisted instrument string, each hair carried through a travelling wave."""
    def __init__(self,p,par=None,n=16,l=12.,nr=360,seed_n=61,macro=False):
        rng=np.random.default_rng(seed_n)
        g=Geo();self.n=n
        self.wires=[];self.l=l
        for j in range(n):
            phase=rng.uniform(0,TAU)
            period=rng.uniform(3.7,12.93)
            r=rng.uniform(.014,.064)
            wire=rng.uniform(.0015,.0066)
            count=(4*(nr-1)+1 if macro and j==0 else nr)
            x=np.linspace(-l,l,count)
            odd=j%4
            major=np.full(count,.073 if j==0 else r)
            if j==1:major*=.179;wire=.008
            ang=x*period+phase if j else x*37.18
            co=arr(count,x,major*np.cos(ang),major*np.sin(ang))
            self.wires.extend(co)
            g.tube([p.hair,p.candle,p.silk,p.blue][(j if j in (0,1) else (0 if odd<2 else odd))],co,wire,(10 if j==0 else 8) if macro else 6)
        string=g.build('The breathing string',par=par)
        string['swept']=True
        self.me=string.data
        self.points=np.asarray(g.v)
        self.src=self.points[:,0]
    def pulse(self,x,t,q=.71):
        wave=self.src-x
        dz=.19*np.exp(-wave*wave*1.6)*np.sin(wave*5.4)
        trail=np.minimum(0,wave)
        dz+=np.exp(trail*.8)*np.sin(wave*6.21+1.84)*bend(-wave*2.8)*.062
        dy=np.cos(self.src*4+t*5.4)*.064*np.exp(-.82*wave*wave)
        dy+=.008*np.cos(2*self.src-t*2)
        place(self.me,self.points+arr(len(self.src),0,dy*q,dz*q))
    def bearing(self,left,right,signal):
        # A winding entering a ferrule has to share its displacement.
        # Leave the jaws free to ride a small fraction of the pulse.
        x=self.src
        v=np.empty(self.points.shape,'f')
        self.me.vertices.foreach_get('co',v.ravel())
        for piece in (left,right):
            d=np.abs(x-piece.location.x)
            c=(v[d<.102,1:]-self.points[d<.102,1:]).mean(axis=0)*.39
            piece.location.y=float(c[0])
            piece.location.z=float(c[1])
            fix=1.-bend((d-.267)/.181)
            v[:,1:]+=(self.points[:,1:]+c-v[:,1:])*fix[:,None]
        place(self.me,v)
        # The wave front carries one glint in the braid.
        dist=np.abs(x-signal)
        nearest=dist<.019
        weight=(.019-dist[nearest])**2
        centre=np.average(v[nearest,1:]-self.points[nearest,1:],axis=0,weights=weight)
        return V((signal,float(centre[0]),float(centre[1])))
def collar(p,w=1):
    g=Geo()
    g.M=rot(pi/2,'Y')
    g.lathe(p.husk,[(.092,-.26),(.168,-.205),(.175,-.12),(.134,-.07),(.134,.06),(.18,.133),(.158,.187),(.107,.263),(.087,.249),(.085,-.25),(.092,-.26)],40)
    for z,r in [(-.196,.169),(-.11,.168),(0.,.135),(.043,.135),(.139,.174),(.174,.166),(.221,.137)]:
        g.hoop(p.silk,r,z,.009,40,6)
    for i in range(12):
        trans=rot(i*pi/6)
        g.box(p.blue,(.142,0,0),(.018,.044,.182),trans)
        g.ball(p.candle if i%3==0 else p.brass,(.153,0,-.05),.013,10,6,trans)
    return g
def harp(p,central=False):
    # A jaw of brass curving around the small red sounder.
    g=Geo()
    for i in (-1,1):
        g.M=rot(i*.116,'Y')@rot(pi/2,'X')
        start=i*pi*.5-.741
        g.lathe(p.husk,[(.429,-.098),(.508,-.098),(.552,.016),(.492,.052),(.431,.031),(.429,-.098)],60,start=start,sweep=1.482)
        for z,r in [(.04,.45),(.05,.51),(-.096,.48)]:
            g.hoop(p.gold,r,z,.015,44,6,start=start,sweep=1.482)
        for j in range(17):
            a=start+.019+j*.0902
            g.box(p.gold if j%4==0 else p.silk,(.503,0,.053),(.096,.027,.03),rot(a))
            if j%4==0:g.ball(p.red,polar(a,.514,.088),.028,9,6)
    return g

def current(cable,p):
    # Add a different travelling highlight to each type of filament.
    # Read x from the actual bent mesh. Keep the other strings dark.
    taps=[]
    for i,m in enumerate(cable.me.materials):
        gain,jump,spread={p.candle:(11.,.022,1.9),p.hair:(2.84,-.018,2.14),
            p.silk:(1.83,-.044,1.68),p.blue:(.36,-.12,1.053)}[m]
        m=m.copy();m.name='Signal on '+m.name
        m.cycles.emission_sampling='NONE'
        cable.me.materials[i]=m
        t=m.node_tree
        out=next(j for j in t.nodes if j.type=='OUTPUT_MATERIAL')
        prior=out.inputs[0].links[0].from_socket
        sep=node(t,'ShaderNodeSeparateXYZ')
        link(t,node(t,'ShaderNodeNewGeometry'),'Position',sep,0)
        delay=node(t,'ShaderNodeMath',operation='SUBTRACT')
        link(t,sep,0,delay,0)
        value=mathnode(t,'ADD',.822,mathnode(t,'MULTIPLY',spread,delay.outputs[0]))
        light=node(t,'ShaderNodeEmission')
        assign(t,light,0,ramp(t,value,[(0.,'000000'),(.14,'380800'),(.46,'6F0900'),(.69,'EF3F02'),
                       (.818,'FFDA7C'),(.867,'FF960E'),(.936,'AC1900'),(1.,'000000')]))
        add=node(t,'ShaderNodeAddShader')
        assign(t,add,0,prior)
        link(t,light,0,add,1)
        link(t,add,0,out,0)
        taps.append((delay.inputs[1],light.inputs[1],gain,jump))
    def pass_by(x,power,ambient):
        for a,b,strength,offset in taps:
            a.default_value=x+offset
            b.default_value=strength*power
        # Preserve the steady light of the vein inside the cable.
        for m in cable.me.materials:
            if m.name.startswith('Signal on '+p.candle.name):emitpower(m,ambient)
    return pass_by

def question(p,echo=False):
    bg=sky('19303B','574136','0E090B',.011)
    cable=Cable(p,l=9.,nr=1281,macro=True)
    rig=parent('A pendulum')
    g=seed(p)
    core=g.build('The hearer',par=rig)
    core.scale=(.249,)*3
    rim=harp(p).build('Sonic comb',par=rig)
    c=collar(p)
    latch=c.build('First toggle',(-.861,0,.01))
    pin=copy(latch,(.723,0,0))
    # Finer, unplucked strings, half visible in the negative space.
    rng=np.random.default_rng(424)
    b=Geo()
    for j in range(79):
        z=.32*rng.normal();y=.64+rng.random()*3.61
        amp=.24*rng.random();phase=rng.random()*TAU
        b.tube(p.hair if j%4 else p.brass,[(x,y,z+amp*sin(x*.63+phase)+x*.12) for x in np.linspace(-9,9,51)],rng.uniform(.001,.015),4)
    b.build('Strings not played')
    m=halo('Sound dust',p.candle,.412,5,0,0,-1.2,2.4,1061,(.00052,.0041))
    lustre=point((0,-.17,.08),'FF5914',1,.032)
    warm=area('Soft rectangle',(-1.65,-1.5,2.21),(.1,0,0),'FFD88F',0,1.39,.128)
    cold=area('Two lines in the dark',(.5,2.,.97),(.263,0,0),'A4DFFF',0,2.77,.075)
    red=area('From below',(.19,-.53,-1.19),(-.33,0,0),'FF3A12',0,.705,.17)
    motes=Geo();motes.ball(p.alive,(0,0,0),1,9,4)
    n=183;fire=Instances('First displacement',motes,n)
    at=rng.uniform(-.025,.23,n);a=rng.random(n)*TAU;speed=rng.uniform(.22,1.52,n)
    xx=rng.normal(.03,.87,n);size=rng.uniform(.00052,.00533,n)
    spot=ball('Accent',p.sun,(0,0,0),.018,30,18)
    passage=current(cable,p)
    def call(t,u):
        vel=1.456+1.28*smooth(.29,3.58,t)
        hit=t-2.976
        x=hit*vel
        mote=smooth(1.36,2.1,t)*(1-smooth(3.52,5.52,t))
        q=smoother(1.17,2.94,t)
        alive=smoother(2.56,3.05,t)
        flash=exp(-hit*hit*64)
        cable.pulse(x,t,.73)
        aether=cable.bearing(latch,pin,x)
        passage(x,mote,.14*q+1.91*alive)
        m(t,.013,.049)
        crest=-.192*exp(-hit*hit*2.55)*sin(hit*12)
        rim.rotation_euler=(.23-.38*alive+.24*sin(2.1*hit),.074+.066*sin(2.2*t),1.14-.96*alive)
        core.rotation_euler=(.19*sin(t*1.7),-.23*alive,hit*2.53)
        rig.location=(0,.046*flash,crest*.77)
        latch.rotation_euler.x=.244+2.45*smoother(-.4,.12,hit)
        pin.rotation_euler.x=-2.71*smoother(.05,.62,hit)
        # The light travels faster than the remnants of the impact.
        spot.location=aether+V((0.,-.047,.011*cos(7*x)))
        lustre.location=aether+V((0.,-.127,.048))
        lustre.data.energy=(.81+2.54*flash)*mote
        warm.data.energy=31*q+72*flash
        cold.data.energy=32*q+24*flash
        red.data.energy=9*alive+5*flash
        bg.inputs[1].default_value=.024*q
        emitpower(p.candle,.14*q+1.91*alive);emitpower(p.sun,13*mote)
        emitpower(p.ruby,alive*(1.47+.29*cos(hit*6.84))+1.82*flash)
        age=hit-at;dist=.203+age*speed
        fire.set(arr(n,age*xx,-.1+dist*np.cos(a),dist*np.sin(a)-.18*age*age),
                 scl=.000001+size*bend(age/.047)*bend((1.94-age)/1.62))
        approach=smoother(1.07,3.01,t);away=smoother(3.041,5.43,t)
        pos_x=-1.179*(1-approach)+.038*away+.219*smoother(3.37,4.91,t)
        aim=V((pos_x,0,.05-.046*approach+crest*.37))
        e=aim+V((-.526+1.26*smoother(1.97,4.89,t),-1.74-.552*approach-3.68*away,.69-.81*approach+.74*away))
        shoot(e,aim,74-6*approach-18*away,.99+.52*approach,focus=V((pos_x,-.212*approach,.04+crest*.21)),
              roll=-13+17*approach+7.56*away,stretch=1.25)
    return call

def bell(p):
    g=Geo()
    g.disk(p.husk,.411,-1.571,-.062,.076,12,.015)
    g.disk(p.slate,.446,-.19,.031,.109,8,.013,rot(pi/8))
    for z in (-.89,-.43,-.19,.021):
        g.disk(p.brass,.438,z,z+.037,.381,36,.006)
    g.disk(p.gold,.39,.032,.087,.296,48,.007)
    g.disk(p.jade,.333,-.01,.218,.261,45,.008)
    g.disk(p.brass,.341,.143,.289,.278,48,.008)
    g.disk(p.black,.312,.235,.348,.188,48,.006)
    g.hoop(p.silk,.296,.343,.014,40,6)
    for j in range(21):
        g.M=rot(j*TAU/21)
        g.box(p.husk,(.319,0,.207),(.104,.035,.16))
        g.box(p.gold,(.354,0,.089),(.11,.019,.033))
        g.disk(p.brass,.025,-.67,-.12,.012,7,.003,pos(.39,0,0))
    g.M=Matrix.Identity(4)
    g.box(p.jade,(0,.942,.57),(.314,.31,1.84))
    for side in [-1,1]:
        x=side*.17
        g.box(p.silk,(x,.93,.486),(.034,.244,1.71))
        g.tube(p.brass,[(x,.93,1.401),(x,.67,1.257),(x,.501,.471),(x,.21,-1.021)],.033,6)
        g.disk(p.brass,.209,-.05,.05,.08,21,.011,pos(x*1.85,.919,1.398)@rot(pi/2,'Y'))
    return g
def keycap(p):
    g=Geo()
    g.disk(p.silk,.114,-.35,.579,.038,24,.006)
    g.disk(p.silk,.287,.452,.539,.07,36,.009)
    g.hoop(p.brass,.27,.531,.023,39,7)
    g.lathe(p.milk,[(.01,.511),(.31,.512),(.371,.53),(.374,.558),(.351,.586),(.225,.603),(.142,.642),(.012,.648)],48)
    g.hoop(p.silk,.298,.596,.006,40,5)
    g.hoop(p.gold,.159,.636,.008,45,4)
    g.disk(p.jade,.159,.627,.648,.109,40)
    g.ball(p.red,(0,0,.64),(.113,.113,.018),24,8)
    g.tube(p.tin,[polar(33.*t,.193,.061+.388*t) for t in np.linspace(0,1,97)],.012,5)
    for i in range(17):
        g.box(p.husk,(.272,0,.606),(.035,.006,.007),rot(i*TAU/17))
    return g

def hammer(p):
    g=Geo()
    g.disk(p.husk,.155,-.316,.316,.038,32,.012,rot(pi/2,'Y'))
    g.disk(p.silk,.083,-.443,.443,.03,32,.006,rot(pi/2,'Y'))
    for i in (-1,1):
        g.disk(p.tin,.143,-.039,.039,.013,10,.004,pos(i*.38,0,0)@rot(pi/2,'Y'))
        g.ball(p.red,(i*.423,0,0),(.023,.042,.042),16,8)
        g.tube(p.silk,[(i*.219,-.074,.034),(i*.19,-.32,.06),(i*.121,-.753,.082),(i*.116,-1.056,.073)],.023,7)
        g.tube(p.red,[(i*.227,-.109,-.006),(i*.23,-.267,-.018),(i*.119,-.654,-.022),(i*.093,-1.019,-.061)],.012,5)
    # A chisel carved down both edges, spine reinforced by a bright strip.
    g.lathe(p.brass,[(.11,.067),(.109,.225),(.067,.741),(.12,.998)],14,rot(pi/2,'X'))
    g.box(p.jade,(0,-.498,.084),(.104,.713,.053))
    for i in range(12):
        g.box(p.silk,(0,-.215-.046*i,.109),(.098,.011,.014))
    g.disk(p.silk,.19,-.091,.116,.026,36,.021,pos(0,-1.09,0))
    g.disk(p.jade,.174,.102,.147,.003,28,.013,pos(0,-1.09,0))
    g.disk(p.gold,.118,.146,.16,.093,24,.004,pos(0,-1.09,0))
    g.ball(p.ruby,(0,-1.09,.147),(.083,.083,.036),24,8)
    g.ball(p.milk,(0,-1.09,-.093),(.164,.164,.138),27,11)
    g.disk(p.silk,.193,-.077,-.038,.15,40,.006,pos(0,-1.09,0))
    return g
class Keyboard:
    def __init__(self,p,cols,rows,par=None):
        i,j=np.meshgrid(np.arange(*cols),np.arange(*rows))
        self.i=i.ravel();self.j=j.ravel()
        self.x=x=self.i*1.023+self.j*.113;self.y=y=self.j*2.11;self.z=z=self.j*.37
        self.n=n=len(x)
        self.body=Instances('Singing boxes',bell(p),n,par)
        self.body.set(arr(n,x,y,z))
        self.cap=Instances('Elastic keycaps',keycap(p),n,par)
        self.arm=Instances('Keys',hammer(p),n,par)
        g=Geo()
        g.hoop(p.candle,.336,0,.019,32,6)
        g.hoop(p.alive,.304,-.046,.013,32,4)
        self.heat=Instances('Transient',g,n,par)
        g=Geo()
        for j in range(16):
            a=j*2.4;s=.17+.15*cos(j*3)
            g.ball(p.sun if j%2 else p.alive,polar(a,.17+.311*s,.263+.32*sin(a*3.31)),.004+(.011 if j%3 else .014)*s,5,4)
        self.wake=Instances('Metallophonic sparks',g,n,par)
    def move(self,hits):
        x,y,z,n=self.x,self.y,self.z,self.n
        arrv=bend((hits+.472)/.47);recoil=bend((hits-.008)/.495)
        r=np.maximum(0,hits)
        a=-.683+1.179*arrv-1.02*recoil
        strike=np.sin(24.*r)*np.exp(-10.27*r)
        a+=strike*.088
        self.arm.set(arr(n,x,y+.919,z+1.398),arr(n,a,0,0))
        self.cap.set(arr(n,x,y,z-.094*strike))
        self.heat.set(arr(n,x,y,z+.36-.084*strike),scl=.000001+bend((hits+.026)/.054)*(1-bend((hits-.13)/.682)))
        amount=bend(hits/.21)*(1-bend((hits-.19)/.55))
        self.wake.set(arr(n,x,y,z+.664+1.53*r-2.28*r**2),arr(n,0,0,x*.31+r*1.7),np.maximum(.000001,amount))

def instrument(p):
    bg=sky('314563','7D4F39','1B1217',.105)
    mx,mul=mist('333041',2.37,14,.836,power=.53)
    board=Keyboard(p,(-7,28),(0,6))
    rail=Geo()
    for h in [1.399,-.379,-.721]:
        rail.disk(p.brass,.05,-9.,31.,.01,12,.012,pos(0,.918,h)@rot(pi/2,'Y'))
    for y in [-.426,-.618,1.327]:
        rail.disk(p.silk,.025,-8.,32,.005,8,.002,pos(0,y,.058)@rot(pi/2,'Y'))
    rail.box(p.slate,(8.24,.31,-1.37),(39.,2.352,.519))
    for i in range(6):rail.build('Rack',(.113*i,2.11*i,.37*i))
    # Rings of teeth at the back suggest deeper levels of the instrument.
    n=147
    pillars=Instances('Bass register',tower(p,True),n)
    rng=np.random.default_rng(898)
    pillars.set(arr(n,rng.uniform(-17,31,n),rng.uniform(12.,21.,n),rng.uniform(-3,2,n)),scl=rng.uniform(.56,1.55,n))
    warm=area('Tracking highlight',(-2,-2.,3.8),(0,0,.65),'FFDDB4',128,3.43,.47)
    cold=area('Returned through the teeth',(2,2.21,4.41),(0,.63,.74),'8CDDF9',151,2.87,.79)
    area('Copper row',(9.,5.,5.8),(6,3,1),'FF7826',460,7.,1.67)
    area('Very high edge',(12.,7.,8.),(6.,7.,0),'FDEBCE',1030,12.,1.)
    mote=halo('Ash on the key',p.candle,.59,11.,4,1.,.53,2.1,583,(.001,.0051))
    tracker=point((0,0,.51),'FF5E05',1,.094)
    gem=seed(p).build('An impulse')
    def play(t,u):
        from keystroke import position
        gx,gy,gz,radius=position(t)
        travel=board.i*.99+board.j*(.81+.071*np.sin(board.i*1.04+board.j))
        start=(np.sqrt(np.maximum(0,1.431**2+4*.239*travel))-1.431)/.478
        start[travel<-.01]=-12.
        hits=t-1.15-start
        board.move(hits)
        v=.79*smoother(-.29,2.39,t)+.21*u
        d=2.17+.713*u+4.89*smoother(1.49,6.61,t)
        pos=V((gx,0,.667))
        crest=gz-.688
        gem.location=V((gx,gy,gz))
        gem.scale=(radius,)*3
        gem.rotation_euler=(.05,.12,t*3.)
        tracker.location=pos+V((0,-.122,.178+crest))
        tracker.data.energy=1.28+5.11*exp(-((t-1.15)/.13)**2)
        warm.location.x=pos.x-1.74;cold.location.x=pos.x+1.91
        mote(t,.04,.13)
        cx=pos.x
        target=V((cx-.051+.46*u,-.154+.84*u*u,.694+.133*(1-v)+.134*u+.073*(1.-smooth(.26,1.25,t))))
        eye=target+V((d*(.63-1.09*v),-d*(1.-.21*v),d*(.224+.527*v*v)))
        shoot(eye,target,49.3-17.1*v,1.346-.72*u,focus=pos+V((0,-.218,.046+.72*crest)),roll=14-24.1*v,stretch=1.186)
    return play

