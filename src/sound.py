"""Print stereo sections. Ex: python src/sound.py A R --name mv1 [--bus air word]."""
from score.theatre import *
import importlib,argparse
BLOCK={'A':'voice','B':'bodies','R':'weather','C':'reunion','D':'scar'}
def play(keys,buses,stamp,skip=False,reuse=False):
    if not skip:
        for k in keys:
            m=importlib.import_module('score.'+BLOCK[k])
            for bus in buses:
                f=DRY/stamp/f'{k}_{bus}.wav'
                if reuse and f.is_file():continue
                tic=time.monotonic()
                d=Desk(k,bus,4519+73*list(BLOCK).index(k)+FAMILIES.index(bus))
                pars=getattr(m,bus)(d)
                d.take(stamp,**(pars or {}))
                print('      %.1f s'%(time.monotonic()-tic),flush=True)
                del d
def listen(keys,stamp):
    from score.console import track
    for k in keys:
        y=track(k,stamp)
        if y is None:continue
        audition(Path(stamp)/f'{k}.wav',y)
        print(f'{k} start {origin(k)} s, rms {rmsdb(y):.2f}, crest {ndb(abs(y).max())-rmsdb(y):.2f}',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('keys',nargs='+',choices=list(BLOCK))
    p.add_argument('--name',default='score')
    p.add_argument('--bus',nargs='+',choices=FAMILIES,default=FAMILIES)
    p.add_argument('--skip',action='store_true');p.add_argument('--reuse',action='store_true')
    a=p.parse_args()
    play(a.keys,a.bus,a.name,a.skip,a.reuse)
    listen(a.keys,a.name)
