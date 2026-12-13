"""The city of numbers. Colonnades on an open foundation.
Distances here are in units of the planetary carrier.
"""
from stage import *
def colours():
    p=palette()
    p.stone=metal('Bone and lime','FFE8CB',.04,.61,.05,[(.24,'987C63'),(.408,'D3B798'),(.56,'EED4BA'),(.64,'FBEFDC'),(.708,'DFC5A4')],.0034,4.64)
    p.ash=metal('Dust on the parapet','C09872',.13,.6,.012,'846045',.0026,11.)
    p.soot=metal('Graphite and ochre','37303A',.48,.45,.12,'170F19',.00087,32.)
    p.red=metal('Lost lacquer','8F180B',.33,.31,.31,'36050C',.0018,11.)
    p.line=metal('Orichalcum','FFA75A',.9,.18,.18,'793418',.00044,17.,aniso=.35)
    p.roof=metal('Crazed glaze','2C4346',.5,.32,.12,'112531',.0032,23.)
    p.chrome=metal('Toothed bronze','A95325',.91,.21,.11,'32190C',.00032,26.)
    p.chalk=metal('Clouds on stone','FFF0CF',.05,.46,.102,'C7A77F',.00091,19.)
    p.graphite=metal('Stone bed','3D3930',.6,.33,.32,'130F18',.0011,36.)
    p.silk=metal('Wire','FFAF50',.73,.19,.16,emit=('FFAF5C',.16))
    p.snow=emission('Sun under the eaves','FFEABD',4.2)
    p.neon=emission('Iron under strain','FF3612',4.6)
    return p

def archstone(g,m,angle,scale,ri,ro,z,thick):
    # One trapezoidal voussoir above the springing point of the arch.
    a,b=angle-scale*.491,angle+scale*.491
    points=[]
    for y in [-thick*.5,thick*.5]:
        points+= [(r*cos(u),y,z+r*sin(u)) for r,u in [(ri,a),(ro,a),(ro,b),(ri,b)]]
    g.faces(points,[(0,1,2,3),(4,7,6,5),(1,0,4,5),(2,1,5,6),(3,2,6,7),(0,3,7,4)],m,False)
def arcade(p,hero=False):
    g=Geo()
    # One bay, views through the capitals into the lower galleries.
    for sign in [-1.,1.]:
        g.M=pos(sign*.446,0,0)
        for i in range(4):
            g.box(p.stone if i%2 else p.ash,(0,0,.12+i*.24),(.10,.24,.238))
        g.box(p.stone,(0,0,.047),(.108,.27,.094))
        g.box(p.soot,(0,0,.897),(.129,.281,.022))
        g.box(p.ash,(0,0,.944),(.144,.29,.062))
        if hero:
            for v in (-1,1):
                g.lathe(p.chalk,[(.045,.04),(.045,.11),(.039,.13),(.028,.17),(.032,.796),(.037,.82),(.046,.839),(.049,.889)],9,pos(0.,v*.135,0))
                g.hoop(p.line,.043,.819,.008,9,4,pos(0.,v*.135,0))
    g.M=Matrix.Identity(4)
    n=21 if hero else 11
    for j in range(n):
        a=(j+.5)*pi/n
        keystone=j==n//2
        archstone(g,p.chalk if j%3 else p.stone,a,pi/n,.381 if keystone else .394,.515,.965,.277 if keystone else .236)
        if hero:
            archstone(g,p.ash,a,pi/n,.372,.399,.965,.255)
            archstone(g,p.soot,a,pi/n,.441,.445,.965,.246)
    for sign in (-1,1):
        g.box(p.ash,(.437*sign,0,1.196),(.125,.205,.36))
        g.box(p.ash,(.345*sign,0,1.349),(.251,.211,.1))
        if hero:
            g.box(p.ash,(.384*sign,0,1.238),(.13,.219,.106))
            g.box(p.ash,(.274*sign,0,1.338),(.16,.221,.099))
    g.box(p.stone,(0,0,1.401),(.999,.25,.06))
    g.box(p.ash,(0,0,1.446),(1.,.29,.059))
    g.box(p.soot,(0,0,1.482),(.99,.31,.014))
    g.box(p.stone,(0,0,1.52),(1.,.337,.065))
    if hero:
        for i in range(13):
            for v in (-1,1):
                g.box(p.stone,(i/13.-.461,v*.144,1.613),(.024,.027,.13))
        for v in (-1,1):
            g.box(p.line,(0,v*.144,1.685),(1.,.036,.016))
            g.box(p.soot,(0,v*.144,1.657),(1.,.022,.015))
    return g
def ribs(p):
    g=Geo()
    g.disk(p.stone,.295,-3.1,.01,.049,12,.005)
    g.disk(p.soot,.32,-.084,-.044,.13,12,.009)
    g.disk(p.ash,.387,-.046,-.025,.13,12,.009)
    g.disk(p.stone,.406,-.023,.069,.13,12,.009)
    g.disk(p.line,.409,-.033,-.028,.4,12,.001)
    g.disk(p.roof,.233,.074,.32,.15,12,.005)
    g.disk(p.stone,.243,.318,.336,.15,12,.004)
    for i in range(12):
        g.M=rot((i+.5)*TAU/12)
        g.box(p.stone,(.296,0,-1.02),(.046,.021,1.866))
        g.box(p.soot,(.29,0,-1.33),(.018,.061,2.454))
        g.box(p.ash,(.247,0,.196),(.023,.048,.251))
    g.M=Matrix.Identity(4)
    g.lathe(p.chalk,[(.199,.34),(.175,.42),(.13,.487),(.093,.52),(.04,.56),(.031,.64),(.014,.65),(.002,.89)],12,sm=False)
    return g
def stair(p,n=46):
    g=Geo()
    for i in range(n):
        g.box(p.stone if i%8 else p.ash,(i*.05-.025*n,0,i*.025-.0125*n),(.051,.251,.072))
        if not i%3:
            for sign in (-1.,1.):
                g.box(p.ash,(i*.05-.025*n,sign*.118,i*.025-.0125*n+.076),(.019,.018,.128))
    for sign in (-1.,1.):
        g.box(p.soot,(0.,sign*.1,-.065),(.056*n,.027,.039),rot(-.46365,'Y'))
        g.box(p.line,(0.,sign*.118,.131),(.056*n,.012,.012),rot(-.46365,'Y'))
    return g

def city(p):
    rng=np.random.default_rng(7388)
    # Curved viaducts in an immense sinkhole. At least one straight line of
    # passage remains open from -Y to the soundboard.
    bays=[];piers=[];steps=[]
    for i,(rad,count,deck,high) in enumerate([(2.13,48,-.36,4),(3.37,51,.69,4),(4.24,49,.23,4),(6.52,54,2.31,5),(8.36,73,2.84,4),(9.42,54,3.19,4),(13.2,67,4.65,4),(17.,101,7.8,6),(23.,137,8.,6),(32.,117,13.46,5)]):
        w=2.*rad*tan(pi/count)*1.014
        phi=.27*(i%4)
        for j in range(count):
            a=(j+.5)*TAU/count+phi
            x,y=rad*cos(a),rad*sin(a)
            route=y<0 and abs(x)<2.05 and rad<16.6
            hf=.23+.897*sin(4*a-1.2*i)+.79*cos(a*7+i*.72)
            nnear=int((hf+.63)*.88)
            level=(deck+w*1.56*min(nnear,3)) if i else deck
            if route:level=min(-.61-.095*rad,level)
            if 0<i<3 and not route and cos(3*a)<-.13:level-=w*1.55
            if i<4 and y<1.64:level=min(level,.55)
            if 2<i and y>0 and sin(a*2+i*.5)<-.19:level-=w*1.56
            if i and not route and (j%8==0 or rng.random()<.024):
                hh=w*(3.8 if i>3 else 2.43)
                if i<=3 and y<0:hh=w*.84
                piers.append((*polar(a,rad,level+hh*.46),a,1.06*w,1.06*w,hh))
            for row in range(high):
                h=level-(row+1)*1.55*w
                if h<-5.2 or (row>1 and rng.random()<.23):continue
                bays.append((x,y,h,a+pi/2,w,w,w))
            if i and i<=6 and j%4==0 and not (i==1 and j==4):
                direction=(-1)**((j//4)%2)
                steps.append((*polar(a,rad-.5,level-.918*w),a+direction*.55,.84*w,.94*w,1.32*w))
    def placeall(title,g,items):
        array=np.array(items)
        part=Instances(title,g,len(items))
        part.set(array[:,:3],arr(len(items),0.,0.,array[:,3]),array[:,4:])
        return part
    near=[b for b in bays if math.hypot(*b[:2])<6.7]
    far=[b for b in bays if math.hypot(*b[:2])>=6.7]
    levels=[(placeall(title,g,items),np.array(items)) for title,g,items in (
        ('Inner court',arcade(p,True),near),
        ('Outer viaducts',arcade(p,False),far),
        ('Rooftop bells',ribs(p),piers),
        ('Six directions of ascent',stair(p),steps))]
    def rise(t):
        # Assemble course by course. The distant terraces are still moving when
        # the camera first crosses the parapet. The passage itself stays open.
        for l,(o,items) in enumerate(levels):
            pos=items[:,:3].copy()
            x,y,z=pos.T
            r=np.hypot(x,y)
            a=np.arctan2(y,x)
            t0=13.58+.084*r+.63*np.cos(7.*a+.57*l)+.14*l
            amount=bend((t0+2.8-t)/2.8)
            scramble=bend((t-39.8-.14*r-.61*np.sin(5.*a))/2.)
            pos[:,2]-=amount*(1.7+.381*r)
            pos[:,2]+=scramble*(.64+np.cos(4*a)**2*.83)*np.where(r<4.1,.1,1.)
            o.set(pos)
    # A colonnade at the centre supports the great ring.
    g=Geo()
    g.disk(p.ash,1.95,-4.6,-.38,1.39,192,.038)
    g.disk(p.stone,1.979,-.42,-.35,1.12,168,.009)
    g.disk(p.soot,1.98,-.391,-.37,1.83,168,.003)
    g.disk(p.stone,1.952,-.12,-.053,.94,192,.012)
    for j in range(60):
        g.M=rot(TAU*j/60)
        g.box(p.chalk,(1.803,0,-.26),(.092,.106,.282))
        g.box(p.line,(1.876,0,-.181),(.061,.018,.138))
        g.box(p.ash,(1.825,0,-.152),(.126,.134,.079))
    g.build('The machine stands on air')
    return rise

def theatre_floor(p):
    g=Geo()
    g.disk(p.graphite,9.84,-2.35,-2.261,1.77,280,.012)
    for j,r in enumerate([1.918,2.071,2.31,2.81,2.92,3.12,3.74,4.69,5.04]):
        g.disk(p.ash if j%3 else p.soot,r+.04,-2.28,-2.13,r-.06,208,.011)
        g.hoop(p.line,r,-2.126,.007,214,5)
    for j in range(120):
        g.M=rot(j*TAU/120)
        g.box(p.ash if j%3==0 else p.soot,(2.24,0.,-2.16),(.64,.018,.102))
        g.box(p.line,(2.17,0.,-2.09),(.42,.014,.013))
        if j%2==0:
            g.disk(p.roof,.072,-2.31,-1.38,.019,12,.005,pos(2.498,0.,0))
            g.disk(p.soot,.061,-1.48,-1.324,.026,12,.005,pos(2.498,0.,0))
            g.ball(p.line,(2.498,0.,-1.36),.048,10,7)
        if j%4==0:
            g.box(p.stone,(3.2,0.,-1.61),(1.93,.13,.21))
            g.box(p.ash,(3.2,0.,-1.48),(1.63,.082,.044))
            g.box(p.line,(3.2,0.,-1.45),(1.645,.027,.023))
    g.build('Crypt of the wheels')

