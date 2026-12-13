"""III. What the sky stops doing and the ground keeps doing.

Water receives only observed impacts. The flowers have their own bus. After
120.48 that track is made solely of predictions, including the many errors.
"""
from score.instruments import *
from score.matter import *
from rain_clock import Basin

STOP=120.48
DRIP=98.40
@lru_cache(None)
def field():
    # Same grid, row order and hexagon spacing as worlds.garden.coords.
    uv=np.array([(q,r) for r in range(-27,28) for q in range(-54,55)
                 if (q+r*.5)**2+(r*.866)**2<27.1**2])
    p=np.stack([(uv[:,0]+uv[:,1]*.5)*2.12,1.836*uv[:,1]],axis=1)
    p=p[np.argsort(np.linalg.norm(p,axis=1))]
    return Basin(p[:,0],p[:,1])
def ears(x,y,t):
    # Listening radius and position follow the flight, then reverse left/right
    # when the camera turns upside down. They are deliberately closer than
    # the actual lens, so that the listener can still pick out separate blows.
    pos=[(86.,0,0,2.32),(91.,0,0,7.642),(94.,0,0,9.7),
         (101.87,-4,-6.7,4.71),(104.,-1.57,-1.2,3.92),(106.,4.,2.3,3.419),
         (108.,7.7,7.44,4.165),(110.,6.85,11.2,5.41),(111.,1.,1.,9.),
         (116.,1.,1.,16.),(118.,0.,-9.2,5.67),(120.53,0.,-6.89,4.73),
         (124.81,0.,-.28,3.491),(129.,-.46,1.22,4.127),(132.6,0.,0.,6.793),
         (135.613,0.,0.,2.97),(137.812,0.,0.,1.292)]
    q,u,v,d=np.asarray(pos).T
    a=x-np.interp(t,q,u);b=y-np.interp(t,q,v);h=np.interp(t,q,d)
    rad=np.sqrt(a*a+b*b)
    strength=(3.13/h)*np.exp(-.89*(rad/h)**1.579)
    ang=math.pi*ramp(t,121.1,127.23)
    pan=.93*np.tanh((a*np.cos(ang)+b*np.sin(ang))/(h*.81))
    return strength,pan
@lru_cache(None)
def happenings(sense='impact'):
    b=field()
    if sense=='impact':data=b.rain
    elif sense=='sounding':data=b.wake
    else:data=b.forecasts
    t=data+12
    ok=((t>=86.)&(t<94.))|((t>=102.)&(t<137.847))
    i,j=np.nonzero(ok)
    t=t[i,j]
    # No points outside the dimensions of the active section.
    box=np.where(t<94.,13,np.where(t<110.,18,np.where(t<118.,26,27)))
    mask=np.hypot(b.x[i],b.y[i])<2.12*(box+.1)
    t,i,j=t[mask],i[mask],j[mask]
    strength,pan=ears(b.x[i],b.y[i],t)
    return t,strength,pan,i,j
def show():
    for m in ['impact','sounding','prediction']:
        t,v,p,i,j=happenings(m)
        print(m,'spatial candidates',len(t),'before/after cut',sum(t<=STOP),sum(t>STOP),'last',round(t.max(),5))
        if m=='impact':assert not (t>STOP).any()
        for a,b in [(86,94),(102,110),(110,118),(118,STOP),(STOP,129),(129,138)]:
            k=(t>=a)&(t<b)
            print('%6.2f..%6.2f'%(a,b),' count',np.sum(k),'close',np.sum(k&(v>.28)),'weight',round(np.sum(v[k]**2),1))
def crown(d,at,a,pan,size):
    """The cavity opens. A hollow rebound, then the jet breaks into a few beads."""
    rng=np.random.default_rng(1529+int(at*1143))
    u=sec(.39*size)
    x=np.zeros_like(u)
    for off,f,jump,ring,amp in [(.003,274,.61,.015,.57),(.023,433,.69,.034,1.),(.031,498,.59,.023,.61),
                                  (.078,1041,.51,.014,.38),(.157,691,.416,.022,.51)]:
        off*=rng.uniform(.846,1.12)
        v=u-off*size
        pos=np.maximum(v,0.)
        sine=np.exp(-pos/(size*ring))*ramp(v,0.,.00133)*ramp(v,.225,.18)
        phi=phase((f/size)*(1.+jump*(1.-np.exp(-pos/(ring*size*.7)))))
        burst=.81*np.sin(phi)+.31*np.sin(phi*2.021+.71)+.25*np.sin(phi*2.734-.87)
        x+=amp*sine*burst
    # There is a broad, wet component underneath the pitched one.
    y=haze(rng,u,740,12940,2)
    z=haze(rng,u,414,2847,2)
    x+=ramp(u,0.,.0006)*(.142*y*np.exp(-u/.041)+.21*z*np.exp(-u/.094))*(.88+.28*smooth_noise(rng,len(u),109.))
    d.put(at,level(fade_tail(x),.123,.114),a,pan,.541,.67)
    for _ in range(13):
        f=rng.uniform(470.,2140.)
        dt=rng.uniform(.062,.417)*size
        p=pan+rng.uniform(-1.,1.)*.415*(dt*2+.033)
        b=bubble(rng,f/size,rng.uniform(.0111,.0326),rng.uniform(.274,.734))
        d.put(at+dt,fade_tail(b),a*rng.uniform(.02,.09)*np.exp(-3.*dt),p,.917,.37)
def attacks(d,at,level0,pan,key,wide=False):
    """An actual water contact, not the lighter actuation of a petal."""
    splash(d,at,level0*.734,pan,.635)
    crown(d,at+.003,level0*(.97 if wide else .746),pan,
          1.342 if at>90 else (1.136 if wide else .824+.135*math.cos(at*2.41)))
    thump(d,at,.291*level0,tune(key)/2,pan*.7,.227,hall=.71,impact=.56)
    strike(d,at+.006,key,level0*.685,pan,'enamel',.893,.481,1.582,.704)
    strike(d,at+.016,note(key)+12,level0*.281,-.31*pan,'celesta',1.131,.344,1.15,.532)
    tap(d,at,level0*.347,pan,'lip')
    if wide:
        for j in range(13):
            p=pan+d.rng.uniform(-.517,.517)
            t=at+.047+j*.0267+d.rng.normal()*.0157
            splash(d,t,level0*.11/(1+.158*j),p,.793,True)
def click(d,at,a,pan=0.,factor=1.):
    tap(d,at,.71*a,pan,'key')
    tap(d,at+.044*factor,.44*a,pan-.036,'lip')
    winding(d,at+.012,.36*a,pan,.341*factor,9,-1,1141.,.492)
    tap(d,at+.297*factor,.366*a,pan,'glass')
    for i in range(8):
        tap(d,at+.026*factor*i,.197*a,pan+.11*math.sin(TAU*i/8),'scale',.296)
def actuation(d,at,a,pan):
    late=float(ramp(at,117.,120.46))
    tap(d,at,(.76-.23*late)*a,pan,'key' if late<.55 else 'gear',.334+.23*late)
    tap(d,at+.137,(.441-.279*late)*a,pan,'flag',.221)
    tap(d,at+.473,(.542-.146*late)*a,pan,'scale' if late<.55 else 'wood',.61)
def machinery(d):
    # Dry body, actuators, and the little metallic ricochet left by each motion.
    r=d.rng
    click(d,76.9,.617,-.071,1.34)
    me=field()
    for i in range(1,37):
        x,y=me.x[i],me.y[i]
        h=math.hypot(x,y)
        actuation(d,76.9+.135*h,.393*math.exp(-h/4),.771*math.tanh(.527*x))
        tap(d,77.89+.18*h,.226*math.exp(-h/4),math.tanh(.411*x),'lip')
    for j in range(5):
        at=80.59+j*1.31
        click(d,at+.126,.524,.233*math.cos(1.231*j),1.)
        for side in (-1,1):
            actuation(d,at+.766+side*.656,.156,side*.553)
    # The time-lens opens, well before the falling pearl reaches it.
    click(d,DRIP-2.21,.668,-.13,3.041)
    winding(d,DRIP-1.811,.237,.142,1.792,23,1,617.,.711)
    twang(d,DRIP-.883,.111,290.,-.41,.71,.796,True)
    tap(d,DRIP-.423,.224,.139,'glass',.814)
    for i in range(1,37):
        x,y=me.x[i],me.y[i]
        offset=.6*y-.23*x+1.1*math.sin(.4*y+x*.6)
        t=DRIP+offset-2.21
        if 94<=t<101.86:
            actuation(d,t,.19*math.exp(-math.hypot(x,y)/7),.786*math.tanh(.331*x))
    t,w,p,idx,j=happenings('sounding')
    use=np.flatnonzero(w>.021)
    for q in use:
        level0=r.uniform(.69,1.08)*w[q]
        at=t[q]
        actuation(d,at,level0*.543,p[q])
        if w[q]>.415:tap(d,at+1.159,.227*level0,p[q],'lip',.411)
    print('audible flower actions',len(use),'after rain',sum(t[use]>STOP),flush=True)
    # The mechanical bed stays attenuated while our backs are turned to it.
    curve=[(74,.71),(76.51,1.),(79.67,1.),(85.98,.874),(86.23,.813),(92.69,.73),(94.11,.513),
           (96.07,.891),(97.56,1.16),(100.,1.),(102,.81),(104.58,.91),(111.17,.77),(117.176,.733),
           (120.436,.772),(120.537,.006),(120.84,.026),(121.284,.121),(122.379,.298),(124.711,.617),(126.716,.782),
           (129.,.846),(131.85,.817),(134.547,.724),(136.891,.278),(137.626,.0)]
    return dict(curve=curve,wet=.751,alt=True)
def air(d):
    # The sky, including the directed close-ups. Its whole return, wet or
    # dry, is cut at the same instant. No future impact is written here.
    r=d.rng
    veil(d,73.693,4.514,316,2668,.073,colour=.73)
    wash(d,76.613,.194,.037,.894,.313,811.,drive=.712)
    attacks(d,76.65,1.042,.036,'D4',True)
    for j,n in enumerate(('A4','E5','F5','C5','A4')):
        at=80.59+j*1.31
        attacks(d,at,.792-.051*j,.214*math.cos(j*1.23),n,False)
        for k in range(4):
            splash(d,at+.171+.082*k,.107/(1+.381*k),r.uniform(-.58,.58),.678,True)
    # Each of the near showers comes from the same event records as the image.
    t,w,p,i,j=happenings('impact')
    assert t.max()<=STOP
    visible=np.flatnonzero(w>.063)
    for k in visible:
        splash(d,t[k],w[k]*r.uniform(.097,.232),p[k],.56,True)
        if w[k]>.715:tap(d,t[k],w[k]*.249,p[k],'gear',.516)
    print('audible impacts',len(visible),'last',round(max(t[visible]),4),flush=True)
    veil(d,82.31,12.179,631,7960,.143,colour=.812,
         shape=[(0,.0),(4.,.52),(8.,1.),(10.96,.84),(11.82,0.)])
    veil(d,85.53,8.851,121.,987.,.106)
    # A negative impulse in the pressure at the cut to slow motion.
    wash(d,93.943,.212,-.27,.823,.453,381.)
    veil(d,94.33,3.703,313,3711,.041,.04,colour=.813)
    wash(d,DRIP,.291,.19,1.363,.353,1638.,.61,.936)
    attacks(d,DRIP,1.347,.0,'D4',True)
    rumble(d,DRIP-.071,2.671,71.,34.27,.536,.061)
    for j in range(5):
        t=DRIP+.157+.314*j
        splash(d,t,.16-.02*j,.61*math.sin(j*2.23),.914,True)
    # Broad pressure and distant hiss are underscoring, the individual
    # foreground contacts remain synchronised to their droplets.
    levelshape=[(0,.02),(1.31,.413),(3.43,1.04),(6.32,.75),(8.96,1.21),
                (11.47,.88),(14.662,1.11),(17.89,1.23),(20.11,1.18),(20.59,.955),(21.,0.)]
    veil(d,99.71,22.251,843,8534,.37,colour=.882,shape=levelshape)
    veil(d,99.74,22.227,122,1227,.336,colour=.587,shape=levelshape)
    veil(d,101.671,20.39,6117,14910,.096,colour=.9,shape=levelshape)
    for y in [102.391,103.823,105.791,107.287,108.89,109.88,116.83,118.28]:
        wash(d,y,.286,r.choice([-1,1])*.816,.753,.514,375.+571*r.random(),drive=1.21)
    rumble(d,109.627,8.78,31.28,52.,.424,.28)
    # The distant shower, wide and only lightly coloured by the space.
    for q in range(152):
        t0=101.+r.random()*19.47
        freq=r.uniform(1172.,4217.)
        raw=water_once(int(r.integers(0,45)),True)
        colour=level(reson(raw,freq,2.31),.096,.1)
        d.put(t0,colour,r.uniform(.047,.156),r.uniform(-1,1),.263,.361)
    return dict(wet=.89,curve=[(73.,.38),(76.321,1.),(77.,.963),(80.,.856),(85.2,.932),(89.98,1.),
              (93.74,.874),(94.324,.031),(95.545,.062),(96.883,.479),(98.251,.932),(99.81,.888),
              (103.,1.),(109.81,.981),(115.67,1.11),(119.73,.971),(120.442,1.07),(STOP+.021,.0)])

def word(d):
    # The mouth has become a field of percussive voices. No recorded water
    # sounds, no repeating file. A clock with no contact still sounds.
    t,w,p,idx,cycle=happenings('prediction')
    me=field()
    dist=np.hypot(me.x,me.y)
    note_map=['D4','A4','E5','F5','C5','A4','D5','E4','A3','C5','G5','D6','A5','F5']
    use=np.flatnonzero(w>.054)
    for k in use:
        i=idx[k]
        q=int(math.floor(dist[i]*1.93+1.762*math.cos(me.x[i]*.79)+cycle[k]*.481))
        n=note_map[q%len(note_map)]
        # No phase quantisation. The hall slowly reveals the missing rain.
        sound=t[k]
        gain=w[k]*d.rng.uniform(.19,.36)*(1.-.132*ramp(sound,119.,121.))
        strike(d,sound,n,gain,p[k],'enamel',1.042,.584,.457,.521,int(i%3))
        tap(d,sound+.0016,gain*(1.241 if sound<STOP else .661),p[k],'lip',.244)
        if i%4==1 and dist[i]<17.:
            strike(d,sound-.298,note(n)+12,gain*.611,p[k],'drop',.84,.47,.764,.467,int(i%2))
    programme=me.forecasts[0]+12
    # One identifiable iris returns, on a phrase already heard on water.
    for j,when in enumerate(programme):
        if STOP<when<137.13:
            part=j-20
            n=('D5','A4','E5','F5','C5','A4','D5','A4','E5','F5')[part]
            s=math.sin(part*1.797)*.431
            strike(d,when,n,.496 if when<129 else .427,s,'celesta',1.673,.367,1.16,.619,j%4)
            strike(d,when+.016,note(n)-12,.289 if when<129 else .173,s-.14,'wire',1.496,.239,1.347,.592,j%3)
    print('audible anticipated notes',len(use),'after rain',sum(t[use]>STOP),flush=True)
    return dict(wet=1.08,curve=[(85,.6),(90.,.47),(92.7,.712),(94.19,.1),(95.,0.),(101.7,0.),
           (102.85,.675),(109.82,.841),(119.,.734),(120.473,.416),(120.524,.015),(120.781,.021),(121.466,.63),
           (123.49,.747),(126.567,1.233),(128.134,1.513),(129.68,1.38),(132.61,1.181),(135.27,.721),(137.89,.0)])
def orchestra(d):
    # Wait through the first contact. On the trial strikes the struck metal
    # supplies most of the harmony. Only a faint shadow is played beneath it.
    bow(d,76.937,'D3',2.738,.097,-.13,'ooo',3,1.82,.93,hall=1.28)
    bow(d,79.713,'A3',4.174,.071,.31,'flute',3,2.54,1.498,hall=1.21)
    bow(d,82.919,'D2',4.813,.132,-.167,'bass',2,2.23,.83,hall=1.06)
    bow(d,85.308,'F3',3.603,.14,-.29,'cello',3,1.56,.89,grow=.384)
    bow(d,85.271,'E4',2.918,.119,.21,'viola',4,1.243,.68,hall=.962)
    clock=field()
    for j,at in enumerate(clock.rain[0,1:5]+12):
        n=('D4','A4','E5','F5')[j]
        strike(d,at,n,.429-.051*j,-.211+.149*j,'wire',.911,.231,1.1,.423)
        if j<2:continue
        when=clock.forecasts[0,j+1]+12
        bow(d,when-.74,note(n)-24,1.174,.224,.371*math.sin(j*2.1),'fret',4,.576,.718,hall=.953)
    chord(d,88.836,'C2 G2 D3 A3',3.861,[.191,.177,.151,.163],'pipe',3,attack=1.721,release=1.411,hall=1.196)
    bow(d,90.484,'G4',3.071,.166,-.22,'viola',4,1.75,.745,origin='F4',slip=.518,hall=.976)
    bow(d,90.878,'A4',3.02,.133,.44,'ooo',6,2.18,1.21,hall=.757)
    # R04. A note starts from silence in reverse, blooms, then a falling drop
    # joins its after-sound a fraction of a second after the expected beat.
    z=tone('celesta','D5',2,.696,.35)
    d.put(97.992-len(z)/RATE,z[::-1],.313,-.12,1.37,.28)
    bow(d,94.336,'D5',2.533,.092,.056,'airglass',3,1.78,.953,hall=1.271)
    bow(d,95.112,'A3',3.145,.177,.326,'ooo',5,2.671,.637,hall=1.074)
    bow(d,95.537,'E4',2.413,.163,-.325,'choir',4,2.19,.887,hall=.947)
    strike(d,96.463,'A4',.259,.214,'wire',1.06,.21,.83,.428,reverse=False)
    strike(d,97.713,'F5',.213,-.21,'enamel',1.01,.465,1.74,.363)
    # Twelve bars of growth. A downbeat lasts the period of the early rain.
    # The orchestra plays in metre, the actual droplets have no metronome.
    b=1.86;start=STOP-12*b
    basses=['D2','F2','Bb1','A1','G1','C2','F2','Bb1','G1','A1','D2','C2']
    tones=[
      'D3 A3 F4 E5','C3 A3 E4 C5','F3 A3 C4 D5','E3 A3 C4 E5',
      'D3 A3 Bb3 F4','G3 C4 E4 D5','C3 A3 C4 E5','F3 A3 D4 C5',
      'D3 G3 Bb3 A4','E3 G3 C#4 E5','A2 A3 F4 E5','G2 D3 E4 A4']
    ob=[
      'D5 A4 E5 F5','C5 A4 G4 C5','D5 C5 F5 A5','G5 E5 A4 C5',
      'D5 Bb4 F4 G4','C5 D5 E5 G5','A5 G5 E5 C5','F5 D5 C5 A4',
      'Bb4 D5 F5 A5','G5 E5 C#5 A4','D5 A5 F5 E5','D5 E5 A5 C6']
    for k,(bass,ch,top) in enumerate(zip(basses,tones,ob)):
        mark=start+k*b
        gain=.55+.48*float(ramp(k,0.,7.))+.17*(k==10)
        l=ch.split();v=top.split()
        blow=.39+.241*float(ramp(k,2.,8.))
        bow(d,mark-.031,bass,b*.979,.49*gain,-.07,'bass',2,.123,.434,hall=.592)
        bow(d,mark+.061,note(bass)+12,b*.86,.312*gain,.17,'cello',4,.138,.409,hall=.639,intensity=.677,grow=-.24)
        chord(d,mark+.011,ch,b*.947,[q*gain for q in (.284,.238,.224,.129)],
              'viola' if k<8 else 'cello',4,roll=.026,attack=.36,release=.381,hall=.671,grow=.39,intensity=.633)
        if k in (0,2,4,6,7,8,9,10,11):
            chord(d,mark-.045,' '.join(l[:3]),b*.915,[q*gain for q in (.27,.227,.184)],
                  'horn',3,attack=.38 if k%2==0 else 1.471,release=.519,roll=.013,hall=.821,intensity=blow,grow=.386)
        # Alternating eighths are passed from the wet organ to the hammer.
        for j in range(8):
            t=mark+j*b/8
            n=note(v[j//2])-(12 if j%2==0 else (24 if j%4==1 else 0))
            if k<2 and j%2:continue
            strike(d,t,n,(.29 if j%4==0 else .164)*gain,math.sin(j*2.09+k*.792)*.61,
                   'wire' if j%2==0 else 'enamel',.62,.284,.619,.622)
        # The skin of the rain. No sampled percussion.
        if k>0:
            thump(d,mark,.442*gain,tune(bass),0.,.378,.754,.52)
            thump(d,mark+b*.37,.197*gain,119,-.43,.191,.361,.697)
            thump(d,mark+b*.625,.276*gain,tune(bass)*1.503,.219,.341,.41,.479)
        if k>=2:
            for j in [0,3,6]:
                n=note(l[[0,1,0][j//3]])-(12 if j!=3 else 0)
                bow(d,mark+b*j/8,n,.251,.251*gain,(-1)**j*.433,'rosin',3,.062,.181,hall=.454,intensity=.679,grow=-.374)
        if k>=6:
            for j in (1,2,4,5,7):
                tap(d,mark+b*j/8,.24 if j==4 else .099,math.sin(j*3.1)*.574,'wood',.88)
        if k%2==0:
            strike(d,mark,l[0],.363*gain,-.241,'brass',1.14,.282,1.4,.62)
        if k in (1,4,8,10):
            wash(d,mark,.266*gain,-.691,1.16,.541,431.,hall=1.21)
    # A solo line grows into a crowd. The long values cross the little attacks.
    melody=[(0,'D4',.807),(.62,'A4',1.075),(1.57,'E5',.642),(2.036,'F5',.953),
            (2.806,'C5',.621),(3.326,'A4',.793),(3.952,'D5',1.21),
            (5.092,'E5',.462),(5.476,'G5',.756),(6.04,'A5',1.232),
            (7.08,'F5',.672),(7.679,'E5',.441),(8.,'D5',.845),(8.763,'Bb4',.581),
            (9.264,'C#5',.673),(9.87,'D5',1.16),(10.913,'E5',.416),(11.32,'A5',1.02)]
    prev=None
    for i,(off,n,span) in enumerate(melody):
        t=start+off*b
        mass=float(ramp(off,.2,7.31))
        bow(d,t,n,b*span,(.216+.138*mass),.282,'choir',6,min(.618,b*span*.484),.494,
            hall=.979,intensity=.67+.166*mass,grow=.36,origin=prev if i%4 else None,slip=.113)
        if off>1.:
            bow(d,t+.033,note(n)-12,b*span*.911,.228+mass*.1,-.48,'viola',4,.291,.465,
                origin=prev and note(prev)-12,slip=.084,hall=.9,intensity=.65)
        prev=n
    # Absolute break in the orchestral track. Only the independent petals
    # have sound for the next eight seconds.
    chord(d,128.717,'C2 G2 E3 A3',3.717,[.22,.19,.164,.139],'ooo',5,hall=1.648,attack=2.11,release=1.37)
    bow(d,129.267,'E5',2.936,.153,-.4,'flute',3,1.91,.927,hall=1.38)
    chord(d,131.41,'D2 A2 D3 F3',3.273,[.296,.239,.202,.178],'pipe',3,hall=1.041,attack=.761,release=1.23)
    bow(d,131.487,'D5',2.932,.218,.28,'choir',7,1.518,.658,hall=1.34)
    chord(d,133.187,'G2 D3 A3 E4',3.472,[.254,.229,.206,.113],'viola',4,attack=1.416,release=.962,hall=1.26)
    bow(d,134.387,'A5',2.792,.177,.517,'ooo',5,1.728,.71,hall=1.232)
    chord(d,135.116,'D3 A3 E4 F#4',2.819,[.329,.327,.258,.225],'choir',6,
          attack=2.47,release=.887,grow=.811,hall=1.293)
    for i in range(14):
        n=('A3','D4','F#4','E5','A5','D6','E6')[i%7]
        at=134.825+3.14*(1-(1-i/14)**1.251)
        strike(d,at,n,.146+i*.01,math.cos(2.37*i)*.727,'celesta',1.213,.217,.91,.447)
    wash(d,137.664,.35,.127,2.43,.67,1714,hall=1.11)
    return dict(curve=[(74,.786),(76.767,.92),(86.,1.),(93.41,.841),(94.17,.176),(95.,.241),
          (96.21,.886),(98.31,.841),(102.,1.),(109.09,.936),(113.91,.837),(117.96,.943),(120.38,.987),
          (STOP+.087,0.),(128.41,.0),(129.26,.821),(132.295,1.),(136.711,1.),(137.82,.84),(138.911,.177),(140.233,.0)])
if __name__=='__main__':show()

