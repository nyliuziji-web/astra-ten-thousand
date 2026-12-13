"""Material gestures. Ring-downs, gears, membranes, pressure waves and air."""
from score.theatre import *
from score.instruments import fade_tail,modal,plate
from voicebox import word,vowel

def who(d,t,k='who',a=1.,stretch=1.,choir=False,profile=0):
    seed=91+profile*19
    # A strained sibilant, then more and more articulated glottal pulses.
    if k=='who':
        v=vowel(k,1.147*stretch,1.126,1.074,.469,seed,.66)
        time=sec(len(v)/RATE)
        v*=.817+.183*ramp(time,.159*stretch,.249*stretch)
        d.put(t,level(v,.077),a*.814,0.,1.127,.38)
        aux=word(k,1.283*stretch,.843,1.033,1.67,seed+3)
        d.put(t+.021,level(aux,.065),.624*a,-.19,1.23,.413)
        if choir:
            v2=word(k,1.19*stretch,.861,.979,.817,seed+4)
            d.put(t+.11,level(v2,.063),.34*a,.44,1.31,.31)
    else:
        for count,(dt,rate,pitch,tract,air,gain,pan) in enumerate([
            (.00,1.121,.969,.984,.533,.631,.02),(-.067,1.44,.593,.922,.29,.195,.17),
            (.048,1.281,1.175,1.104,1.704,.343,-.415)]):
            throat=vowel if count==0 else word
            v=throat('me',rate*stretch,pitch,tract,air,seed+count)
            d.put(t+dt,level(v,.101),a*gain,pan,1.261,.462)
def veil(d,t,dur,lo,hi,a,pan=0.,shape=None,colour=.45,hall=.27,order=2,seed=None):
    """An unvoiced atmosphere with two different timbres and wandering level."""
    rng=d.rng if seed is None else np.random.default_rng(seed)
    u=sec(dur)
    e=ramp(u,0.,min(.56,dur*.21))*ramp(u,dur,dur-min(.67,dur*.22))
    if shape:e*=env(u,shape)
    breath=.73+.27*smooth_noise(rng,len(u),.71)
    x=haze(rng,u,lo,hi,order)
    rec=[]
    for s in [-1,1]:
        y=haze(rng,u,lo,hi,order)
        p=np.clip(.75+.224*smooth_noise(rng,len(u),1.427),.11,1.39)
        rec.append(x*(1.-colour)+y*p*colour)
    rec=level(np.stack(rec,-1),.104)
    d.put(t,rec,a*e*breath,pan,hall,0.)
def wash(d,at,a=.47,pan=.0,before=.78,tail=.478,centre=733.,drive=1.,hall=.57,wide=True):
    # A travelling edge. The high-frequency lobe passes the listener sooner.
    r=d.rng
    t=sec(before+tail)-before
    x=t/np.where(t<0,before,tail)
    prefix=np.sqrt(np.maximum(0.,1.-np.abs(x)))
    e=prefix**2*np.exp(-2.71*x*x)
    core=haze(r,t,centre*.45,min(centre*2.117,14180.),2)
    high=haze(r,t,centre*1.24,min(18000.,centre*5.86),2)
    low=haze(r,t,max(27.,centre*.126),centre*.769)
    move=ramp(x,-.31,.27)
    edge=.65*high*(1.-move*.98)+.813*low*move
    y=.09*e*(core*.89+edge*drive)*np.clip(smooth_noise(r,len(t),26.5,1.,.144),.421,1.6)
    pos=pan if not wide else pan*(ramp(x,-.78,.46)*2-1.)
    d.put(at-before,y,a,pos,hall,.194)
def cutair(d,t,a,f=970.,pan=0.,dur=.49,hall=.23):
    u=sec(dur)
    rng=d.rng
    x=haze(rng,u,f*.38,min(16000.,f*2.476),2)
    y=haze(rng,u,f,min(17100.,f*4.7),2)
    r=ramp(u,0.,min(.008,dur*.12))*np.exp(-4.27*u/dur)*ramp(u,dur,dur*.79)
    source=r*(x+y*.65*np.exp(-16.*u/dur))
    d.put(t,source,.132*a,pan,hall,.3)

def thump(d,t,a=.53,pitch=58.,pan=0.,dec=.456,hall=.718,impact=.77):
    # A loose membrane coupled to the air inside a sounding box.
    rng=d.rng
    u=sec(min(5.36,dec*6.17))
    bend=pitch*(1.+(.93+.38*impact)*np.exp(-38.*u)+.182*np.exp(-8.6*u))
    ph=phase(bend)
    x=(np.sin(ph)+.54*np.sin(1.498*ph+.31)+.24*np.sin(2.197*ph+.61)+.13*np.sin(3.317*ph))*np.exp(-u/dec)
    e=np.exp(-u/(.138*dec))
    beater=haze(rng,u,91,510)*.74
    y=haze(rng,u,454,3730)*.43
    x+=impact*(beater+y*np.exp(-44.*u))*e
    x*=ramp(u,0.,.003)
    x=np.tanh(.89*x)
    d.put(t,level(fade_tail(x),.162,.15),a,pan,hall,.51)
def rumble(d,t,dur,f0,f1,a=.5,attack=.19,pan=0.,hall=.62):
    r=d.rng
    u=sec(dur)
    ca=ramp(u,0.,dur)
    f=f0+(f1-f0)*ca+smooth_noise(r,len(u),1.67,amp=.52)
    phi=phase(f)
    body=np.sin(phi)+.56*np.sin(phi*2.+.038)+.38*np.sin(phi*3+.102)+.152*np.sin(phi*4.071)
    sub=haze(r,u,30,128)
    tube=haze(r,u,55,221)
    e=ramp(u,0.,dur*attack)*ramp(u,dur,max(0,dur*(attack-.05)))
    x=level(np.tanh(.77*body+.32*sub+.122*tube),.14)*e
    d.put(t,x,a,pan,hall,.218)
def twang(d,at,a=1.,pitch=143.08,pan=0.,dur=2.,hall=.717,up=False):
    # Frozen string modes with weak dispersion, and a faster pitch envelope.
    r=d.rng;t=sec(dur)
    slide=(-.295 if up else .32)*np.exp(-9.*t)
    slide+=.057*np.exp(-3.*t)*np.sin(t*53.)
    phase0=phase(pitch*(1+slide))
    tone=np.zeros_like(t)
    for i in range(1,23):
        if pitch*i>13160:break
        k=i*np.sqrt(1+.00091*i*i)
        gain=(.69+.232*np.sin(i*5.62))/(i**.589)
        tone+=float(gain)*np.sin(float(k)*phase0)*np.exp(-float(i**.65*3.41/dur)*t)
    skin=haze(r,t,1246,9281)*np.exp(-t/.031)
    source=tone+skin*.43
    source*=ramp(t,0.,.00138)
    d.put(at,level(fade_tail(source),.113,.13),a,pan,hall,.38)
def winding(d,t,a=.6,pan=0.,dur=.673,teeth=9,sign=1,fq=1020.,hall=.29):
    # Entrain a noisy edge to a small wheel. Tooth contacts accelerate.
    r=d.rng
    u=sec(dur)
    phase0=TAU*teeth*(u/dur)**(1.61 if sign==1 else .658)
    tread=np.maximum(0,np.cos(phase0))**12
    y=haze(r,u,fq*.6,fq*3.41,2)*(.21+tread)
    y=plate(y,[(fq*.81,9.,.58),(fq*1.71,16.5,.421),(fq*2.14,8.,.711),(fq*3.713,14.4,.39)])
    tonal=phase(float(fq)*(.51+sign*.09*ramp(u,0.,dur))*(1.+.007*np.sin(phase0)))
    x=y+.22*np.sin(tonal)*(.58+tread)
    x*=ramp(u,0.,dur*.14)*ramp(u,dur,dur*.692)
    d.put(t,level(x,.069),a,pan,hall,.262)

@lru_cache(232)
def chip(k=0,material='key'):
    rng=np.random.default_rng(723+k)
    f=(1.+rng.normal(0,.082))*dict(key=717,glass=2461,lip=320,wood=257,scale=1530,flag=4130,gear=461,wing=2901)[material]
    dt=dict(key=.027,glass=.093,lip=.016,wood=.055,scale=.013,flag=.01,gear=.043,wing=.018)[material]
    t=sec(.067+dt*4.5)
    n=whiten(rng,len(t))
    source=flt(n,.48*f,min(f*4.97,13800.),2)
    knock=np.exp(-t/(dt*.19))+.621*np.exp(-((t-.417*dt)/(.137*dt))**2)+.283*np.exp(-t/(dt*.75))
    y=level(source)*knock
    z=modal(f*np.array([.83,1.,1.61,2.12,3.73,4.19,8.5]),[.24,.84,.33,.25,.142,.197,.086],
               dt*np.array([1.,1.185,1.21,.72,.63,.412,.142]),.11,len(t)/RATE,.00047)
    q=dict(key=.632,glass=1.35,lip=.263,wood=.88,scale=.165,flag=.083,gear=.688,wing=.076)[material]
    pulse=(y+q*z)*ramp(t,0.,.00035)*ramp(t,t[-1],t[-1]*.72)
    return level(pulse,.114,.018)
def tap(d,t,a=.513,pan=0.,what='key',hall=.28,r=None):
    if r is None:r=int(d.rng.integers(0,22))
    d.put(t,chip(r,what),a,pan,hall,.61)
def spray(d,t,a=.28,n=63,dur=.63,pan=0.,width=.42,what='scale',hall=.48,reverse=False):
    r=d.rng
    for i in range(n):
        x=r.random()**1.845
        dt=t+dur*(x if not reverse else 1.-x)
        p=pan+width*r.uniform(-1.,1.)
        tap(d,dt,a*r.uniform(.23,1.)*(1.-x)**1.33,p,what,hall)
def bubble(rng,f=872.,dec=.026,bend=.366):
    # Pressure released as an air bubble contracts.
    u=sec(min(.568,dec*8.))
    ph=phase(f*(1.+bend*(1.-np.exp(-u/(dec*.66)))))
    x=np.sin(ph)+.21*np.sin(1.977*ph+.29)
    x+=.14*haze(rng,u,683,10632)
    return x*ramp(u,0.,.00271)*np.exp(-u/dec)
@lru_cache(135)
def water_once(k=11,small=False):
    rng=np.random.default_rng(921+k)
    u=sec(.393 if small else .817)
    particles=6 if small else 19
    d=np.zeros_like(u)
    f=math.exp(rng.normal(6.99 if small else 6.27,.263))
    y=bubble(rng,f,.022 if small else .038,.293)
    add(d,tick(.003),y,1.03)
    for i in range(particles):
        dt=.004+(.148 if small else .361)*(rng.random()**1.88)
        f=math.exp(rng.normal(7.62,.673))
        q=bubble(rng,min(f,6010),rng.uniform(.003,.027),rng.uniform(-.176,.41))
        add(d,tick(dt),q,rng.uniform(.16,.77)*math.exp(-dt*6.23))
    splash=haze(rng,u,1131,10380)*np.exp(-u/(.048 if small else .081))
    rock=haze(rng,u,134,787)*np.exp(-u/(.012 if small else .044))
    d+=(splash*.299+rock*.237)*ramp(u,0.,.0011)
    d=fade_tail(d)
    return level(d,.103,.074)
def splash(d,t,a=1.,pan=0.,hall=.596,small=False):
    d.put(t,water_once(int(d.rng.integers(0,56)),small),a,pan,hall,.324)
def wings(d,t,a=.55,pan=0.,dur=.427,n=4,high=1800):
    rng=d.rng
    for i in range(n):
        s=t+i*dur/n
        wave=.077*rng.uniform(.45,1.15)
        cutair(d,s,a*.719,high*rng.uniform(.72,1.23),pan,wave,hall=.72)
        tap(d,s+.019,a*.27,pan,'wing',.23)
        cutair(d,s+.071,.32*a,high*.73,pan,.081,hall=.57)
