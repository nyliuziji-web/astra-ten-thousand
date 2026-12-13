"""The first mathematical building. Architecture, escapement and pen."""
from stage import *
from worlds.stone import colours,city,arcade,ribs,stair,theatre_floor
from worlds.planetary import Compass,sprocket
from worlds.choir import headon,figure,xy,aperture
from choir_score import angle,trace,RAD

def bridge(p):
    g=arcade(p,True);o=g.build('At the entrance')
    o.location=(0.,-5.12,-2.54);o.scale=(4.58,)*3
    g=arcade(p,True);o=g.build('At the second entrance')
    o.location=(0.,-9.25,-1.423);o.scale=(2.51,)*3
    return o
def satellites(p):
    rng=np.random.default_rng(10240)
    gears=[]
    for j in range(2):
        n=[61,42][j]
        g=sprocket(p,.25,24,.068)
        track=Instances('Other clocks',g,n)
        az=np.linspace(0,TAU,n,endpoint=False)+.7*j
        r=2.69+1.2*j+.14*np.cos(az*11+.7*j)
        x=np.cos(az)*r;y=np.sin(az)*r
        z=-1.12+.24*np.sin(az*4.7)-.122*j
        sc=.49+.38*np.sin(az*7.2+.33)**2
        sgn=(-1.)**np.arange(n)
        speed=rng.uniform(.79,1.23,n)
        gears.append((track,n,x,y,z,az,sc,sgn,speed))
    colossi=[]
    for i in range(21):
        a=TAU*(i+.51)/21;sz=.47+.38*sin(1.04*i+.55)**2
        if abs(cos(a))<.35 and sin(a)<0:continue
        w=6.103+1.05*cos(a*6)
        b=parent('Wheel palace',at=polar(a,w,-.41+.71*sin(7.1*a)))
        b.rotation_euler=(pi/2.,0.,a-pi/2.+.15*sin(a*4))
        disk=sprocket(p,sz,36,.107).build('Wheel of the city',par=b)
        g=Geo();g.disk(p.ash,.108,-.71,.28,.047,32,.007)
        g.disk(p.line,.05,.21,.33,.013,24,.004)
        g.hoop(p.soot,sz*1.17,-.123,.067,84,7)
        g.hoop(p.line,sz*1.17,-.054,.008,96,7)
        g.box(p.ash,(0,-sz*.44,-.245),(.165,sz*2.91,.17))
        g.build('Axle',par=b)
        colossi.append((disk,sz))
    def draw(t):
        a=angle(t,'wheel')
        for j,(disk,sz) in enumerate(colossi):
            disk.rotation_euler.z=a*(-1)**(j%2)*.118/sz
        for g,n,x,y,z,az,sc,sgn,speed in gears:
            s=bend((t-38.09-.31*np.sin(3*az))/4.71)
            lift=s*speed*(2.92+2.83*np.sin(az*7)**2)
            if n==61:lift*=.12+.88*bend((abs(az-.92)-.396)/.145)
            tilt=.69*s*sgn*speed
            g.set(arr(n,x+s*.24*np.sin(az*11+t),y,z+lift),
                  arr(n,pi/2*s+tilt,.12*np.cos(az*3.3)+tilt,az+sgn*a*speed),sc)
    return draw
def light(p,k):
    bg,mp=skydome(ROOT/'assets/dusk.exr',.318,az=-1.85)
    sun((-.57,.84,.645),'FFDB9E',10.9,1.59)
    sun((.39,-.17,1.62),'76ACFF',1.58,41.)
    area('In the open',(-1.,1.82,7.),(0,0,0),'FFDBC8',124,6.39,4.31)
    area('Blue on the stone',(.42,-1.84,3.),(0,0,0),'94BDFF',53,4.83,2.48)
    area('Light on the teeth',(2.09,.72,1.1),(0,0,0),'FFBA5E',68,2.11,.21)
    area('Eaves',(-3.73,-1.,.91),(0,0,0),'EC9B52',163,4.93,.32)
    mx,mul=mist('ACB9D8',6.23 if k!='C05' else 12.42,23.8,.684,power=.453)
    return bg,mp,mx
def build(k):
    p=colours();p.rim=p.soot;p.ink=p.coal
    bg,mp,mx=light(p,k)
    layers=city(p);theatre_floor(p)
    blink=point((0,0,.71),'FF4B03',.0,.32)
    draw=satellites(p)
    if k=='C03':arch=bridge(p)
    compass=Compass(p,k)
    if k=='C06':
        from worlds.moth import Luna
        luna=Luna(p)
        from worlds.carrier import Carrier
        traveller=Carrier(luna,compass.crown,p)
    dust=halo('Pollen and sand',p.snow,1.3,9.,0,0,-2.,6.,675,(.0005,.0041),seed=481)
    def action(t,f,u):
        dust(f,.27,.135);draw(t)
        layers(t)
        tip=compass.set(t)
        if k=='C05':
            headon(t)
        elif k=='C03':
            enter=1.-(1.-min(1.,f/5.2))**2
            dur=smooth(1.13,6.85,f)
            sweep=smoother(2.,7.43,f)
            d=12.43-8.73*enter-1.74*dur
            arc=-pi/2+.89*dur+.41*sweep
            eye=polar(arc,d,1.49-.84*sin(pi*.99*dur)+1.64*sweep)
            aim=V((.133,-.082,.328+.51*(1-smooth(.89,3.18,f))))
            aim+=.14*sweep*(tip-aim)
            focus=V((0.,-2.03*(1.-dur),.42))
            # Start on the city axis. Climb onto the planet's carriage,
            # lower the centre to show the light underneath the nib, then
            # ride with the red bead into the thorax of the first moth.
            ride=smoother(3.77,5.8,f)
            lock=smoother(6.17,6.957,f)
            arm=polar(pi/2+angle(t,'wheel'),1.,.404)
            on=mix(arm,tip,.346+.654*lock)
            on.z-=.15*(1.-lock)
            eye+=.99*ride*(on-V((.133,-.082,.328)))
            aim=mix(aim,on,ride)
            focus=mix(focus,tip,smoother(3.65,5.12,f))
            lens=28.+13.75*sweep-4.94*smoother(3.88,5.71,f)
            window=B.context.scene.world.mist_settings
            window.start=4.05+3.71*(1.-enter)
            shoot(eye,aim,lens,.665,focus=focus,roll=7.3-13.4*dur)
        else:
            # Follow the regulator as the restraining forks lift free.
            h0,d0,l0,y0,r0=aperture(36.)
            d=smoother(-.04,2.53,f)
            whip=smoother(2.33,6.64,f)
            rise=smooth(2.084,4.16,f)
            pivot=V((0.,0.,.418))
            crown=V((0.,0.,compass.crown.location.z))
            luna.lift(t,crown)
            traveller.turn(t,crown)
            aim=mix(V((0.,y0,0.)),pivot,d)
            aim=mix(aim,crown,rise)
            rad=.034+1.2861*d+1.66*whip-.868*smooth(5.55,7.71,f)
            phi=-pi/2+.89*d+1.71*whip
            eye=aim+polar(phi,rad,d0*(1.-d)+1.157*d-2.94*whip)
            lens=mix(l0,48.45,d)-15.43*whip-2.93*smooth(5.38,6.56,f)
            roll=r0-18.*d+24.*whip
            focus=mix(aim,crown,smooth(.87,1.96,f))
            shoot(eye,aim,lens,.92-.28*d+.41*whip,focus=focus,roll=roll)
            blink.location.z=.71+1.46*whip
            blink.data.energy=44.*math.exp(-((f-1.44)/.215)**2)+2.71*whip
            window=B.context.scene.world.mist_settings
            window.start=4.53+7.69*(1-d)
            window.depth=23.8+32.*whip
            mp.inputs['Rotation'].default_value[2]=mix(-1.85,-4.47,smooth(2.4,5.4,f))
            bg.inputs[1].default_value=.318+.54*whip
            mul=next(x for x in mx.id_data.nodes if x.type=='MATH')
            mul.inputs[1].default_value=.684-.46*smooth(3.42,6.12,f)
    return action
