"""The final stereo dub. One clock from the first sample to black.

Subsample peaks are estimated at 192 kHz. The volume curve is stereo linked,
has finite slopes in both directions, and includes a little look-ahead. A
single curve is applied to each of the four prints so the stems sum to the mix.
"""
from score.theatre import *
from score.console import faders
from scipy.ndimage import maximum_filter1d
import subprocess as sp, argparse, json, csv
from cut import cut, at
from locations import ROOT

def readings(mac,quantum=.10):
    # K weighting for this project's one sampling rate, stereo, no surround gain.
    assert RATE==48000
    k=np.array([[1.53512485958697,-2.69169618940638,1.19839281085285,1.,-1.69065929318241,.73248077421585],
              [1.,-2.,1.,1.,-1.99004745483398,.99007225036621]])
    n=tick(quantum)
    z=np.zeros((len(k),2,2))
    out=[]
    for jj in range(0,len(mac),20*RATE):
        u,z=sg.sosfilt(k,mac[jj:jj+20*RATE],axis=0,zi=z)
        out.append(np.mean(np.sum(u*u,axis=1).reshape(-1,n),axis=1))
    return np.concatenate(out)
def LU(power):
    return -.691+10.*np.log10(power+1.e-18)
def loudness(tenths):
    b=np.convolve(tenths,[.25]*4,'valid')
    eligible=LU(b)>-70.
    floor=max(-70.,LU(b[eligible].mean())-10.)
    return LU(b[LU(b)>floor].mean())
def maxima(x):
    # Half-millisecond bins. Padding keeps the interpolation away from joins.
    mm=24;acc=[]
    for i in range(0,len(x),8*RATE):
        e=min(len(x),i+8*RATE)
        lo=max(0,i-160);hi=min(e+160,len(x))
        high=sg.resample_poly(x[lo:hi],4,1,axis=0,window=('kaiser',8.81))
        high=high[4*(i-lo):4*(e-lo)]
        acc.append(np.max(abs(high).reshape(-1,mm*8),axis=1))
    return np.hstack(acc)
def on_time(x,data,t=0.):
    time=np.arange(len(x))/RATE+t
    x*=np.float32(np.interp(time,np.arange(len(data))*.0005+.00025,data))[:,None]
def volume(peaks,amp,limit):
    # Reduction in dB. Normal transients pass without gain modulation.
    gain=ndb(peaks)+amp-limit
    gain=np.maximum(gain,0.)
    hold=maximum_filter1d(gain,21,origin=-1,mode='nearest')
    # Limit the rate of change in both directions, then smooth. The hold is
    # longer than the smoothing kernel, preserving the ceiling at a transient.
    def slopes(u,k):
        t=np.arange(len(u))*.0005*k
        return np.maximum.accumulate(u+t)-t
    y=slopes(slopes(hold,24.)[::-1],521.)[::-1]
    h=np.hanning(17);h/=h.sum()
    y=np.convolve(np.pad(y,8,mode='edge'),h,'valid')
    return np.float32(db(amp-y)),y
def phase_match(x):
    # The very low end of an acoustic space has no reliable lateral position.
    side=(x[:,0]-x[:,1])*.5
    bass=flt(side,None,85.,1)
    adj=.65*bass
    x[:,0]-=adj;x[:,1]+=adj
    return x
def read_family(bus,idx,stamp):
    x=np.zeros((tick(LENGTH),2),'f')
    for k in CUES:
        file=DRY/stamp/f'{k}_{bus}.wav'
        g=faders[k][idx]
        src=retrieve(file)
        if len(src)!=tick(extent(k)):raise ValueError('unexpected duration '+str(file))
        if isinstance(g,(tuple,list)):place_gain(origin(k),src,g)
        else:src*=g
        add(x,tick(origin(k)),src)
    # In the quiet half-turn the hall reflection is more lateral than its
    # source. Keep the melody present on small speakers without moving it.
    if bus=='word':
        for marks in [[(120.7,1.),(123.,.918),(125.,.678),(128.93,.733),(132.8,.793),(136.73,1.)],
                      [(212.29,1.),(212.98,.724),(217.94,.724)]]:
            i=tick(marks[0][0]);j=tick(marks[-1][0])
            tail=x[i:j]
            side=(tail[:,0]-tail[:,1])*.5
            adj=side*(1.-env(np.arange(i,j)/RATE,marks))
            tail[:,0]-=adj;tail[:,1]+=adj
    return phase_match(x)
def lineup(x,levels,peaks,path):
    a=levels.reshape(-1,10)
    q=peaks.reshape(-1,2000).max(axis=1)
    per_s=LU(a.mean(axis=1))
    data=[]
    for k,(s,e) in cut.items():
        v=x[tick(s):tick(e)]
        # Stereo correlation for mono compatibility.
        lr=np.mean(v[:,0]*v[:,1])/np.maximum(.000001,rms(v[:,0])*rms(v[:,1]))
        data.append([k,s,e,float(loudness(levels[s*10:e*10])),float(ndb(max(q[s:e]))),float(lr)])
    with path.open('w',newline='',encoding='utf8') as f:
        c=csv.writer(f)
        c.writerow(['shot','in','out','I','TP','stereo_corr'])
        for row in data:c.writerow(row[:3]+[round(x,3) for x in row[3:]])
    with path.with_name('seconds.csv').open('w',newline='',encoding='utf8') as f:
        c=csv.writer(f)
        c.writerow(['sec','shot','lu','tp','rms'])
        for s in range(len(a)):c.writerow([s,at(s),round(per_s[s],3),round(ndb(q[s]),3),round(rmsdb(x[tick(s):tick(s+1)]),3)])
def measure(file):
    # Independent external measurement of the true delivered format.
    cmd=['ffmpeg','-nostdin','-hide_banner','-v','info','-nostats','-i',str(file),
         '-map','0:a:0','-af','loudnorm=I=-15.5:TP=-1.7:LRA=15:print_format=json','-f','null','-']
    raw=sp.run(cmd,capture_output=True,check=True).stderr.decode('utf8',errors='replace')
    fields=json.loads(raw[raw.rindex('{'):raw.rindex('}')+1])
    return {k:float(v) for k,v in fields.items() if k.startswith('input_')}
def record(out,x):
    out.parent.mkdir(exist_ok=True,parents=True)
    if np.abs(x).max()>=1.:raise ArithmeticError('Full-scale overflow')
    # TPDF dither decorrelates 24-bit quantisation error with the pure tails.
    r=np.random.default_rng(743)
    y=x*8388608.
    y+=r.random(y.shape,dtype='f')-r.random(y.shape,dtype='f')
    y=np.int32(np.rint(y))<<8
    import wave
    tmp=out.with_suffix('.wip.wav')
    with wave.open(str(tmp),'wb') as f:
        f.setparams((2,3,RATE,len(x),'NONE',''))
        for i in range(0,len(y),RATE):
            f.writeframes(y[i:i+RATE].view('u1').reshape(-1,4)[:,1:].tobytes())
    os.replace(tmp,out)
def dub(a):
    dest=DRY/a.out
    dest.mkdir(exist_ok=True,parents=True)
    y=np.zeros((tick(LENGTH),2),'f')
    for idx,bus in enumerate(FAMILIES):
        src=read_family(bus,idx,a.name)
        print(bus,'rms %0.2f peak %0.2f'%(rmsdb(src),ndb(abs(src).max())),flush=True)
        y+=src
        if a.stems:digest(dest/(bus+'.wav'),src)
        del src
    p=readings(y)
    pk=maxima(y)
    pre=loudness(p)
    print('before trim %.2f LUFS %.2f dBTP'%(pre,ndb(pk.max())),flush=True)
    trim=a.lufs-pre
    for i in range(3):
        gain,reduction=volume(pk,trim,a.ceiling)
        g2=np.mean(gain.reshape(-1,200)**2,axis=1)
        post=loudness(p*g2)
        if abs(post-a.lufs)<.016:break
        trim+=a.lufs-post
    print('trim %.3f dB, limiter max %.3f dB, time limiting %.2f%%'%(trim,max(reduction),100*np.mean(reduction>.05)),flush=True)
    np.save(dest/'gain.npy',gain)
    on_time(y,gain)
    # Keep the mix and the optional stems at identical start sample and length.
    if a.stems:
        ref=np.zeros_like(y)
        for b in FAMILIES:
            f=dest/(b+'.wav')
            v=retrieve(f)
            on_time(v,gain)
            digest(f,v)
            ref+=v;del v
        error=np.max(abs(ref-y))
        print('stem sum error',error,flush=True)
        assert error<1.e-6
        del ref
    mix=dest/'mix.wav'
    record(mix,y)
    lineup(y,readings(y),pk*gain,dest/'shots.csv')
    if a.export:record(Path(a.export),y)
    if a.measure:
        checked=measure(mix)
        (dest/'meter.json').write_text(json.dumps(checked,indent=2),encoding='utf-8')
        print(checked,flush=True)
        assert checked['input_tp']<=-.99 and abs(checked['input_i']-a.lufs)<.3
    print(mix,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--name',default='score')
    p.add_argument('--out',default='stereo')
    p.add_argument('--lufs',type=float,default=-15.5)
    p.add_argument('--ceiling',type=float,default=-1.95)
    p.add_argument('--export',type=str)
    p.add_argument('--stems',action='store_true')
    p.add_argument('--measure',action='store_true')
    dub(p.parse_args())
