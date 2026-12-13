"""An artificial mouth with two syllables. Source-filter synthesis, no recording."""
import math,os
from pathlib import Path
import numpy as np
from scipy import signal as sg
from scipy.io import wavfile
R=48000
TAU=math.tau
def ease(t,a,b):
    x=np.clip((t-a)/(b-a),0,1)
    return x*x*(3-2*x)
def peak(y):
    return y/(np.max(abs(y))+1e-10)
def band(z,l,h,r=R):
    return sg.sosfilt(sg.butter(3,[l,h],'bandpass',fs=r,output='sos'),z)
def freq_filter(x,series,gains,bandwidth):
    window=1248;stride=144
    n=1+int(len(x)/stride)
    freq,time,spec=sg.stft(x,fs=R,nperseg=window,noverlap=window-stride)
    h=np.zeros_like(spec,dtype='d')
    for i,values in enumerate(series):
        f=np.interp(time,np.linspace(0,len(x)/R,len(values)),values)
        d=(freq[:,None]-f[None,:])/(bandwidth[i]*.5)
        h+=gains[i]/(1+d*d)**.69
    _,out=sg.istft(spec*h,fs=R,nperseg=window,noverlap=window-stride)
    return out[:len(x)]
def word(k='who',duration=1.,register=1.,tract=1.,air=.5,seed=7):
    rng=np.random.default_rng(seed)
    t=np.arange(int(duration*R))/R;u=t/duration
    def profile(*v):return np.interp(u,np.linspace(0,1,len(v)),v)
    if k=='who':
        f0=profile(148,156,151,150,144,149,165,184,202,211,212,208)
        formants=[[386,410,501,608,549,467,337,286,252],
                  [1880,1900,2015,1970,2045,2210,2400,2520,2580],
                  [2540,2540,2630,2670,2773,2832,3000,3110,3090],
                  [3500,3700,3590,3700,3650,3740,3710,3680,3720],
                  [4450,4470,4610,4420]]
        start= .194
        v=ease(u,start,.34)*(1-ease(u,.62,.97))*(.9+.1*np.sin(2.1*t*TAU))
    else:
        f0=profile(141,136,126,114,105,101,98,111,131,135)
        formants=[[269,281,359,449,528,574,581,556,527],
                  [615,643,702,789,861,895,948,884,853],
                  [2380,2411,2440,2540,2490,2590],
                  [3400,3460,3490,3430],[4380,4480,4590]]
        start=0.
        v=ease(u,start,.22)*(1-ease(u,.61,.967))
    white=rng.standard_normal(len(t))
    drift=np.interp(t,np.arange(0,duration+.01,.006),rng.normal(0,.0053,len(np.arange(0,duration+.01,.006))))
    f=f0*register*(1.+.0047*np.sin(TAU*6.2*t)+drift)
    p=np.cumsum(f/R)%1.
    # A glottal airflow pulse with a steep closure.
    flow=np.where(p<.45,.5-.5*np.cos(p/.45*math.pi),np.where(p<.677,.5+.5*np.cos((p-.45)/.227*math.pi),0.))
    clean=peak(np.gradient(flow))
    aspirated=peak(band(white,205,12000))*(.81+.23*flow)
    excitation=clean*(1-air*.53)+aspirated*(air*1.36+.11)
    series=[np.array(q)*tract for q in formants]
    source=np.r_[0,np.diff(excitation)]+.075*excitation
    voiced=freq_filter(source,series,[1.,.29,.176,.082,.041],[92,129,184,222,431])
    y=peak(voiced)*v
    if k=='who':
        hiss=freq_filter(white,[[1997,2211,2451],[3344,3201,3044],[5160,5390]],[.8,1.,.56],[757,1774,2065])
        y+=peak(hiss)*.319*ease(u,0,.137)*(1-ease(u,.173,.307))
    y+=.053*peak(aspirated)*ease(u,.43,.79)*(1-ease(u,.842,1))
    return np.float32(peak(band(y,65,13500)))
if __name__=='__main__':
    out=[]
    for reg,tract,air in [(1,1.06,.35),(.84,.97,.11),(1.16,1.08,.86)]:
        for k in ['who','me']:
            out+=[word(k,.87,reg,tract,air),np.zeros(8640)]
    wavfile.write(Path(os.environ['ASTRA_CACHE'])/'vowel.wav',R,np.int16(23500*np.concatenate(out)))

def vowel(k='me',duration=1.,register=1.,tract=1.,air=.5,seed=3,weight=1.):
    """A voiced core articulated by moving formants, with independent aspiration."""
    rng=np.random.default_rng(seed)
    u=np.arange(round(duration*R))/R/duration
    t=duration*u
    def shape(*v):return np.interp(u,np.linspace(0,1,len(v)),v)
    def drift(rate):return np.interp(u,np.linspace(0,1,rate),rng.standard_normal(rate))
    if k=='me':
        # Start with rounded lips, lower the jaw, and let the pitch fall into
        # a breath before the tiny upward inflection at the very end.
        b=shape(151,147,138,123,119,110,104,104,101,101,104,108,118,133,151,151)
        a=shape(0,.31,.51,.66,.91,1.,.97,.96,.76,.71,.56,.45,.49,.52,.49,.37,.16,0)
        form=[shape(256,257,286,335,486,584,586,573,561,568,569,562,521,423),
              shape(559,566,577,614,761,904,979,981,979,977,982,993,989,1014),
              shape(2071,2216,2490,2616,2680,2590,2477,2364),shape(3320,3410,3440,3630,3480,3560),shape(4100,4370,4310)]
        aspirate=shape(.0,.11,.23,.286,.33,.38,.41,.51,.71,.89,1.11,1.4,1.33,1.42,1.63,1.87)
        peaks=[1.,.523,.169,.083,.033]
    else:
        b=shape(147,143,140,139,141,139,141,147,153,157,164,179,191,203,207,198)
        a=shape(0,0,.013,.126,.625,.92,1.,.92,.883,.794,.678,.614,.597,.44,.312,.16,.0)
        form=[shape(433,461,513,598,611,518,446,361,286,254,243,231),
              shape(1783,1842,1911,1920,1956,2029,2347,2492,2574,2611),
              shape(2340,2421,2612,2774,2920,3016),shape(3594,3732,3714,3790),shape(4334,4640)]
        aspirate=shape(.21,.61,1.,.65,.61,.44,.54,.763,1.18,1.6,1.84)
        peaks=[1.,.364,.211,.121,.032]
    bend=(.0047*np.sin(TAU*5.21*t)+.0078*drift(39)+.0098*drift(183))
    hz=b*register*(1+bend)
    theta=np.cumsum(hz)*(TAU/R)
    f0=np.arange(1,69)[:,None]
    # Formant envelopes at a slow control rate are applied to each partial.
    g=20
    fn=f0*hz[None,::g]
    h=np.zeros_like(fn)
    for track,center,w in zip(form,peaks,[101,122,194,276,391]):
        h+=center/np.sqrt(1+((fn-track[None,::g]*tract)*1.79/w)**2)**1.48
    h*=np.exp(-fn/5212.)*(200./fn)**.218
    h[0]+=weight*.32;h[1]+=weight*.153
    h/=np.sqrt((h*h).sum(0))
    x=np.zeros_like(u)
    for i,row in enumerate(h):
        if row.max()<.001:continue
        phase=(i+1)*(theta-.891)+2.*np.arctan(i*.361)
        x+=np.interp(t,t[::g],row)*np.sin(phase)
    src=rng.standard_normal(len(u))
    breath=freq_filter(src,[curve[::g]*tract for curve in form],peaks,[138,216,282,429,381])
    breath/=(np.std(breath)+1.e-9)
    source=(x*(.997+drift(36)*.071)+air*breath*(.81-.17*np.sin(theta))*aspirate)
    if k=='me':
        source*=(1.+.105*np.sin(theta*.5)*np.exp(-((u-.61)/.15)**2))
    else:
        hiss=freq_filter(src,[[1991,2436,2912],[3212,3539,3566],[5125,5377]],[.91,1.,.49],[813,1421,2254])
        hiss/=np.std(hiss)+1.e-9
        source*=a
        source+=.288*hiss*ease(u,.0,.133)*(1.-ease(u,.154,.272))
    if k=='me':source*=a
    y=band(source,67,13300)
    return np.float32(peak(y))

