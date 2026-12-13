"""Checks on the clocks, receipts and actions that went into the picture. No Blender."""
import numpy as np
import json, argparse
from pathlib import Path
from cut import cut,frames,FPS,shots,at
import colony,rain_clock,keystroke
import choir_score as choir
from lines import verse
from score.theatre import CUES,RATE,LENGTH
from score.weather import field
from score.voice import keys

def timing():
    assert len(cut)==34 and sum(frames(k) for k in cut)==5232
    assert RATE==48000 and RATE%FPS==0
    assert all(at(cut[k][0])==k and frames(k)>0 for k in cut)
    for part,(start,end) in CUES.items():
        group=[k for k in cut if k.startswith(part)]
        assert cut[group[0]][0]==start and cut[group[-1]][1]==end
    assert LENGTH==shots[-1][1]==218
    assert all(a<b<=c for (a,b,*_),(c,*_) in zip(verse,verse[1:]))
    assert len(verse)==21 and verse[0][2:]==verse[-1][2:]
    t=np.arange(6*2400)/2400
    q=keystroke.separation(t)
    assert q.min()>.009
    marks=keystroke.times(np.arange(15))
    audible=np.array([t-5 for t,i,j in keys() if j==0 and t<11])
    mismatch=np.max(abs(audible-marks[marks<6]))
    assert len(audible)==13 and mismatch<1e-9
    return dict(frames=5232,seconds=LENGTH,fps=FPS,samplesPerFrame=RATE//FPS,lines=len(verse),
        hammerHits=len(audible),minGap=round(float(q.min()),7),soundOffsetSamples=round(RATE*float(mismatch)))
def divisions():
    i,j=np.meshgrid(np.arange(100),np.arange(100))
    counts=[]
    for n in range(frames('B03')):
        *_,s,ph,m=colony.state(i,j,n/FPS)
        counts.append(int(np.sum(s>.001)))
    assert counts[0]==2 and counts[-1]==10000 and np.min(np.diff(counts))>=0
    return dict(initial=counts[0],lastExposure=counts[-1],everySecond=counts[::24])
def drops():
    # Use all actual locations in the listening field. Also report the
    # controlled 37 x 37 grid so the original test can be repeated.
    def observe(b):
        measured=b.rain
        forecasts=b.forecasts[:,:measured.shape[1]]
        seen=np.isfinite(measured)
        match=seen&(measured>=90)&np.isfinite(forecasts)
        delta=forecasts[match]-measured[match]
        # Replace the future with silence after each possible sample.
        # The predictor for k+1 must have been fixed before the k+1 st hit.
        for k in range(3,19):
            censored=measured.copy()
            censored[:,k:]=np.inf
            dry=rain_clock.model(censored)[0]
            assert np.array_equal(dry[:,:k+1],b.forecasts[:,:k+1])
        a,press,age,due,elapsed,ready=b.response(115.)
        assert np.all(due==50.) and np.max(a)>.99 and max(abs(delta))<.4
        return dict(cells=len(b.x),hits=int(seen.sum()),lastFilmTime=round(float(12+measured[seen].max()),6),
                    predictions=int(match.sum()),meanAbsMs=round(float(np.mean(abs(delta))*1000),3),
                    p95AbsMs=round(float(np.percentile(abs(delta),95)*1000),3),
                    flowersAbove95At127s=int((a>.95).sum()),cutoffTests=16)
    x,y=np.meshgrid(np.arange(-18,19)*2.12,np.arange(-18,19)*1.836)
    return dict(squareTest=observe(rain_clock.Basin(x.ravel(),y.ravel())),listeningField=observe(field()))
def mechanism():
    def get(move,link):
        ts,w=choir.run(move,link)
        def desc(start,end):
            ok=(ts>=start)&(ts<end)
            p=w[ok]
            hz=(p[-1]-p[0])/choir.TAU/(ts[ok][-1]-ts[ok][0])
            def plv(k):
                return float(np.abs(np.exp(1j*(k*p[:,choir.PLAIN]-p[:,2,None])).mean(axis=0)).mean())
            return dict(hz=np.round(hz,6).tolist(),coherence=round(float(abs(np.exp(1j*p).mean(axis=1)).mean()),6),
                lock1=round(plv(1),6),lock2=round(plv(2),6))
        return dict(before=desc(28,36),after=desc(47,52))
    p=get(True,True); n=get(False,True); u=get(True,False)
    assert p['before']['lock1']>.95 and p['after']['lock2']>.9 and p['before']==n['before']
    assert n['after']['lock1']>n['after']['lock2'] and u['after']['lock2']<p['after']['lock2']
    return dict(film=p,noChange=n,unlinked=u)
def suite():
    return dict(timing=timing(),colony=divisions(),rain=drops(),choir=mechanism())
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path)
    a=p.parse_args()
    r=suite()
    if a.out:
        a.out.parent.mkdir(exist_ok=True,parents=True)
        a.out.write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(json.dumps(r,ensure_ascii=False))
