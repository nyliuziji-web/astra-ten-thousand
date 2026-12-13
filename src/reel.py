"""Durable film rolls. One Blender process per group of compatible exposures.
Output paths are either new, or resumed at the first missing (atomically saved) EXR.
"""
import os,sys,shutil,time,argparse,subprocess,collections,re,itertools,json
from pathlib import Path
from collections import deque
from cut import cut,frames
from locations import framepath,rollbase
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(os.getenv('ASTRA_CACHE',ROOT/'cache'))
BLENDER=os.getenv('BLENDER','blender')
recipe={
    'A01':(80,5),'A02':(60,5),'A03':(48,5),'A04':(40,5),'A05':(40,5),'A06':(36,5),
    'B01':(44,7),'B02':(44,7),'B03':(40,5),'B04':(40,5),'B05':(56,6),
    'B06':(60,5),'B07':(64,5),'B08':(44,7),'B09':(44,7),
    'R01':(40,7),'R02':(40,7),'R03':(36,5),'R04':(48,7),
    'R05':(56,6),'R06':(56,6),'R07':(48,6),'R08':(36,6),
    'C01':(60,7),'C02':(44,6),'C03':(56,6),'C04':(52,6),
    'C05':(48,7),'C06':(72,7),'C07':(52,6),
    'D01':(60,7),'D02':(72,8),'D03':(60,7),'D04':(28,5),
}
def film(k,w=3840):
    a=recipe[k];return (w,*a)
def line(key):
    return [p for p in cut if p.startswith(key)]
def safe_space(out,n=1,reserve=12):
    free=shutil.disk_usage(out).free/2**30
    if free<reserve+n*.023:raise RuntimeError(f'{free:.2f} GiB free, need {reserve+n*.023:.2f} GiB.')
def main(a):
    CACHE.mkdir(exist_ok=True,parents=True)
    order=[]
    for k in a.keys:
        if not line(k):raise KeyError(k)
        order.extend(line(k))
    if a.wait:
        f=framepath(a.wait,a.tag)/f'{frames(a.wait)-1:05d}.exr'
        while not f.is_file():
            if time.time()-t0>32400:raise RuntimeError('Waited for a missing take for over nine hours')
            time.sleep(5)
    group=lambda k:((a.width,a.samples,a.depth) if a.samples else film(k,a.width),rollbase(k,a.tag))
    for ((w,s,depth),d),keys in itertools.groupby(order,key=group):
        keys=list(keys)
        n=sum(frames(k) for k in keys)
        d.mkdir(exist_ok=True,parents=True)
        for k in keys:
            n-=sum(1 for f in (d/k).glob('?????.exr') if f.stem.isnumeric() and int(f.stem)<frames(k))
        if not n:print(keys,'already done');continue
        safe_space(d,n)
        fn=CACHE/(a.tag+'_'+'-'.join(keys)+'_take.log')
        cmd=[BLENDER,'-b','-t','12','--factory-startup','--python-exit-code','1','-P',str(ROOT/'src/shoot.py'),'--',*keys,'-w',str(w),'-s',str(s),'--depth',str(depth),'--tag',a.tag,'--resume']+(['--custom'] if a.samples else [])
        print('ROLL',keys,'frames',n,w,s,depth,str(fn),flush=True)
        with fn.open('a',encoding='utf8') as log:
            print(time.strftime('%Y-%m-%d %H:%M:%S'),cmd,file=log)
            ring=deque(maxlen=32)
            with subprocess.Popen(cmd,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8',errors='replace') as proc:
                for raw in proc.stdout:
                    ring.append(raw)
                    if raw.startswith(('PRINT','BUILT','BACKEND','SHUTTER','SHOOT_COMPLETE')) or re.search('(?i)error|failed|warning:|exception',raw):
                        log.write(raw);log.flush()
                    if raw.startswith('PRINT') and int(raw.split()[2])%96==0:print(raw.rstrip(),flush=True)
            if proc.returncode:
                print(''.join(ring),file=log)
                print(''.join(list(ring)[-10:]))
                raise RuntimeError(f'Worker exited {proc.returncode}. See {fn}.')
        for k in keys:
            miss=[i for i in range(frames(k)) if not (d/k/f'{i:05d}.exr').is_file()]
            if miss:raise RuntimeError(f'{k} missing {len(miss)} exposures.')
        print('ACQUIRED',keys,round(time.time()-t0,1),'seconds',flush=True)
if __name__=='__main__':
    t0=time.time()
    p=argparse.ArgumentParser()
    p.add_argument('keys',nargs='+')
    p.add_argument('--tag',default='neg1')
    p.add_argument('--wait')
    p.add_argument('--width',type=int,default=3840)
    p.add_argument('--samples',type=int,default=0)
    p.add_argument('--depth',type=int,default=5)
    main(p.parse_args())
