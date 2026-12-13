"""I. In the time it takes to say one syllable."""
from score.instruments import *
from score.matter import *

# Seven strokes. The first five are recognisable when the apparatus grows.
THEME=('D4','A4','E5','F5','C5','A4','D5')
def keys():
    struck=[]
    for i in range(-7,28):
        for j in range(6):
            x=i*.99+j*(.81+.071*math.sin(i*1.04+j))
            if x<-.01:continue
            t=6.15+(math.sqrt(1.431**2+4*.239*x)-1.431)/.478
            if t<11.037:struck.append((t,i,j))
    return sorted(struck)
def flights():
    u=np.linspace(0.,7.,900)
    q=np.clip((u+.79)/8.73,0,1)
    y=-14.+39.61*q**3*(10.+q*(-15.+6.*q))
    for i in range(40):
        centre=-19.8+1.58*i
        if y[0]<=centre<=y[-1]:
            t=11.+np.interp(centre,y,u)
            yield t,i
def ink():
    # Time at which the response travels halfway down each stroke.
    for i in range(7):yield 18+6.89+.191*i+.336*.5+.112,i
def word(d):
    who(d,.388,a=.829)
    who(d,26.46,'me',a=1.133,stretch=1.04,choir=True)
    return dict(wet=.793,curve=[(0,1),(25,1),(28.551,1),(29.87,.0)])
def machinery(d):
    # Preparatory tension. The sound passes a little before the red point.
    tap(d,1.846,.28,-.658,'lip')
    winding(d,2.079,.19,-.317,.631,7,fq=1602)
    cutair(d,2.713,.331,4327,-.614,.163)
    thump(d,2.975,.839,49,.0,.647,.92)
    twang(d,2.977,.913,146.835,-.08,2.57,.937)
    tap(d,2.983,.81,.05,'gear')
    spray(d,2.977,.29,95,.883,.047,.665,'flag')
    winding(d,3.216,.227,.358,.681,12,-1,fq=926,hall=.78)
    tap(d,3.564,.306,.498,'glass')
    wash(d,4.878,.319,.756,.77,.319,791)
    tap(d,4.98,.404,.258,'wood')
    for t,i,j in keys():
        first=(i==0 and j==0)
        pan=min(.934,max(-.944,.4*math.sin(.46*i)+j*.092-.036))
        v=(.988 if first else .732 if not j else .381/(1.+.28*j))
        v*=d.rng.uniform(.84,1.105)
        tap(d,t,v,pan,'key' if j%2==0 else 'gear',.52)
        tap(d,t-.0087,.408*v,-pan,'lip',.31)
        tap(d,t+.0841,.375*v,pan,'wood',.23)
        if j==0:
            winding(d,t-.29,.196,.092,.41,5,fq=1392.-i*19.01)
            spray(d,t,.133,15,.25,pan,.317,'flag')
            thump(d,t,.264 if i else .544,110.+11*math.sin(i),pan*.44,.173,.44,.467)
    for t,i in flights():
        p=math.sin(i*1.783)*.817
        tap(d,t,.224,p,'wood',.748)
        cutair(d,t-.11,.201,2021+395*math.cos(i),p,.31)
        spray(d,t,.083,21,.337,p,.321,'gear',.821)
    for t,f,pan in [(10.991,46,-.014),(13.673,61,.21),(15.48,54,-.113),(17.88,74,.31)]:
        thump(d,t,.941 if t<11.1 else .453,f,pan,.731,.724)
        winding(d,t+.023,.327,-pan,1.242,24,-1,fq=513)
    for i in range(18):
        t=18.356+6.337*(1.-(1.-i/18)**1.421)
        p=math.sin(4.1*i)*.84
        cutair(d,t,.147,1792.+62*i,p,.263)
        twang(d,t,.189*(1.-.026*i),146.83*2**(i%4*.58333),p,.73,.792)
        tap(d,t,.129,p,'scale')
    for t,i in ink():
        pan=-.47+.158*i
        tap(d,t-.034,.353,pan,'wood')
        tap(d,t,.358,pan,'key')
        # The neighbouring plates land a few milliseconds apart.
        spray(d,t-.149,.153,161,.493,pan,.424,'scale',hall=.734)
        spray(d,t-.228,.073,93,.273,pan,.441,'gear',.523,True)
        if i in (0,3,6):thump(d,t,.29,126.-i*9,pan*.42,.167,.623,.66)
    tap(d,26.688,.317,.21,'glass',1.)
    # At the blackout the gesture travels back over the seven teeth.
    for j in range(7):
        t=29.229+j*.17
        spray(d,t,.223/(1+.14*j),52,.289,.33-.12*j,.36,'lip',.36)
        tap(d,t,.182/(1+.21*j),.32-.1*j,'gear')
    return dict(curve=[(0,1.),(9.2,1.),(13.81,.83),(18,1),(25.14,1),(26.51,.698),(28.94,.056),(29.11,1.),(30.54,.706),(31.43,.0)])
def air(d):
    veil(d,.09,4.81,93,417,.126,colour=.752)
    veil(d,.831,3.11,1752,7161,.057,pan=-.162,colour=.681)
    rumble(d,.721,4.818,44.1,76.8,.284,.413)
    wash(d,2.968,.721,.81,.911,.81,943,hall=.98)
    wash(d,3.108,.418,.348,.642,1.02,222,hall=1.11)
    veil(d,4.31,7.61,80,856,.156,colour=.47)
    veil(d,4.81,6.65,1187,3987,.098,colour=.85)
    rumble(d,8.531,4.417,68.,34.7,.37,.526)
    wash(d,10.914,.643,-.49,1.36,.852,931,hall=1.11)
    veil(d,10.827,7.97,129.,716.,.322,colour=.684)
    veil(d,10.11,9.41,871.,7922.,.144,colour=.659)
    for i,at in enumerate([11.16,12.753,14.49,15.718,16.77,17.89]):
        wash(d,at,.396+.164*math.sin(i),(-1)**i*.593,.76,.75,387*1.286**i,drive=1.29,hall=1.)
    rumble(d,13.018,5.537,35.,57.92,.342,.51)
    wash(d,17.968,.473,.943,1.07,.46,1691.,drive=1.54)
    for i,at in enumerate((18.061,19.41,20.894,21.798,22.37,23.989)):
        wash(d,at,(.16,.088,.193,.09,.164,.206)[i],.85*math.cos(2.92*i),
             .271+.322*d.rng.random(),.333+.376*d.rng.random(),673.+d.rng.uniform(100,2376))
    rumble(d,19.937,7.14,42.25,55.,.462,.682)
    veil(d,18.07,8.941,129.,631.,.167)
    wash(d,26.24,.474,.52,2.711,.443,641,drive=1.021)
    wash(d,26.57,.327,-.31,1.846,.19,3162)
    wash(d,29.314,.348,-.67,.21,1.458,471)
    rumble(d,28.968,1.903,61.,22.1,.274,.28)
    return dict(curve=[(0,.2),(1.7,.81),(2.73,1),(25.9,1),(26.61,.314),(28.62,.071),(29.1,1.),(30.3,.417),(31.1,.0)])
def orchestra(d):
    # Breath and the low pipes have not quite found a common pitch.
    bow(d,.619,'D2',2.228,.223,-.091,'bass',2,1.88,.78,hall=.881)
    bow(d,1.148,'A4',2.11,.091,.324,'ooo',3,1.617,.886)
    strike(d,2.986,'D4',.472,-.15,'brass',1.317,.24,1.18)
    strike(d,3.031,'A5',.163,.14,'celesta',1.09)
    chord(d,3.063,'D2 A2 E3',2.847,[.312,.26,.214],'pipe',3,hall=1.317,attack=.46,release=.812)
    bow(d,3.472,'F4',1.179,.128,-.583,'viola',3,.921,1.21)
    strike(d,4.876,'E4',.216,.332,'enamel',.714)
    pattern=list(THEME)+['A3','D4','E4','F4','G4','D5','E5','A5']
    for t,i,j in keys():
        # A music box is the bridge between the mechanical and tonal tracks.
        if j==0:
            n=pattern[i%len(pattern)]
            strike(d,t,n,.741-.178*math.sin(i*1.4)**2,math.sin(i*.559)*.51,'wire',.676,.29,.77,.721)
            strike(d,t+.011,note(n)+12,.156,-.38*math.sin(i),'enamel',.81,.18,.58)
        elif j in (1,3,5) and (i+j)%2:
            n=('A3','D4','F4','C5','E5')[(2*i+j)%5]
            strike(d,t+.017,n,.071+.134/(j+.72),.18*j-.211,'celesta',.68,.41,.71)
    bow(d,6.079,'D2',4.648,.218,-.218,'cello',5,.78,1.41,hall=.76)
    bow(d,6.94,'A2',3.84,.191,-.39,'cello',4,1.74,1.14,intensity=.438)
    bow(d,7.67,'C4',3.12,.16,.427,'viola',4,.938,.653,intensity=.74,grow=.11)
    bow(d,8.164,'E5',2.481,.124,-.611,'choir',5,1.94,.62)
    chord(d,9.416,'G2 D3 E4',1.47,.218,'horn',3,hall=1.09,attack=1.294,release=.56,grow=.581)
    # The inner nave opens. Bass and treble move in opposite directions.
    chord(d,10.898,'D2 A2 F3 E4',3.,[.73,.517,.52,.33],'horn',4,roll=.061,attack=.158,release=.914,hall=.887,intensity=.79,grow=-.32)
    chord(d,10.879,'D3 A3 E4',3.151,[.432,.344,.283],'cello',5,attack=.341,release=.671,hall=.86)
    strike(d,11.13,'D3',.344,.087,'brass',1.19,.16,1.454)
    bow(d,10.762,'D5',2.396,.343,.173,'choir',6,.647,.734,hall=1.06,grow=.75)
    bow(d,12.776,'A4',1.473,.342,.173,'choir',6,.318,.704,hall=1.07,origin='D5',slip=.17)
    chord(d,13.719,'Bb1 F2 D3 A3 E4',2.46,[.457,.382,.36,.309,.266],'viola',4,hall=.97,attack=.54,release=.836)
    bow(d,13.823,'E5',1.673,.288,-.091,'choir',5,.512,.59,hall=1.201)
    bow(d,15.137,'F5',1.91,.221,-.257,'viola',4,.513,.567,hall=1.)
    chord(d,15.467,'C2 G2 C3 G3 D4',2.457,[.538,.401,.32,.21,.19],'horn',4,hall=1.,attack=.73,release=.984,grow=.424)
    chord(d,15.051,'C4 E4 A4',2.902,.21,'choir',5,attack=1.34,release=.71,hall=1.08)
    for m,n in enumerate(('D5','F5','C6','A5','E5','C5','A4','G4')):
        strike(d,14.627+.399*m,n,.114+m*.013,math.cos(3.723*m)*.618,'celesta',1.)
    chord(d,17.919,'Bb1 F2 D3 A3',3.455,[.468,.361,.34,.292],'cello',5,hall=.81,attack=.178,release=.842)
    chord(d,20.656,'G1 D2 F3 A3',2.542,[.39,.354,.31,.262],'viola',5,hall=.93,attack=.633)
    chord(d,22.782,'A1 E2 C#3 G3',3.286,[.366,.389,.274,.219],'horn',5,attack=1.055,release=.551,hall=1.04,intensity=.726)
    bow(d,22.313,'D5',3.819,.167,.321,'viola',5,1.218,1.074,grow=.63)
    # Crossing wires wind toward a single pin.
    for j in range(34):
        t=17.985+7.124*(1.-(1.-j/34)**1.243)
        line=(['D4','A3','F4','A4','E5','F4'] if t<20.8 else ['G3','D4','F4','A4','D5','Bb4'] if t<23 else ['A3','E4','G4','C#5','E5','A5'])
        strike(d,t,line[j%6],.252+.088*math.cos(j*2.32),.672*math.sin(j*.58),'wire',.912,.294,.666,.556)
    for t,i in ink():
        strike(d,t,THEME[i],.334+.056*math.sin(i),-.38+.13*i,'enamel',.91,.27,.517)
    chord(d,24.137,'A3 E4 G4 C#5',2.103,.183,'choir',6,roll=.065,hall=1.18,attack=1.938,release=.357)
    # A gap for the vowel. We only hear its harmonics.
    strike(d,26.721,'D5',.212,.316,'celesta',1.19,.51,1.26)
    bow(d,26.827,'D2',1.882,.203,-.16,'pipe',2,.823,1.29,hall=1.29)
    bow(d,26.961,'A4',1.707,.121,.31,'ooo',3,.812,.886,hall=1.23)
    strike(d,29.241,'A3',.148,-.35,'wire',1.178,.19,.713)
    return dict(curve=[(0,.71),(2.664,.904),(3.,1.),(10.22,.89),(11.,.83),(17.57,.903),(18.4,1.),
          (24.11,1.),(26.11,1.058),(26.482,.28),(26.883,.655),(28.831,.663),(29.81,.414),(31.113,.0)])
