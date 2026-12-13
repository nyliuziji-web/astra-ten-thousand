"""One body, bearing scars from the many. End on the intake of breath."""
from stage import *
from cut import cut
from worlds.abbey import lightboxes,chamber_lights,Letter,vaulted
from worlds.garden import lacquer
from worlds.relic import Relic
from worlds.compress import streams,return_fans

def travelling(t,relic):
    w=smoother(.09,3.34,t)
    leave=smoother(3.17,7.416,t)
    d=2.088+6.43*w-5.03*leave
    target=relic.flight.lerp(relic.focus,.18*leave)
    x=(2.413*sin(1.219*t-.64)*sin(pi*clamp(t/7.187))**1.62-.5*leave)
    dz=-.67+1.79*smoother(.19,2.73,t)-.26*leave
    eye=target+V((x,-d,dz))
    angle=18.9*(1.-w)+36.14*sin(1.61*t)*sin(pi*clamp(t/7))**1.7-8.4*leave
    lens=39.-11.37*w+16.15*leave
    return eye,target,lens,1.1-.54*leave,angle
def evidence(t,relic):
    x=clamp((t-7.)/7.)
    landing=1.-smoother(8.04,9.06,t)
    discover=smoother(9.24,11.52,t)
    release=smoother(12.15,14.16,t)
    focus=relic.bound.lerp(relic.spyglass_point,discover).lerp(relic.under,release)
    eye=path([(-.62,-7.68,.35),(-.81,-6.42,.237),(-.48,-6.023,-.076),
              (.208,-6.217,-.346),(.94,-6.111,-.031),(1.24,-6.18,.164),
              (.96,-6.63,.577),(.203,-6.83,.317)],x)
    follow=discover*(1.-release)
    eye+=V((.094,.137,.127))*follow
    aim=focus.lerp(relic.focus,.108+.1*release)
    aim+=V((.014,0.,.153*landing+.032+(.063-.046*smoother(10.97,11.34,t))*follow))
    focus=focus.lerp(eye,.018*(1.-discover)+.026)
    return eye,aim,43.17+1.81*sin(pi*x),1.62+.77*sin(pi*x),focus,-6+9.46*sin(4.4*x)
def camera_reprise(t,relic):
    if t<7.98:
        e,a,l,f,r=travelling(t,relic)
        u=smoother(6.942,7.977,t)
        if u:
            ee,aa,ll,ff,fo,rr=evidence(t,relic)
            shoot(e.lerp(ee,u),a.lerp(aa,u),mix(l,ll,u),mix(f,ff,u),a.lerp(fo,u),mix(r,rr,u),stretch=1.07)
        else:shoot(e,a,l,f,a,r,stretch=1.1)
    elif t<14.:
        e,a,l,f,fo,r=evidence(t,relic)
        shoot(e,a,l,f,fo,r,stretch=1.08)
    else:
        e,a,l,f,fo,r=evidence(14.,relic)
        # The first flash repeats the motion on the string. Begin rising as if
        # we could once again find the one station where the plates line up.
        drift=smoother(13.84,16.49,t)
        turn=smoother(15.94,21.27,t)
        move=smooth(16.,21.117,t)
        e=V(e).lerp(V((.441,-7.58,-.96)),drift)
        target=V(a).lerp(V((-.13,-5.579,-1.293)),drift)
        a2=V((.412*sin(3.1*move),-.69+.57*move,-.12+1.84*sin(move*pi)))
        cam=V((3.41*sin(1.69*move+.42),-9.13-10.41*move,3.74*sin(pi*move)+.97))
        e=e.lerp(cam,turn)
        target=target.lerp(a2,turn)
        track=smooth(14.01,14.66,t)*(1.-smooth(18.53,20.83,t))
        target=target.lerp(relic.core,.78*track)
        target.z+=.038
        l=mix(44.17,33.45,smooth(15.12,18.61,t))+14.38*smooth(18.51,21.61,t)
        roll=mix(r,6.,drift)+18.26*sin(pi*turn)-13.76*turn
        focus=target
        aperture=1.17+.52*turn
        if t<14.57:
            # The first shutter of D03 opens on the last motion of D02.
            # Carry the tangent of that dolly into the pull back to the wire.
            tau=t-14.
            tail=evidence(14.,relic)
            prior=evidence(14.-1./256.,relic)
            coast=[p+(p-q)*(tau*256.) for p,q in zip(tail,prior)]
            weight=smoother(14.,14.57,t)
            e,target,l,aperture,focus,roll=[mix(a,b,weight) for a,b in zip(
                coast,(e,target,l,aperture,focus,roll))]
        # Leave the repeated question over the opening flower while
        # the pearl clears the front vanes, then bow to the string.
        follow=smoother(14.08,14.548,t)*(1.-smoother(15.12,15.546,t))
        target=target.lerp(relic.core+V((0.,0.,.075)),follow)
        focus=focus.lerp(relic.core,follow)
        shoot(e,target,l,aperture,focus,roll,stretch=1.08)
def answering(p,scale=4./3.):
    # Put the entire inscription on the other side of the returned pearl.
    # Dilate about the one viewpoint (0,-24,0) from which the word can be
    # read. Every plate keeps its projected size and position at that seat.
    mount=parent('Behind the returning thought')
    shards=Letter(p,mount)
    mount.scale=(scale,)*3
    mount.location.y=shards.d*(scale-1.)
    return shards

def answer_time(t):
    return 1.91+5.545*smoother(15.,21.69,t)

def home(k):
    p=lacquer(lightboxes())
    bg,lights=chamber_lights(p)
    retract=vaulted(p,port=4.568,aisle=True)
    relic=Relic(p)
    folds=streams(p,relic) if k=='D01' else None
    fans=return_fans(p)
    shards=answering(p) if k=='D03' else None
    motes=halo('Still breathing',p.candle,1,11.,0,4,-6.,12.,2200,(.0016,.0073))
    moving=area('The long steady sky',(-.5,18.,3.),(0.,15.,0.),'96DEFF',85,3.77,1.15)
    moving2=area('The red edge',(1.,15.,-1.),(0.,15.,0.),'FFD07C',69.,2.81,.72)
    lamp=point((0.,15.,0.),'FF5B1B',2.,.21)
    mx,mul=mist('46627C',4.19,36.2,.77,power=.24)
    def draw(f,u):
        t=f+cut[k][0]-cut['D01'][0]
        old=smooth(2.03,7.01,t)
        quiet=smoother(11.72,14.593,t)
        first=smoother(15.06,16.103,t)
        wake=smoother(16.07,18.861,t)
        flare=smooth(19.39,20.978,t)
        light=(.63-.44*old)*(1-.987*quiet)+.24*first+.61*wake
        m=1.1*(1.-.74*old)*(1.-.991*quiet)+.321*first+.78*wake
        bg.inputs[1].default_value=.133*m
        for l,w in lights:l.data.energy=w*light
        for mat,kw in [(p.sun,4.27),(p.candle,4.16),(p.milk,.13),(p.hair,.048)]:
            emitpower(mat,kw*m)
        emitpower(p.ruby,.58+.636*math.exp(-((t-16.075)/.25)**2)+.31*math.exp(-((t-7.066)/.43)**2)+.52*first+.273*sin(t*3.4)*m)
        emitpower(p.etched,.19*m+4.45*flare)
        mx.inputs[2].default_value=tuple(c*.29*m for c in rgb('46627C'))+(1.,)
        window=B.context.scene.world.mist_settings
        window.start=5.37+10.28*smooth(17.19,21.07,t)
        relic.draw(t)
        motes(t,.03,.13)
        if folds:folds(t)
        fans(t)
        if shards:
            # Woken just in time, then cut away while the new word is still absent.
            shards.move(answer_time(t))
        retract(8.68)
        moving.location=relic.flight+V((-.43,-.38,1.437))
        moving2.location=relic.flight+V((1.401,-.824,-.62))
        lamp.location=relic.flight+V((-.061,-.216,.11))
        moving.data.energy=(57.+62.*sin(pi*clamp(t/7)))*m
        moving2.data.energy=(55.+92.*sin(pi*clamp(t/7)))*m
        lamp.data.energy=.291+.68*m
        camera_reprise(t,relic)
    return draw
def titleset():
    # Negative space is kept for the title, etched separately at print resolution.
    from worlds.abbey import seed
    p=lightboxes()
    bg=sky('000000','000000','000000',0)
    spark=seed(p).build('An answer held in reserve')
    light=area('Quiet crack',(-.42,-.36,.59),(0.,0.,0.),'FFDB8C',1.,.7,.099)
    flame=emission('The dying embers','FC9944',.0)
    rng=np.random.default_rng(538)
    n=677
    g=Geo();g.ball(flame,(0,0,0),1.,8,4)
    gp=Instances('Cinders',g,n)
    x=rng.uniform(-3,3,n);y=rng.uniform(-2.2,2.,n);z=rng.normal(.0,.76,n)
    size=np.exp(rng.normal(-7.18,.72,n)).clip(.00006,.00261)
    phi=rng.uniform(0,TAU,n)
    def draw(t,u):
        m=smoother(.411,2.21,t)*smoother(6.784,5.56,t)
        shoot((0,-5.,0.),(0,0,0),36,.091)
        spark.location=(0.,.0,-.471)
        spark.rotation_euler=(.0,.233*sin(t),t*.92)
        spark.scale=(.0264*m+.00001,)*3
        light.location=(-.41*cos(.71*t),-.34,-.321)
        light.data.energy=.59*m
        emitpower(p.ruby,1.14*m)
        emitpower(flame,1.81*m)
        glow=.243+.754*(.5+.5*np.sin(phi+1.91*t))
        room=bend((abs(z)-.183)/.471)
        gp.set(arr(n,x+.17*t,y+.09*np.sin(3*x+t),z+.042*np.sin(phi+t)+.061*t),scl=size*(.054+glow*room))
    return draw

def build(k):
    return titleset() if k=='D04' else home(k)
