from stage import *
from worlds.garden import *
from cut import cut
class Splash:
    def __init__(self,p,fluid,seed=12):
        g=Geo();n=204;j=32
        g.grid(fluid,n,2*j+1,lambda i,j:polar(i*TAU/n,.12+j*.024,j*.009),loop=True,flip=True)
        self.crown=g.build('Sheet of liquid silver')
        self.n=n;self.j=j
        g=Geo();g.ball(fluid,(0,0,0),1,14,9)
        self.dust=Instances('Spindrift',g,83)
        rng=np.random.default_rng(seed)
        self.angle=TAU*np.arange(83)/83
        self.lag=rng.uniform(.03,.25,83)
        self.speed=rng.uniform(.28,1.3,83)
        self.rise=rng.uniform(.2,1.,83)
        self.diam=rng.uniform(.004,.021,83)
    def move(self,t,z,sz=1.,center=(0,0),energy=1.):
        x,y=center;u=clamp(t/1.1); j=self.j;n=self.n
        i=np.arange(n);a=TAU*i/n
        v=1-abs(np.arange(2*j+1)[:,None]-j)/j
        inner=np.where(np.arange(2*j+1)[:,None]>j,1,-1)
        wave=.085*np.sin(7*a+u*2)+.086*np.sin(4*a+2-u*3)+.045*np.sin(17*a-.45)
        crest=(np.sin(a*10+wave*5+u)+1.)**2*.057
        show=smooth(-.025,.12,t)*(1-smooth(.59,1.1,t))
        rr=.028+v*(.18+.34*u)*(1+wave*v*.66)+v**3*(.055+.13*u)
        zz= -.04+.107*np.exp(-v*6)*(1-u)+ v**2.42*energy*show*(.205+wave*.83+crest)
        rr+=inner*.009*show*v*np.sqrt(np.minimum(1,20*(1-v)))
        zz-=inner*.008*(1-v)
        xyz=np.stack([rr*np.cos(a),rr*np.sin(a),zz],axis=-1)
        place(self.crown.data,xyz)
        self.crown.location=(x,y,z-.21*smooth(.66,1.1,t))
        self.crown.scale=(max(.00001,sz*show),)*3
        b=t-self.lag
        dist=.175+(self.speed*(.88*b+.09))
        h=.07+energy*self.rise*(1.5*b+.18)-1.3*b*b
        s=sz*self.diam*bend(b/.055)*bend((h+.04)/.13)*bend((1.49-t)/.2)
        self.dust.set(arr(83,x+sz*dist*np.cos(self.angle),y+sz*dist*np.sin(self.angle),z+h*sz),
                      arr(83,0,np.arctan2(.95*self.speed,abs(1.5*self.rise-2.6*b)),self.angle),
                      np.maximum(.000001,arr(83,s,s,s*(1+.38*self.speed))))
class Pearl:
    def __init__(self,p,fluid):
        self.rig=parent('The first drop')
        g=Geo()
        g.lathe(fluid,[(max(.0001,cos(a)*(1-.18*sin(a))),sin(a)*1.14+.114*sin(a)**4) for a in np.linspace(-pi/2,pi/2,48)],72)
        g.ball(p.ruby,(.02,.0,-.19),.32,32,20)
        g.hoop(p.gold,.331,-.19,.024,40,6,pos(.02,0,0)@pos(0,0,-.19)@rot(.43,'Y')@pos(0,0,.19))
        g.ball(p.sun,(-.03,-.04,.21),.045,22,12)
        for i in range(11):
            g.ball(p.tin,polar(i*2.4,.5-.2*sin(i*3.5),.38*sin(i*41.3)),.02+.018*cos(i),12,6)
        self.body=g.build('A floating pupil',par=self.rig)
        self.high=ball('Offcut',fluid,(0,0,2.38),.15,20,10,self.rig)
        self.tiny=ball('Offcut',fluid,(0,0,2.9),.061,14,8,self.rig)
        self.time=0
    def move(self,t,base,x=0,y=0,rad=.168,fall=.113):
        u=clamp(t/.235)
        z=base+rad*(1.015-.60*u)-min(0,t)*fall*(6+.58*t)
        self.rig.location=(x,y,z)
        s=rad*(1-smooth(.02,.28,t))
        self.rig.scale=(s*(1+.54*u)+.000001,s*(1+.54*u)+.000001,s*(1-.76*u)+.000001)
        self.body.rotation_euler=(.07*sin(t*2),.13*cos(3*t),.75*t)
        return V((x,y,z))
def forecast_close(key):
    p=lacquer(palette());bg=studio(p)
    fluid=water(tint='DEF6FF',rough=.026)
    field=Garden(p,rad=9,near=2)
    mx,mul=background(p)
    motes=halo("Dusting",p.sun,1,6,0,0,-.1,4,124,(.0016,.0051))
    main=Pearl(p,fluid);splash=Splash(p,fluid);glow=point((0,0,1),'FF370A',1,.12)
    def draw(t,u):
        motes(t,.06,.026)
        hit=t-4.40
        off=hit-.6*field.y+.23*field.x-1.1*np.sin(.4*field.y+field.x*.6)
        a=bend((off+2.21)/1.77)*(1-bend((off-1.58)/2.26))
        press=np.where(off<0,0,np.sin(off*12)*np.exp(-3*np.maximum(0,off)))
        field.move(a,press)
        v=main.move(hit,.678-.095*press[0])
        glow.location=(.34,.23,.80);glow.data.energy=(.8*smooth(-1.8,-.3,hit)+5*exp(-hit*hit*12))
        splash.move(hit,field.h[0]+.224,.79)
        reveal=smoother(.35,2.63,t)
        dive=smoother(4.72,9.75,t)
        tgt=mix(v.z,.5*(v.z+.662),reveal*.96)
        target=V((0,0,mix(tgt,.725,smooth(.04,2.,hit))+-.01*reveal+.119*exp(-((t-1.58)/.53)**2)+.041*exp(-hit*hit*1.6)-.164*dive))
        focus=V((0,0,mix(v.z,field.h[0]+.186,smooth(-2.5,.48,hit))))
        eye=polar(-2.08+u*1.15,2.72+2.34*reveal+.5*dive+1.14*exp(-((t-2.5)/.84)**2)-1.16*exp(-((t-4.82)/.95)**2),target.z-.32+1.72*reveal+5.41*dive)
        shoot(eye,target,68-23*reveal+12*dive-5.9*exp(-((t-2.36)/.81)**2),.64-.28*reveal,focus=focus,roll=6*sin(u*TAU),stretch=1.08)
    return draw

def build(key):
    if key=='R04':return forecast_close(key)
    return weather(key)


from rain_clock import Basin,seeded
def run_in(points,u):
    if u>=0:return path(points,u)
    # Extend the first cubic for the half shutter before frame zero.
    a,b,c=map(V,points[:3])
    return bez(a,a+(b-a)/6,b-(c-a)/6,b,(len(points)-1)*u)

def weather(key):
    p=lacquer(palette())
    night=key in ('R01','R02','R03')
    clear=key in ('R07','R08')
    daylight=.12 if night else .4
    studio(p,daylight)
    fluid=water(tint='ECFAFF',rough=.028)
    if night:
        sky('080E1C','2A5465','080914',.38,.055)
        for l in D.lights:
            l.energy*=.37
        mx,mul=mist('3C6982',3.7,24,.89,power=.46)
        area("Blue back edge",(-2,4,4),(0,0,.5),'79C8FF',490,4,1.3)
    else:
        bg,mp=skydome(ROOT/('assets/air.exr' if key=='R07' else 'assets/sky.exr'),.285,az=-1.73)
        mx,mul=mist('92CED9',6.6,32,.83,power=.68)
    rad,near,relief={
        'R01':(7,2,0),'R02':(9,3,.12),'R03':(13,2,0),'R05':(18,5,.32),
        'R06':(26,1,.45),'R07':(27,3,.49),'R08':(27,3,.49)}[key]
    field=Garden(p,rad,near,relief=relief);x=field.x;y=field.y;n=field.n
    pavilions(p,n=80,dist=rad*1.72,mx=8)
    if key in ('R05','R07','R08'):ridges(p,rad*2.15)
    motes=halo('Harmonic dust',p.sun,1,14,0,0,-1.,8,500,(.002,.009))
    rng=np.random.default_rng(61);r=np.hypot(x,y);th=np.arctan2(y,x)
    # Every receiver has a clock; each temporal estimate uses prior arrivals only.
    obs=Basin(x,y)
    pulse=Geo();pulse.hoop(p.hot,1,0,.014,36,4)
    resonators=Instances("Tone ring",pulse,n)
    pupil=Geo();pupil.ball(p.sun,(0,0,0),1,48 if key=='R08' else 10,23 if key=='R08' else 6)
    strike=Instances('After-light',pupil,n)
    g=Geo()
    g.ball(fluid,(0,0,0),(1,1,1.52),14,7);g.ball(p.tin,(.24,.1,2.),.28,7,4)
    rain=Instances('Drops',g,n)
    rp=Geo()
    for j in range(13):
        a=j*2.4
        rp.tube(p.tin if j%4 else p.sun,[polar(a,.12,.04),polar(a,.26+rng.random()*.10,.16+rng.random()*.28)],.006,3)
        rp.ball(fluid,polar(a,.49,.42*rng.random()+.12),.015,6,4)
    catching=None
    if key in ('R05','R06','R07'):
        from worlds.spray import Catch
        catching=Catch(field,p,fluid,rain.src)
    else:
        plumes=Instances('Scattering',rp,n)
    dt=0.
    if key in ('R05','R06','R07'):
        # Back-lit spray in the distance adds parallax; the foreground rain is event-based.
        n2=(21400 if key!='R06' else 33200);g=Geo()
        # Backlighting through a short column of spray. Give the scattered
        # glint a taper behind the bright head. Optics still integrate the
        # motion of the entire curtain (including the dolly and defocus).
        veil,tree,out=shade('Virga in backlight')
        coord=node(tree,'ShaderNodeTexCoord')
        sep=node(tree,'ShaderNodeSeparateXYZ')
        link(tree,coord,'Generated',sep,0)
        z=sep.outputs[2]
        flash=node(tree,'ShaderNodeEmission')
        geo=node(tree,'ShaderNodeNewGeometry')
        alt=node(tree,'ShaderNodeSeparateXYZ')
        link(tree,geo,'Position',alt,0)
        # A warm reflection very close to the flower, replaced by bluish
        # white daylight further up. The heads flare at different heights.
        h=alt.outputs[2]
        hue=ramp(tree,mathnode(tree,'MULTIPLY',h,.28),[(0.,'FF9150'),(.128,'FFD599'),(.39,'DBF3FF'),(1.,'ADDFFF')])
        assign(tree,flash,'Color',hue)
        scatter=node(tree,'ShaderNodeObjectInfo').outputs['Random']
        glint=ramp(tree,scatter,[(0.,.39),(.45,.75),(.84,1.37),(1.,2.56)])
        glint=mathnode(tree,'MULTIPLY',glint,mathnode(tree,'SUBTRACT',1.,geo.outputs['Backfacing']))
        intensity=ramp(tree,z,[(0.,0.),(.063,1.34),(.154,1.55),(.38,.57),(.62,.355),(.794,.064),(.91,.027),(1.,0.)])
        assign(tree,flash,1,mathnode(tree,'MULTIPLY',glint,intensity))
        transmit=node(tree,'ShaderNodeBsdfTransparent')
        assign(tree,transmit,0,ramp(tree,z,[(0.,1.),(.07,.72),(.23,.82),(.75,.962),(1.,1.)]))
        gate=node(tree,'ShaderNodeAddShader')
        link(tree,transmit,0,gate,0)
        link(tree,flash,0,gate,1)
        link(tree,gate,0,out,0)
        veil.cycles.emission_sampling='NONE'
        g.lathe(veil,[(.0001,-.066),(.48,-.06),(.93,-.021),(1.,.018),(.94,.126),(.629,.38),(.446,.741),(.191,.91),(.0001,1.)],9)
        shower=Instances('Virga',g,n2)
        yy=rng.uniform(-21,32,n2);xx=rng.uniform(-23,23,n2)
        hh=rng.random(n2);speed=rng.uniform(6.,14.,n2);size=rng.uniform(.005,.019,n2)
        if key=='R06':
            # A second curtain, high overhead. The camera can pass through it.
            yy[15400:]=rng.uniform(-37.,26.,n2-15400)
            size[15400:]*=1.34
            speed[15400:]*=1.24
    if key=='R01':
        main=Pearl(p,fluid);splash=Splash(p,fluid,37)
        light=point((0,.13,1),'FF580B',1,.06)
        ob=area('Gap in storm',(1.2,-1.,2.),(0,0,1),'8ADCFF',52,.48,1.)
    if key=='R02':
        spls=[Splash(p,fluid,41+j) for j in range(5)]
        area('Runner edge',(5.85,2.91,4.9),(5.37,0,.6),'BBE2FF',504,6,.88)
        area('Runner gold',(5.,-1.,2.),(5.,0,.8),'FFBE7B',90,4.28,.48)
    if key=='R08':
        light=point((.05,.03,1),'FFA525',0,.01)
    def move(t,u):
        a0=62+(cut[key][0]-cut['R01'][0])+t  # weather score predates the extended cut
        motes(t,.16,-.09)
        if clear:
            # The sky empties. From this point even the light motes drop below the horizon.
            B.data.objects['Harmonic dust'].location.z=-14*smoother(1.82,5.2,11 if key=='R08' else t)
        amount,press,age,due,elapsed,ready=obs.response(a0)
        showering=key in ('R05','R06','R07')
        if showering:
            # Hold each particle's event index over the exposure. Keep
            # the articulation of the garden continuous about the impact.
            middle=round(t*FPS)/FPS if B.context.scene.get('stream_shutter',False) else t
            dt=t-middle
            if dt:
                _,_,age,due,elapsed,ready=obs.response(a0-dt)
                age=age+dt
                due=due-dt
                elapsed=elapsed+dt
        size=.066
        if key=='R01':
            hit=t-2.65
            tt=hit-.25
            delta=tt-.135*r
            amount=bend(delta/.74)*(1-bend((delta-1.04)/1.27))*np.exp(-.235*r)
            press=np.sin(18*hit)*exp(-4.05*max(0,hit))*np.asarray((hit>=0)&(r<.2))
            press+=.53*np.sin(delta*12)*np.exp(-3*np.maximum(0,delta))*(delta>0)
            age=hit-r*.18
            due=np.full(n,50.)
            v=main.move(hit,.888-.095*press[0],rad=.131,fall=.172)
            splash.move(hit,.883-.09*press[0]-.215*smooth(.23,.74,hit),.75,energy=.91)
            light.data.energy=.04+6*exp(-abs(hit)*2.8)+1.32*amount[0]
            h=mix(v.z+.084*(1-smooth(.02,1.01,t)),.951-.365*smooth(3.1,4.94,t),smoother(1.63,2.71,t))
            tgt=V((0,0,h))
            eye=polar(-1.19-.73*u,2.67+.69*smooth(.15,2.36,t)+1.67*smooth(1.92,5.58,t),h+.30+.68*smooth(0,2.5,t)+2.75*smoother(2.8,6.8,t))
            focus=V((0,0,mix(v.z,.9-.2*smooth(2.7,3.6,t),smooth(2.35,2.7,t))))
            shoot(eye,tgt,68-16*u,.94-.32*sin(u*pi),focus=focus,roll=-6+9*u)
        if key=='R02':
            # Trial strikes sweep left to right. These come before the sustained rain.
            xp=(x/2.12+1.)
            offset=.59+xp*1.31+abs(y)*.42
            age=t-offset
            due=np.where(age<=0,-age,50.)
            delta=age-.126
            amount=bend(delta/.53)*(1-bend((delta-.72)/.76))
            press=.95*np.sin(np.maximum(0,age)*19)*np.exp(-4*np.maximum(0,age))
            size=.121
            xx0=-2.12+(t-.59-.28)*2.12/1.31
            for z,s in enumerate(spls):
                i=int(np.argmin(abs(x-2.12*(z-1))+abs(y)))
                s.move(age[i],field.level[i]+.891-.235*smooth(.18,.56,age[i])-.08*press[i],.772,(x[i],y[i]),.86)
            shoot((xx0-.6,-5.81,2.12+.77*sin(u*2.86)),(xx0,0,.89),58,.42,roll=4.2-10*u)
        if key=='R03':
            size=.087
            dist=3.46+23.75*smoother(-.99,9.32,t)
            B.context.scene.world.mist_settings.start=3.8+(dist-3.46)*.86
            B.context.scene.world.mist_settings.depth=24+dist*.41
            shoot((.4+.82*sin(u*2.4),-3.4*(1-u)-.03,dist),(0,0,.41),49-11*u,1.17,roll=-25+77*u)
        if key=='R05':
            size=.092
            eye=run_in([(-6.1,-10,2.19),(-4,-4.63,1.48),(.32,.1,1.39),(6.31,3.8,2.42),(7.1,9.,6.48)],u)
            target=run_in([(-4,-6.7,.62),(-1.57,-1.2,.94),(4,2.3,.84),(7.7,7.44,.78),(6.85,11.2,.61)],u)
            shoot(eye,target,29+12*sin(pi*u),.6+.3*u,roll=-9+15*sin(5.7*u))
        if key=='R06':
            size=.104
            r0=TAU*.115*u
            eye=polar(-2.36+r0,7.41+28.96*ease(u),6.38+36.6*u)
            shoot(eye,(1,1,.3),37+10*u,.68,roll=21*sin(4*u-.88))
            B.context.scene.world.mist_settings.start=8+41*u
            B.context.scene.world.mist_settings.depth=26+17*u
        if key=='R07':
            size=.119
            # The shower shuts off. Pitch rises through the horizon and rolls over,
            # so the last image of the rain is held above the viewer.
            v=smoother(1.19,9.42,t)
            h=4.61-2.17*smooth(0,3.84,t)+.55*u
            eye=V((.49*cos(u*pi),-19.25+9.845*(u+.156*smooth(7.48,10.99,t)*(1-u)),h))
            tilt=-.48+.601*smoother(.0,5.47,t)+.173*sin(v*pi)-(.121+atan2(2.44,10.625))*smoother(6.32,10.99,t)
            tgt=eye+V((.03,cos(tilt)*10.902,sin(tilt)*10.902))
            shoot(eye,tgt,33-9.72*sin(pi*v),1.8,focus=13.3,roll=-5+185*smoother(3.1,9.22,t))
            mul.inputs[1].default_value=.86-.61*smooth(1.7,4.68,t)
            B.context.scene.world.mist_settings.depth=31
            bg.inputs[1].default_value=.23+.22*smooth(1.69,6.48,t)
        if key=='R08':
            # The continued opening is entirely driven by extrapolated forecasts.
            d=smoother(.35,9.72,t)
            v=smoother(.63,8.85,t)
            coast=.748*t*(1-smooth(.013,3.44,t))
            eye=V((sin(v*pi)*1.78-.49*(1-v),-(1-v)*9.4-.005+coast,2.99+10.94*sin(pi*d)**1.5-1.88*d+.05*t*(1-smooth(.0,3.38,t))))
            tgt=V((-.46*(1-v),1.22*(1-v)+coast,.55+.105*v))
            shoot(eye,tgt,33+41*smoother(5.9,9.64,t),1.8-.70*v,roll=180+92*d-degrees(atan2(eye.x-tgt.x,tgt.y-eye.y))-degrees(atan2(.03,10.625)),focus=mix(13.3,(V((0,0,.697))-eye).dot((tgt-eye).normalized()),smooth(0,2.21,t)))
            B.context.scene.world.mist_settings.start=6.6+8*sin(pi*d)
            mul.inputs[1].default_value=.25+.5*d
            B.context.scene.world.mist_settings.depth=31
            bg.inputs[1].default_value=.45
            # One body holds the note as we move inside it.
            amount[0]=max(amount[0],smooth(5.41,6.11,t));light.data.energy=2*smooth(8.35,8.99,t)
            emitpower(p.ruby,.5+5.43*smoother(8.24,8.81,t))
        field.move(amount,press)
        z=field.h
        age=np.maximum(-20,np.minimum(30,age))
        pulse_age=np.where(ready,elapsed-.84,age)
        zz=field.level
        rad=.28+.99*bend(np.maximum(0,pulse_age)/.7)
        rad*=bend((pulse_age+.01)/.041)*bend((.67-pulse_age)/.14)
        if key=='R01':
            rad*=np.exp(-.14*r)
            rad[r<.01]=.0
        # Short flashed annular fronts. Hidden between events under the black bed.
        in_bed=rad<.01
        if showering:
            # Unlike the next clock arrival, this circle remains near the
            # floor. An extinct ring should shrink in place.
            in_bed=np.zeros(len(rad),bool)
        resonators.set(arr(n,x,y,zz+.045-np.where(in_bed,2.,0.)),scl=np.maximum(.00001,rad))
        flash=amount**3*.077+.035*bend((.41-abs(age))/.25)
        if key=='R08':flash[0]=flash[0]*(1-smooth(5.8,6.67,t))+.19*smoother(8.46,8.98,t)
        strike.set(arr(n,x,y,z+.185),scl=np.maximum(.00001,flash))
        dh=np.minimum(due,3.5)
        radius=size*(.86+.35*np.sin(x*22+y*3.6))
        dr=radius*bend((2.58-due)/.71)
        h=zz+.85-.18*ready+6.85*dh-.74*dh*dh
        if key=='R02':
            h=zz+.968+2.95*dh-.24*dh*dh
            dr*=1.08
        rx=x+.063*dh;ry=y-.133*dh
        if key=='R06':
            # One drop was crossing the camera's entrance pupil on the rising crane.
            # Give only this flight a crosswind. Both offsets vanish at contact.
            headwind=(field.uv[:,0]==-1)&(field.uv[:,1]==-3)&(abs(a0+due-100.)<.1)
            rx[headwind]-=.33*dh[headwind]
            ry[headwind]-=.35*dh[headwind]
        if showering:
            # The falling front (not the centre) reaches the ruby on cue.
            # Blend the small correction away upstream of the macro lens.
            h+=(.008+1.52*radius)*bend((.74-dh)/.58)
            dr*=bend((age+.008)/.217)
        rain.set(arr(n,rx,ry,h),scl=np.maximum(.00001,dr))
        plume_t=bend(age/.53);strength=(.074+.94*plume_t)*bend((.51-age)/.198)*bend(age/.052)
        if key=='R01':strength*=0
        if key=='R02':strength[abs(y)<.21]*=0
        h=zz+.851-.19*ready-.479*plume_t**2+.105*np.sin(pi*plume_t)
        if catching:
            catching.move(age,z,radius,key=='R07' and middle>=3.53)
        else:
            plumes.set(arr(n,x,y,h),arr(n,0,0,field.phase),np.maximum(.00001,strength))
        if key in ('R05','R06','R07'):
            # Wrap a falling particle between frames and leave its trajectory
            # continuous while the shutter is open. Ease into the top of each layer.
            d=np.mod(hh*14-middle*speed,14)-dt*speed
            head=bend((14.-d)/1.41)
            if key=='R06':
                d[15400:]=11.+np.mod(hh[15400:]*37.-middle*speed[15400:],37.)-dt*speed[15400:]
                head[15400:]=bend((48.-d[15400:])/2.71)
            rad0=size_shower*(.67+.62*smooth(0.,3.,t) if key=='R05' else 1.29)*bend((108.61-a0-d*.095)/.44)*bend(d/.6)
            if key=='R06':
                rad0[15400:]*=bend((d[15400:]-11.)/3.5)
                rd=np.sqrt((xx-eye.x)**2+(yy-eye.y)**2+(d-eye.z)**2)
                rad0*=bend((rd-1.92)/3.12)
            wind=.018*np.sin(.43*yy+.7*t)+.023*np.sin(hh*135.+.36*xx)+.012*np.cos(xx*.782-.53*t)
            rx=xx+d*(.028+wind)+.026*np.sin(hh*37.+t*1.6)
            ry=yy-d*.011+.056*np.sin(.7*t+xx*.247)
            if key!='R06':
                dist=np.sqrt((rx-eye.x)**2+(ry-eye.y)**2+(d+.36-eye.z)**2)
                rad0*=bend((dist-.43)/1.02)
            rad0*=head
            streak=np.minimum(1.,rad0/.0095)*speed*(.033+.014*hh)
            if key=='R07':
                # All sprays including out-of-focus trails have faded before
                # the camera turns. Omit the invisible second curtain.
                shower.ob.hide_render=middle>2.81
                if middle>2.81:assert rad0.max()==0.
            shower.set(arr(n2,rx,ry,d+.36),
                       arr(n2,.011,.028+wind,0),np.maximum(1e-6,arr(n2,rad0*.356,rad0*.356,streak)))
    if key in ('R05','R06','R07'):size_shower=size
    move.field=field
    return move


def ridges(p,dist,seed=22):
    # Three shorelines with independently displaced strata interrupt the horizon.
    rng=np.random.default_rng(seed)
    g=Geo();n=3600
    theta=np.arange(n)*TAU/n
    def terrain(rng,base):
        fringe=np.zeros(n)
        for k in range(8):
            m=base*2**k
            h=rng.normal(0,1,m)
            f=np.arange(n)*m/n;i=f.astype(int)
            b=f-i; w=b*b*(3-2*b)
            fringe+=((1-w)*h[i]+w*h[(i+1)%m])*.596**k
        return fringe
    for layer,col in enumerate(('40565E','758993','A0A7AF')):
        freq=[13,19,11][layer];r=dist*(1+.53*layer)
        zz=(.027+layer*.0085+.009*terrain(rng,freq)*1.16+.021*np.sin(theta*5+layer*.4)**2+
             .019*(.64+.4*layer)*abs(terrain(rng,freq//3))) * r
        zz=np.maximum(zz,.021*r)
        mats=[emission('Sheet haze',col,.38+.043*j) for j in range(3)]
        folds=terrain(rng,19)
        xyz=[]
        for k in range(4):
            v=k/3.;rho=r*(.82+.19*v+.021*folds+.015*terrain(rng,29)*(1-v))
            xyz.append(arr(n,rho*np.cos(theta),rho*np.sin(theta),-3*(1-v)+zz*v))
        for k in range(3):
            g.grid(mats[k],n,2,lambda i,j:xyz[j+k][i],loop=True,sm=False)
        g.M=Matrix.Identity(4)
        for i in rng.integers(0,n,224):
            if abs(folds[i])<.94:continue
            reach=.011*r*(.2+abs(folds[i])*.42)
            g.M=pos(xyz[-1][i])@rot(theta[i])
            g.lathe(mats[0],[(reach*.29,-reach*.6),(reach*.056,reach*.57),(.001,reach*1.29)],6)
        g.M=Matrix.Identity(4)
    g.build('Edges of the inland sea')

