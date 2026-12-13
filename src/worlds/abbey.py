"""A sounding chamber out of time. Z=up, the hall opens towards -Y."""
from stage import *

def lightboxes():
    p=palette()
    p.ruby=metal('Liquid vermilion','ED1A05',.43,.17,.53,[(.24,'3F0103'),(.39,'630102'),(.55,'A50601'),(.76,'F23805')],.0006,3.6,('FF1904',.72))
    t=p.ruby.node_tree
    q=next(b for b in t.nodes if b.type=='BSDF_PRINCIPLED')
    v=node(t,'ShaderNodeLayerWeight').outputs['Facing']
    sound=ramp(t,v,[(.0,'FF2C04'),(.29,'DF1403'),(.67,'470002'),(.93,'200100'),(1,'FF6507')])
    assign(t,q,'Emission Color',sound)
    p.husk=metal('Cold fire clay','433D46',.59,.31,.142,'15111C',.005,4)
    p.silk=metal('Silk gold','F3B876',.78,.238,.25,'99523C',.0008,15,aniso=.61)
    p.hair=metal('Crossing wire','D69E80',.91,.14,.09,emit=('C46C49',.023))
    p.jade=metal('Midnight enamel','204943',.6,.3,.32,'171424',.0012,8.)
    p.slate=metal('Slotted stone','564858',.39,.41,.2,[(.18,'110D12'),(.43,'2C2025'),(.49,'403438'),(.51,'231C20'),(.62,'493444'),(.72,'4F4C54')],.005,4.)
    p.candle=emission('Out on the balcony','FF9E45',4.75)
    p.alive=emission('Firing','FF2604',12.)
    p.veil=emission('Warm air','FFC575',.97)
    p.etched=metal('Calligraphic ivory','F3DAA1',.62,.3,.16,'BA801D',.001,21,emit=('FFB953',1.6))
    p.milk=metal('Aortic valve','FFF0CB',.15,.26,.3,'A65E3B',.00085,9,emit=('FFBE78',.14))
    return p

def seed(p,detail=1):
    """A slightly tilted gold orbit with a red pupil at every scale."""
    g=Geo();m=28 if detail==0 else 84
    g.ball(p.ruby,(0,0,0),1,m,m//2)
    g.M=rot(-.43,'Y')@rot(.17,'X')
    g.hoop(p.gold,1.068,0,.065,m,8)
    g.hoop(p.brass,1.068,.034,.026,m,5)
    if detail:
        g.hoop(p.brass,1.071,-.034,.026,m,5)
        for i in range(72):
            at=rot(TAU*i/72)
            g.box(p.black if i%6 else p.tin,(1.135,0,0),(.011,.011,.034 if i%6 else .072),at)
        for i in range(6):
            a=TAU*i/6
            g.ball(p.tin,polar(a,1.142),.038,8,6)
        g.disk(p.gold,.19,.978,1.012,.093,48)
        g.ball(p.black,(0,0,.999),(.103,.103,.051),32,10)
    return g

def tower(p,slim=False):
    # Ribbed hexagonal sound boxes. Narrow slots carry the light.
    g=Geo()
    g.disk(p.husk,1.,-6.,6.,.82,8,.041)
    for i in range(8):
        g.M=rot((i+.5)*pi*.25)
        g.box(p.black,(.91,0,0),(.11,.42,11.96))
        g.box(p.brass,(.953,0,0),(.052,.056,12.26))
        g.box(p.jade,(.93,.247,0),(.063,.107,12.))
        for s in (-1,1):
            g.disk(p.brass,.059,-6,6,.01,7,.004,pos(.962,s*.28,0))
            g.disk(p.gold,.018,-5.54,5.48,.008,5,.002,pos(.991,s*.173,0))
            if slim:continue
            for j in range(-4,5):
                x=s*.088;y=j*1.23
                g.box(p.blue,(.968,x,y),(.012,.067,.97))
                g.box(p.candle if (j*99+i*7)%12==0 else p.coal,(.98,x,y),(.012,.021,.527))
    g.M=Matrix.Identity(4)
    for z in (-5.89,-4.62,-3.16,.14,2.82,4.61,5.89):
        g.disk(p.brass,1.092,z-.063,z+.063,.97,8,.014)
        g.disk(p.black,1.185,z-.031,z+.031,1.,8,.014)
        if not slim:
            g.hoop(p.gold,1.118,z+.045,.018,16,4)
            for i in range(8):
                g.box(p.jade,(1.057,0,z-.11),(.161,.216,.278),rot(i*pi/4))
    return g

def vaulted(p,par=None,seed_n=75,port=3.75,aisle=False):
    """A resonator nave viewed from its transept, with multiple galleries."""
    rng=np.random.default_rng(seed_n)
    alt=[];sizes=[];orn=[]
    for d,x0 in enumerate((7.,9.41,13.45,17.58)):
        for s in (-1,1):
            for j in range(18):
                y=-14+2.64*j
                x=s*(x0+.63*sin(y*.28+d*2))
                alt.append((x,y,0))
                sc=rng.uniform(.56,.94)*(1.29 if j%6==0 else .91)
                sizes.append((sc,sc,2.6+.63*rng.random()))
                orn.append((0,0,pi/8*(j%2)))
    for i in range(43):
        a=TAU*i/43;sc=.44+.51*abs(cos(a*7))
        if aisle and abs(cos(a))<.42 and sin(a)<0:continue
        alt.append((18*cos(a),19+7.64*sin(a),0));sizes.append((sc,sc,2.87));orn.append((0,0,a))
    inst=Instances('Nave',tower(p),len(alt),par);inst.set(alt,orn,sizes)
    g=Geo()
    g.disk(p.husk,.172,-3.36,3.36,.104,10)
    g.disk(p.black,.11,-10.36,10.36,.07,10)
    g.disk(p.pat,.123,-6.96,6.96,.08,8)
    g.disk(p.gold,.049,-13.61,13.61,.017,9)
    for z in (-6.96,-3.71,-3.36,3.36,3.71,6.96):
        g.disk(p.brass,.195,z-.072,z+.072,.053,9)
    for i in range(4):
        g.M=rot(i*pi/2)
        g.box(p.brass,(.179,0,0),(.02,.015,6.611))
        g.box(p.candle,(.143,0,0),(.026,.011,9.219))
        g.box(p.husk,(.182,0,0),(.063,.041,1.92))
    n=1300
    x=rng.normal(0,7.,n);y=rng.uniform(-6.,17.,n)
    z=rng.uniform(12.5,17.5,n)*rng.choice((-1.,1.),n)
    scale=rng.uniform(.31,1.19,n)
    z-=np.sign(z)*np.minimum(4.,.003*x*x)
    pipes=Instances('Library of flutes',g,n,par);ys=y;ns=n
    pipes.set(arr(n,x,y,z),scl=arr(n,scale,scale,.635+.27*scale))
    # Crossing arcades with bridges hung like a great instrument.
    g=Geo()
    for i in range(4):
        r=port+1.6+i*.195
        g.hoop(p.gold if i==3 else p.black,r,.04*i,.034+(.084 if i==0 else 0),124,6)
    for sign in (-1,1):
        for j in range(26):
            a=sign*(.36+j*.043)+pi/2
            g.M=rot(a)
            r=port+1.72
            g.box(p.slate,(r+.51,0,0),(1.23,.124,.41))
            g.box(p.brass,(r-.021,0,.219),(.32,.152,.113))
            g.box(p.gold,(r+.015,0,.31),(.111,.033,.094))
            g.box(p.candle if j%5==0 else p.jade,(r+.271,0,.262),(.253,.041,.047))
            if j%2:continue
            g.tube(p.brass,[(r+.04,0,.15),(r+.312,.03,.36),(r+1.14,0,.031),(r+1.66,-.25,-.228)],.033,5)
    n=13
    arcades=Instances('Suspended archways',g,n,par)
    xx=np.arange(n)
    arcades.set(arr(n,0,xx*2.87-5.9,0),arr(n,pi/2,0.,0),arr(n,1+.11*np.sin(xx*1.75),1+.115*np.cos(xx*2.35),1))
    g=Geo()
    for j in range(23):
        for s in [-1,1]:
            g.M=pos(s*(6.54+.24*cos(j)),j*1.227-5.,0)
            for h in [-1,1]:
                x0=g.M[0][3];m=g.M.copy()
                zz=h*(3.82+1.26*aisle+.29*np.cos(j*2.1))
                g.tube(p.brass,[(-x0*t,0,zz+h*1.37*sin(pi*.5*t)) for t in np.linspace(0,1,21)],.023,6)
                for i in range(2):
                    y=-.083 if i else .083
                    g.tube(p.hair,[(-x0*t,y,zz+h*(1.28*sin(pi*.5*t)+1.3*(1-t)**3)) for t in np.linspace(0,1,20)],.007,4)
                for i in range(11):
                    t=(i+.35)/11
                    g.box(p.silk,(-x0*t,0,zz+h*1.37*sin(pi*.5*t)),(.035,.241,.072))
                    if (j+i)%5==0:g.ball(p.candle,(-x0*t,.03,zz+h*1.37*sin(pi*.5*t)),.042,7,4)
    g.build('Bridges in the rafters',par=par)
    box('Stone at the vanishing point',p.coal,(0,30,0),(110,.08,110),par=par)
    def retract(t,y=ys,n=ns):
        # Leave just the cross-vault lit while the seven strokes speak.
        gate=bend((t-5.62-.217*np.abs(x)-.056*y-.15*np.sin(4*x+3.36*y))/1.36)*(1-bend((t-11.24-.041*y+.1*scale)/1.72))
        opening=np.minimum(1.,np.maximum(.26,1-.061*np.abs(x)))
        pipes.set(arr(n,x,y,z+np.sign(z)*5.71*opening*gate))
    return retract

def stave(p,glowing=True):
    g=Geo()
    g.box(p.black,(0,.22,0),(.97,.32,.86))
    g.box(p.brass,(0,.041,0),(.958,.118,.991))
    g.box(p.etched if glowing else p.red,(0,-.041,0),(.937,.053,.87))
    g.box(p.silk,(.38,-.066,0),(.032,.031,.816))
    for i in [-1,1]:
        g.box(p.gold,(-.31,-.078,.313*i),(.102,.043,.057))
        g.box(p.silk,(i*.5,.192,0),(.107,.099,.188))
    g.box(p.blue,(0,.496,0),(.218,.24,.22))
    return g
class Letter:
    def __init__(self,p,par=None,nib=.022,seed_n=531):
        rng=np.random.default_rng(seed_n)
        brush=np.load(ROOT/'assets'/'word.npz')['brush']
        records=[]
        self.d=24.
        for i,row in enumerate(brush):
            lo=row[:,:2];b=row[:,2:]
            arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(lo,axis=0),axis=1))]
            arc/=arc[-1]
            nn=ceil(np.sum(np.linalg.norm(np.diff(lo,axis=0),axis=1))*.0069/nib)
            for j in range(nn):
                u=(j+.5)/nn;ix=int(np.argmin(abs(arc-u)))
                xy=lo[ix];ac=b[ix]
                r=ac*.0069
                # Axes of the polished plates, across and along the brush.
                beta=atan2(ac[1],ac[0])-pi*.5
                cols=max(1,round(np.linalg.norm(r)*2/(nib*2.71)))
                for k in range(cols):
                    v=2*(k+.5)/cols-1
                    x,y=xy+ac*v
                    height=2*np.linalg.norm(r)/cols
                    lead=.12*sin(j*.19+i+v*2.71)
                    length=nib*(1.012+lead)
                    records.append((i,u,v,(x-499)*.0069,(475-y)*.0069,beta,length,height))
        self.n=n=len(records)
        i,u,v,x,z,beta,l,h=np.asarray(records).T
        layers=np.array([.41,-4.05,1.22,-.65,3.07,-2.47,-3.21])
        y=layers[i.astype(int)]+1.25*np.sin(u*TAU*1.175+i*2.9)+.72*np.sin(u*pi*4+i)+.14*v
        y+=.18*np.sign(v)*np.sin(u*TAU*1.5+i)+rng.uniform(-.015,.015,n)
        # Inverse pinhole projection. Only one position reveals the inscription.
        f=(y+self.d)/self.d
        self.xyz=arr(n,x*f,y,z*f)
        self.strand=i;self.distance=u;self.v=v
        self.angle=beta
        self.lin=arr(n,l*f,.037*f,h*f)
        self.loose=rng.uniform(-1,1,n)
        self.delay=6.89+.191*i+.336*u+.093*np.sin(phase:=v*2.3+u*TAU*1.56)+.047*self.loose
        self.phase=phase
        self.leaves=Instances('A word in seven voices',stave(p),n,par)
        gg=Geo()
        gg.box(p.hair,(0,.62,0),(.04,1.24,.04))
        gg.box(p.gold,(0,.113,0),(.058,.056,.056))
        use=np.flatnonzero((abs(v)<.43)&(np.arange(n)%8==0))
        self.parent=par;self.p=p;self.ids=use
        self.rods=Instances('Returning rods',gg,len(use),par)
        # Delicate yellow-green fibres join the separate planes.
        g=Geo()
        for j in range(190):
            at=int(rng.choice(use))
            a=self.xyz[at];s=1 if a[0]>0 else -1
            b=a+np.array([s*rng.uniform(.12,1.16),rng.uniform(1.,4.),rng.uniform(-1.01,1.)])
            c=np.array([s*rng.uniform(4.27,6.4),rng.uniform(7.,13.5),rng.uniform(-3.,3.)])
            d=np.array([s*7.3,rng.uniform(7,18),c[2]+rng.uniform(-.68,.68)])
            g.tube(p.hair if j%3 else p.silk,[bez(a,b,c,d,u) for u in np.linspace(0,1,24)],rng.uniform(.0014,.0061),4)
        self.root=g.build('Wiring',par=par)
        spark=Geo();spark.ball(p.candle,(0,0,0),1,7,4)
        self.sound=Instances('Contact points',spark,n,par)
        print('PINS',n,flush=True)
    def move(self,t,hold=False,withdraw=None):
        n=self.n;i=self.strand;u=self.distance;v=self.v
        H=self.xyz
        lead=t-self.delay
        tick=bend((lead+1.57)/1.49)
        down=bend((lead-.01)/.336)
        wave=np.exp(-4.*np.maximum(0,lead))*np.sin(12.6*np.maximum(0,lead))
        run=t-11.31-.17*i-.114*u
        out=bend(run/.78) if not hold else 0.
        # Dark undersides store the previous phase. The check catches each blade.
        curl=(1-tick)*(1.9+.84*np.sin(i*3.+u*4.+t*.65+self.phase)+.136*self.loose)
        angle=(2.91-1.14*tick-1.77*down)+.29*wave+.171*self.loose*(1-tick*.77)+.149*np.sin(u*19+i*1.31+t*2.)-out*3.2
        r=np.sin(4*i+u*TAU+t*.39)
        x=H[:,0]+curl*(r+.31*v)+.041*wave+out*.251*np.cos(i)
        y=H[:,1]+(1-tick)*(1.8*r+.95*np.cos(2.*i+u*11+.54*t))+.332*wave+.51*out
        z=H[:,2]+curl*np.cos(9*u+3*i+.34*t)+out*.61*np.sin(i+v)
        tr=arr(n,x,y,z)
        if withdraw is not None:
            tr[:,1]+=withdraw(tr)
            y=tr[:,1]
        self.leaves.set(tr,arr(n,angle,self.angle+(1-tick)*2.3*r,.045*self.loose+.44*curl),self.lin)
        nt=self.ids
        self.rods.set(tr[nt],scl=arr(len(nt),.131,np.maximum(.05,(10.-y[nt])*.8),.131))
        pulse=np.exp(-((lead-.149)/.086)**2)+.25*np.exp(-((lead+3.21-.22*np.sin(7*u))/.136)**2)
        lam=np.minimum(1,bend((t-.2)/.89))*np.maximum(.00001,(.018+.006*self.loose)*pulse)
        self.sound.set(tr+np.array([0,-.03,0]),scl=np.maximum(lam,.000001))

def chamber_lights(p):
    b=sky('394753','3A2732','0D1120',.23)
    lights=[
      area('High ivory',(-3,2,8),(0,-2,0),'FFD7A0',1120,5.4,1.4),
      area('Salt rim',(6.21,.36,3.56),(0,-3,1),'8DBEFF',770,1.73,6.27),
      area('Rose edge',(-5,-3,-3.7),(-1,0,0),'FE6835',524,3.42,.96),
      area('Gold through grating',(1.12,8.14,4.9),(.93,2.86,1.4),'FFE5AA',624,4.17,1.9),
      area('Narrow skylight',(-3.81,-8.8,3.37),(1,2.6,-.5),'FFD899',240,5.9,.48),
      area('Sill across the chasm',(.11,3.09,-6.21),(2.16,-.41,2.84),'6BB5CC',314,3.,3.3),
      area('Rake along pillars',(-5.77,9.1,1.),(-7.,-.77,1.),'F5C185',297,2.26,.69),
      area('Opposite',(6.16,13,-.4),(8.,-.77,-1.),'9ACCFF',298,2.26,.47),
    ]
    return b,[(l,l.data.energy) for l in lights]

