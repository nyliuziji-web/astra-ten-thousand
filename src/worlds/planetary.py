"""An internal gear and its pen. Pitch radii 1.25 and .25.
The centre of the planet advances one unit. Its face makes four turns
backwards per revolution. The extension of the ruling arm is adjustable.
"""
from stage import *
from worlds.abbey import seed
from worlds.choir import figure,xy
from choir_score import angle,RAD,trace
from filaments import Strands
def blank(g,m,z,r,n,tooth,height,hole,internal=False,beveled=False):
    # Involute flanks, 20 degree pressure angle. Undercut region left straight
    # below the base circle. Backlash in the solid envelope for silhouettes.
    alpha=pi/9;rb=r*cos(alpha);inv=tan(alpha)-alpha
    direction=1 if not internal else -1
    def flank(rr):
        a=acos(min(1.,rb/rr))
        return min(.428*TAU/n,max(.047*TAU/n,.231*TAU/n+direction*(inv-tan(a)+a)))
    root=r-direction*tooth*1.18
    tip=r+direction*tooth*.937
    ring=[]
    for j in range(n):
        f=j*TAU/n
        ring.append((root,f-pi/n))
        for u in [.0,.22,.43,.65,.843,1.]:
            rr=root+u*(tip-root);ring.append((rr,f-flank(rr)))
        for u in [1.,.843,.65,.43,.22,.0]:
            rr=root+u*(tip-root);ring.append((rr,f+flank(rr)))
    pts=[]
    for rr,a in ring:
        for rad,h in [(hole,-1),(rr,-1),(rr,1),(hole,1)]:
            pts.append((rad*cos(a),rad*sin(a),z+h*height*.5))
    f=[]
    for j in range(len(ring)):
        u=4*j;v=4*((j+1)%len(ring))
        for k in range(4):
            l=(k+1)%4
            face=(u+k,v+k,v+l,u+l)
            f.append(face if not internal else face[::-1])
    g.faces(pts,f,m,False)

def sprocket(p,r=.25,n=30,t=.083):
    g=Geo()
    blank(g,p.chrome,0,r,n,r*2/n,t,.824*r)
    g.disk(p.line,r*.882,-t*.54,t*.54,r*.798,n*2,.006)
    g.disk(p.line,r*.294,-t*.62,t*.62,r*.072,n*2,.003)
    g.disk(p.rim,r*.254,-t*.71,t*.71,r*.112,n*2,.005)
    g.disk(p.gold,r*.176,-t*.74,t*.74,r*.084,n*2,.001)
    g.hoop(p.soot,r*.821,t*.54,.011*r,n*2,6)
    g.hoop(p.soot,r*.214,t*.71,.009*r,n*2,6)
    for j in range(6):
        g.M=rot(TAU*j/6)
        # Triangular braces under each head of the planet.
        for sg in (-1.,1.):
            g.tube(p.line,[(.22*r,sg*.089*r,0.),(.49*r,sg*.058*r,0.),(.8*r,sg*.194*r,0.)],r*.058,6)
        g.box(p.chrome,(r*.55,0,0.),(r*.59,r*.115,t*.85))
        g.box(p.line,(r*.55,0,t*.424),(r*.53,r*.088,.005))
        g.ball(p.gold,(r*.712,0,t*.41),r*.029,8,5)
    return g
def diskplate(p,open=False):
    g=Geo()
    g.disk(p.soot,1.837,-.083,.003,.102,288,.004)
    g.disk(p.graphite,1.786,-.022,.009,.215,288,.004)
    g.disk(p.ash,1.934,-.061,.003,1.79,256,.006)
    g.disk(p.chalk,1.925,-.022,.018,1.819,256,.008)
    g.disk(p.line,1.808,-.034,.022,1.784,192,.004)
    for r in (.338,.413,.862,1.01,1.504,1.642,1.751):
        g.hoop(p.line,r,.01,.0021,240,5)
    g.disk(p.ash,.284,-.031,.022,.143,96,.003)
    g.disk(p.red,.272,.01,.024,.205,96,.002)
    g.disk(p.line,.216,.023,.031,.152,96,.002)
    for j in range(360):
        g.M=rot(j*TAU/360)
        g.box(p.soot,(1.91,0,.019),(.021,.005,.003))
        if not j%5:
            g.box(p.soot,(1.878,0,.019),(.09,.011,.004))
            g.box(p.line,(1.652,0,.013),(.063,.004,.005))
        if not j%24:
            g.hoop(p.line,.014,.011,.004,20,5,pos(.366,0.,0))
        if not j%36:
            g.disk(p.ash,.047,.012,.062,.011,14,.004,pos(1.54,0.,0))
            g.ball(p.line,(1.54,0,.062),.019,12,7)
            g.box(p.line,(.6,0,.01),(.37,.002,.003))
    g.build('A dial of the year')

def fixedring(p):
    g=Geo();g.M=rot(pi/2+pi/150)
    blank(g,p.line,0.,1.25,150,1./60,.076,1.331,True)
    g.disk(p.red,1.343,-.043,.039,1.312,248,.002)
    g.disk(p.chrome,1.358,-.045,.044,1.329,248,.004)
    g.hoop(p.gold,1.338,.041,.005,256,6)
    g.hoop(p.ash,1.291,.039,.006,256,5)
    for i in range(75):
        g.M=rot(TAU*i/75)
        m=pos(1.318,0.,0.)
        g.disk(p.soot,.013,-.045,.049,.0015,10,.001,m)
        g.box(p.line,(1.318,0,.048),(.019,.003,.0021))
        g.box(p.ink,(1.288,0,.038),(.029,.006,.002))
        if not i%5:
            g.disk(p.line,.031,-.12,-.024,.015,12,.002,pos(1.342,0.,0))
    return g

def scribe(p,length=RAD):
    g=Geo()
    # A brass post through the 30-tooth gear and the bored lever.
    # It runs on the same rotation as the arm and gear.
    g.disk(p.line,.0147,-.216,.061,.004,36,.0006)
    g.disk(p.soot,.032,-.047,.074,.008,32,.002)
    g.hoop(p.gold,.033,-.042,.003,48,6)
    for side in (-1,1):
        d=side*.032
        g.tube(p.line,[(0.,d,.0),(.093,d*1.8,.0),(.19,d*2.3,.0),(length-.085,d*1.21,-.008),(length,d,-.014)],.009,8)
        g.box(p.gold,(.319,d*.76,0.),(.588,.008,.008))
    g.box(p.red,(.305,0,-.003),(.704,.044,.032))
    g.box(p.gold,(.314,0,.013),(.662,.027,.007))
    g.box(p.ink,(.314,0,.017),(.662,.011,.004))
    g.disk(p.line,.068,-.032,.04,.017,36,.006)
    g.disk(p.ink,.048,.036,.063,.018,36,.003)
    g.disk(p.gold,.033,.051,.068,.019,36,.004)
    g.ball(p.ruby,(0,0,.067),.022,16,8)
    for i in range(46):
        g.box(p.ink,(.071+i*.012,.023,.013),(.002,.032 if not i%5 else .011,.005))
    # The nib is held by a ring of prongs. Keep the low side clear of
    # the raised rivets on the dial, even when the stroke turns in.
    M=pos(length,0,0)
    g.disk(p.line,.068,-.036,.004,.035,48,.004,M)
    g.disk(p.ink,.056,-.044,.008,.030,48,.004,M)
    g.hoop(p.gold,.061,.004,.0031,48,6,M)
    g.lathe(p.chalk,[(.007,-.044),(.029,-.038),(.033,.006),(.030,.011),(.007,.013)],36,M)
    for j in range(8):
        a=j*TAU/8.
        q=M@rot(a)
        g.box(p.chrome,(.057,0.,.003),(.024,.012,.011),q)
        g.ball(p.gold,(.065,0.,.009),.005,10,5,q)
    # A poised counterweight.
    g.box(p.chrome,(-.108,0,0.),(.126,.034,.04))
    g.disk(p.ink,.046,-.033,.029,.002,32,.005,pos(-.183,0.,0))
    g.disk(p.line,.043,.014,.034,.017,32,.004,pos(-.183,0.,0))
    return g

def pivot(p):
    # Shoulders of the central spindle. Leave the three running surfaces
    # narrow enough to turn independently in the two wheels and the lever.
    g=Geo()
    g.disk(p.chrome,.157,.036-.244,.081-.244,.032,72,.003)
    g.disk(p.red,.142,.066-.244,.090-.244,.028,72,.003)
    g.hoop(p.line,.148,.069-.244,.009,72,7)
    g.disk(p.line,.0107,.061-.244,.354-.244,.002,48,.0004)
    g.disk(p.line,.084,.166-.244,.189-.244,.009,48,.003)
    g.disk(p.rim,.038,.183-.244,.248-.244,.007,56,.001)
    g.disk(p.ink,.119,.235-.244,.257-.244,.024,72,.003)
    g.disk(p.red,.096,.242-.244,.267-.244,.007,48,.003)
    g.hoop(p.line,.118,.249-.244,.006,72,7)
    g.hoop(p.line,.081,.264-.244,.003,72,6)
    g.disk(p.line,.029,.341-.244,.344-.244,.009,48,.0008)
    g.ball(p.ruby,(0,0,.352-.244),(.008,.008,.007),24,10)
    for i in range(12):
        g.M=rot(TAU*i/12)
        g.box(p.chalk,(.113,0.,.252-.244),(.022,.011,.022))
        g.ball(p.snow,(.103,0,.264-.244),.003,9,5)
    return g


class Compass:
    def __init__(self,p,k):
        self.p=p;self.k=k
        diskplate(p)
        self.ring=fixedring(p).build('150 teeth',(0,0,.126))
        self.gear=sprocket(p).build('30 teeth')
        self.arm=scribe(p).build('An extended pen')
        self.hub=pivot(p).build('Clockwork on a clutch',(0,0,.244))
        # A dark relief where the pen passed before the cut.
        self.n=1441
        self.groove=Strands('Chasing',p.silk,3,self.n,6)
        self.hot=Strands('The present stroke',p.snow,1,423,7)

        # The hairline below the jewel shows how the register is written.
        # Both the fresh trail and the three gold inlays sit under the gears.
        for q in (self.groove.ob,self.hot.ob):
            q.location.z=.0197
            q.scale.z=.302
        self.lightink=emission('Ruling light','FFC47E',11.27)
        g=Geo()
        g.lathe(self.lightink,[(.00295,0.),(.00146,.14),(.00133,.70),(.00284,1.)],20)
        self.ray=g.build('Light between nib and dial')
        g=Geo()
        g.ball(self.lightink,(0.,0.,0.),(.0091,.0091,.0038),24,12)
        self.fleck=g.build('Last point written')
        self.spark=point((0,0,0),'FFAA46',.022,.021)
        self.tip=seed(p).build('Record of the pen')
        self.glow=point((0,0,0),'FF5A16',.62,.04)
        self.press=Strands('Moment of perturbation',p.neon,1,193,6)
        g=Geo()
        # Two bearings in the support. The pin at x=1 passes through
        # the carrier. The main spindle turns in the bearing at x=0.
        g.disk(p.chrome,.089,-.013,.015,.045,64,.002)
        g.disk(p.gold,.069,-.014,.016,.043,64,.002)
        g.box(p.red,(.517,0.,-.004),(.90,.069,.013))
        g.box(p.chrome,(.514,0.,.006),(.899,.046,.012))
        g.box(p.silk,(.514,0.,.012),(.899,.029,.002))
        for i in range(34):
            g.box(p.ink,(.128+i*.024,0.,.013),(.003,.025 if i%4 else .054,.0014))
        g.disk(p.line,.060,-.013,.016,.021,48,.002,pos(1.,0.,0.))
        g.disk(p.rim,.043,-.014,.017,.018,48,.001,pos(1.,0.,0.))
        self.lever=g.build('Carrier',(0,0,.210))
        self.tip.rotation_mode='QUATERNION'
        self.band=(rot(-.43,'Y')@rot(.17,'X')).inverted()
        self.release()
    def release(self):
        p=self.p
        self.crown=sprocket(p,.181,24,.038).build('Regulator')
        self.crown.location=(0,0,.391)
        self.bell=sprocket(p,.164,30,.034).build('Brake')
        self.bell.location=(0,0,.304)
        self.balance=sprocket(p,.257,36,.038).build('Lower balance')
        self.balance.location=(0,0,.132)
        self.locks=[]
        for j in range(3):
            g=Geo()
            g.box(p.line,(.090,0.,.013),(.139,.036,.028))
            g.box(p.red,(.115,0.,.023),(.080,.022,.014))
            g.disk(p.gold,.027,-.011,.039,.011,32,.003,pos(.126,0.,0))
            g.disk(p.rim,.016,.01,.041,.007,32,.001,pos(.126,0.,0))
            g.box(p.soot,(.041,0.,-.004),(.031,.028,.043))
            for side in [-1,1]:
                g.box(p.chrome,(.12,.017*side,.003),(.09,.008,.020))
            self.locks.append(g.build('Fork of the escapement'))
    def set(self,t):
        a=angle(t,'wheel');b=pi/2-4.*a
        d=pi/2+a
        c=polar(d,1.)
        self.gear.location=c+V((0,0,.126));self.gear.rotation_euler.z=b
        self.arm.location=c+V((0,0,.284));self.arm.rotation_euler.z=b
        self.lever.rotation_euler.z=d
        self.hub.rotation_euler.z=.25*a
        strike=smoother(37.06,38.38,t)
        self.crown.rotation_euler.z=2.5*angle(min(39.73,t),'wheel')+.44*smooth(39.73,42.21,t)
        self.crown.rotation_euler.x=.177*sin(2*t)*smooth(38.2,40.,t)
        self.crown.location.z=.377+.139*strike+1.93*smoother(38.43,43.072,t)
        self.bell.rotation_euler.z=-a
        self.bell.location.z=.304+.010*strike
        self.balance.rotation_euler.z=.5*a
        for j,o in enumerate(self.locks):
            ang=TAU*j/3+.73
            # Rise before spreading, so the tips cross the pen's orbit
            # above the red bead. Clear the bore before the crown lifts.
            delay=.052*j
            lift=smoother(36.975+delay,37.274+delay,t)
            spread=smoother(37.206+delay,37.871+delay,t)
            z=.440+.104*lift+.466*smoother(38.70,41.88,t)
            o.location=polar(ang,.212*spread,z)
            o.rotation_euler=(0.,-.02-1.052*spread,ang)
        self.ring.location.z=.126
        tip=c+polar(b,RAD,.404)
        self.tip.location=tip
        r=math.hypot(tip.x,tip.y)
        # As the pen passes over a bearing, let the light reach that
        # surface. A soft envelope follows the tips of the fixed gear.
        bridge=smooth(1.212,1.236,r)*smooth(1.38,1.349,r)
        across=smooth(.116,.04,abs(RAD*sin(b-d))) if cos(b-d)<0. else 0.
        z=mix(mix(.0475,.173,bridge),.225,across)
        self.ray.location=(tip.x,tip.y,z)
        self.ray.scale.z=.24-z
        self.fleck.location=(tip.x,tip.y,z)
        self.spark.location=(tip.x,tip.y,min(z+.011,.232))

        self.tip.rotation_quaternion=(rot(b)@rot(1.143,'Y')@rot(1.7*t)@self.band).to_quaternion()
        self.tip.scale=(.083,)*3
        self.glow.location=tip+V((0,0,.007))
        self.glow.data.energy=.91+1.51*strike
        s=np.linspace(-TAU,0.,self.n)
        # A path only appears after the stylus has passed that way.
        strength=bend((a-angle(14.,'wheel')+s+.134)/.32) if self.k=='C03' else np.ones_like(s)
        br=(.008+.011*smooth(17,20,t))*(.85+.15*np.cos(5*s))
        pts=figure(a+s)
        unit=a+s
        normal=-(np.exp(1j*unit)-4*RAD*np.exp(-4j*unit));normal=1j*normal/np.abs(normal)
        nrm=np.arange(-1,2)[:,None]*normal[None,:]
        self.groove.set(xy(pts+.028*nrm,.055+.009*np.sin(unit*5)),(br+1e-4)*np.maximum(.003,strength))
        u=np.linspace(-1.36,0.,423)
        hot=xy(figure(a+u),.078+.01*np.sin((a+u)*5))
        self.hot.set(hot[None],.023*np.linspace(.001,1,423)**.52)
        r=.02+2.33*smoother(37.153,38.564,t)
        flash=xy(r*np.exp(1j*np.linspace(0,TAU,193)),.25)
        self.press.set(flash[None],.00001+.011*smooth(37.063,37.32,t)*smooth(38.53,38.114,t))
        return tip
