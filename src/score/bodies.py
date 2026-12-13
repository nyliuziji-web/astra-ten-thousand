"""II. The canon breaks itself into ten thousand small clocks."""
from score.matter import *
from score.instruments import *
from score.voice import THEME
from colony import state

@lru_cache(None)
def births():
    i,j=np.meshgrid(np.arange(100),np.arange(100))
    on=state(i,j,0.)[3]>.001
    groups=[]
    for f in range(1,145):
        x,y,z,size,*_=state(i,j,f/24)
        live=size>.001
        new=np.flatnonzero(live&~on)
        if len(new):groups.append((44.+f/24,x.ravel()[new],y.ravel()[new]))
        on=live
    assert sum(len(g[1]) for g in groups)==9998
    return groups
def word(d):
    # The distant syllable that relights the pinprick, on the intake of breath.
    who(d,32.053,'who',.284,stretch=.896,choir=True,profile=2)
    return dict(wet=1.43,curve=[(31,1),(33.7,1),(35.1,0)])
def machinery(d):
    r=d.rng
    tap(d,32.976,.355,.026,'lip')
    tap(d,33.497,.314,-.317,'glass')
    winding(d,33.36,.264,.437,1.37,31,1,1290.)
    winding(d,34.99,.243,-.362,1.261,14,-1,636.)
    for i in range(94):
        x=i/94;phi=TAU*x
        delay=.167*math.sin(phi*4+.226)+.532*math.sin(phi*1.)
        at=34.46+delay
        tap(d,at,r.uniform(.019,.151),math.cos(phi)*.628,'flag',.38)
        tap(d,35.68+.58*delay,r.uniform(.019,.117),math.cos(phi)*.828,'key',.56)
    for i in range(7):
        thump(d,34.453+i*.499,.229-.053*(i%2),81.,.18*(-1)**i,.276,1.02,.37)
    wash(d,37.945,.238,-.681,.431,.512,1417.)
    splash(d,38.923,.227,-.43,.751)
    # Each thread breaks at its own scale; the lowest note holds the membrane.
    for i in range(33):
        at=r.uniform(41.461,42.812)
        x=r.uniform(-.83,.93)
        tap(d,at,r.uniform(.086,.37),x,'lip',.61)
        if i%2==0:twang(d,at,.095,tune(('F4','A4','C5','E5','G5')[i%5]),x,r.uniform(.17,.47),.66)
    thump(d,39.585,.434,94.,.19,.42)
    winding(d,39.681,.211,-.489,1.419,19,-1,712.)
    winding(d,39.693,.198,.493,1.483,17,-1,913.)
    thump(d,42.194,.437,61.,.0,.249)
    cutair(d,42.611,.223,361,.43,.471)
    spray(d,43.67,.227,53,.301,-.316,.651,'scale',.39,True)
    # Count each birth. A louder tick at first, later a dense, spatial
    # shimmer. Per-particle gain falls like the square root of local density.
    partials=np.zeros((7,tick(6.4),2),dtype='f')
    for t,x,y in births():
        n=len(x)
        span=max(3.61,np.max(abs(x)))
        amp=(.141 if n>60 else .287)/(max(1,n)**.487)
        for point,vertical in zip(x,y):
            pan=point/span*.857
            onset=t+r.uniform(-.017,.019)
            tap(d,onset,amp*r.uniform(.492,1.123),pan,'flag' if n>112 else 'scale',.281)
            # One note per concentric band on the collective iris. The
            # excitations share resonators. Their individual phase survives.
            k=int(math.hypot(point,vertical)*.0581)%7
            energy=r.uniform(-1.,1.)/(max(1,n)**.329)
            index=tick(onset-44+.031)
            partials[k,index,0]+=energy*math.sqrt(1.-pan)
            partials[k,index,1]+=energy*math.sqrt(1.+pan)
        if n<4:
            tap(d,t,.143,pan,'glass',.593)
    notes=np.zeros_like(partials[0])
    for k,pulse in enumerate(partials):
        resonator=tone('enamel',['D5','A5','C6','F5','A4','E6','D6'][k],k,.56,.331)
        for side in (0,1):
            notes[:,side]+=sg.oaconvolve(pulse[:,side],resonator)[:len(notes)]
    d.put(43.969,fade_tail(level(notes,.075),.43),.659,0.,.894,.137)
    thump(d,44.042,.541,78.,0,.417)
    thump(d,46.844,.359,110.,.114,.573)
    thump(d,48.374,.54,84,.1,.443)
    winding(d,48.462,.216,.24,1.146,37,1,1393.)
    # The eyes first catch the light individually. The population follows.
    tap(d,50.086,.604,-.423,'key')
    winding(d,50.161,.227,.315,.471,7,-1,917.)
    for k in range(488):
        t=50.13+3.866*r.random()**.729
        x=.736*math.sin((t-50)*1.47-2.23)+r.uniform(-.267,.267)
        amp=r.uniform(.026,.117)
        tap(d,t,amp,x,'key' if k%3 else 'flag',.594)
    tap(d,52.737,.468,.177,'glass')
    for i in range(5):
        at=54.089+i*.783
        wash(d,at,.21,(-1)**i*.763,.32,.45,1308.+297*i,1.,.921)
        twang(d,at,.142,219.81*2.**(i%2+.583),math.cos(i)*.634,.86,.887,up=True)
        spray(d,at-.19,.081,37,.293,math.cos(i)*.462,.31,'wing',.85)
    # The very same 154 chambers grow, break, grow again, and disappear.
    for i in range(154):
        q=i/153
        p=.692*math.sin(q*5.92*math.pi)
        lag=r.uniform(.0,.019)
        g=.113*r.uniform(.41,1.11)
        for start,dur,back,kind in [(57.982,3.394,False,'lip'),(62.442,1.032,True,'scale'),
                                   (63.57,1.17,False,'key'),(65.123,1.497,True,'scale')]:
            at=start+dur*(1.-q if back else q)
            tap(d,at+lag,g,p,kind,.273)
    for t in [62.672,65.427]:
        twang(d,t,.249,390.,.327,.338,.63)
        cutair(d,t+.032,.221,2431,-.21,.312)
        thump(d,t+.117,.239,174.,.12,.413,.186)
        spray(d,t,.116,88,.577,.021,.85,'glass',.783)
    # Last lid. Damp the upper partials before killing the light.
    thump(d,67.095,.531,76.,0,.557,.71)
    winding(d,67.27,.238,.422,1.823,19,1,841.)
    winding(d,68.71,.157,-.516,1.492,47,-1,1331.)
    spray(d,69.798,.172,112,.637,-.032,.66,'key',.18,True)
    tap(d,70.453,.646,-.05,'gear',.214)
    tap(d,70.505,.46,.052,'wood',.17)
    # Neck and satellite. One tiny release, then suspended air.
    wash(d,71.984,.15,.231,.418,.621,346.,.71,.53)
    v=bubble(r,416.,.017,-.126)
    d.put(71.846,v,.103,.006,.416,.512)
    tap(d,72.484,.197,-.04,'lip',.368)
    splash(d,72.513,.328,.132,1.18,True)
    v=bubble(r,685.,.023,.147)
    d.put(72.5,v,.144,.012,.941)
    tap(d,72.549,.062,.32,'glass')
    return dict(curve=[(31.,.81),(41.,1.),(47.91,.794),(50,.855),(54.,1.),(67.,.812),(70.534,1.),
        (70.7,.022),(71.3,.0),(71.741,.981),(73.74,.822),(75.1,.0)],wet=.891)
def air(d):
    veil(d,31.921,6.771,173,1761,.143,colour=.817)
    wash(d,34.397,.26,.39,1.681,1.426,411.,hall=1.018)
    rumble(d,32.497,5.673,49.,69.37,.273,.471)
    for i in (-1,1):
        wash(d,39.792,.237,i*.627,1.041,1.582,415.+i*116,hall=.313)
        veil(d,39.471+.031*i,4.168,591.,1996.,.11,i*.778,colour=.87)
    wash(d,42.394,.213,-.762,.68,.818,2587.)
    rumble(d,41.61,5.44,68.,35.,.246,.474)
    veil(d,42.978,7.49,121.,972.,.242,colour=.783)
    wash(d,48.912,.393,.879,1.114,.94,1095.)
    rumble(d,47.13,4.976,32.,71.6,.324,.39)
    wash(d,50.063,.367,-.57,.489,.641,971.)
    wash(d,52.083,.161,-.519,.883,1.768,672.)
    veil(d,50.123,7.922,661.,7314.,.136,colour=.704)
    veil(d,52.091,6.533,128.,499.,.198,colour=.81)
    wash(d,57.983,.369,.759,1.416,.871,912.)
    veil(d,57.479,9.697,117.,1191.,.153,colour=.7)
    for t in (62.891,65.693):
        wash(d,t,.359,-.479,.239,.86,1290.)
        rumble(d,t-.121,1.439,146.,49.,.267,.17)
    rumble(d,66.721,4.579,71.23,36.66,.279,.292)
    wash(d,70.33,.423,.243,1.381,.442,312.)
    veil(d,70.694,4.263,111.,475.,.067,colour=.567)
    return dict(curve=[(30.31,.11),(33.79,.72),(45.44,.881),(49.,1.),(60.,.862),(69.,1.),(70.39,.673),(70.716,.054),(74.,.161)])

def orchestra(d):
    # 6/8. A voice sees its double across the stereo field. D minor
    # gradually acquires its bright sixth, then a major third.
    strike(d,32.286,'D6',.154,.112,'celesta',1.27)
    bow(d,32.033,'D3',3.21,.218,-.017,'pipe',3,1.651,.971,hall=1.316)
    chord(d,32.579,'A3 E4 F4',3.19,[.187,.137,.184],'ooo',5,roll=.173,attack=1.476,release=1.03,hall=1.18)
    chord(d,34.327,'D2 A2 D3',3.422,[.34,.248,.24],'cello',5,attack=.626,release=1.23,hall=1.09)
    strike(d,34.448,'D4',.484,.08,'wire',.837)
    bow(d,34.618,'F4',1.168,.297,.29,'viola',5,.317,.373)
    bow(d,35.514,'E4',1.674,.383,.32,'viola',5,.353,.571,origin='F4',slip=.143)
    bow(d,36.708,'A4',1.824,.284,-.476,'choir',6,.55,.674,origin='E4',slip=.294,hall=1.02)
    for i,(at,n) in enumerate(zip([34.479,35.221,35.74,36.032,36.88,37.39,37.613],THEME)):
        strike(d,at,note(n)+(12 if i in [0,5] else 0),.29,.664*math.cos(i),'enamel',.863,dec=.863)
    progression=[
        (38.,'F2 C3 A3 E4',3.11),(41.,'G2 D3 A3 B3',2.976),
        (43.98,'D2 A2 F3 C4',2.92),(46.952,'Bb1 F2 D3 A3',1.58),(48.426,'C2 G2 C3 E3',1.55)]
    for t,notes,span in progression:
        chord(d,t,notes,span,[.391,.284,.263,.192],'cello',4,attack=.195,release=.498,grow=.47,hall=.91)
    for i,mel in enumerate([
        ('A4','E5','C5','A4','B4','D5'),('B4','F5','D5','B4','A4','G4'),
        ('F4','E4','D5','A4','C5','E5'),('F5','D5','A4','C5','E5','G5')]):
        # In imitation. The follower enters three eighths later and does
        # not retrace the octave of the starting line.
        t0=38.+3*i
        for j,n in enumerate(mel):
            at=t0+j*.5
            pan=-.061-.542*ramp(at,38.,42.365)
            lead=(.538 if not j%3 else .369)
            strike(d,at,n,lead,pan,'wire',.62,.427,.891,.674)
            if j%3==0:
                strike(d,at,note(n)-12,.343,pan*.57,'enamel',.936,.274,.793)
            if at<48.446:
                strike(d,at+1.48,note(n)-12,.296,-pan,'wire',.713,.36,.69,.71)
                strike(d,at+1.732,n,.111,-pan,'celesta',.917,.361,.57)
        for j in range(6):
            a=note(mel[j])
            if i<2 and j%2==1:continue
            strike(d,t0+j*.5+.249,a-24,.19,(-1)**j*.52,'slate',.68,.571,1.016,.46)
        for h in [0,3]:
            n=mel[h]
            bow(d,t0+h*.5,n,1.382,.276,-.411,'viola',5,.321,.519,hall=.94,grow=.31)
    # Opposed glissandi, made from the actual succession of new births.
    for j,(time,x,y) in enumerate(births()):
        n=len(x)
        if n<22 and j%4:continue
        step=(j//2)%7
        root=('D4','F4','G4','A4','C5','D5','E5')[step]
        dn=note(root)-12+(12 if j%3==1 else 0)
        amp=.047+min(.118,math.log1p(n)*.021)
        strike(d,time,dn,amp,.731*math.sin(.41*j),'enamel',.693,.167,.314,.543)
        if n>124:strike(d,time+.057,note('F5')+note('D4')-dn,amp*.667,-.78,'drop',.761,.188,.412)
    chord(d,44.236,'D3 A3 E4',3.18,[.237,.192,.164],'choir',5,attack=1.81,release=.76,hall=1.07)
    chord(d,47.316,'Bb2 D3 F4',1.673,[.261,.216,.174],'horn',4,attack=.441,release=.71,hall=.9)
    chord(d,48.528,'C3 E4 G4',1.458,[.322,.227,.159],'choir',5,attack=.411,release=.685,hall=.91)
    # Camera obscura. One dry accent, then each prism bends a separate note.
    for k in range(4):
        t=50.+k
        nn=('D3','F#3','A3','E4')[k]
        strike(d,t,nn,.482,-.391,'slate',.721,.472,1.266)
        bow(d,t,nn,.36,.336,-.319,'cello',3,.058,.194,hall=.68,intensity=.846,grow=-.442)
        for j in range(3 if k%2 else 5):
            v=('D5','A4','F#5','A5','E5','G5','B5')[(k+j*3)%7]
            strike(d,t+(j+.91)/6,v,.196+.079*(j==0),.671*math.sin((t+j/6.-50.)*1.47-2.23),'enamel',.776,.423,.46)
    # A wing senses pressure along its entire length.
    chord(d,53.65,'G2 D3 F#3 B3',4.03,[.405,.299,.248,.134],'pipe',3,attack=.734,release=.749,hall=1.16)
    chord(d,53.83,'A3 D4 F#4',3.79,.258,'choir',5,attack=1.631,release=.768,grow=.49,hall=1.29)
    for i,(off,n,dur,fr) in enumerate([(0.,'A4',1.37,'D4'),(1.13,'B4',1.06,'A4'),(1.885,'F#5',1.1,'B4'),(2.777,'E5',1.31,'F#5')]):
        bow(d,53.96+off,n,dur,.247,.523*math.sin(i*1.32),'flute',2,.167,.556,origin=fr,slip=.22,hall=1.224)
    for j in range(15):
        chorus=['G3','A3','B3','D4','E4','F#4','A4']
        strike(d,54.056+.262*j,chorus[j%len(chorus)],.221,.817*math.sin(1.131*j),'wire',1.26,.269,.856,.411)
    # On the shell, let the needle start the same phrase twice. Even the
    # acoustic space is cut when the order vanishes the second time.
    for t in (58.036,63.627):
        strike(d,t,'B2',.573,-.107,'wire',.546,.77,.86)
        for i,n in enumerate(['B4','F#5','C#6','D6','A5','F#5','B5']):
            offset=[0,.514,.791,1.086,1.731,2.571,3.161][i]
            if t>61 and offset>2.:continue
            strike(d,t+offset,n,.412-.029*i,.557*math.cos(i*1.071),'celesta',1.029,.207,1.11,.42,i)
            strike(d,t+offset+.021,note(n)-12,.376,-.61*math.sin(i*.932),'wire',.719,.18,.598,.349,i)
    chord(d,58.091,'B2 F#3 D4 C#5',3.861,[.411,.262,.242,.128],'cello',4,attack=.71,release=1.018,hall=.851)
    bow(d,58.161,'B4',3.306,.157,-.571,'oh',5,2.38,.677)
    bow(d,60.193,'F#4',1.931,.209,.43,'viola',4,.27,.588)
    chord(d,63.624,'B2 F#3 D4',1.812,[.395,.254,.193],'cello',4,attack=.634,release=.32,hall=.838)
    # Return to a single blind body.
    chord(d,66.989,'B1 D3 F#3 A3',2.945,[.366,.255,.18,.15],'pipe',3,attack=.187,release=.693,hall=.691)
    bow(d,67.049,'D4',2.173,.254,.257,'viola',5,.312,.731,hall=.686,grow=-.42)
    strike(d,68.304,'B4',.263,.217,'enamel',.713)
    strike(d,69.113,'F#4',.322,-.371,'wire',.921,dec=.617,vel=.492)
    strike(d,71.829,'E5',.124,.196,'celesta',1.276,.133,1.731)
    return dict(curve=[(29.,.56),(32.,.73),(34.,1.),(37.98,.918),(48.,.883),(49.769,1.),(50.051,.958),(55.,1.),
       (57.81,.813),(58.01,1.),(62.303,1.),(62.73,.16),(63.109,.031),(63.573,.014),(63.621,.916),
       (65.094,1.),(65.514,.045),(65.873,0.),(66.893,0.),(66.987,.873),(68.94,.891),(70.01,.429),
       (70.557,.0),(71.722,.0),(71.826,.869),(73.841,.603),(75.828,.0)])

