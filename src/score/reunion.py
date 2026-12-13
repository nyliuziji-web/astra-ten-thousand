"""IV. The law we draw together. The four clocks remain independent of the band.

The bell of each material is struck on each outer extremum of its own curve.
No quantisation. Five extremities to a circuit. In the little broken round at
the end, even if the brass is muted, the cogs can be heard doubling their rate.
"""
from score.instruments import *
from score.matter import *
from choir_score import run,angle,MODES,section as shot

# A harmony gives a colour to the attack, never a date.
HAR=[
 (137.8, 'D2', 'D3 A3 E4 F#4 B4'),
 (141.467,'G1', 'G3 A3 D4 B3 F#4'),
 (145.055,'B1', 'B2 F#3 C#4 D4 A4'),
 (149.859,'E2', 'E3 B3 G4 D4 A4'),
 (152.029,'B1', 'B2 F#3 D4 A3 C#4'),
 (155.764,'G1', 'G2 D3 A3 B3 F#4'),
 (159.505,'E2', 'E3 B3 F#4 G4 D5'),
 (163.704,'A1', 'A2 E3 B3 D4 G4'),
 (165.245,'A1', 'A2 E3 A3 C#4 G4'),
 (166.041,'D2', 'D3 A3 E4 F#4 A4'),
 (167.746,'B1', 'B2 F#3 C#4 D4 F#4'),
 (169.367,'E2', 'E3 B3 F#4 G4 B4'),
 (170.927,'C#2','A2 E3 B3 E4 A4'),
 (172.685,'A1', 'A2 D3 E3 A3 D4'),
 (174.,   'D2', 'D3 A3 E4 D4 A4'),
 (175.32, 'D2', 'A2 F3 Bb3 D4 A4'),
 (177.22, 'D2', 'Bb2 F3 C4 D4 F4'),
 (179.742,'Bb1','Bb2 F3 A3 D4 C5'),
 (181.998,'A1', 'F3 C4 G4 A4 C5'),
 (183.872,'G1', 'G2 D3 A3 Bb3 F4'),
 (185.987,'Bb1','Bb2 F3 C4 D4 A4'),
 (187.914,'A1', 'A2 E3 B3 D4 G4'),
 (189.136,'A1', 'A2 E3 A3 C#4 E4'),
 (190.055,'D2', 'D3 A3 F4 E4 A4')]
def colour(at):
    return next(h for h in reversed(HAR) if at+.083>=h[0])

@lru_cache(None)
def beat(index,splits=1):
    ts,curves=run()
    x=5.*splits*curves[:,index]/TAU
    z=np.arange(np.ceil(x[0]),np.floor(x[-1])+1)
    t=np.interp(z,x,ts)+138.
    return t,np.int32(z)
def measure(index,at):
    t,n=beat(index)
    return round(float(t[np.argmin(abs(t-at))]),5)
def inventory():
    # A record of physical clock times, in timeline seconds.
    for i,m in enumerate(MODES):
        t,n=beat(i)
        print(m,'starts',round(t[0],5),'count',sum(t<190.),'between 180 and 190',sum((t>=180)&(t<190)))
        for a,b in [(138.,150.),(166.,174.),(180.,190.)]:
            u=t[(t>=a)&(t<b)]
            print('    %s..%s s: intervals in ms'%(a,b),round(min(np.diff(u))*1000),round(max(np.diff(u))*1000))

def front(i,t):
    reveal=138+7*i
    if t<reveal-.1:return 0.
    if t<166:return float(np.interp(t,[reveal-1,reveal,reveal+5.71,min(reveal+7.186,165.99),166],[.2,1.,1.,.444,.562]))
    if t<174:
        n=int((t-166)*24)
        return 1.456 if shot(n)==MODES[i] else .673
    if t<179.67:return 1.12 if i==2 else (.41 if t<176.52 else .339)
    return .711 if i==2 else .621

def word(d):
    gallery=[-.481,.549,-.259,.263]
    for i,m in enumerate(MODES):
        times,strokes=beat(i)
        for at,stamp in zip(times,strokes):
            if at>=190.:break
            fg=front(i,at)
            if not fg:continue
            k=stamp%5
            # The bright point at an extremity also fixes the stereophonic motion.
            pan=gallery[i]+.251*math.cos(TAU*k/5+2.11*i)
            a=(1.174 if k==0 else (.927 if k==2 else .821))*fg
            start,bass,ch=colour(at)
            scale=[note(q) for q in ch.split()]
            hz0=scale[k]
            # Four physical mechanisms expressing one intervallic idea.
            if i==0:
                n=hz0+12
                strike(d,at,n,.577*a,pan,'celesta',1.,.219,1.07,.634)
                strike(d,at+.019,n+12,.134*a,.5*pan,'drop',.81,.482,.622,.414)
                tap(d,at,.157*a,pan,'glass',.84)
                if at<145.49:
                    bow(d,at-.23,n,.573,.122*a,pan,'airglass',2,.274,.561,hall=1.27,width=.71)
            elif i==1:
                n=hz0
                strike(d,at,n,.579*a,pan,'wire',.81,.437,1.12,.617)
                strike(d,at+.021,n+12,.307*a,pan,'enamel',.94,.482,.65,.481)
                wet=bubble(d.rng,tune(n)*1.024,.074,.161)
                d.put(at,wet,.041*a,pan,.761,.53)
            elif i==2:
                n=note(bass)+12 if k==0 else hz0-12
                strike(d,at,n,.558*a,pan,'slate',.567,.416,.826,.787)
                strike(d,at+.008,n+12,.411*a,pan,'wire',.543,.246,.611,.726)
                if k==0:thump(d,at,.33*a,tune(bass)*1.02,.03,.251,.507,.61)
            elif i==3:
                n=hz0+12
                strike(d,at,n,.326*a,pan,'reed',.926,.327,.551,.462)
                bow(d,at-.064,n,.347,.17*a,pan,'flute',3,.112,.26,hall=.926,width=.617,grow=-.34)
        print(m,'N',sum((times>=138+i*7-.1)&(times<190)),flush=True)
    # Leave some sound in the engine when the orchestra drops away.
    return dict(curve=[(138,.79),(144.76,.898),(145.,.997),(151.,.894),(152.1,.959),(157.7,.862),
         (160.,.997),(165.8,.928),(173.74,1.08),(175.251,.927),(175.52,.431),(176.21,1.17),
         (178.418,.978),(179.91,.71),(183.,.841),(189.5,1.061),(190.6,.434),(192.,0.)],wet=.883)

def escapement(d,start,end,level0):
    """A toothed wheel. Each tick is indexed to the actual angular motion."""
    i=2
    # 150 teeth in the ring. Emphasise every third mesh and give
    # a much quieter acoustic edge to the intervening contacts.
    sub,id0=beat(i,30)
    for t0,j in zip(sub,id0):
        if t0<start or t0>=end or j%3==0:continue
        a=np.interp(t0,[151.78,154.26,158.88,159.21,166.,167.5,168.9,169.2,173.23,174.61,176.52,177.6,178.466],
                    [.06,.5,1.,0.,0.,.31,.28,.0,.0,.95,1.04,.79,.0])
        if a>.02:
            tap(d,t0,.056*a,.316*math.sin(TAU*j/150),'lip',.37,int(j%18))
    t,n=beat(i,10)
    for at,k in zip(t,n):
        if at<start or at>=end:continue
        w=float(np.interp(at,[152.,153.4,156.138,158.77,159.,166.,167.5,169.,171.8,173.44,174.,175.24,175.55,176.58,177.22,178.68,179.717,180.926,182.8],
                        [.21,.317,.773,1.33,.27,.216,.799,.646,.168,.827,1.13,1.418,.468,1.33,1.05,.716,.447,.18,0.]))
        w*=level0
        pan=.457*math.sin(TAU*k/50.)+.13*d.rng.uniform(-1,1)
        tap(d,at,w*(.391 if k%5==0 else .111),pan,'gear' if k%5==0 else 'lip',.457)
        tap(d,at+.0131,w*(.379 if k%10==0 else .105),pan+.073,'wood' if k%5==0 else 'key',.31)
        if k%10==0:
            tap(d,at+.0323,w*.316,pan-.068,'scale',.582)
            thump(d,at+.037,w*.268,86.26,pan,.114,.471)
        if k%50==0:
            twang(d,at,w*.136,146.82*1.023,pan,.484,.547)
            thump(d,at,w*.257,43.,0.,.296,.471)
def turn(d,t,inst,intensity=1.):
    a=.482*intensity
    if inst=='birds':
        wings(d,t-.064,.416*intensity,.52,.31,3,1240)
        wash(d,t+.026,a,-.61,.237,.341,881.,1.44,.61)
    if inst=='lens':
        tap(d,t,.392*intensity,.18,'glass')
        wash(d,t,a,.52,.36,.113,2122.,.72,.49)
    if inst=='tide':
        splash(d,t,.347*intensity,.149,.61)
        wash(d,t,a,.534,.418,.218,494.,.934,.44)
    if inst=='wheel':
        thump(d,t,a*1.07,69.4,-.059,.231,.44,.79)
        winding(d,t-.073,a*.751,.396,.47,6,1,1281.,.421)
def wingbeat(d,t,a,pan):
    tap(d,t+.026,.269*a,pan,'wing',.466)
    cutair(d,t,.745*a,1437.,pan,.178,.397)
    cutair(d,t+.018,.697*a,419.,pan,.183,.399)
    cutair(d,t+.061,.356*a,1742.,pan,.107,.627)
    tap(d,t+.078,.199*a,pan-.057,'scale',.438)
def moths(d):
    # Track the near moth through the two backgrounds.
    # Folding the two vanes does not have the same sound as the downstroke.
    for sign in [-1,1]:
        winding(d,179.273,.512,.341*sign,.52,11,-1,812.,.719)
        cutair(d,179.52,.441,2381.,.477*sign,.441)
        twang(d,179.624,.215,211.7+sign*4,.521*sign,.73,1.02,True)
        tap(d,179.761,.453,sign*.632,'key',.787)
        spray(d,179.78,.116,23,.914,sign*.576,.372,'wing',.73)
    # Speeds and starting phase of worlds.wheel / worlds.birds
    ts=np.linspace(179.612,190.14,21001)
    x=ts-181.
    u=np.clip((x-.06)/(3.12-.06),0.,1.)
    travel=7.87*(ts-138.-42.43)+2.03*(6*u**5-15*u**4+10*u**3)
    for phase_ in np.arange(0.,travel.max(),TAU):
        for half,offset in enumerate([0.,math.pi]):
            now=float(np.interp(phase_+offset,travel,ts))
            if now>=189.97:continue
            v=(.841 if half==0 else .438)
            v*=np.interp(now,[180.,181.,181.82,183.68,185.3,187.6,188.9,189.9],[1.,1.,.934,.546,.441,.431,.731,.991])
            wingbeat(d,now,v,math.sin(now*3.14)*.123)
    for i in range(145):
        at=d.rng.uniform(181.23,189.41)
        pan=d.rng.uniform(-.994,.994)
        strength=.02+.087*d.rng.random()**2
        wings(d,at,strength,pan,.336,2,2121.)

def bearings(d):
    # Excite the hub with the fundamental tooth frequency and its overtones.
    # An irregular pin puts a band of air at ear level once a revolution.
    ts=sec(28.83)
    t=151.97+ts
    theta=angle(t-138.,2)
    roll=150.*theta
    r=d.rng
    level_env=env(t,[(152.,0.),(152.54,.291),(154.,.351),(156.5,.613),(158.79,.993),(159.13,.07),
                   (162.,.024),(166.,.063),(167.5,.336),(168.833,.423),(169.155,.15),(172.18,.133),
                   (173.51,.716),(175.26,1.13),(175.6,.263),(176.65,.991),(177.6,1.),(178.22,.416),(180.731,.0)])
    y=np.zeros_like(t)
    for i,amp in [(1,.659),(2,.48),(3,.391),(4.013,.325),(6,.151),(11,.05)]:
        y+=np.sin(roll*i+math.pi*.35)*amp
    y*=(.5+.24*np.cos(theta-.13)+.24*np.sin(roll*1.991))
    breath=haze(r,t,114.,717.)*(.6+.42*np.sin(roll))
    y=level(y+.984*breath,.061)
    d.put(t[0],y,.489*level_env,-.113,.6,.584)
def machinery(d):
    r=d.rng
    # C01. The focal plane passes between blue shells.
    for i,t in enumerate([138.293,138.763,139.421,140.921,142.12,143.259,144.096,144.628]):
        p=.618*math.sin(i*4.37)
        winding(d,t-.187,.276 if i in (1,6) else .141,p,.324 if i<3 else .581,6+i,(-1)**i,1217.+i*57.,.541)
        tap(d,t,.368 if i<5 else .286,p,'glass',.754)
        tap(d,t+.051,.188,p-.071,'key',.366)
        if i%2==0:twang(d,t,.121,438.+i*5,p,.724,.722)
    # C02. Liquid eddies cling to a small hard ball.
    for i in range(72):
        t=145.+r.random()*7.
        phi=float(angle(t-138,'tide'))
        boom=math.sin(phi)
        p=np.clip(.377*math.cos(phi)+.512*r.uniform(-1,1),-1,1)
        splash(d,t,.11*(.86+boom*.47)*r.uniform(.4,1.12),p,.534,True)
    # C03 and its reprises.
    bearings(d)
    escapement(d,152.0,182.786,1.116)
    for i,at in enumerate([152.042,153.789,155.767,156.148,157.317,158.774]):
        pan=(-1)**i*.481
        hit=1 if i==0 else (.84 if i==2 else .671)
        thump(d,at,.521*hit,58.,pan*.34,.281,.831,.417)
        winding(d,at-.046,.24*hit,pan,.613,17,1,733.,.471)
        tap(d,at+.021,.31*hit,pan,'wood')
        if i<3:twang(d,at,.164*hit,122.+i*11,-pan,.672,.814)
    # C04. One of these tiny objects will return later in close-up.
    for i in range(118):
        at=158.961+r.random()**2*7.031
        near=r.uniform(.071,.163)*(.292+.94*(1.-ramp(at,159.4,164.2)))
        wings(d,at,near,r.uniform(-1.,1.),.292,2,int(r.uniform(942.,3352.)))
    for at,pan,gain in [(159.096,.141,.71),(159.57,-.28,.611),(159.947,.83,.477),(160.81,-.13,.371)]:
        wings(d,at,gain,pan,.41,3,1436.)
    # Each splice catches the tail of the physical sound on the previous side.
    for x,k in enumerate([0,36,72,108,144,156,168,180]):
        turn(d,166+k/24,shot(k),1. if x<4 else .861)
    thump(d,174.08,.265,53.3,.07,.393,.603,.311)
    # The escapement lifts off its pin. Then the impact is repeated all
    # around the rim in a changing rhythm.
    t=175.317
    tap(d,t-.009,.874,-.12,'gear',.381)
    tap(d,t+.034,.526,.14,'lip',.343)
    tap(d,t+.066,.534,-.12,'key',.329)
    thump(d,t,.704,41.25,.02,.564,.67,.882)
    twang(d,t+.039,.487,92.49,-.07,1.74,1.113,True)
    winding(d,t+.129,.511,.263,1.024,17,1,586.,.78)
    for key,at in enumerate([175.82,176.336,176.77,177.226]):
        tap(d,at,.669,.26*math.cos(1.77*key),'gear',.846)
        winding(d,at-.1,.34,-.34,.271,6,1,481.,.483)
        tap(d,at+.044,.42,-.36,'key',.846)
        thump(d,at,.32+.091*key,82.-key*10,-.159,.261,.887)
    for j in range(42):
        p=r.uniform(-1.,1.)
        at=177.184+r.random()**1.67*2.372
        strength=.76-.413*abs(p)
        tap(d,at,.498*strength,p,'gear',.913)
        tap(d,at+.047,.314*strength,p-.07,'scale',.861)
        if j%3==0:
            twang(d,at,.214*strength,r.uniform(232.,472.),p,r.uniform(.271,.92),.794,True)
            winding(d,at,.219*strength,p,.626,r.integers(5,16),-1,823.+r.random()*831,.772)
    moths(d)
    return dict(wet=.789,alt=True,curve=[(138.,.942),(145.,1.019),(152.,1.042),
          (158.67,1.041),(159.11,.843),(160.84,1.142),(165.931,.82),(171.97,1.027),(175.214,1.133),
          (175.588,1.048),(176.718,.933),(178.139,.712),(179.738,1.173),(181.317,1.191),(185.,.817),(189.71,1.052),(191.,.113),(192.,0.)])
def underwater(d):
    # A corrugated boundary, moving like the pigment.
    t0=144.776
    v=sec(7.541)
    theta=angle(t0+v-138.,1)
    x=TAU*.1*t0+theta
    wax=np.exp(1j*x)+.716*np.exp(-4j*x)
    rng=d.rng
    # Noise through a bank of moving resonances using overlap between neighbours.
    bed=np.zeros_like(v)
    y=whiten(rng,len(v))
    f=6.91+.823*wax.real+.47*smooth_noise(rng,len(v),1.687)
    for n in np.arange(4.9,9.334,.312):
        z=level(reson(y,math.exp(n),3.18),.072)
        env1=np.clip(1.-abs(f-n)/.644,0.,1.)
        bed+=z*env1
    e=ramp(v,0.,.317)*ramp(v,7.53,6.419)*(.712+.253*wax.imag)
    d.put(t0,bed,.511*e,.441*wax.real,.546,.21)
    for i in range(118):
        q=rng.random()
        f=math.exp(5.72+2.24*rng.random())
        b=bubble(rng,f,.017+.073*rng.random(),rng.uniform(-.231,.238))
        d.put(t0+q*7.,b,.04*(.881-.362*q)*rng.random(),rng.uniform(-.876,.876),.563,.512)
def air(d):
    wash(d,138.223,.441,-.62,.937,.843,1098.,.717,.96)
    veil(d,137.03,8.824,187.,1987.,.177,.03,colour=.739)
    veil(d,138.04,7.217,2121.,8124.,.092,.03,colour=.92)
    for t,a,pan in [(138.51,.25,.23),(139.82,.197,.58),(141.64,.153,-.671),(144.197,.313,.756),(144.831,.371,-.328)]:
        wash(d,t,a,pan,.613,.371,2104.,1.017,.593)
    underwater(d)
    splash(d,145.026,.587,-.147,.493)
    veil(d,144.816,7.621,61.,279.,.297,colour=.61)
    wash(d,145.146,.411,.262,.73,.658,392.,1.17,.86)
    for i,t in enumerate((146.551,148.136,149.133,150.85,151.872)):
        wash(d,t,.163+.147*(i%2),(-1)**i*.682,.482,.613,316.+i*78,1.,.674)
    # C03 sun and an unseen city.
    veil(d,151.217,8.297,68.,583.,.216,colour=.491)
    veil(d,151.911,6.841,316.,5100.,.122,colour=.866)
    rumble(d,151.683,6.13,34.,59.39,.271,.187,-.151,.643)
    wash(d,152.057,.384,-.351,.637,.816,311.,1.31,.921)
    wash(d,152.912,.34,-.843,.312,.227,651.,.963,.573)
    wash(d,156.871,.21,.743,.681,.533,964.,1.28,.614)
    # Backlit swarming.
    veil(d,158.384,7.781,768.,7130.,.232,colour=.896)
    veil(d,158.979,7.284,98.,1683.,.233,colour=.76)
    wash(d,158.963,.591,.65,.418,.612,1671.,1.193,.731)
    wash(d,160.019,.391,-.612,.583,.917,923.,.66,.66)
    wash(d,162.067,.326,.873,1.341,.671,461.,1.117,.729)
    veil(d,165.151,9.828,162.,2196.,.274,colour=.89)
    for i in [0.,1.5,3.,4.5,6.]:
        wash(d,166.+i,.197,-.611,.484,.341,521.*2.**(-i/6),1.21,.63)
    rumble(d,173.697,3.93,39.16,32.51,.341,.15,-.06,.771)
    wash(d,175.307,.506,.428,1.137,.281,619.,1.32,1.126)
    veil(d,175.815,3.868,1312.,6347.,.169,colour=.683)
    wash(d,177.168,.414,.39,.683,.611,758.,1.11,.817)
    wash(d,179.53,.273,-.518,1.37,.514,2133.,1.36,.961)
    # Air from the bright side of the rim to the dark.
    veil(d,179.732,10.647,142.,2617.,.239,colour=.85)
    veil(d,181.13,9.219,3173.,13183.,.126,colour=.966)
    wash(d,181.161,.263,.56,.663,.631,1483.,.87,.723)
    wash(d,183.084,.373,.88,.831,.633,717.,1.1,.621)
    wash(d,184.361,.396,-.77,.924,.851,1841.,1.3,.621)
    wash(d,189.86,.352,.457,1.09,.321,1147.,1.21,.814)
    return dict(curve=[(137.,.311),(138.107,.94),(145.,1.),(147.07,.832),(151.,1.03),(157.,.88),(159.,.83),
               (164.,.933),(168.,.82),(173.,.99),(178.,1.),(184.,1.13),(189.964,.881),(191.684,.001)],wet=.791)


def singing(d,seq,kind,n,pan,a,mode=.574,hall=.891,attack=.24,release=.28):
    prev=None;stop=None
    for j,(at,until,note0,gain) in enumerate(seq):
        span=until-at
        assert span>.08
        k=note(note0)
        port=prev if prev and stop-at>-.183 and 0<abs(prev-k)<=7 else None
        bow(d,at,k,span,gain*a,pan,kind,n,attack=min(attack,span*.481),release=min(release,.34*span),
            origin=port,slip=.084 if span<.71 else .147,intensity=mode,grow=.427 if span>.71 else -.236,
            hall=hall,room=.184,breath=.96,width=.784)
        prev=k;stop=until

def orchestra(d):
    # At a distance from the first rain, give the same third a new inflection.
    # A distant organ pipe, then one clear alto voice crossing the spaces.
    chord(d,137.93,'D2 A3 E4 F#4',3.483,[.24,.149,.125,.086],'pipe',3,
          attack=1.93,release=.736,hall=1.09,roll=.052)
    chord(d,141.347,'G2 D3 A3 B3',3.921,[.225,.17,.141,.127],'ooo',5,
          attack=1.472,release=.686,hall=1.08)
    bow(d,143.27,'F#4',1.693,.108,.331,'flute',3,.91,.978,hall=1.193)
    line=[(139.614,140.548,'D4',.683),(140.612,141.463,'A4',.884),
          (141.471,142.437,'E5',1.),(142.447,143.083,'F#5',.871),(143.105,143.966,'B4',.78),
          (143.953,144.721,'A4',.671),(144.661,146.294,'D5',.831)]
    singing(d,line,'flute',2,.22,.217,.589,.984,.291,.311)
    # C02 embeds the intervals below the liquid's surface.
    for t,n,k in [(145.071,'B1','bass'),(145.481,'F#2','cello'),(146.063,'A3','viola'),(146.877,'C#4','viola'),(147.42,'D4','ooo')]:
        span=149.88-t
        bow(d,t,n,span,.278 if t<146 else .137,.245*math.sin(t*7.),k,3,min(span*.65,.882),.618,hall=.917,intensity=.39,grow=.543)
    chord(d,149.716,'E2 B2 D3 G3',2.41,[.319,.253,.17,.145],'cello',4,
          roll=.033,attack=.443,release=.653,hall=.912)
    phrase=[(145.036,145.938,'D4',.84),(145.88,146.883,'C#4',.781),
          (146.903,147.417,'B3',.73),(147.386,147.981,'A3',.719),(147.937,149.114,'F#3',.973),
          (149.18,149.881,'D3',.811),(149.813,151.065,'G3',.893),(151.04,151.53,'A3',.731),
          (151.531,152.674,'B3',.93)]
    singing(d,phrase,'cello',2,-.39,.29,.555,.691,.143,.231)
    # A few very short strokes along the eddies.
    u,j=beat(1,3)
    for tm,k in zip(u,j):
        if tm<145.03 or tm>=152.:continue
        _,base,ch=colour(tm)
        n=note(ch.split()[[2,4,3,2,1,2,4,2][k%8]])
        strike(d,tm,(n+12 if k%2 else n),(.115 if k%3 else .179),.416*math.sin(k*1.296),'enamel',.955,.23,.724,.453)
    # C03. Brass enters from below. A light touch at each downbeat is
    # enough, the 150 teeth of the rim already supply a lot of energy.
    chord(d,152.024,'B1 F#2 B2 D3',3.638,[.367,.252,.241,.173],'tuba',4,roll=.017,attack=.216,release=.614,hall=.753,grow=.13)
    chord(d,152.399,'A3 C#4 D4',3.327,[.161,.107,.128],'viola',5,attack=1.71,release=.496,hall=.9)
    chord(d,155.732,'G1 D2 G2 B2 F#3',3.72,[.374,.248,.203,.158,.141],'horn',4,roll=.016,attack=.33,release=.733,hall=.773)
    bow(d,155.81,'A3',3.173,.176,.22,'ooo',6,1.773,.632,hall=1.061)
    q=[(152.091,152.79,'F#3',.839),(152.851,153.56,'B3',.938),(153.51,154.31,'C#4',.81),
       (154.321,155.887,'D4',1.17),(155.82,156.37,'D4',.71),(156.451,157.842,'A3',.973),
       (157.794,158.482,'B3',.827),(158.489,159.525,'D4',1.114)]
    singing(d,q,'horn',3,.356,.295,.637,.746,.127,.37)
    u,j=beat(2,2)
    for mark,k in zip(u,j):
        if mark<152 or mark>159.:continue
        _,b,c=colour(mark)
        n=note(b)+(12 if k%2==0 else 19)
        bow(d,mark,n,.187,.224 if k%4==0 else .171,-.39,'rosin',3,.057,.142,hall=.557,intensity=.67,grow=-.31)
        if k%2==0:
            strike(d,mark+.023,note(c.split()[1]),.241,.482,'brass',.923,.391,.681,.682)
    # The flock thins against the sun. Take the floor away from the bass.
    bow(d,159.324,'B3',4.13,.238,-.191,'ooo',6,1.074,.775,hall=1.24,intensity=.554)
    bow(d,159.148,'G4',2.171,.167,.293,'viola',6,.711,.581,hall=1.21,intensity=.65)
    chord(d,161.173,'E2 B2 G3 F#4',2.49,[.253,.177,.168,.105],'pipe',3,
          roll=.042,attack=1.238,release=.579,hall=.872)
    chord(d,163.676,'A1 E2 B2 D3 G3',2.28,[.349,.254,.205,.167,.127],'bass',3,attack=.563,release=.347,hall=1.123)
    rise=[(159.321,160.863,'E4',.79),(160.749,161.26,'F#4',.733),(161.276,162.058,'G4',.844),
          (162.1,162.93,'A4',1.),(162.855,163.727,'B4',.994),(163.676,164.583,'D5',1.03),
          (164.55,165.269,'E5',1.11),(165.217,166.047,'C#5',.94)]
    singing(d,rise,'choir',6,.21,.329,.671,.941,.416,.47)
    singing(d,[(s+.06,e+.061,note(n)-12,g) for s,e,n,g in rise[2:]],'viola',4,-.42,.238,.631,.787,.148,.22)
    for s in [163.71,164.545,164.957,165.286,165.638,165.835]:
        n=round((s-163.68)*7)
        thump(d,s,.167+.0171*n,110.-n*2.,.134*math.cos(n*2),.171,.754,.36)
    # C05. All four oscillators nearly touch. The accompanying bars are
    # counted on one common hand. The four foreground voices keep their own.
    sync=[166.023,166.834,167.746,168.606,169.367,170.113,170.927,171.834,172.685,173.441,174.]
    roots='D2 B1 E2 C#2 A1'.split()
    middle=['A2 D3 F#3 E4','F#2 A2 D3 B3','B2 E3 G3 F#4','A2 E3 B3 C#4','E2 D3 E3 A3']
    tops=['D5 F#5 E5 A4','B4 D5 F#5 E5','G5 F#5 E5 D5','C#5 A4 E5 B5','A5 E5 D5 A4']
    for i,(bass,ch,peak) in enumerate(zip(roots,middle,tops)):
        s=sync[2*i]
        dur=sync[2*i+2]-s
        level0=(.871,.864,.956,1.051,1.102)[i]
        bow(d,s-.038,bass,dur*.937,.422*level0,-.05,'bass',3,.135,.276,hall=.459)
        chord(d,s-.014,ch,dur*.889,[.194,.18,.164,.146],'horn' if i%2==0 else 'cello',4,
              attack=.173,release=.361,roll=.019,hall=.761,intensity=.694,grow=.37)
        chord(d,s+.06,' '.join(ch.split()[1:]),dur*.91,[.17,.146,.095],'viola',4,attack=.484,release=.345,hall=.743)
        thump(d,s,.423*level0,tune(bass)*1.02,0.,.314,.75,.537)
        thump(d,s+.75*dur,.267,tune(bass)*2.04,-.27,.197,.491,.473)
        for j in range(8):
            at=sync[2*i+j//4]+(j%4)*.25*(sync[2*i+j//4+1]-sync[2*i+j//4])
            if i<3 or j%2==0:
                n=note(ch.split()[[0,1,2,1,0,3,2,1][j]])
                bow(d,at,n,.139,.169 if j%4 else .211,(-1)**j*.49,'rosin',3,.034,.134,hall=.403,intensity=.646,grow=-.124)
            if j%2:continue
            n=peak.split()[j//2]
            strike(d,at,n,.256*level0,.39,'wire',.821,.361,.643,.691)
            bow(d,at+.014,note(n)-12,.318,.193,-.26,'fret',3,.113,.218,hall=.69,grow=-.23)
            if j%4==0:thump(d,at+.047,.187,93.41,.247,.191,.326,.567)
    for s,root in [(166.023,'D3'),(169.367,'E3'),(172.685,'A2')]:
        strike(d,s,root,.317,-.147,'brass',1.03,.476,.917,.846)
    joining=[(165.964,167.441,'D5',1.),(167.445,167.914,'C#5',.81),
           (167.913,168.601,'B4',.764),(168.544,169.406,'F#4',.93),
           (169.325,170.194,'G4',.91),(170.107,170.844,'B4',.953),
           (170.806,171.96,'E5',1.),(171.872,172.69,'A5',.817),
           (172.605,173.458,'E5',.893),(173.391,174.079,'D5',1.123)]
    singing(d,joining,'choir',6,-.067,.346,.743,.843,.26,.324)
    singing(d,[(s-.023,e-.032,note(n)-12,g) for s,e,n,g in joining],'horn',3,.296,.278,.579,.567,.181,.192)
    # An empty bar in the orchestra isolates the intervention.
    strike(d,174.114,'D2',.263,.12,'brass',1.417,.489,1.21,.557)
    bow(d,174.064,'D3',1.26,.118,-.271,'viola',3,.654,.469,hall=1.29)
    # Under the start of the new beat, one falling suspension.
    bow(d,175.401,'F3',2.47,.159,.141,'ooo',6,1.596,.631,hall=1.373,origin='F#3',slip=1.11)
    bow(d,176.857,'Bb2',2.691,.221,-.316,'cello',4,1.21,.64,hall=1.171)
    bow(d,177.193,'D3',2.617,.198,.349,'viola',5,1.637,.311,hall=1.32)
    bow(d,177.877,'F4',1.92,.212,.47,'ooo',6,1.38,.419,hall=1.114)
    # Threads recover at the octave. Wing and escapement now in counterpoint.
    notes='D4 F4 C5 D5 F5 A5 Bb5'.split()
    for j,n in enumerate(notes):
        t=177.296+2.392*(j/7.)**.78
        strike(d,t,n,.189+.012*j,math.sin(t*11.37)*.52,'celesta',1.241,.239,.98,.571)
    flight(d)
    return dict(wet=.913,curve=[(137.,.28),(138.,.621),(141.2,.841),(144.791,1.093),(149.431,.937),
          (152.,1.014),(155.78,1.024),(158.58,1.),(159.026,.669),(161.482,.977),(165.715,.931),
          (166.1,1.),(171.44,.946),(173.78,1.),(174.233,.395),(175.29,.227),(176.71,.77),
          (179.427,1.01),(180.73,1.),(183.519,.977),(187.421,.952),(189.91,.943),
          (190.16,.761),(190.884,.441),(192.27,.123),(194.,0.)])


def flight(d):
    # A return of the original minor third and the seven strokes.
    time=[179.742,181.998,183.872,185.987,187.914,190.055]
    basses=['Bb1','A1','G1','Bb1','A1']
    third=['F2 A2 D3 F3','F2 C3 G3 A3','D2 Bb2 D3 G3','F2 C3 D3 F3','E2 A2 B2 D3']
    divisi=['Bb3 A3 D4 C5','A3 C4 F4 G4','G3 Bb3 F4 A4','Bb3 D4 A4 C5','A3 D4 E4 B4']
    for i in range(5):
        f=time[i];dur=time[i+1]-f
        k=(.737,.94,1.,1.053,1.06)[i]
        if i==4:dur-=.135
        # Weight without an attack on the first wingbeat.
        bow(d,f-.147,basses[i],dur+.131,.494*k,-.103,'bass',3,.207 if i else 1.318,.612,
            hall=.629,grow=.57,intensity=.667)
        chord(d,f-.07,third[i],dur,[g*k for g in (.272,.261,.193,.158)],'horn',4,
             attack=.496 if i else .782,release=.474,roll=.019,hall=.861,intensity=.672,grow=.466)
        chord(d,f-.01,divisi[i],dur,[g*k for g in (.211,.176,.161,.129)],'viola',4,
              attack=.611,release=.451,hall=.956,intensity=.74,roll=.04,span=.716,grow=.537)
        if i>0:
            bow(d,f+.03,note(basses[i])+12,dur*.914,.252,.26,'cello',5,.17,.436,hall=.618)
            thump(d,f,.337*k,tune(basses[i])*.98,.031,.416,.723,.387)
        if i in (1,3):
            strike(d,f-.009,note(basses[i])+12,.482,-.13,'brass',1.191,.451,.97,.631)
        # Reduced to the clock alone as the near insect approaches.
        if i==4:
            bow(d,189.081,'C#4',.855,.298,-.224,'viola',6,.271,.423,hall=.93,origin='D4',slip=.319)
            chord(d,189.169,'A2 E3 G3',.716,[.233,.216,.177],'tuba',3,attack=.394,release=.34,hall=.752)
    talk=[(179.493,180.519,'D4',.81),(180.472,181.581,'A4',.949),(181.483,182.351,'E5',.98),
          (182.296,183.741,'F5',1.056),(183.652,184.242,'C5',.817),(184.228,184.977,'A4',.736),
          (184.942,186.047,'D5',1.043),(186.023,186.495,'E5',.81),(186.456,187.144,'F5',.894),
          (187.116,188.221,'A5',.926),(188.193,188.762,'G5',.871),(188.687,189.132,'E5',.816),
          (189.182,189.977,'A4',.832)]
    singing(d,talk,'choir',7,.176,.407,.794,.994,.431,.413)
    singing(d,[(s+.042,e+.054,note(n)-12,g) for s,e,n,g in talk],'viola',5,-.46,.331,.721,.862,.192,.354)
    # A contrary brass line goes under the choir.
    lower=[(180.77,182.038,'F3',.723),(182.014,182.831,'A3',1.),(182.794,183.879,'C4',.921),
        (183.844,185.567,'Bb3',1.01),(185.501,186.103,'A3',.89),(186.033,187.175,'F3',.903),
        (187.164,187.981,'D3',.891),(187.937,189.167,'E3',.811),(189.132,189.913,'G3',.947)]
    singing(d,lower,'horn',4,.443,.303,.531,.87,.271,.347)
    # The upper strings trace the other orbital speed, including its slips.
    t,n=beat(2)
    for at,q in zip(t,n):
        if at<180.071 or at>189.762:continue
        _,bass,ch=colour(at)
        q=int(q)
        p=.514*math.sin(at*3.681)
        n0=note(ch.split()[[1,2,3,4,2][q%5]])
        strike(d,at,n0+12,.183 if q%5 else .286,p,'wire',.691,.243,.547,.721)
        if at<181.87:continue
        n1=note(bass)+(19 if q%2 else 12)
        bow(d,at+.027,n1,.257,.223,(-1)**q*.417,'rosin',3,.092,.21,hall=.593,intensity=.75,grow=-.318)
        strike(d,at+.167,n0,.136,-p,'drop',.847,.277,.863,.602)
        if q%5 in (0,3):thump(d,at+.013,.261,tune(bass)*1.503,.167,.271,.557,.466)
    # Release into the throat of the instrument.
    wash(d,189.893,.38,.432,2.481,.394,677.,1.294,1.12)

if __name__=='__main__':inventory()

