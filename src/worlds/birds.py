"""A body that is a moving population. The rose and the new counterpoint."""
from stage import *
from worlds.abbey import seed
from worlds.moth import Luna,moth_materials
from worlds.stone import colours
from worlds.planetary import sprocket
from worlds.wingcut import passage
from worlds.choir import headon,figure,xy,rear
from choir_score import angle,trace
from lanes import Passage,focus,pen,night_centre,approach,HERO
VAULT=Path(os.getenv('ASTRA_VAULT',CACHE))
def frame(t):
    return VAULT/'murmur_v1'/f'{round(t*24):05d}.npz'
def shade_wings(p,night):
    for j,(col,albedo,lit) in enumerate([('FFAF52','FFF7CF',.82),('FFF5D5','FFC888',.31),('7AD4FA','77594B',.16)]):
        material=metal('Ash in the sun',albedo if night else ('3C130C','120F18','251214')[j],
                       .49 if night else .28,.27 if night else .59,.1 if night else .016,
                       emit=(col,lit*(2.61 if night else .006)))
        setattr(p,'wing%d'%j,material)
    p.rib=metal('Silk','FFE6B1' if night else '964426',.51,.22,.18,emit=('FFC577',.036 if not night else 1.11))
    p.body=metal('Abdomen','401616',.42,.26,.22)
    p.coral=metal('Underside','AB1F19',.42,.26,.32,emit=('FF4411',.077))
def farwing(p,kind,sign):
    g=Geo()
    mat=getattr(p,'wing%d'%kind)
    def add(m,l):
        pts=[(sign*x,y,z) for x,y,z in l]
        faces=[(0,j,j+1) if sign==1 else (0,j+1,j) for j in range(1,len(l)-1)]
        g.faces(pts,faces,m,False)
    a=(.026,.15,0.);b=(1.06,.666,-.054);c=(.878,.257,-.04)
    r=(.064,-.119,.024);v=(.642,.228,.10);k=(.707,-.089,.033)
    h=(.28,-.349,.012);d=(.576,-.539,-.013)
    add(mat,[a,v,b]);add(p.rib,[v,a,r]);add(mat,[v,r,k,(.826,.067,.013),c,(.964,.355,.023),(1.005,.54,.01),b])
    add(mat,[r,h,(.427,-.447,.03),d,(.627,-.476,.014),(.722,-.331,.013),(.732,-.248,.063),k])
    add(p.coral if kind==2 else mat,[(.429,-.368,.01),(.383,-.815,.056),d])
    add(p.rib,[a,(.693,.566,-.03),(.97,.668,-.012),b])
    add(p.rib,[(.15,.017,.052),(.799,.51,.033),(.172,.071,.029)])
    add(p.coral,[(.405,.19,.079),(.522,.243,.09),(.64,.183,.122),(.513,.144,.109)])
    add(p.rib,[(.319,-.223,.036),(.542,-.34,.041),(.337,-.19,.028)])
    return g
def farbody(p):
    g=Geo()
    g.ball(p.body,(0.,0.,0.),(.097,.4,.131),6,4);g.ball(p.rib,(0,.22,0.),(.119,.161,.126),6,4)
    g.faces([(0,.19,0.),(-.26,.48,.04),(-.085,.193,.0),(.085,.193,.0),(.26,.48,.04)],[(0,1,2),(0,3,4)],p.rib)
    return g

def compound(bank,pitch,yaw):
    # Rz(yaw) Rx(pitch) Ry(bank), in the XYZ convention used by Geometry Nodes.
    a,b=np.sin(bank),np.cos(bank);c,d=np.sin(pitch),np.cos(pitch);s,l=np.sin(yaw),np.cos(yaw)
    return np.stack((np.arctan2(c,d*b),np.arcsin(np.clip(d*a,-1,1)),np.arctan2(s*b+l*c*a,l*b-s*c*a)),axis=-1)
class Cloud:
    def __init__(self,p,first,night,key):
        with np.load(frame(first)) as st:
            k=st['kind'];self.n=len(k)
            self.size=st['size'];self.speed=st['w'];self.seed=st['phi']
        self.night=night
        self.lanes=Passage(key,self.size)
        self.active=np.arange(self.n)
        if key=='C04':self.active=np.delete(self.active,HERO)
        self.anchor=parent('The airborne theatre')
        self.anchor.rotation_euler.x=pi/2
        self.bodies=Instances('A little bronze',farbody(p),len(self.active),self.anchor)
        self.items=[]
        for j in range(3):
            ids=self.active[k[self.active]==j]
            for s in [-1,1]:
                unit=Instances('Insect %d %d'%(j,s),farwing(p,j,s),len(ids),self.anchor)
                self.items.append((s,ids,unit))
    def set(self,t,f):
        with np.load(frame(t)) as st:
            pos=st['p'];vel=st['v'];acc=st['a']
        # Shift each animal from its own integrated midpoint. One exposure
        # is much shorter than the neighbour refresh interval.
        dt=t-round(t*FPS)/FPS
        if abs(dt)>1.e-7:
            pos=pos+dt*vel+(.5*dt*dt)*acc
            vel=vel+dt*acc
        if self.night:approach(pos,t)
        self.lanes.guide(pos,vel,acc,f)
        u=self.seed+TAU*t*2.63*self.speed
        w=np.sin(u)+.177*np.sin(2.*u-.485)
        pitch=np.arctan2(vel[:,2],np.hypot(vel[:,0],vel[:,1]))
        yaw=np.arctan2(-vel[:,0],vel[:,1])
        flap=.82*w+.17
        bank=.79*np.tanh((acc[:,0]*np.cos(yaw)+acc[:,1]*np.sin(yaw))*.069)+.211*np.sin(u*.54)
        size=self.size*(1.21 if self.night else 1.75)
        if not self.night:
            dist=np.linalg.norm(pos-pos[45],axis=1)
            size*=.017+.983*bend((dist-.169)/.203+(t-22.04)*.48)
        j=self.active
        self.bodies.set(pos[j],compound(bank[j],pitch[j],yaw[j]),size[j])
        for s,idx,unit in self.items:
            orientation=compound(bank[idx]-s*flap[idx],pitch[idx],yaw[idx])
            unit.set(pos[idx],orientation,size[idx])
        return pos,vel

def horizon(p,night):
    # Flat water far below the aerial choreography. The reflection moves
    # continuously with the camera, beyond the reach of the last glint.
    m,t,out=shade('The channel')
    bs=node(t,'ShaderNodeBsdfPrincipled')
    assign(t,bs,'Base Color',rgba('040713' if night else '22203B'))
    bs.inputs['Metallic'].default_value=.68
    bs.inputs['Roughness'].default_value=.214
    co=node(t,'ShaderNodeTexCoord');mp=node(t,'ShaderNodeMapping')
    link(t,co,'Object',mp,0);mp.inputs['Scale'].default_value=(.48,2.9,.133)
    n=noise(t,1.12,.11,5,.491,mp.outputs['Vector'])
    b=node(t,'ShaderNodeBump');b.inputs['Strength'].default_value=.53;b.inputs['Distance'].default_value=.032
    assign(t,b,'Height',n);link(t,b,0,bs,'Normal');link(t,bs,0,out,0)
    g=Geo();g.box(m,(0,0,-11.85),(648.,613.,.23));g.build('The sea')
    r=np.random.default_rng(93)
    g=Geo()
    base=metal('Cliff','232231',.12,.48,.0,'0B0F17',.018,6.3)
    blue=metal('Scree','323856',.24,.33,.0,'110826',.042,1.8)
    # Bands of weathered sea mountains in silhouette.
    for j in range(11):
        g.M=rot(2.4*j)@pos(.18*j,.0,-j*.049)@rot(.71*sin(j*9.),'Y')
        g.lathe(base if j%3 else blue,[(1.71,-1.29),(.95,-.78),(.82,-.48),(.26,-.07),(.076,.01),(.01,.096)],8,sm=False)
    n=485
    loc=Instances('Skerries',g,n)
    a=r.uniform(0,TAU,n);radius=r.uniform(85.,164.,n)
    h=-9.84+radius*(.006+.008*np.sin(6*a)+.006*r.standard_normal(n))
    scale=radius*r.uniform(.013,.051,n)
    loc.set(arr(n,radius*np.cos(a),radius*np.sin(a),h),arr(n,.0,.0,a),arr(n,scale,scale,r.uniform(.8,3.6,n)))
    loc.ob.hide_render=True
    return mp

def heavens(p,night):
    bg,mp=skydome(ROOT/'assets'/('plumes.exr' if night else 'amber.exr'),.177 if night else .962,az=-1.693)
    sun((.46,.94,.65),'FFE2B4',1.63 if night else 2.83,2.7)
    area('Counterglow',(-4.,3.,1.72),(0,0,0),'FFC06D',203. if night else 442.,4.56,.36)
    area('Indigo raking',(3.2,-2.38,1.94),(0,0,0),'71B6FF',57.,1.35,4.17)
    if night:
        area('Warm air over the water',(-1.,-4.,.28),(0,0,0),'FFB379',79.,3.82,1.87)
        rng=np.random.default_rng(6129)
        n=3800
        x=rng.uniform(-88,88,n)
        z=rng.uniform(-12,85,n)
        g=Geo();g.ball(p.snow,(0.,0.,0.),1.,6,4)
        glint=Instances('First fixed stars',g,n)
        glint.set(arr(n,x,99,z),scl=np.minimum(.21,rng.exponential(.036,n)))
    return bg,mp

def build(k):
    night=k=='C07'
    p=colours();p.rim=p.soot;p.ink=p.coal
    shade_wings(p,night)
    bg,mp=heavens(p,night)
    sea=horizon(p,night)
    agents=Cloud(p,43. if night else 21.,night,k)
    if not night:
        ruby=seed(p).build('A single member')
        if k=='C04':skimmer=Luna(p)
        lamp=point((0,0,0),'FFC029',.5,.07)
    else:
        luna=Luna(p)
        clock=sprocket(p,.181,24,.038).build('One wheel of the city')
        from worlds.carrier import Carrier
        traveller=Carrier(luna,clock,p)
        glow=point((0,-.56,.08),'FF9D4B',.76,.21)
    def action(t,f,u):
        sea.inputs['Location'].default_value=(.26*f,.31*f,.18*f)
        pos,vel=agents.set(t,f)
        if k=='C04':
            # Moving through air at wing height; first in silhouette, then scattering.
            spread=smoother(-.11,4.52,f)
            turn=smoother(.15,6.24,f)
            tail=smoother(4.061,7.45,f)
            r=.869+10.81*spread-.94*tail
            a=.05+.53*sin(pi*turn)
            hero=V((pos[45,0],-pos[45,2],pos[45,1]))
            mark=smooth(1.29,4.09,f)
            aim=mix(hero,V((-1.24*(1.-spread),.0,.15+.17*sin(1.34*f))),mark)
            eye=aim+V((r*sin(a),-r*cos(a),-.156*r+.39*sin(.94*f)*spread))
            shoot(eye,aim,32.31+9.12*tail,1.03+.32*spread,aim,roll=7.1*cos(f*.891)-4.88*tail)
            skimmer.root.location=hero
            v=vel[45]
            skimmer.root.rotation_mode='QUATERNION'
            skimmer.root.rotation_quaternion=(rot(pi/2,'X')@rot(atan2(-v[0],v[1]))@rot(atan2(v[2],math.hypot(v[0],v[1])),'X')@rot(.39*sin(3.2*f),'Y')).to_quaternion()
            skimmer.root.scale=(focus(f),)*3
            skimmer.beat(t,freq=2.1,amp=1.1)
            (a,b,c),rho=pen(t,f,pos[HERO])
            ruby.location=(a,-c,b)
            ruby.hide_render=round(f*FPS)<109
            ruby.scale=(rho,)*3
            lamp.location=ruby.location+V((0.,-.16,0.));lamp.data.energy=.032+.59*tail
        elif k=='C05':
            headon(t,True)
            (a,b,c),rho=pen(t,f)
            ruby.location=(a,-c,b)
            ruby.scale=(rho,)*3
            lamp.location=ruby.location+V((0.,-.138,.02));lamp.data.energy=.656
            mp.inputs['Rotation'].default_value[2]=-1.89
        else:
            # Start at the scale of the regulator. A single flight opens into a
            # double orbit; the two oscillators write a different curve in the air.
            retreat=smoother(.19,4.65,f)
            hero=smoother(.06,3.12,f)
            lift=smoother(1.81,5.8,f)
            collect=smoother(6.11,9.38,f)
            spread=smooth(2.6,4.8,f)
            span=angle(t,'birds')
            pos0=V(night_centre(f))
            s,attitude,offset,lens,stop,roll,stretch=passage(f,t,retreat,hero,lift,spread,collect)
            luna.root.location=pos0
            luna.root.scale=(s,)*3
            luna.root.rotation_euler=attitude
            luna.beat(t,phase=7.87*(t-42.43)+2.03*hero,amp=.968)
            traveller.turn(t)
            glow.location=pos0+V((0.,-.4,-.086))
            aim=pos0*(1.-hero)
            eye=aim+offset
            shoot(eye,aim,lens,stop,pos0,roll=roll,stretch=stretch)
            mp.inputs['Rotation'].default_value[2]=-1.746-.389*lift
            bg.inputs[1].default_value=.51-.366*lift
    return action
