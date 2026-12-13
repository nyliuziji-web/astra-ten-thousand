"""Reshoot a frame from the time displayed in the listening room.

The usable timebase is mm:ss.ff, with ff an integer in [0,23].
The photograph is developed at camera resolution, before YUV or video
compression. Questions/verses are optional. The final title is always kept.
"""
import json,re,argparse
from cut import cut,at,frames,FPS

def timecode(j):
    return f'{j//(60*FPS):02}:{j//FPS%60:02}.{j%FPS:02}'

def position(code):
    if not re.fullmatch(r'[0-9]{2}:[0-9]{2}\.[0-9]{2}',code):
        raise ValueError('Use mm:ss.ff as in the listening room, e.g. 02:28.14')
    m,s,f=map(int,re.split('[:.]',code))
    j=(60*m+s)*FPS+f
    if s>=60 or f>=FPS or j>=cut['D04'][1]*FPS:
        raise ValueError('No such frame '+code+' (00:00.00 to 03:37.23, 24 fps)')
    k=at(j/FPS)
    return k,j-cut[k][0]*FPS

def neighbours(k,n):
    from exposure import OPEN
    from finish import TRAVEL
    # Live shutters sample their environment within a single exposure.
    if k in OPEN:return [n]
    return list(range(max(0,n-1),min(frames(k),n+1+(k in TRAVEL))))

def planning(codes):
    from choir_score import section
    needed={}
    dynamics=set()
    for code in codes:
        k,n=position(code)
        group=needed.setdefault(k,set())
        group.update(neighbours(k,n))
        if k=='C05':
            material=section(n)
            if material=='tide':dynamics.add('C02')
            if material=='birds':dynamics.add('C04')
        elif k in ('C02','C04','C07'):
            dynamics.add(k)
    return {k:sorted(needed[k]) for k in cut if k in needed},sorted(dynamics)

def develop_frame(code,caption=False):
    from locations import ROOT
    from portfolio import develop,write_png,integer,sha,tag
    from exposure import OPEN,integrated
    from reel import film
    from libretto import titles
    from choir_score import section
    k,n=position(code);src=tag(k)
    if (k in OPEN)!=integrated(k,src):
        raise ValueError('Check negative shutter for '+code)
    frame=develop(k,n)
    titles(frame,k,n,timed=caption)
    stem=code.replace(':','-')+'_'+k+f'_{n:03}'+('_zh' if caption else '')
    path=ROOT/'film/frames'/(stem+'.png')
    write_png(path,integer(frame))
    w,s,d=film(k)
    note=dict(timecode=code,frame=cut[k][0]*FPS+n,shot=k,localFrame=n,rate=FPS,
              format='RGB 16-bit sRGB',width=w,height=1600,cyclesSamples=s,bounces=d,
              material=section(n) if k=='C05' else None,allowCaptions=caption,
              exposed=neighbours(k,n),sha256=sha(path))
    path.with_suffix('.json').write_text(json.dumps(note,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print('FRAME',code,k,n,path,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('times',nargs='+')
    p.add_argument('--captions',action='store_true')
    opt=p.parse_args()
    for code in dict.fromkeys(opt.times):develop_frame(code,opt.captions)
