"""V. One note came home with me.

The weather imprisoned in the drop still has exactly the clock of the garden.
The finite song at the end is interrupted before the third stroke of 我.
"""
from score.instruments import *
from score.matter import *
from score.reunion import wingbeat,singing
from score.voice import THEME
from score.weather import field,crown
from scipy.optimize import brentq

TOUCH=197.285
AWAY=198.483
PULSE=206.075
CUT=211.
def quintic(x):
    x=np.clip(x,0.,1.)
    return x**3*(10.+x*(6.*x-15.))
def signs():
    def pen(t):
        return 1.91+5.545*quintic((t-205.)/6.69)
    for i in range(7):
        threshold=6.89+.191*i+.336*.5+.112
        if threshold>=pen(211.):break
        yield brentq(lambda t:pen(t)-threshold,205.,211.),i
def water():
    bed=field()
    # Same coordinates as Garden(3,1), with a band of 37 cells inside the sphere.
    near=np.flatnonzero(np.hypot(bed.x/2.12,bed.y/2.12)<3.1)
    for i in near:
        x,y=bed.x[i],bed.y[i]
        for cycle,clock in enumerate(bed.rain[i]):
            at=197.+(clock-87.43)/1.141
            if 195.91<at<201.47:
                a=quintic((at-195.83)/1.72)*(1.-quintic((at-200.18)/1.55))
                weight=(1.-math.hypot(x,y)/10.)**1.27*a
                pan=.478*math.tanh(x/4)-.227*ramp(at,198.73,200.92)
                yield at,weight,pan,i,cycle
def word(d):
    # Tiny predictions around the point of contact. Let the one returning
    # syllable be heard close to the left wall of this much larger room.
    count=0
    for tm,w,pan,i,cycle in water():
        count+=1
        n=('D6','A5','D5','F5','A4','E5','D5')[int(i*913+cycle)%7]
        strike(d,tm,n,.158*w,pan,'drop',.844,.412,.603,.381,i%3)
        if i%7==0:
            strike(d,tm-.244,note(n)-12,.134*w,pan,'enamel',1.312,.187,.883,.567)
    print('miniature events',count,'strokes',list(signs()),flush=True)
    who(d,203.753,a=.942,stretch=1.036,profile=0)
    # The expected third stroke is now a single drop falling in the dark.
    t=212.421
    crown(d,t,.367,-.035,1.074)
    splash(d,t+.003,.236,.023,1.12)
    strike(d,t+.008,THEME[2],.232,.023,'enamel',1.44,.294,1.68,.52)
    strike(d,t+.041,'A4',.148,-.122,'celesta',1.764,.381,1.696,.418)
    strike(d,t+.021,'D4',.117,.21,'wire',1.85,.274,1.474,.537)
    bow(d,t+.21,'D3',2.409,.039,.047,'ooo',5,1.06,1.593,hall=1.32)
    return dict(wet=.742,curve=[(195.,.0),(196.61,.471),(197.271,.81),(198.116,1.09),
               (199.26,.796),(200.43,.449),(201.719,.231),(203.517,1.047),(205.27,1.),(207.14,.0),(211.942,.0),(212.41,.94),(214.62,.84),(216.27,.53),(217.751,.0)])
def fold(d):
    # Five helices of small contacts. Each lens passes the listener once.
    groups=[('glass',43,.169),('lip',39,.131),('gear',62,.228),('scale',118,.171),('wood',62,.211)]
    r=np.random.default_rng(932)
    for k,(mat,n,a) in enumerate(groups):
        rnd=r.random(n)
        for j in range(n):
            v=j/n
            spread=rnd[j]-.5
            t=190.39+5.72*v+spread*.27
            phi=k*TAU/5+1.89*(t-190)+(v-.26)*6.19+1.11*math.sin(5.62*v+(t-190)*1.42)
            p=.851*math.cos(phi)
            hit=a*(.73+.374*math.cos(phi+.833))*d.rng.uniform(.56,1.212)
            tap(d,t,hit,p,mat,.632)
            if k==2 and j%4==0:
                winding(d,t-.154,.196,.93*p,.261,5,1,813.,.439)
            if k==1 and j%6==1:
                twang(d,t,.123,217+100*math.sin(j*3.),p,.42,.67)
    for j in range(18):
        p=(-1)**j*.71
        t=191.41+2.6*j/18.
        tap(d,t+.871,.294,p,'key')
        spray(d,t+.623,.121,16,.671,p,.217,'scale',.791)
        tap(d,t+.976,.225,-p,'wood')
def keyboard(d):
    # The pressure and the recoil touch the same rows twice.
    for j in range(7):
        for i in range(-12,13):
            x=.773*i+.327*(j%2)
            if abs(x)<1.23 and j<3:continue
            y=-4.77+.771*j
            pan=.837*math.tanh(.328*x)
            hit=.331*d.rng.uniform(.621,1.18)*math.exp(-abs(x)*.096-.091*j)
            first=196.5+.15*abs(x)+.133*(y+4)
            second=206.042+.194*abs(x)+.181*(y+4.)
            tap(d,first,.61*hit,pan,'key',.462)
            tap(d,second,hit,pan,'wood',.671)
            tap(d,second+.027,.619*hit,pan,'key',.658)
            # As the keys swing down the hammers are caught a second time.
            late=207.37+.104*abs(x)+.079*(y+4.8)+.557
            tap(d,late,.814*hit,pan,'gear',.671)
            tap(d,late+.196,.573*hit,pan,'flag',.581)
def landing(d):
    v=np.linspace(0.,12.4,21001)
    phi=7.87*(v+52-42.43)+2.03+.96*v*v/(v+2.)
    for z in np.arange(math.ceil(phi[0]/math.pi)*math.pi,phi[-1],math.pi):
        t=float(np.interp(z,phi,v))
        scale=np.interp(t,[0.,1.32,3.15,5.51,6.51,7.1,7.996,8.764,9.77,10.91,12.3],
                        [.631,.41,.25,.344,.361,.113,.074,.427,.441,.187,.053])
        wingbeat(d,190.+t,scale*(.631 if round(z/math.pi)%2 else 1.),.311*math.sin(t*2.1))
    # Six careful steps. The remaining keys are folded away below the flower.
    for s in (-1.,1.):
        for i in (0,1,2):
            t=TOUCH-.083+.026*i+.021*s
            p=s*(.093+.017*i)
            tap(d,t,.191,p,'wing')
            tap(d,t+.017,.178,p,'lip')
            tap(d,AWAY-.077+i*.072,.216,p,'scale')
            tap(d,AWAY+.119+i*.091,.114,p,'glass')
    winding(d,196.128,.198,.218,.687,12,-1,1171.,.461)
    for i in range(7):
        tap(d,196.181+.063*i,.219,.321*math.cos(i),'gear',.563)
    thump(d,TOUCH,.274,196.,.031,.187,.506,.433)
    tap(d,TOUCH+.018,.226,-.057,'glass',.78)
    tap(d,TOUCH+.307,.294,.073,'key',.72)
    tap(d,TOUCH+.478,.123,.072,'wood',.57)
    twang(d,AWAY+.004,.187,295.18,.073,.678,.671,True)
    # Microcolony around a lens, picking up a fragment of the celestial apparatus.
    r=d.rng
    for i in range(92):
        t=199.318+r.random()*3.724
        pan=.316*math.sin(i*1.997+1.71*(t-190.))+.173
        wings(d,t,.043*r.uniform(.32,1.),pan,.34,2,2427.)
    for i in range(3):
        tap(d,200.091+i*.637,.219-i*.044,.481,'glass',.812)
        winding(d,200.104+i*.629,.157-.026*i,.38,.464,5,-1,1291.-i*235,.554)
def machinery(d):
    fold(d)
    keyboard(d)
    landing(d)
    # Reprise of the string and hammer, more widely spaced at first.
    tap(d,PULSE-1.127,.25,-.614,'lip')
    winding(d,PULSE-.894,.169,-.317,.631,7,fq=1602)
    cutair(d,PULSE-.262,.241,4327,-.614,.163)
    thump(d,PULSE,.821,49,.0,.647,.92)
    twang(d,PULSE+.002,.904,146.835,-.08,2.57,.937)
    tap(d,PULSE+.009,.79,.05,'gear')
    spray(d,PULSE,.287,104,.883,.047,.665,'flag')
    winding(d,PULSE+.239,.272,.358,.681,12,-1,fq=926,hall=.78)
    for j,t in enumerate([206.419,206.82,207.129,207.291,207.781,208.014,208.17,208.262]):
        pan=(-1)**j*(.247+j*.061)
        tap(d,t,.337,pan,'gear' if j%2==1 else 'wood',.573)
        thump(d,t,.187 if j%2==0 else .279,92.,pan*.33,.17,.636,.58)
    for j in range(21):
        t=208.181+2.367*(1.-(1.-j/21)**1.71)
        pan=.764*math.sin(4.109*j)
        tap(d,t,.314,pan,'key',.693)
        spray(d,t,.16,17,.347,pan,.31,'scale',.696)
    for t,i in signs():
        tap(d,t-.094,.41,-.572+.773*i,'gear',.654)
        tap(d,t,.462,.381-.72*i,'glass',.71)
        spray(d,t-.231,.19,69,.48,-.278+i*.69,.53,'scale',.521)
        thump(d,t,.36,69.3,.016,.232,.61)
    return dict(wet=.821,curve=[(189.,.431),(190.,.961),(191.251,1.08),(194.712,1.152),
          (196.292,.802),(197.86,.723),(198.472,1.),(200.651,.813),(202.37,.381),(203.689,.013),
          (204.67,.112),(205.16,.83),(206.031,1.),(207.43,.916),(209.813,1.111),(210.941,1.062),(211.007,.0)])

def air(d):
    # Sound of the passage, slowly closing down to the width of the drop.
    wash(d,190.027,.473,-.68,.783,.911,494.,1.23,.88)
    veil(d,189.227,7.94,94.,1331.,.274,colour=.81,
          shape=[(0,.02),(1.,.71),(2.,1.03),(4.5,.864),(6.24,1.),(7.21,.13),(7.71,0.)])
    veil(d,189.98,7.331,1367.,7814.,.173,colour=.671)
    for t,pan,amp,dry,fc in [(190.911,.62,.272,.61,1417),(191.96,-.711,.347,.41,526),
                      (193.104,.611,.413,.73,731),(194.325,-.641,.37,.514,1161),(195.217,.711,.23,.41,616)]:
        wash(d,t,amp,pan,dry,.52,fc,1.19,.743)
    rumble(d,190.,6.991,52.9,34.71,.352,.284,-.08,.741)
    wash(d,196.115,.283,-.441,1.291,.419,834.,1.,.812)
    # Hearing the rain again, but through a single surface.
    for at,w,pan,i,cycle in water():
        splash(d,at,w*.139,pan,.652,True)
    veil(d,195.94,5.416,923.,9564.,.083,-.14,colour=.672,hall=.531)
    splash(d,TOUCH,.37,.02,.56)
    crown(d,TOUCH+.005,.46,.011,.841)
    splash(d,TOUCH+.196,.121,-.121,.78,True)
    crown(d,AWAY+.019,.22,.09,.698)
    splash(d,199.37,.279,-.28,.73)
    splash(d,200.736,.173,-.39,.71,True)
    # A thin optical whistle as the point is passed to the string.
    veil(d,200.412,2.946,731.,2821.,.062,.02,colour=.81)
    veil(d,202.123,3.537,113.,648.,.053,colour=.64)
    wash(d,205.813,.117,.218,.923,.613,1121.,.721,.913)
    wash(d,206.082,.237,.491,.33,.74,417.,.841,.71)
    veil(d,205.88,6.711,622.,7512.,.147,-.057,colour=.91)
    rumble(d,206.937,4.71,37.1,54.61,.463,.64,.113,.767)
    for t,pan,a in [(207.243,.68,.187),(208.081,-.667,.274),(208.84,.711,.263),
                    (209.741,-.451,.291),(210.44,.51,.361)]:
        wash(d,t,a,pan,.54,.431,741.,1.06,.593)
    wash(d,211.073,.433,.121,1.831,.34,1421.,1.31,1.14)
    return dict(wet=.822,curve=[(188.,.031),(190.,.973),(191.,1.),(193.81,1.026),(196.4,.774),
           (197.247,.934),(198.573,.877),(200.,.617),(202.6,.431),(204.5,.517),(206.,.983),(209.76,1.144),(210.956,1.11),(211.01,0.)])

def orchestra(d):
    # The first four notes have returned, but the lower voices are folding
    # into a pianissimo. From the return to the impact we lose an octave.
    progression=[
      (189.963,191.906,'D2','A2 F3 E4 A4',1.12),
      (191.906,193.564,'C2','G2 E3 Bb3 D4',.911),
      (193.564,195.238,'Bb1','F2 A2 D3 C4',.816),
      (195.238,197.274,'A1','D3 E3 A3 E4',.607)]
    for j,(s,e,r,b,g) in enumerate(progression):
        dur=e-s
        bow(d,s,r,dur,.461*g,-.116,'bass',3,.166,.523,hall=.751)
        chord(d,s+.018,b,dur,[n*g for n in (.337,.292,.238,.147)],'viola' if j>0 else 'horn',5,
              attack=.214+j*.113,release=.441+j*.071,hall=.897,roll=.026,intensity=.721-.05*j,grow=-.31)
        bow(d,s+.15,note(r)+12,dur*.872,.266*g,.371,'cello',4,.141,.463,hall=.771,grow=-.471)
        if j<=2:
            thump(d,s,.451*g,tune(r)*1.019,.07,.433,.776,.481)
            strike(d,s,note(r)+12,.283*g,.24,'brass',1.11,.377,1.263,.61)
        if j<=1:
            chord(d,s+.154,b.split()[1:],dur*.864,[.197,.17,.11],'ooo',6,attack=.57,release=.587,hall=1.193)
    melody=[(189.957,190.913,'D5',1.04),(190.842,191.344,'A4',.946),(191.266,191.883,'F4',.86),
          (191.815,192.831,'E4',1.),(192.771,193.602,'D4',.871),(193.481,194.663,'F4',.768),
          (194.542,195.289,'C4',.698),(195.228,196.934,'A3',.571)]
    singing(d,melody,'choir',7,.241,.391,.68,1.031,.241,.394)
    singing(d,[(s+.011,e+.033,note(n)-12,g) for s,e,n,g in melody],'cello',3,-.39,.327,.62,.881,.176,.266)
    # The points of sound tighten into a single small bell.
    for i in range(22):
        p=i/22.
        t=190.+6.286*p**1.257
        n=note(THEME[(21-i)%7])+12*(1-i//10)
        strike(d,t,n,.193+.044*math.cos(i),.69*math.sin(t*2.78),'wire',.869,.314,.691,.622)
        if i%3==0:tap(d,t,.193,.22*math.cos(i),'wood',.675)
    # Miniature. There is no bass line now, only the four strings in the air.
    strike(d,TOUCH+.003,'D4',.492,.011,'enamel',1.112,.462,1.76,.534,1)
    strike(d,TOUCH+.012,'D5',.232,-.117,'celesta',1.273,.38,1.81,.396,1)
    strike(d,TOUCH+.075,'A4',.233,.347,'wire',1.318,.347,1.31,.37,1)
    t=197.285
    for i,(at,n) in enumerate([(198.451,'E5'),(199.267,'F5'),(200.242,'C5'),(200.93,'A4'),(201.797,'D5')]):
        strike(d,at,n,.286-.028*i,math.cos(i*2.76)*.443,'celesta' if i%2 else 'wire',1.296,.243,1.451,.49,2)
    bow(d,197.633,'D3',3.111,.114,-.219,'ooo',5,1.457,.914,hall=1.29)
    bow(d,198.48,'A3',3.07,.108,.26,'flute',3,1.768,.691,hall=1.14)
    bow(d,199.454,'E4',2.607,.09,.419,'viola',4,1.417,1.193,hall=1.247)
    # The same open fifth that accompanied the first pluck.
    strike(d,PULSE+.056,'A5',.166,.14,'celesta',1.09)
    chord(d,PULSE+.088,'D2 A2 E3',2.731,[.311,.253,.22],'pipe',3,hall=1.279,attack=.461,release=.734)
    bow(d,PULSE+.309,'D3',3.663,.179,-.411,'viola',5,1.37,.68,hall=.92)
    bow(d,PULSE+.811,'A3',3.727,.181,.399,'ooo',6,1.673,.71,hall=1.17)
    chord(d,207.638,'D3 A3 E4 F4',2.873,[.23,.186,.157,.131],'cello',4,roll=.061,attack=1.331,release=.713,hall=.961,grow=.573)
    bow(d,208.171,'D2',3.,.411,.046,'bass',3,.886,.714,hall=.873,grow=.48)
    bow(d,208.098,'A4',3.226,.266,.32,'choir',7,2.39,.772,hall=1.08,intensity=.782,grow=.64)
    bow(d,208.553,'E5',2.681,.253,-.21,'ooo',6,2.066,.61,hall=.972,intensity=.683,grow=.723)
    for i in range(13):
        t=206.782+3.288*(1.-(1.-i/13)**1.473)
        n=note(THEME[i%7])-(24 if i<7 else 12)
        strike(d,t,n,.221+(.093 if i%3==0 else .0),math.sin(i*2.24)*.39,'wire',.864,.23,.789,.67)
        if i in (1,4,6,8,10,12):thump(d,t,.249,72.814,.071,.224,.68,.5)
    for t,i in signs():
        strike(d,t,THEME[i],.473,-.361+.491*i,'enamel',.901,.274,.651,.671)
    # The silence is punched out in the same room that just held the choir.
    return dict(wet=.952,curve=[(189.,.077),(189.94,.81),(190.438,.958),(193.206,.937),
          (196.021,.949),(197.143,.678),(197.258,.917),(198.79,.851),(201.684,.726),(203.57,.0),
          (205.89,0.),(206.1,.998),(209.79,.944),(210.916,1.21),(211.002,.0)])
if __name__=='__main__':print(list(signs()),len(list(water())))

