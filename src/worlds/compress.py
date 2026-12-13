"""An instrument folds up behind the flying animal.
The scales return in five streams to the receivers they left in the first act.
"""
from stage import *
from worlds.abbey import seed,stave
from worlds.lens import bank
from worlds.planetary import sprocket
from worlds.garden import shell,boss
from worlds.cornea import corolla,deep
from filaments import Strands

def streams(p,relic):
    rng=np.random.default_rng(932)
    glass=relic.opt;clock=relic.clock;eye=deep()
    g=Geo();g.ball(p.sun,(0,0,0.),1.,7,5)
    n=3570
    dust=Instances('Returned sparks',g,n)
    groups=[]
    for k,(source,count,name,rad) in enumerate([(bank(glass,0,glass.glass),43,'Optical memory',.282),
        (corolla(eye,True),39,'Blind eye',.458),(sprocket(clock,.287,23,.047),62,'The pen',1.14),
        (shell(p,True),118,'The petals',.52),(boss(p,True),62,'A beat',.63)]):
        track=Instances(name,source,count)
        q=np.linspace(0,1,count,endpoint=False)
        x=rng.random(count)
        groups.append((track,count,q,x,rad))
    tubes=Strands('Five descending voices',p.hair,20,376,5)
    ribs=metal("Mother of a thousand wings","EB9443",.44,.175,.38,emit=("FFE797",1.85))
    coil=Strands('A ripple in the light',ribs,5,376,6)
    inc=np.arange(5)[:,None]
    coord=np.linspace(0,1,376)[None,:]
    tone=np.linspace(0,1,n//5)[None,:]
    jitter=rng.standard_normal((n,3));scale=rng.uniform(.002,.024,n)
    def wire(d,v,k,t,spread):
        phi=k*TAU/5
        d0=3.93+v*2.41-t
        w=bend((t-.03-.76*v)/1.423)*bend((6.89-.631*v-t)/1.36)
        pitch=.139+1.61*w
        r=(.47+4.9*v**.687+.23*np.sin(18*v+phi+t*2.15))*w+.017
        angle=phi+1.89*t+(v-.26)*6.19+1.11*np.sin(5.62*v+t*1.42)
        # Behind the traveller the ribs open out, turn, then zip up again.
        # The head of the returning spiral is behind the last pair of
        # wings, including the hindwing on its downstroke. Let the wake
        # shorten with the body as it approaches the flower.
        room=.18+1.69*relic.luna.root.scale.x
        y=1.61*v+6.02*v*w+room*(1.-.705*bend(v*2.32))+np.zeros_like(angle)
        if np.ndim(spread):
            r=r+spread*.047*w
            angle+=spread*.024*np.sin(11.1*v+phi+2.83*t)
        pos=np.stack([r*np.cos(angle),y,r*np.sin(angle)],axis=-1)
        return pos+d,angle,w
    def draw(t):
        tip=np.array(relic.flight)
        for k,(g,n0,q,x,rad) in enumerate(groups):
            xyz,a,w=wire(tip,q,k,t,x-.5)
            r=rad*w*(.391+.71*x)*(1.+.11*np.cos(18.*q))
            g.set(xyz,arr(n0,pi/2+.493*np.sin(8*q+2.1*t),a-.39+.34*np.cos(t+5*x),.76*t+.21*np.sin(21*q)),.0001+np.maximum(.0,r))
        lines=[];rad=[]
        for j in range(4):
            pts,a,w=wire(tip,coord,inc,t,j-1.5+np.zeros_like(coord))
            lines.append(pts);rad.extend((.00001+.009*w**1.9)*(1.-.6*coord)+np.zeros_like(inc))
        tubes.set(np.concatenate(lines),np.array(rad))
        lightpos,a,w=wire(tip,coord,inc,t,.33+np.zeros_like(coord))
        coil.set(lightpos,.000012+.012*w*bend(.58+.51*np.sin(t*4.1-21*coord+inc)))
        # The dust leaves and re-enters between exposures. It may not
        # cross the full field within one sample of the shutter.
        mid=round(t*FPS)/FPS
        centre=(tone+.27*mid)%1.
        flight=np.clip(centre+.27*(t-mid),0.,1.)
        xyz,a,w=wire(tip,flight,inc,t,0.)
        floor=xyz.reshape(-1,3)
        age=np.tile(w[0],5)
        taper=np.tile(bend(np.minimum(centre,1.-centre)[0]/.038),5)
        dust.set(floor+np.array([.189,.133,.157])*jitter*age[:,None],scl=.000001+taper*(.00005+age*scale))
    return draw

def return_fans(p):
    # Sliding resonators arrive perpendicular to the light. When firmly seated
    # their sizes and spacing recall the old plates, without forming the answer.
    g=stave(p,False)
    rows=18;count=231
    n=rows*count
    fan=Instances('Chords of the lost hall',g,n)
    idx=np.repeat(np.arange(rows),count)
    center=np.tile(np.arange(count),rows)/count
    angle=center*TAU
    q=idx/(rows-1.)
    turn=q*TAU*.5+angle
    shift=.5+.5*np.sin(9*angle+q*3.21)
    def move(t):
        f=bend((t-.871-q*2.6-.55*shift)/1.94)
        wave=.44*np.sin(5*turn+t*3.*(1.-f))
        unfold=bend((t-17.-1.33*q-.19*shift)/1.31)
        r=3.76+1.79*q+.44*shift+wave+7.*(1-f)-1.23*unfold
        a=angle+.411*q-.81*f+1.46*unfold+1.63*(1-f)*q+.11*np.sin(3*turn)
        x=r*np.cos(a);z=r*np.sin(a)
        y=-2.+21.5*q+1.4*np.cos(4*turn)
        scl=.051+.061*f
        fan.set(arr(n,x,y,z),arr(n,1.53*(1.-f)-.07,-a,-.92+2.2*f-.13*shift),
                arr(n,scl*.67,scl*1.1,scl*1.09))
    return move
