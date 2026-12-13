"""The clock moth. A pair of hinged, veined sails on a brass escapement.
Local axes are X, wing to wing; Y, forward; Z, back of the insect.
"""
from stage import *
from worlds.abbey import seed
from filaments import Strands
def moth_materials(p):
    p.shell=metal('Luna silk','FFF5D3',.36,.239,.361,'BE945A',.00134,36,('FFE2AF',.318),glass=.23,aniso=.49)
    p.fall=metal('Powder of the wing','9FF6FC',.46,.29,.21,'355D5B',.0018,31,('95E6FF',.17),glass=.12)
    p.vein=metal('Silk filament','FFE3A8',.84,.22,.33,'AA5927',.00028,57,('FFCF72',.461))
    p.hair=metal('Carbon fibre','432525',.79,.31,.26,'090B11',.00052,41.)
    p.drops=emission('Light in the wings','FFF4CD',3.4)
    p.dyed=metal('Orpiment','FF9B37',.46,.22,.37,'A52B14',.0004,46,('FFBC5D',.39))
    p.nacre=metal('Powder blue','78AFB7',.47,.26,.29,'102039',.0037,14)
    p.flame=metal('Heart of dust','FFF0C0',.28,.24,.4,'D69F44',.00027,42,('FFDD87',.97))
    p.ring=metal('Orange beating','FE380B',.21,.25,.4,emit=('FF3105',1.1))

def botanical(p):
    g=Geo()
    # A body in articulated porcelain and chitin, with two tiny eyes.
    g.ball(p.hair,(0.,.094,.006),(.084,.183,.085),40,22)
    g.ball(p.flame,(0.,.098,.009),(.076,.174,.077),40,22)
    for j in range(11):
        r=.061*(1-.044*j)
        y=-.091-.037*j
        g.M=pos(0.,y,-.021-.006*j)@rot(1.68,'X')
        g.lathe(p.vein if j%2 else p.nacre,[(r*.67,-.021),(r*.94,-.018),(r,.004),(r*.81,.029),(r*.63,.031)],24)
        g.hoop(p.hair,r,.006,.003,24,6)
        if j%2==1:g.ball(p.drops,(.83*r,0.,0.),.006,10,5)
    g.M=Matrix.Identity(4)
    g.disk(p.vein,.072,.029,.095,.017,32,.006,pos(0.,.033,0))
    g.ball(p.shell,(0.,.25,0.),(.073,.076,.062),32,16)
    for sign in (-1.,1.):
        g.ball(p.ring,(sign*.056,.273,.008),.038,24,12)
        g.ball(p.hair,(sign*.071,.29,.015),.019,18,10)
        g.hoop(p.line,.036,0,.003,24,6,pos(sign*.063,.277,.011)@rot(1.05,'Y'))
        # Paired antennae with evenly diminishing barbs.
        u=np.linspace(0,1,45)
        pts=np.array([[sign*(.022+.241*x-.029*sin(6*x)),.263+.412*x,.011+.12*sin(3.19*x)] for x in u])
        g.tube(p.vein,pts,.008-.0067*u,6)
        for j in range(9,44):
            a=V(pts[j]);l=.053*(.051+sin(j/44*pi))
            for side in (-1.,1.):
                g.tube(p.vein,[a,a+V((sign*side*l,l*.47,l*.14))],.0011,3)
        g.ball(p.drops,pts[-1],.005,9,6)
        tail=[(sign*(.021+.14*t+.039*sin(8*t)),-.46-.682*t,-.07+.052*sin(7*t)) for t in u]
        g.tube(p.vein,tail,.0059-.0049*u,5)
        g.ball(p.dyed,tail[-1],.0091,10,6)
    return g

def wing(p,rear=False):
    # Every dart of the membrane has a root, vein, folded facet and frayed edge.
    g=Geo(); strips=25 if not rear else 21
    def sample(t,u):
        if rear:
            r=1.-.4*t
            x=.102+(.69-.31*t+.083*sin(4.11*t))*u
            y=-.038-.107*t+(-.04-.525*t**.62-.34*exp(-((t-.815)/.09)**2))*u**1.19
            z=-.034
        else:
            x=.121+(.919-.456*t*t+.061*sin(pi*t))*u
            y=.166-.226*t+(.587-.432*t-.286*sin(2.31*t))*u**1.22-.029*u
            z=.0
        x+=.047*sin(strips*pi*t)**2*u**5
        y+=.032*sin(3.1*u)*(1.-t)
        z+=.052*sin(u*pi)-.067*u**4+.014*cos(t*strips*TAU)*u-.041*t*u
        return V((x,y,z))
    for i in range(strips):
        t=i/strips;v=(i+.88)/strips
        a=np.linspace(.0,1,24)
        # Narrow open slots in outer third. The oblique bars form eyespots.
        row=[]
        for j,z in enumerate(a):
            for s in (t,(t+v)*.5,v):
                row.append(sample(s,z))
            if j==0:continue
            eye=((i/strips-.47)/.206)**2+((z-.686)/.153)**2
            material=p.shell if i%4 else p.flame
            if z<.129:material=p.hair
            elif z<.23:material=p.dyed
            elif z<.37 and i%3:material=p.fall
            elif z>.88:material=p.fall if z<.96 else p.vein
            elif eye<1.21:
                material=p.dyed if eye>1.0 else (p.hair if eye>.61 else p.fall)
                if eye<.281:material=p.vein
                if eye<.163:material=p.ring
            if not rear and i<2:material=p.vein
            if rear and i>strips*.72 and z>.68:material=p.dyed if i%4==0 else p.vein
            g.faces(row[-6:],[(0,3,4,1),(1,4,5,2)],material,False)
        line=[sample(t,x) for x in a]
        g.tube(p.vein if i%4 else p.hair,line,.0049-.0032*a,5)
        g.ball(p.drops,sample((v+t)/2,.992),.0045 if i%3 else .0087,8,5)
        if not i%2:
            for x in np.linspace(.52,.85,7):
                g.ball(p.vein,sample(t,x),.0022+.0012*math.sin(i*x),7,4)
    for u in [.29,.45,.87,.98]:
        g.tube(p.vein if u<.46 else p.hair,[sample(t,u) for t in np.linspace(0,1,160)],.0028,5)
    reach=np.linspace(0,1,42)
    g.tube(p.vein,[sample(.0,x) for x in reach],.012-.0092*reach,7)
    return g
# Fore, middle and rear linkage. Tuck position, heel inclination, and
# direction of the knee. Fitted against the six poses during landing.
TUCK=((0.0579,0.1357,-0.2539),(0.049,-0.0544,-0.2327),(0.0872,-0.2885,-0.2326))
AIR=((-0.1034,0.3324,0.94),(0.0456,0.1943,0.94),(0.0029,-0.2184,0.94))
WET=((0.2687,-0.2179,1.0),(0.031,0.0272,1.0),(1.1652,-0.3558,1.0))
FOLD=((0.1492,0.9327,-0.7028),(0.1369,0.7567,-0.7696),(0.112,-0.8309,-1.0025))
PROP=((1.2058,1.2226,-0.3748),(1.0908,0.4447,-0.449),(0.7237,-2.5501,-0.6555))
def mirror(params,j,s):
    x,y,z=params[j]
    return V((s*x,y,z))
def elbow(base,foot,s,j,weight,t):
    """Analytic three-link closure. Keep the last segment upright against
    the meniscus, rotating it toward the hip only when reach demands it.
    """
    l1,l2,l3=((.157,.179,.097),(.152,.161,.083),(.179,.181,.092))[j]
    back=base-foot
    d=back.length
    back.normalize()
    # Solve the cone of possible ankle positions around the toe. Inside it
    # choose a slope with enough room for the other two rods to articulate.
    air=mirror(AIR,j,s)
    wet=(mirror(WET,j,s)+.33*back).normalized()
    rise=air.lerp(wet,weight).normalized()
    least=(d*d+l3*l3-(l1+l2-.006)**2)/(2.*d*l3)
    if least>.999:raise ValueError(('foot out of reach',t,s,j,least))
    if rise.dot(back)<least:
        off=(rise-back*rise.dot(back)).normalized()
        rise=least*back+sqrt(1.-least*least)*off
    ankle=foot+l3*rise
    u=ankle-base
    dist=u.length
    if not abs(l1-l2)<dist<l1+l2:raise ValueError(('joint',t,s,j,dist))
    u.normalize()
    kick=.12*sin(10.*(t-7.21)+j)*exp(-4.*max(0.,t-7.21))
    tucked=mirror(FOLD,j,s)
    perch=mirror(PROP,j,s)
    perch.z-=kick
    pole=tucked.lerp(perch,weight)
    norm=(pole-u*pole.dot(u)).normalized()
    diag=(l1*l1+dist*dist-l2*l2)/(2.*dist)
    knee=base+u*diag+norm*sqrt(max(0.,l1*l1-diag*diag))
    return knee,ankle

STRUT=(.009,.008,.007,.0095,.0061,.0054,.006,.0039,.0021)
def path_to_water(start,foot,s,j,w,t):
    knee,bend=elbow(start,foot,s,j,w,t)
    return [start,start.lerp(knee,.46),start.lerp(knee,.94),
            knee,knee.lerp(bend,.12),knee.lerp(bend,.87),bend,bend.lerp(foot,.51),foot]
def folded(p):
    g=Geo()
    for s in (-1.,1.):
        for j in range(3):
            start=V((s*.04,.171-j*.066,-.051))
            tip=mirror(TUCK,j,s)
            g.tube(p.hair,path_to_water(start,tip,s,j,0.,0.),STRUT,6)
            g.ball(p.silk,tip,(.0065,.0065,.0046),8,6)
    return g
class Luna:
    def __init__(self,p,with_core=True,flex=False):
        moth_materials(p)
        self.root=parent('A clock moth')
        body=botanical(p)
        self.body=body.build('Body',par=self.root)
        if not flex:
            self.held=folded(p).build('Folded struts',par=self.root)
        else:
            self.limbs=Strands('Landing struts',p.hair,6,9,6,par=self.root)
            self.rest=np.asarray(body.v)
            self.balljoint=ball('At the edge',p.silk,(0,0,0),1.,8,6,par=self.root)
            self.foot=[self.balljoint]+[copy(self.balljoint,par=self.root) for i in range(5)]
        self.front=seed(p).build('The clock in a wing',par=self.root)
        self.front.location=(0.,.092,-.046);self.front.scale=(.105,)*3
        self.front.rotation_euler.x=-.31
        self.wings=[]
        for rear in (True,False):
            g=wing(p,rear)
            for sign in (-1.,1.):
                o=g.build('Flight membrane',par=self.root)
                o['swept']=1
                data=np.array(g.v)
                data[:,0]*=sign
                self.wings.append((o,data,sign,rear))
    def beat(self,t,open=1.,freq=1.6,amp=1.,phase=None):
        if phase is None:phase=TAU*freq*t
        for ob,rest,s,back in self.wings:
            # Spanwise lag, wrist flexion and folding in the plane of the hinge.
            u=abs(rest[:,0]);v=rest[:,1]
            q=phase-1.14*u+.68*v-(.51 if back else 0.)
            aa=(.81*sin(phase-.435)+.14)*amp
            twist=amp*(.69*np.sin(q)-.45*sin(phase-.435))
            lift=(aa+twist+.062)*open+1.39*(1.-open)
            forward=(1.-open)*(.31 if not back else -.22)
            dx=(u-.113)*(.17+.83*open)
            yy=v*(.24+.76*open)+forward*dx
            xx=.108+dx*np.cos(lift)-rest[:,2]*np.sin(lift)*open
            zz=dx*np.sin(lift)+rest[:,2]*np.cos(lift)-.015
            zz+=amp*(.038+.15*np.cos(q))*open*v
            yz=np.stack([s*xx,yy,zz],-1)
            place(ob.data,yz)
    def lift(self,t,crown):
        start=smoother(40.48,41.58,t)
        spread=smoother(40.71,42.53,t)
        s=.00001+.671*start
        self.root.scale=(s,)*3
        self.root.location=crown
        self.root.rotation_euler=((.31+.092*sin(7.87*(t-42.43)))*spread,.19*sin(6*t)*spread,-.55+.37*(1-spread))
        self.beat(t,spread,amp=spread*.968,phase=7.87*(t-42.43))

    def alight(self,t,weight,center,axes,attitude,dew_basis,torso):
        # In flight the six small struts trail the abdomen. Each tarsus finds
        # a separate point on the water and stays there until release.
        self.root.rotation_mode='QUATERNION'
        self.root.rotation_quaternion=attitude
        scale=self.root.scale.x
        local=attitude.to_matrix().transposed()
        joints=[]
        for s in (-1.,1.):
            for j in range(3):
                start=V((s*.04,.171-j*.066,-.051))
                foot=mirror(TUCK,j,s)
                if weight>.000001:
                    phi=pi-1.17
                    toe=V((s*(.046+.005*j),.057-.043*j,0.))
                    toe.rotate(rot(phi).to_3x3())
                    toe.x-=.024
                    toe.y+=.003
                    toe.z=axes.z*sqrt(max(.01,1.-(toe.x/axes.x)**2-(toe.y/axes.y)**2))
                    desired=(local@(center+dew_basis@toe-self.root.location))/scale
                    foot=foot.lerp(desired,weight)
                    foot.z+=.216*weight*(1.-weight)
                joints.append(path_to_water(start,foot,s,j,weight,t))
                ob=self.foot[len(joints)-1]
                ob.location=foot
                ob.scale=(.0065,.0065,.0046)
        self.limbs.set(np.array(joints),np.array(STRUT)[None,:])
        # Lift the ribbons of the tail in an arc as weight goes onto the legs.
        rest=self.rest
        y=rest[:,1]
        theta=.448*torso*np.minimum(1.,np.maximum(0.,(-y-.024)*2.7))
        r=rest.copy()
        r[:,1]=y*np.cos(theta)+rest[:,2]*np.sin(theta)
        r[:,2]=-y*np.sin(theta)+rest[:,2]*np.cos(theta)
        place(self.body.data,r)

