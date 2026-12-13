"""No sample libraries. The struck and bowed families share the same tunings."""
from score.theatre import *
from scipy import signal as sg

def spectrum(x,c,w):
    return np.exp(-.5*((x-c)/w)**2)
def body(f):
    return (.51+.62*spectrum(f,223,54)+.38*spectrum(f,354,83)+
       .29*spectrum(f,555,22)+.36*spectrum(f,957,127)+.77*spectrum(f,2421,516))
def fade_tail(x,d=.012):
    k=min(len(x),tick(d))
    if k:x[-k:]*=np.linspace(1.,0.,k,dtype='f').reshape((-1,)+(1,)*(x.ndim-1))
    return x
def modal(freq,mag,decay,phase0=0.,duration=4.,up=.0015):
    # Integrate the impulse response of independent, slightly stiff modes.
    f,a,c,p=np.broadcast_arrays(freq,mag,decay,phase0)
    t=sec(duration)
    out=np.zeros_like(t)
    for w,x,d,q in zip(f.flat,a.flat,c.flat,p.flat):
        if abs(x)<.00003 or w>18120 or d<.0006: continue
        n=min(len(t),tick(d*8))
        u=t[:n]
        out[:n]+=float(x)*np.sin(float(TAU*w)*u+float(q))*np.exp((-1./float(d))*u)
    if up:
        m=min(len(out),tick(up*6))
        out[:m]*=1.-np.exp((-1./up)*t[:m])
    return fade_tail(out)
def plate(x,modes,w=1.):
    y=x.copy()
    for f,q,amp in modes:y+=(amp*w)*reson(x,f,q)
    return y
def wire(f,vel,damp,rng):
    # Felt on two or three strings, with detuning, a bridge comb, and a
    # second, slower decay in the near-unison strings. Pitches are in Hz.
    n=min(36,max(5,int(17500/f)))
    h=np.arange(1,n+1)
    stiff=.000052+.0000000005*f*f+.000012*rng.random()
    fq=h*f*np.sqrt((1.+stiff*h*h)/(1.+stiff))
    high=(1+(fq/(1460.+vel*4510.))**3.1)**(-.81)
    a=np.abs(np.sin(math.pi*h*rng.uniform(.118,.175)))**.72*high*body(fq)/(h**(1.43-.478*vel))
    a*=np.exp(rng.standard_normal(n)*.127)
    tau=(1.093*(277./f)**.32*(1./((h*.67+.33)**.512))+.026)*damp
    delay=(.0027-.00167*vel)*((244./f)**.34)
    phase0=rng.uniform(-.38,.38,n)
    dur=min(6.831,tau[0]*5.63)
    factors=[(.0,1.,.95),(-.00097,.46,1.33),(.00128,.535,.647)] if f>153 else [(0.,1.,.934),(.00152,.556,1.76)]
    x=0
    for df,g,dc in factors:
        x=x+modal(fq*(1.+df),a*g,tau*dc,phase0+rng.uniform(-.137,.137,n),dur,delay)
    t=sec(.069)
    # The soft, almost wooden hammer sits before the metallic pitched body.
    excitation=haze(rng,t,190,1856+2403*vel,2)*np.exp(-t/.0093)*ramp(t,0.,.00194)
    x[:len(t)]+=excitation*(.091+.082*vel)
    x=plate(x,[(177,6,.38),(383,8,.31),(771,11,.14),(1702,7,.153),(3221,5,.15)])
    return x
# ratio, gain, decay at the middle register. Each metal has a different set
# of modes. The second weakly split partial beats after the attack.
schemes={
 'enamel':[(1,1,.69),(.9981,.21,1.08),(2.006,.149,.36),(2.727,.171,.234),
           (3.969,.062,.37),(4.112,.089,.161),(5.63,.057,.075),(7.22,.074,.086),(12.129,.038,.027)],
 'drop':[(1,1,.127),(1.031,.319,.082),(2.109,.177,.058),(2.71,.053,.069),(2.732,.051,.018),(4.923,.171,.018)],
 'celesta':[(1.,1.,1.412),(1.001861,.264,1.04),(2.001,.081,.77),(3.011,.16,.351),
            (3.97,.061,.369),(5.194,.11,.273),(5.209,.04,.118),(7.19,.012,.136),(9.76,.023,.041)],
 'brass':[(.496,.31,2.34),(.998,.558,1.22),(1.,.59,2.71),(1.006,.116,.78),
          (1.493,.51,1.35),(1.995,.413,.804),(2.497,.076,.414),(2.91,.193,.708),
          (3.016,.251,.424),(3.911,.197,.161),(4.592,.099,.144),(5.882,.115,.053),(7.31,.093,.072),(9.31,.056,.097)],
 'slate':[(1.,1,.201),(1.94,.275,.191),(2.495,.203,.078),(3.241,.265,.052),(4.31,.16,.043),
          (4.614,.159,.051),(6.971,.188,.03),(8.854,.078,.011),(11.45,.11,.023)],
 'reed':[(1.,1.,.993),(1.003,.174,.77),(2.,.196,.276),(3.,.137,.193),(4.02,.111,.121),
         (5.112,.12,.082),(6.31,.101,.04),(11.58,.03,.02)]
}
@lru_cache(maxsize=215)
def tone(name,n,variant=0,damp=1.,vel=.62):
    f=tune(n)
    rng=np.random.default_rng(341+variant+round(f*10))
    if name=='wire' or name=='hammer':
        x=wire(f,vel,damp,rng)
    else:
        parts=schemes[name]
        u,a,tau=np.array(parts).T
        a*=(1.+.106*rng.standard_normal(len(u)))*np.exp(-np.maximum(0,u*f-1855)/(1722+5071*vel))*(u**(.41*(vel-.47)))
        a/=np.max(abs(a))+.00001
        tau*=damp*(424./f)**.227
        dt=.00065+(1-vel)*.00161
        x=modal(f*u,a,tau,rng.uniform(-.32,.52,len(u)),min(7.8,tau.max()*5.75),dt)
        m=min(len(x),tick(.061))
        y=whiten(rng,m)*np.exp(-np.arange(m)/(.0071*RATE))
        y=flt(y,533.,3504.+3883.*vel,2)
        x[:m]+=y*(.216*vel+.066)
    return level(x,.103,.132)
def strike(d,t,n,a=1.,pan=0.,spec='wire',hall=.42,room=.22,dec=1.,vel=.63,var=None,reverse=False):
    if var is None:var=int(d.rng.integers(0,4))
    k=tone(spec,n,var,dec,vel)
    d.put(t,k if not reverse else k[::-1],a,pan,hall,room)

# Voiced families: interpolate rotating tables of partials, then excite
# them with slowly wandering pitch. Every stand has its own phase and bow.
TABLE=16384
def formants(h,f,kind,shade,rng):
    freq=h*f
    if kind in ('viola','rosin','cello','fret'):
        # A bowed string with losses at the bridge and a body resonance.
        position=.177-.089*shade+rng.uniform(-.026,.026)
        harmonic=(.024+np.abs(np.sin(math.pi*h*position)))**.37/h**(1.14-.37*shade)
        core=(.49+.26/(1.+(freq/1045)**2)+.65*spectrum(freq,253,77)+.72*spectrum(freq,440,91)
              +.58*spectrum(freq,723,97)+.26*spectrum(freq,1042,213)
              +1.027*spectrum(freq,2655,525)+.29*spectrum(freq,3851,650))
        response=core*harmonic*np.exp(-freq/(1980+5906*shade))
        if kind=='fret':response*=np.exp(-freq/2710)
        if kind=='cello':
            response*=(.61+.334*spectrum(freq,198,71)+.52*spectrum(freq,533,136))*np.exp(-freq/9812.)
    elif kind in ('horn','tuba'):
        cutoff=351.+shade*(1920 if kind=='horn' else 1210)
        response=(.179+1.19*spectrum(freq,385,221)+.71*spectrum(freq,825,512)
                  +shade*.437*spectrum(freq,1300,709))/h**(.493-.13*shade)
        response*=np.exp(-(freq/cutoff)**1.45)
    elif kind in ('ooo','aaa','eee','choir','oh','open'):
        low=f<198
        # Peaks for each vowel, with a small change in tract length per voice.
        vowel={'ooo':[(319,128,1.1),(733,131,.379),(2310,340,.15),(3134,435,.22),(4230,361,.079)],
               'oh': [(461,144,1.1),(877,182,.675),(2243,277,.17),(3121,366,.269),(4393,419,.063)],
               'aaa':[(776,186,1.03),(1194,231,.76),(2531,257,.362),(3057,263,.323),(4059,299,.151)],
               'eee':[(412,138,1.11),(1938,184,.672),(2512,259,.292),(3173,191,.162),(4019,310,.124)]}
        if kind in ['choir','open']:kind='ooo' if shade<.34 else ('oh' if shade<.72 else 'aaa')
        form=vowel[kind]
        tr=rng.uniform(.894,.974) if low else rng.uniform(.993,1.138)
        spectral=np.zeros_like(h,dtype='d')+.038
        for p,b,g in form:spectral+=g*spectrum(freq,tr*p,b*.71)
        response=spectral/h**(.839-shade*.382)*np.exp(-freq/7100.)
    elif kind in ('pipe','flute','bass','viola_stop'):
        # Wind. The first partial takes longer to lock in than the breath.
        if kind=='flute':a=[1,.124,.296,.049,.072,.023,.027,.011,.004]
        elif kind=='bass':a=[1,.596,.294,.089,.064,.049,.041,.022,.014,.009]
        elif kind=='viola_stop':a=[1,.431,.51,.377,.349,.324,.179,.132,.101,.066,.053,.044,.025,.017,.023]
        else:a=[1,.267,.471,.233,.277,.075,.117,.038,.091,.056,.022]
        response=np.zeros(len(h))
        response[:min(len(a),len(h))]=a[:len(h)]
        response*=np.exp(-freq/(679.+3313*shade))
    elif kind=='airglass':
        return np.exp(-.64*h)*(.71+.35*np.cos(h*3.13))
    else:raise KeyError(kind)
    return response
def tables(f,kind,rng):
    h=np.arange(1,1+min(175,int(17533/f)))
    pitch=f*rng.uniform(.937,1.064)
    phi=np.exp(1j*rng.uniform(-1.19,1.19,len(h)))
    offsets=rng.uniform(.82,1.18,len(h))
    out=[]
    for u in (.12,.61,.97):
        w=formants(h,pitch,kind,u,rng)
        if np.sum(w)==0:w[0]=1.
        waves=np.fft.irfft(np.r_[0,w*phi*offsets],n=TABLE)
        cycles=level(waves)
        out.append(np.r_[cycles,cycles[0]])
    return out
def section(rng,n,d,kind='viola',voices=5,attack=.28,release=.51,intensity=.67,grow=.39,origin=None,slip=0.,breath=.6):
    f=tune(n)
    t=sec(d+release+.12)
    rec=np.zeros((len(t),2),'f')
    ischoir=kind in ('choir','ooo','eee','aaa','oh','open')
    isbow=kind in ('viola','rosin','cello','fret')
    ispipe=kind in ('bass','pipe','viola_stop','flute')
    pitch_swim=.077 if ischoir else (.024 if ispipe else .052)
    depth=(.118 if ischoir else .102 if isbow else .016 if ispipe else .051)
    for j in range(voices):
        pitch=smooth_noise(rng,len(t),3.1,amp=pitch_swim)
        onset=(.0 if j==0 else rng.uniform(.0,min(.114,.19*attack)))
        active=t-onset
        vibrato=rng.uniform(.66,1.187)*depth*ramp(active,.11,.41)*np.sin(
            t*float(TAU*rng.uniform(4.19,5.92))+rng.uniform(0,TAU)+smooth_noise(rng,len(t),1.31,amp=.76))
        detune=float(rng.normal(0,pitch_swim*.857)) if voices>1 else 0.
        pitch+=detune+vibrato
        pitch+=(-.139 if not ispipe else -.064)*ramp(active,.136,.0)
        if origin is not None:pitch+=(note(origin)-note(n))*ramp(active,max(.051,slip),-.008)
        fr=f*np.exp2(pitch/12.)
        turns=np.cumsum(fr,dtype=np.float64)*(TABLE/RATE)+rng.integers(0,TABLE)
        ix=turns.astype(np.int64)
        frac=np.float32(turns-ix)
        ix=ix.astype('i')&(TABLE-1)
        p,m,ff=tables(f,kind,rng)
        def advance(k):
            a=k[ix];return a+(k[ix+1]-a)*frac
        attention=ramp(active,0,attack*rng.uniform(.738,1.16))*ramp(active,d+release*rng.uniform(.89,1.07),d)
        bow=ramp(t,-.033,d*1.03)
        intensity0=np.clip(intensity+grow*(bow-.57)+smooth_noise(rng,len(t),1.41,amp=.065),.0,1.)
        vel=np.minimum(1.,intensity0*(.62+.38*attention))
        x=advance(p)*np.maximum(0.,1.-vel*2.)+advance(m)*(1.-np.abs(1.-2.*vel))+advance(ff)*np.maximum(0.,2.*vel-1.)
        if isbow or ischoir or kind=='flute':
            # Lip noise and rosin precede the pitched note.
            noise=haze(rng,t,1358,6431 if isbow else 4817)
            x+=noise*(.023+.068*ramp(active,min(.331,attack),-.86*attack))*breath
        y=x*attention*(.84+.16*intensity0+smooth_noise(rng,len(t),2.31,amp=.098))
        stage=.824*(2*j/max(1,voices-1)-1.) if voices>1 else 0.
        rec+=balance(y,stage)
    core=rec[:max(2,tick(d))]
    rec*=.101/(rms(core)+1e-5)
    return fade_tail(rec)
def bow(desk,t,n,d,a=.5,pan=0.,kind='viola',voices=5,attack=.25,release=.47,hall=.68,room=.139,
        intensity=.61,grow=.36,origin=None,slip=.162,breath=1.,shape=None,width=1.):
    y=section(desk.rng,n,d,kind,voices,min(attack,d*.917),release,intensity,grow,origin,slip,breath)
    if shape:
        e=env(sec(len(y)/RATE),shape)
        y*=e[:,None]
    desk.put(t,y,a,pan,hall,room,width)
def chord(desk,t,seq,d,a=.46,kind='viola',voices=4,span=.571,roll=.037,**kwargs):
    notes=seq.split() if isinstance(seq,str) else seq
    gains=[a]*len(notes) if np.isscalar(a) else a
    for j,(n,gain) in enumerate(zip(notes,gains)):
        pan=(j*.414+.037)%1.-.52
        pan=pan*2.*span if j or tune(n)>136 else -.13
        delay=j*roll
        bow(desk,t+delay,n,d-delay,gain,pan,kind,voices,**kwargs)
