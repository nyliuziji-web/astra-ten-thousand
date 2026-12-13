"""Chased brass rain trap. Separately animated rigid blades, piston and stamens."""
from stage import *

def shell(p,light=False,inner=False):
    g=Geo()
    length=.726 if not inner else .518
    # A folded fan, cambered across the spine. Rolled and pinched at the point.
    def vane(x,y):
        w=(.076*(1-x)+.167*sin(pi*x)**.8*(.82+.26*x)+.004) * (.82 if inner else 1)
        groove=.038*(1-y*y)*sin(pi*x)**.6
        return V((length*x,w*y,(.347 if not inner else .232)*(x*x*x*.70+x*x*.30)+.015*sin(x*pi)-groove+.012*x*y))
    def down(x,y):return vane(x,y)-V((0,0,.023-.014*x))
    U,W=(7,4) if light else (21,12)
    for m,v,b in [(p.blade if not inner else p.leaf,vane,False),(p.sepal if not inner else p.pat,down,True)]:
        g.grid(m,U+1,W+1,lambda i,j:v(i/U,2*j/W-1),flip=b)
    for sign in [-1,1]:
        g.grid(p.gold,U+1,2,lambda i,j:(vane if j else down)(i/U,sign),flip=sign==1)
        if not light:
            g.tube(p.brass,[vane(i/U,sign) for i in range(U+1)],.007,5)
            # Fine engraved quills echo the curvature of the valve
            for n in range(1,10):
                x=.073*n+.014
                g.tube(p.gold if n%3==0 else p.blue,
                    [vane(x+.20*t,sign*(.07+.85*t**.79)) for t in np.linspace(0,1,7)],.0026 if n%3==0 else .0015,3)
    if not light:
        g.tube(p.gold,[vane(i/U,0) for i in range(U+1)],np.linspace(.012,.002,U+1),6)
        g.tube(p.brass,[down(i/U,0) for i in range(U+1)],np.linspace(.012,.004,U+1),6)
        g.ball(p.red,down(.75,0),(.026,.022,.021),14,7)
        if not inner:
            for a,b,r in [(.43,.39,.027),(.415,.62,.009),(.605,-.45,.015),(.635,-.381,.005),(.24,-.3,.015),(.31,.69,.006)]:
                g.ball(p.dew,vane(a,b),r,9,6)
        for s in (-1,1):
            for i in range(3):
                t=.42+i*.072
                g.ball(p.gold,down(t,s*.78),.009,7,4)
        g.disk(p.black,.04,-.085,.085,.017,12,.004,rot(pi/2,'X'))
        g.disk(p.gold,.022,-.099,.099,.006,12,.002,rot(pi/2,'X'))
    else:
        g.tube(p.brass,[vane(i/U,0) for i in range(U+1)],.008,3)
    return g

def pedestal(p,low=False):
    g=Geo(); n=20 if low else 72
    g.disk(p.black,1.19,-.41,-.145,.13,6,.022,rot(pi/6))
    g.disk(p.pat,1.16,-.163,-.084,.38,6,.017,rot(pi/6))
    g.disk(p.black,1.119,-.085,-.061,.39,6,.012,rot(pi/6))
    g.disk(p.brass,.935,-.068,-.021,.88,n,.007)
    g.disk(p.pat,.86,-.077,-.032,.61,n,.009)
    g.disk(p.black,.575,-.07,.0,.44,n,.01)
    g.disk(p.brass,.431,-.09,.035,.368,n,.005)
    g.disk(p.black,.368,-.21,.035,.255,n,.007)
    if not low:
        for r,z,d,m in [(.968,-.045,.006,p.gold),(.868,-.045,.008,p.brass),(.616,-.027,.009,p.gold),(.517,-.001,.006,p.blue),(.452,.004,.008,p.tin),(.329,.033,.005,p.gold)]:
            g.hoop(m,r,z,d,n,5)
        for i in range(6):
            g.M=rot(TAU*i/6+pi/6)
            g.disk(p.brass,.061,-.078,-.024,.017,16,.005,pos(1.026,0,0))
            g.box(p.black,(1.026,0,-.023),(.099,.008,.004))
            g.disk(p.tin,.035,-.062,-.009,.006,8,.002,pos(.7,0,0))
            for s in [-1,1]:
                g.tube(p.brass,[(1.095,s*.024,-.058),(.985,s*.208,-.058),(.828,s*.319,-.058),(.658,s*.309,-.028)],.008,5)
        for i in range(96):
            g.M=rot(TAU*i/96)
            if i%2:
                g.box(p.coal,(.777,0,-.029),(.114,.026,.009))
            g.box(p.gold if i%8==0 else p.black,(.91,0,-.018),(.055 if i%8==0 else .03,.009,.009))
        for i in range(24):
            g.M=rot(TAU*i/24)
            g.box(p.blue,(.501,0,-.001),(.086,.086,.02))
            g.box(p.brass,(.4,0,.036),(.046,.021,.014))
    return g
def boss(p,low=False):
    g=Geo();n=20 if low else 72
    g.disk(p.blue,.19,-1,.045,.014,n)
    g.disk(p.brass,.229,-.139,.055,.197,n)
    g.disk(p.black,.31,-.075,.024,.22,n)
    g.disk(p.gold,.277,.008,.056,.197,n)
    g.disk(p.brass,.197,.036,.144,.05,n)
    g.disk(p.gold,.136,.109,.164,.096,n)
    g.ball(p.ruby,(0,0,.144),(.102,.102,.082),n,13)
    g.hoop(p.gold,.107,.166,.009,n,6)
    if not low:
        for i in range(5):g.hoop(p.gold,.193,-.18-.047*i,.01,n,6)
        for i in range(16):
            g.M=rot(TAU*i/16)
            g.tube(p.brass,[(.126,0,.11),(.145,.008,.167),(.159,.011,.218),(.15,.02,.254+.026*sin(i*12))],.0055,5)
            g.ball(p.sun if i%4==0 else p.gold,(.15,.02,.254+.026*sin(i*12)),.012,8,4)
            g.box(p.blue,(.266,0,.048),(.095,.047,.04))
            g.ball(p.tin,(.293,0,.067),.012,7,4)
    return g
def lacquer(p):
    p.dew=water("Sea salt","F9FFFF",rough=.036)
    p.blade=metal('Satin verdigris','51C4B0',.63,.295,.27,[(.2,'114041'),(.44,'176C73'),(.6,'4AAB9D'),(.79,'D5C078')],.0012,7,aniso=.45)
    p.leaf=metal('Mother-of-pearl','D8FBEC',.52,.203,.33,[(.18,'417275'),(.44,'A8DBCE'),(.64,'FFE29F'),(.82,'B1A8B1')],.00085,12,aniso=.33)
    p.sepal=metal('Blue bronze','265463',.78,.3,.17,[(.24,'312824'),(.38,'514231'),(.5,'173B3F'),(.7,'467677')],.0018,9)
    return p
def coords(rad,aspect=1.):
    uv=np.array([(q,r) for r in range(-rad,rad+1) for q in range(-rad*2,rad*2+1) if (q+r*.5)**2+(r*.866*aspect)**2<(rad+.1)**2])
    xy=np.stack([(uv[:,0]+.5*uv[:,1])*2.12,1.836*uv[:,1]],axis=1)
    order=np.argsort(np.linalg.norm(xy,axis=1))
    return uv[order],xy[order]
def flowerpose(a,press):
    return .085 + .367*a - .095*press
def valve(uv,z,x):
    return np.sin(uv[:,0]*.81+x*.4+z)*np.cos(uv[:,1]*.49-z*.5)
class Garden:
    def __init__(self,p,rad=6,near=2,offset=(0,0),relief=0,aspect=1.,dropbase=False):
        self.uv, self.xy=coords(rad,aspect)
        self.xy+=offset;self.n=len(self.uv)
        x,y=self.xy.T;self.x=x;self.y=y
        self.level=relief*(.50*np.sin(y*.27-x*.3)+.3*np.sin(y*.62+x*.07)+.2*np.cos(y*.63+x*.421))
        self.phase=np.mod(np.sin(x*113+y*743)*12.245,1)*TAU
        self.layers=[]
        r=np.linalg.norm(self.xy,axis=1)
        for low,mask in ((False,r<near*2.12+.1),(True,r>=near*2.12+.1)):
            l=np.flatnonzero(mask);n=len(l)
            if not n:continue
            if not dropbase:
                bases=Instances('Sundials',pedestal(p,low),n)
                bases.set(arr(n,x[l],y[l],self.level[l]))
            hubs=Instances('Receivers',boss(p,low),n)
            rings=[]
            for inner,num,rad in [(False,8,.268),(True,7,.208)]:
                if low and inner and near==0: continue
                seeds=Instances('Plumage',shell(p,low,inner),n*num)
                a0=np.tile(np.arange(num)*TAU/num,n)+np.repeat(self.phase[l],num)+(.31 if inner else 0.)
                ia=np.repeat(l,num)
                rings.append((seeds,inner,ia,a0,rad))
            self.layers.append((l,hubs,rings))
    def move(self,amount,press,twist=0.):
        zt=self.level+flowerpose(amount,press)
        self.h=zt
        for l,hubs,rings in self.layers:
            hubs.set(arr(len(l),self.x[l],self.y[l],zt[l]),arr(len(l),0,0,self.phase[l]+amount[l]*.19))
            for seed,inner,ix,a0,r in rings:
                s=amount[ix]
                if inner:
                    b=-1.224+(1.08*s**1.5)-.09*press[ix];z=zt[ix]+.101
                else:
                    b=-1.28+1.39*(1-(1-s)**1.53)-.16*press[ix];z=zt[ix]+.024
                a=a0+.19*s+np.sin(a0*3.1)*(.05*s*(1-s))
                b+=.17*np.sin(a0-self.phase[ix])*s*(1-s)+.018*np.sin(a0*4)*s
                seed.set(arr(len(ix),self.x[ix]+r*np.cos(a),self.y[ix]+r*np.sin(a),z),
                         arr(len(ix),(.088+.065*inner)*(1-.37*s),b,a))
def studio(p,dawn=0):
    # Distant narrow ribbon to pick out the rain and a closer soft box.
    bg=sky('17436D','C1E7F7','19242B',.41+dawn*.55,.034)
    sun((5,8,4),'FFF0BF',2.05+dawn*1.2,7)
    area('Long bank',(-4,3,5),(0,0,.4),'FFE2BB',480,5.6,1.6)
    area('Negative cyan',(3,.6,2.5),(0,0,.5),'87DCFF',123,1,5)
    area('White horizon',(-3,-4,2.8),(0,0,.4),'CCEFFF',108,3,1)
    box('Deep bed',p.coal,(0,0,-1.12),(600,600,.13))
    return bg

def pavilions(p,n=50,dist=22.,mx=9.,seed=2):
    # Observatory masts recede into the fog behind the instruments.
    rng=np.random.default_rng(seed)
    g=Geo()
    g.lathe(p.black,[(.24,-1.75),(.21,.15),(.05,1.02),(.04,1.4),(.12,1.55),(.07,1.59),(.03,1.62),(.01,2.7)],10)
    for j in range(7):
        h=1.29+j*.113;r=.19*(1.4-j*.15)
        g.disk(p.pat,r,h,h+.025,.024,12,.008)
    g.ball(p.gold,(0,0,2.72),.042,10,8)
    for i in range(4):
        g.M=rot(i*TAU/4)
        g.tube(p.brass,[(.1,0,-.4),(.44,0,.75),(.246,0,1.4),(.1,0,1.77)],.025,3)
    ins=Instances('Condensers',g,n)
    r=dist+rng.uniform(0,mx,n);ang=rng.random(n)*TAU
    ins.set(arr(n,r*np.sin(ang),r*np.cos(ang),0),scl=rng.uniform(.44,2.28,n))
    return ins

def background(p):
    sky('0F2D4F','E8CBA3','243B47',.48,.11)
    mx,mul=mist('8199A4',4.6,19,.915,'LINEAR',.57)
    pavilions(p,90,15,10)
    return mx,mul

