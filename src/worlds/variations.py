"""Three more ways to sense a world. Each organism has its own skeleton."""
from stage import *
from worlds.cornea import *
from cut import cut

def camera_array(p):
    g=Geo()
    # Pearlescent socket and a magnifying watch glass.
    g.lathe(p.iris,[(.137,-.74),(.412,-.627),(.748,-.42),(.902,-.18),(.991,-.083),
                   (.896,.136),(.76,.247),(.674,.25),(.592,.105),(.14,.081),(.137,-.74)],24)
    g.disk(p.black,.673,.095,.25,.436,28,.018)
    g.disk(p.silk,.714,.212,.271,.656,28,.013)
    g.ball(p.ink,(0,0,.051),(.65,.65,.322),26,14)
    g.hoop(p.silk,.524,.287,.028,26,5)
    g.hoop(p.white,.919,.036,.066,30,5)
    g.hoop(p.gold,.72,-.35,.033,24,5)
    g.hoop(p.ink,.873,.116,.063,30,5)
    for j in range(27):
        g.M=rot(j*TAU/27)
        g.box(p.silk,(.787,0,.191),(.14,.036,.054))
        g.box(p.quartz if j%4 else p.phosphor,(.545,0,.269),(.172,.027,.076))
        if j%3==0:
            g.ball(p.brass,(.994,0,.073),.063,7,5)
            g.tube(p.gold,[(1.,0,0),(.83,.026,-.23),(.711,.113,-.526),(.272,.061,-.706)],.025,4)
    g.M=Matrix.Identity(4)
    g.ball(p.ruby,(0,0,.227),(.356,.356,.317),30,16)
    g.hoop(p.gold,.363,0.,.013,36,5,pos(0,0,.227)@rot(.86,'X')@rot(-.36,'Y'))
    g.hoop(p.gold,.364,0.,.013,36,5,pos(0,0,.227)@rot(-.36,'Y')@rot(1.14,'X'))
    return g
def insect(key):
    p=deep()
    back,dust=watercolumn(p,144,-12,.79)
    p.shell=metal('Malachite','BBD383',.56,.208,.436,[(.29,'101415'),(.38,'173831'),(.52,'336A50'),(.618,'459475'),(.636,'DCF18D'),(.653,'689C7D'),(.76,'32453A')],.003,4.7)
    center=parent('A colony that looks in every direction')
    rng=np.random.default_rng(107)
    n=488
    order=np.arange(n)
    # Equal area spiral. Each socket is tangent to the body that carries it.
    az=order*(3.-sqrt(5))*pi
    cz=1-2*order/n
    st=np.sqrt(np.maximum(0,1-cz*cz))
    normal=arr(n,st*np.cos(az),st*np.sin(az),cz)
    roll=np.arccos(cz)
    scale=.143+.012*rng.uniform(-1,1,n)
    radii=2.414+.086*np.sin(az*11+.15*order)*st*st
    base=normal*radii[:,None]
    g=Geo()
    g.ball(p.shell,(0,0,0),2.37,92,48)
    g.build('Mantle',par=center)
    gg=Geo();gg.disk(p.silk,.063,0,1,.021,12,.004)
    gg.disk(p.ink,.102,0,.226,.015,10,.004)
    gg.hoop(p.gold,.078,.276,.009,12,5)
    gg.hoop(p.quartz,.112,.211,.014,12,4)
    stems=Instances('Each attached by one nerve',gg,n,center)
    eyes=Instances('Photoreceptors',camera_array(p),n,center)
    plume=Instances('A forest of flagella',hair(p),n,center)
    # Striated bronze rings inside each swelling socket.
    g=Geo()
    for i in range(9):
        z=i*.07
        g.hoop(p.iris if i%2 else p.gold,.082+.011*sin(i*1.77),z,.012,12,5)
    rings=Instances('Extensors',g,n,center)
    spark=ball('The object of attention',p.dawn,(1,2,3),.088,33,16,center)
    source=point((1,1,3),'F6FFE5',12,.171,center)
    area('High dichroism',(1.,-5.72,2.14),(0,0,0),'B8F3B5',328,3.4,.43)
    area('Lime',(-3.36,-1.32,-1.39),(0,0,1.),'53E1B8',374,2.74,.6)
    area('Grazing light',(-1.14,3.42,3.76),(0,0,2.03),'FFF0CB',110,2.7,.6)
    def target(s):
        return np.stack([3.24*np.sin(s*1.47-2.23),2.76*np.sin(s*2.134-.21),3.538+.81*np.cos(s*2.36)],axis=-1)
    def act(t,u):
        dust(t,.17,-.063)
        center.rotation_euler=(.036*t*t,-.051*t**2,.08*t**2)
        near=smooth(0.,1.23,t)
        focus=exp(-((t-2.44)/.89)**2)
        # Adaptation lag varies from pole to pole.
        sight=target(t-order*.0011-.067*st)
        rays=sight-base
        rays/=np.maximum(1e-8,np.linalg.norm(rays,axis=1)[:,None])
        onset=bend((t*4.28-1.21-roll*3.42)/2.41)
        return0=bend((t*4.28-6.77-roll*1.84)/2.67)
        length=.076+.443*onset+.026*np.sin(az*3.49+2.*t)+.192*(onset-return0)+.092*np.sin(az*5+2.3*t)*st
        pos=base+length[:,None]*normal
        heads=normal+.968*rays*onset[:,None]*(1.-.83*return0[:,None])
        heads/=np.linalg.norm(heads,axis=1)[:,None]
        turn=arr(n,0,np.arccos(np.clip(heads[:,2],-1.,1.)),np.arctan2(heads[:,1],heads[:,0]))
        turn[0,2]=mix(.17,turn[0,2],onset[0])
        eyes.set(pos,turn,scale+.035*onset-.025*return0)
        stems.set(base-.091*normal,arr(n,0,roll,az),arr(n,1.,1.,.11+np.maximum(.02,length)))
        rings.set(base-.041*normal,arr(n,0,roll,az),arr(n,1.,1.,.17+np.maximum(.02,length)))
        plume.set(base,arr(n,az+t,roll-pi*.48+.243*np.cos(4*t+az),az+.73),np.maximum(.001,.63*onset))
        spark.location=target(t)
        spark.scale=(.17+1.03*smoother(.78,1.93,t),)*3
        source.location=spark.location;source.data.energy=9.+17.*focus
        eye=path([(.021,-.19,3.15),(.87,-.56,4.64),(3.06,-2.24,6.91),(4.87,-7.34,7.78),(-2.14,-9.24,7.23)],u)
        aim=path([(0,0,2.512),(.33,.11,2.46),(.63,.16,1.36),(.15,0.,.21),(-.21,0,.071)],u)
        shoot(eye,aim,46.-24.04*smoother(.027,1.37,t)+6.39*smoother(2.79,4.51,t),
              1.02+.838*u,focus=aim+(eye-aim).normalized()*1.97*smoother(2.33,4.068,t),roll=-11-14.*sin(u*TAU))
    return act

def variation(key):
    if key=='B04':return insect(key)
    if key=='B05':return velvet(key)
    if key in ('B06','B07'):return nautilus(key)
    if key=='B09':return last_light(key)
    raise ValueError(key)

from filaments import Strands,Film
def membrane():
    m,t,out=shade('Stained capillaries')
    c=node(t,'ShaderNodeTexCoord')
    q=node(t,'ShaderNodeBsdfPrincipled')
    n=noise(t,1.641,.21,5,.49,c.outputs['Object'])
    v=node(t,'ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE')
    v.inputs['Scale'].default_value=16.
    link(t,c,'Object',v,'Vector')
    edge=ramp(t,v.outputs['Distance'],[(0.,.75),(.067,.01)])
    c=ramp(t,n,[(.14,'422B41'),(.289,'59153B'),(.42,'294D8A'),(.57,'589EAB'),(.66,'B7C7C2'),(.72,'DC8D85'),(.863,'E8422C')])
    mx=node(t,'ShaderNodeMixRGB')
    assign(t,mx,0,edge);assign(t,mx,1,c);mx.inputs[2].default_value=rgba('EDB765')
    link(t,mx,0,q,'Base Color')
    q.inputs['Coat Weight'].default_value=.31
    q.inputs['Roughness'].default_value=.19
    q.inputs['Metallic'].default_value=.376
    q.inputs['Emission Strength'].default_value=.23
    link(t,mx,0,q,'Emission Color')
    trans=node(t,'ShaderNodeBsdfTransparent')
    x=node(t,'ShaderNodeMixShader')
    x.inputs[0].default_value=.168
    link(t,q,0,x,1);link(t,trans,0,x,2)
    link(t,x,0,out,0)
    return m

def plumes(side,t,ns,nc,force=1.):
    # Propagating bend, integrated in arclength. A disturbance reaches the
    # distal margin after it passes the anterior root.
    s=np.linspace(0,1,ns)[None,:];q=np.linspace(0,1,nc)[:,None]
    wave=4.38*t-3.89*s-1.646*q+.127*side+.165*sin(3.3*t)
    bend_angle=.071+.886*force*np.sin(wave)*(.641+.49*s)+.092*np.sin(wave*2.12+q*6.+s)
    bend_angle+=.132*np.sin(q*19.41+wave*1.2)*s*s
    def arc(z):return np.c_[np.zeros(nc),np.cumsum((z[:,:-1]+z[:,1:])*.5,axis=1)]*(2.58/(ns-1))
    x=side*(.161+arc(np.cos(bend_angle)))
    z=.01+.104*np.sin(q*pi)-.154*q+arc(np.sin(bend_angle))+.031*(1.-q)*np.sin(s*13.67-t*3.43)
    y=.998-1.573*s**1.75-q*(2.132+.185*cos(2*t)-.637*np.sin(s*4.7))*(1-s*.999)**.67
    y+=.16*np.cos(s*18.-t*1.423)*s*q**4
    return np.stack([x,y,z],axis=2)
# Bank around a stable local meridian as we pass the zenith. The raw
# horizontal reference crosses the optical axis around exposure 65, swinging
# almost 24 degrees in one frame. Allocate the turn over two wing beats.
def approach(pts,u):
    # Continue the initial dolly through the opening half of the shutter.
    if u<0:return V(pts[0])+(V(pts[1])-V(pts[0]))*(.5*(len(pts)-1)*u)
    return path(pts,u)
def relative(t):
    e=approach([(1.19,2.54,2.36),(4.86,3.03,3.53),(3.9,1.26,7.89),(-.83,-2.71,8.81),(-3.83,-4.888,3.93)],t/4.)
    tgt=V((0,.684-1.923*smooth(0,1.91,t)+1.16*smooth(2.5,4.,t),0.))
    return e,tgt
def meridian(f):
    t=f/24.
    e,a=relative(t)
    r=e-a
    return degrees(atan2(r.x,-r.y))+12.-27.*sin(t*.25*2.81)
def bank(t):return span(meridian,t*24.,41.,89.,14.)
def span(direction,f,a,b,ramp):
    if f<=a or f>=b:return 0.
    def slope(x):return (direction(x+.1)-direction(x-.1))*5.
    def curve(x):
        # Exact integral of smoothstep. Speed and acceleration meet the
        # constant-speed section at the two end points.
        x=x/ramp
        return ramp*(x*x*x*(1.-.5*x) if x<1 else x-.5)
    p,q=direction(a),direction(b)
    u,v=slope(a),slope(b)
    top=(q-p-.5*ramp*(u+v))/(b-a-ramp)
    x=f-a
    result=p+u*x+(top-u)*curve(x)
    if f>b-ramp:result+=(v-top)*curve(f-b+ramp)
    return result-direction(f)
def velvet(key):
    p=deep()
    back,dust=watercolumn(p,419,-13.,.693)
    area('White opening',(3.1,1.2,4.),(0,0,0),'FFE5D9',310,2.8,.26)
    area('Chilly hem',(-3.4,-1.,-1.1),(0,0,0),'54A9FF',312,1.68,.5)
    rig=parent('A presence in a field')
    center=seed(p).build('Leading edge',par=rig)
    center.scale=(.167,)*3
    center.location=(0,.855,.118)
    center.rotation_euler=(1.06,.192,-.74)
    g=Geo()
    g.M=rot(-pi/2,'X')
    g.lathe(p.ink,[(.01,-1.86),(.064,-1.43),(.19,-.741),(.241,-.017),(.302,.517),(.271,.836),(.077,1.134),(.001,1.151)],52)
    for j in range(21):
        z=-1.34+.112*j
        r=.056+.192*max(0,1-((z-.231)/1.66)**2)
        g.hoop(p.gold if j%4 else p.white,r+.025,z,.013,26,6)
        g.lathe(p.iris if j%4 else p.pearl,[(r,z+.016),(r+.061,z-.031),(r+.051,z-.093),(r,z-.03)],29)
        if j%3==0:
            g.ball(p.dawn,(0,-r-.071,z-.047),.029,9,5)
    g.M=Matrix.Identity(4)
    for s in [-1.,1.]:
        g.tube(p.white,[(s*(.255+.122*sin(v*4.6)),.413+1.021*v,.144*sin(v*pi)-.193*v) for v in np.linspace(0,1,27)],np.linspace(.118,.002,27),8)
        g.tube(p.gold,[(s*(.291+.122*sin(v*4.47)),.394+1.056*v,.221*sin(v*pi)-.178*v) for v in np.linspace(0,1,27)],np.linspace(.039,.002,27),6)
        for j in range(9):
            g.ball(p.dawn,(s*.253,.664-j*.17,.154),.036,13,8)
    g.build('Spine in 21 sections',par=rig)
    rng=np.random.default_rng(18)
    skin=membrane()
    wings=[]
    for side in [-1.,1.]:
        wa=Film('Membrane',skin,85,73,rig,side==1.)
        ribs=Strands('Silver ribs',p.silk,25,85,5,rig)
        rim=Strands('Conductors',p.phosphor,4,85,5,rig)
        lam=Strands('Pleats',p.pearl,15,73,5,rig)
        fluff=Strands('Wake of hair',p.quartz,43,43,4,rig)
        glint=Geo();glint.ball(p.dawn,(0,0,0),1.,7,4)
        sparks=Instances('Response',glint,25*43,rig)
        wings.append((side,wa,ribs,rim,lam,fluff,sparks))
    n=82;tail=Strands('Harp tail',p.silk,n,91,4,rig)
    gleam=Strands('First harmonics',p.phosphor,8,91,5,rig)
    alpha=rng.uniform(0,TAU,n)[:,None];len0=rng.uniform(2.71,7.1,n)[:,None]
    length=rng.uniform(.0026,.0099,n)[:,None]
    # Small charges in the passing wave orbit the body before propagating rearward.
    field=Strands('Transverse field',p.bell,36,112,4)
    sky_ions=Geo();sky_ions.ball(p.phosphor,(0,0,0),1.,6,5)
    ions=Instances('Travelling charge',sky_ions,36*28)
    def act(t,u):
        dust(t,.113,.071)
        v=smoother(-.13,4.29,t)
        for side,wa,ribs,rim,lam,fluff,sparks in wings:
            xyz=plumes(side,t,85,73)
            wa.set(xyz)
            spine=xyz[::3]
            ribs.set(spine+.007*np.array([0.,0.,1.]),np.linspace(.011,.0027,85)[None,:])
            rim.set(xyz[[0,4,57,72]],np.linspace(.0092,.003,85)[None,:])
            lam.set(xyz[:,::6].transpose(1,0,2),np.linspace(.006,.002,73)[None,:])
            tuft=xyz[-1,::2][:,None,:]
            dist=np.linspace(0,1,43)[None,:]
            s=np.linspace(0,1,tuft.shape[0])[:,None]
            w=s*8.84+t*6.57-dist*4.6
            track=tuft+np.stack([dist*(.294*side*s+.263*np.sin(w)),-(1.2+.49*np.sin(s*13))*dist,
                                  dist*.283*np.cos(w)],axis=2)
            fluff.set(track,.0056*(1-.93*dist))
            shine=spine[:,::2]
            march=shine[:,:,0]*side*.963+shine[:,:,1]*.793+t*4.1
            size=.00298+.0147*bend((np.cos(march*2)-.22)/.772)
            sparks.set(shine.reshape(-1,3),scl=size.ravel())
        q=np.linspace(0,1,91)[None,:]
        wave=alpha+t*3.89+q*8.2
        x=(.053+.14*q+.63*q**1.62)*np.sin(wave)+.392*q*np.sin(2*t-6*q)
        y=-1.063-q*len0
        z=-.022+(.071+.496*q)*np.cos(wave)+q*.58*np.sin(3.47*t-1.22*q)
        fibers=np.stack([x,y,z],axis=2)
        tail.set(fibers,length*(1.-.94*q))
        gleam.set(fibers[[0,3,8,15,16,17,61,65]],.0061*(1.-.61*q))
        rig.location=(.166*sin(3*t),-1.7+4.16*v,.163*cos(t*4.38))
        rig.rotation_euler=(.17*sin(t*4.41),-.91*sin(t*1.73-.26),-.371+.827*v)
        a=(np.arange(36)*TAU/36)[:,None]
        h=np.linspace(-1,1,112)[None,:];phi=a+1.132*h+.43*t
        rho=3.87+1.28*np.cos(3.31*h+1.84*t+3*a)
        grid=np.stack([rho*np.sin(phi),h*11+np.sin(a)*1.76,rho*np.cos(phi)-4.71],axis=2)
        field.set(grid,.0062)
        ions.set(grid[:,::4].reshape(-1,3),scl=(.003+.036*bend((np.sin(3.75*t-5.*h[:,::4]+a)-.67)/.33)).ravel())
        e,offset=relative(t)
        eye=e+rig.location
        tgt=rig.location+offset
        shoot(eye,tgt,27.81-5.37*sin(pi*u),1.141,focus=rig.location,roll=12.-27.*sin(u*2.81)+bank(t),stretch=1.26)
    return act


def chamber(p,mode=0):
    """A septum between successive chambers of a logarithmic shell."""
    g=Geo()
    def turn(u,v):
        # The mouth of each tile folds back on the preceding one.
        th=.132*u+.015*sin(2*v+.6)
        k=exp(.161*th)
        rib=.449+.023*u+.052*u**6+.023*sin(v*2.+.62)
        r=1.+rib*cos(v)
        return V((k*r*cos(th)-1.,k*r*sin(th),k*rib*sin(v)-.021*sin(4*v)))
    bottom=2.24 if mode==0 else 1.66
    sweep=TAU-1.372 if mode==0 else TAU-.157
    # The upper aperture looks into the dark chamber and reveals its stone.
    ns=52
    angles=np.linspace(bottom,bottom+sweep,ns)
    g.grid(p.shell if not mode else p.wine,ns,9,lambda i,j:turn(j/8,angles[i]),flip=True)
    g.grid(p.ink,ns,5,lambda i,j:.963*turn(j/4,angles[i]))
    for a in (angles[0],angles[-1]):
        g.tube(p.gold,[turn(u,a) for u in np.linspace(0,1,11)],.013,6)
    for u in (0,.11,.927):
        g.tube(p.silk if u==.927 else p.brass,[turn(u,v) for v in angles],.011 if u<.5 else .017,5)
    for a in np.linspace(angles[0]+.09,angles[-1]-.09,14):
        g.tube(p.white if not mode else p.gold,[turn(u,a+.041*sin(u*pi)) for u in np.linspace(0,1,8)],np.linspace(.0041,.011,8),4)
    e=turn(.53,.0)
    g.tube(p.silk,[e,e+V((.059,.04,0)),e+V((.102,.058,.034))],(.021,.017,.006),6)
    g.ball(p.dawn if mode else p.red,e+V((.102,.058,.034)),.012,8,5)
    g.M=rot(-.34,'Z')@rot(.11,'X')
    g.disk(p.silk,.144,.176,.216,.106,27,.007,pos(.04,.076,.0))
    g.ball(p.velvet,(.039,.073,.169),.141,17,10)
    return g
def shell_path(u):
    eye=approach([(.12,-.295,.45),(.74,-.76,1.327),(-1.418,-1.84,2.631),(-.289,-1.657,6.923),(1.604,-1.418,12.35)],u)
    target=V((.361*sin(u*pi),-.187*sin(u*pi),.027))
    return eye,target
def shell_angle(f):
    u=f/96.
    e,t=shell_path(u)
    r=e-t
    return degrees(atan2(r.x,-r.y))+21.-32.*u
def nacre(t):return span(shell_angle,t*24.,8.,57.,13.)
def follow_shell(t):
    # Hold the high parallax turn while the live edge continues to grow.
    # Recover the lead over the open ocean before the first erasure.
    f=t*24.
    if f<=13. or f>=76.:return t
    return (f-6.61*(smoother(13.,49.,f)-smoother(49.,76.,f)))/24.
def shell_take(t):
    c=follow_shell(t)
    v=c*.25
    eye,target=shell_path(v)
    return eye,target,36.24-13.46*smoother(.07,2.578,c)+6.2*v,1.584,21.-32.*v+nacre(c)
def erasure(t,u):
    sh=.517*sin(t*3.81)
    eye=path([(1.604,-1.418,12.35),(1.686,-3.127,9.221),(-1.387,-5.517,9.74),(-2.119,-2.17,8.331),(-.32,-.163,1.533)],u)
    aim=V((.107*sh,0,.051*sh))
    return eye,aim,29.02+9.68*smoother(2.81,5.33,t),1.271,-11.-22.*sin(t*1.47)
def round_turn(t):
    # Bridge the pull out and the return before the first memory breaks off.
    # Each end inherits its shot's pose and tangent. Time is shell-local.
    span=20./24.
    u=(t-4.)/span+.5
    q=1.-u
    a=4.-.5*span
    b=.5*span
    x=1./256.
    left,right=shell_take(a),erasure(b,b/5.)
    after,before=shell_take(a+x),erasure(b-x,(b-x)/5.)
    s=smoother(0.,1.,u)
    c=span*u*q**3*(1.+3.*u)/x
    d=span*q*u**3*(1.+3.*q)/x
    return tuple(mix(l,r,s)+c*(dl-l)+d*(dr-r) for l,dl,dr,r in zip(left,after,before,right))
def remnant(camera,rig,center,t):
    # Extrapolate the next shot backwards in three dimensions. The last
    # chamber comes loose from the shell, one turn away from being a pupil.
    f=t*24.
    center.rotation_mode='QUATERNION'
    q=Euler((1.241,0.,.496*(t+4.))).to_quaternion()
    center.rotation_quaternion=q
    if f<=90.:return
    s=smoother(90.,118.,f)
    d=t-5.
    v=11.1+d
    head=Euler((-.27,-.16,4.016+.472*d)).to_quaternion()
    bead=Euler((1.08,.43*sin(1.93*v),.23+.48*cos(2.349*v))).to_quaternion()
    p=head@V((.052*sin(1.136*v),.029*cos(1.754*v),.179))
    eye=V((.89,-1.58,5.11))
    lens=(V((0.,0.,.177))-eye).to_track_quat('-Z','Y')@Quaternion((0,0,1),radians(-24.))
    pole=rig.rotation_euler.to_quaternion()
    view=camera.rotation_quaternion.copy()
    # Transfer the pose in the other camera's coordinates, including its
    # perspective, instead of resizing either surface.
    reach=0.101/0.177
    pupil=(lens.inverted()@(p-eye))*reach
    world=rig.location+pole@center.location
    goal=world-view@pupil
    camera.location=camera.location.lerp(goal,s)
    camera.data.lens=mix(camera.data.lens,47.,s)
    camera.data.dof.focus_distance=mix(camera.data.dof.focus_distance,-pupil.z,s)
    rot=pole.inverted()@view@lens.inverted()@head@bead
    center.rotation_quaternion=q.slerp(rot,s)

def nautilus(key):
    p=deep()
    sky('912512','391211','0B0613',.152)
    p.shell=metal('Accreted bone','F9DAA1',.267,.294,.417,[(.12,'33132D'),(.32,'9C382A'),(.497,'F4B683'),(.664,'FFF1D3'),(.727,'63A29B'),(.828,'592930')],.0026,7.91,aniso=.41)
    p.memo=metal('Held charge','FF3557',.17,.147,.52,'A60423',.0014,9.67,('FF4213',1.687))
    m,tree,out=shade('Iron sea')
    co=node(tree,'ShaderNodeTexCoord').outputs['Generated']
    n0=noise(tree,6.22,.823,7,.694,co)
    c=ramp(tree,n0,[(.115,'06030D'),(.312,'130917'),(.41,'2C0D19'),(.529,'52132C'),(.641,'86343E'),(.709,'EB9651'),(.831,'4C1C43')])
    e=node(tree,'ShaderNodeEmission');assign(tree,e,0,c);e.inputs[1].default_value=.469
    link(tree,e,0,out,0);m.cycles.emission_sampling='NONE'
    ocean=ball('The colour of time',m,(0,0,0),33.,64,32)
    sweep=halo('Silt',p.dawn,.49,12.,0,0,-7.,9.7,3161,(.0015,.0091))
    area('Pale line',(-2.6,3.1,2.94),(0.,1.36,0),'FEEBCD',537,2.6,.69)
    area('Tidal cold',(-3.,-1.8,.514),(0,0,.313),'8CDEFF',481,1.22,3.11)
    area('Inner red',(3.12,-1.72,1.69),(0,0,0),'FF9974',223,3.8,.753)
    area('Cave light',(1.1,3.25,-4.9),(-1.,1.037,.056),'FDCB99',956,4.87,.49)
    rig=parent('Memory of the spiral')
    rng=np.random.default_rng(98)
    n=154;indices=np.arange(n);pitch=.1319
    a0=1.28
    phase=a0+(indices-(n-1))*pitch
    rad=2.361*np.exp(.161*(phase-a0))
    mats=[]
    for mode in (0,1):
        live=np.flatnonzero(((indices%13)==5)==bool(mode))
        group=Instances('Septa',chamber(p,mode),len(live),rig)
        mats.append((group,live))
    br=Geo();br.ball(p.memo,(.037,.075,.259),.072,15,9)
    br.hoop(p.silk,.083,.259,.009,16,5,pos(.037,.075,0))
    memory=Instances('Memories',br,n,rig)
    # The mouth turns into a fan of curled, sensitive filaments.
    tips=Strands('Floating tentacles',p.pearl,31,81,6,rig)
    strings=Strands('Hair on the mouth',p.silk,93,81,4,rig)
    fly=Geo();fly.ball(p.phosphor,(0,0,0),1.,11,7)
    feelers=Instances('Light tips',fly,31,rig)
    a=TAU*np.arange(31)[:,None]/31
    q=np.linspace(0.,1.,81)[None,:]
    lengths=rng.uniform(1.3,3.39,31)[:,None]
    p0=rng.uniform(.71,1.37,31)[:,None]
    extra=Geo();extra.ball(p.pearl,(0,0,0),(.077,.026,.005),8,4)
    chips=Instances('Shedding',extra,1463,rig)
    ii=rng.integers(43,n,1463);dirs=rng.uniform(-1.,1.,(1463,3))
    move=rng.uniform(.8,1.4,n);init=rng.random(n)
    center=seed(p).build('The original moment',par=rig)
    center.scale=(.101,)*3;center.location=(0,0,.08)
    center.rotation_euler.x=1.241
    def act(t,u):
        a=t if key=='B06' else t+4.
        s=a/9.
        sweep(a,.25,.081)
        ocean.rotation_euler.y=.24*a
        ocean.rotation_euler.x=.091*cos(1.92*a)
        # A gradual accretion, one eviction, one attempt to recover it.
        seen=.32+.813*smoother(-.17,3.62,a)
        fall=smoother(4.148,5.517,a)
        once=smoother(5.516,6.723,a)
        slip=smoother(6.914,8.842,a)
        limit=seen-.781*fall+.774*once-1.269*slip
        place0=indices/n
        death=bend((place0-limit-.019*init)/.126) if a>=4 else np.zeros(n)
        grow=bend((seen-place0+.01)/.127)
        z=death*(.362+move)*np.sin(phase*1.29+init+3.23*a)
        theta=phase+death*(.341*move+.663*(a-4.)*.217)
        r=rad*(1+death*(.681+.424*move))
        x=r*np.cos(theta);y=r*np.sin(theta)
        xyz=arr(n,x,y,z)
        rotation=arr(n,.021*np.sin(phase*4.+a)+1.34*death*move,death*(1.35+init*2.),theta+death*2.8)
        f=rad*grow*(1.-.961*death)*(1.-smoother(8.021,8.791,a))
        mag=np.maximum(.000001,f)
        for group,l in mats:group.set(xyz[l],rotation[l],mag[l])
        power=1.-bend((place0-limit+.091)/.145)
        memory.set(xyz,rotation,np.maximum(.000001,rad*power*(1.+.056*np.sin(80*place0-a*7.3))))
        shatter=death[ii]*(1.-death[ii])
        chips.set(xyz[ii]+dirs*(.03+death[ii,None]*1.629),dirs*a*3.19,np.maximum(.00001,shatter*3.79))
        tail=theta[-1]+.093
        origin=xyz[-1]+np.array([cos(tail+pi/2),sin(tail+pi/2),0.])*.189
        reach=1.113+np.sin(1.716*a-3.*q)*.364
        w=a*2.13-3.41*q+1.21*np.cos(a*1.4)
        b=.609+.287*np.sin(9*q+a*2.32)*q+.247*np.sin(6.*q+p0)
        dr=np.cos(w*.321+a+2.6*q+p0)*q*.328+.74*np.cos(a*.182+TAU*np.arange(31)[:,None]/31)
        dr+=.181*np.cos(w+q*2.9)*p0
        along=lengths*(q+.223*q*np.sin(5*q+p0*2.6+a*.8))
        zz=b*np.sin(TAU*np.arange(31)[:,None]/31+a*.32)+.369*np.sin(w+p0*4.19)*q+.24*np.sin(q*8.23+a)
        tipscale=mag[-1]/rad[-1]
        tuft=np.stack([np.cos(tail)*dr-np.sin(tail)*along,np.sin(tail)*dr+np.cos(tail)*along,zz],axis=2)
        tuft=origin+tipscale*tuft
        tips.set(tuft,np.maximum(1e-6,.038*p0*(1.01-q**.731)*tipscale))
        fine=np.repeat(tuft,3,axis=0)
        fine[:,:,2]+=tipscale*.163*q*np.sin(9.41*q+np.arange(93)[:,None]*1.7)
        strings.set(fine,np.maximum(1e-6,.0087*(1.1-q)*tipscale))
        feelers.set(tuft[:,-1,:],scl=np.maximum(.000001,.022*tipscale*p0[:,0]))
        rig.location=(0,-.384*sin(a*.642),0)
        rig.rotation_euler=(.28*sin(a*1.517)+.33,-.32*sin(a*.971),-.38+.493*a-.807*fall+.667*once-.951*slip)
        center.rotation_euler.z=.496*a
        if abs(a-4.)<10./24.:take=round_turn(a)
        elif key=='B06':take=shell_take(t)
        else:take=erasure(t,u)
        eye,aim,lens,stop,roll=take
        camera=shoot(eye,aim,lens,stop,roll=roll)
        if key=='B07':remnant(camera,rig,center,t)
    return act


def last_light(key):
    # The same drop used on the first frame of the rain. Until the thin neck
    # breaks, the last glint of the eye is still suspended in the crown.
    from worlds.garden import lacquer,studio,Garden,pavilions
    from worlds.rain import Pearl
    p=lacquer(palette())
    studio(p,.12)
    water_mat=water(tint='ECFAFF',rough=.028)
    bg=sky('080E1C','2A5465','080914',.38,.055)
    for l in D.lights:l.energy*=.37
    mx,mul=mist('3C6982',3.7,24,.89,power=.46)
    area('Blue back edge',(-2,4,4),(0,0,.5),'79C8FF',490,4,1.3)
    field=Garden(p,7,2)
    pavilions(p,80,7*1.72,8)
    field.move(np.zeros(field.n),np.zeros(field.n))
    motes=halo('Harmonic dust',p.sun,1,14,0,0,-1.,8,500,(.002,.009))
    drop=Pearl(p,water_mat)
    point((0,.13,1),'FF580B',.04,.06)
    area('Gap in storm',(1.2,-1.,2.),(0,0,1),'8ADCFF',52,.48,1.)
    arc=area('Exiting the lens',(-.67,.24,4.15),(0,0,3.58),'B8EFF6',3.7,.77,.062)
    rim=area('Under the lid',(1.89,.52,3.27),(0,0,3.68),'FBBE71',3.1,1.83,.107)
    lamps=[(l,l.energy) for l in D.lights]
    g=Geo();n=51;m=41
    g.grid(water_mat,n,m,lambda i,j:polar(i*TAU/n,1,j),loop=True)
    neck=g.build('Pinching')
    # Rim of the closed lid, now seen from beneath.
    g=Geo()
    g.disk(p.black,.783,3.99,4.816,.084,48,.018)
    g.lathe(p.tin,[(.057,3.98),(.073,3.861),(.116,3.87),(.294,3.98),(.546,4.125)],51)
    for i in range(21):
        g.M=rot(i*TAU/21)
        g.tube(p.brass,[(.095,0,3.861),(.231,.04,3.903),(.452,.085,3.933),(.725,.144,4.117)],.013,6)
        g.ball(p.blue,(.181,.01,3.893),(.082,.026,.037),14,8)
    lid=g.build('Closed for good')
    def draw(t,u):
        sound=smoother(0.,2.361,t)
        motes(t-3,.16,-.09)
        hit=t-5.65
        v=drop.move(hit,.888,rad=.131,fall=.172)
        drop.body.rotation_euler.z+=.537*(1-sound)
        for lamp,watts in lamps:
            lamp.energy=watts*sound
        arc.data.energy=4.72*sound*(1.-smoother(1.592,2.98,t))
        rim.data.energy=7.16*sound*(1.-smoother(1.719,2.831,t))
        bg.inputs[1].default_value=.38*sound
        emitpower(p.ruby,.026+.474*sound)
        emitpower(p.sun,5.*sound)
        mul.inputs[1].default_value=.89*sound
        # Squeeze the final liquid bridge to a point.
        a=TAU*np.arange(n)[None,:]/n
        z=np.linspace(v.z+.073,3.893,m)[:,None]
        b=np.linspace(0,1,m)[:,None]
        radius=.052+.044*np.exp(-b*9)+.031*b**6-.054*np.sin(pi*b)**.6*smooth(.42,1.43,t)
        r=radius*(1-smooth(1.21,1.734,t))
        place(neck.data,np.stack([r*np.cos(a),r*np.sin(a),z+np.zeros_like(a)],axis=2))
        neck.hide_render=t>1.683
        lid.hide_render=t>2.49
        follow=smoother(.14,3.178,t)
        d=.848+1.822*follow
        target=V((0,0,v.z-.048+.132*follow+.029*exp(-((t-1.491)/.67)**2)))
        eye=polar(-1.52+.33*follow,d,target.z-.21+.51*follow)
        shoot(eye,target,65+3*follow,1.77-.83*follow,focus=V((0,0,v.z-.029+.029*follow)),roll=-19+13*follow)
    return draw

