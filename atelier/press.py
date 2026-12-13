"""Describe the stage, export the film's impulse and tone palette, bind a single offline HTML."""
from pathlib import Path
import sys, argparse, os, subprocess, json, wave, io, base64
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'src'))
from locations import CACHE,ROOT
import numpy as np
from score.theatre import RATE,tick,peak
from score.instruments import tone,fade_tail
from score.matter import water_once,chip
from score.weather import field
from scipy.signal import resample_poly
from PIL import Image

def instruments():
    sounds={}
    for i in range(4):
        sounds['rain'+str(i)]=water_once(21+7*i,small=i>0)
        sounds['click'+str(i)]=chip(i*3,'gear' if i<2 else 'key')
    for k,(type_,note,hold) in enumerate([
           ('celesta','D5',.756),('drop','A4',.97),('brass','D4',.534),('wire','A4',.79),
           ('enamel','D5',.71),('reed','D4',1.234)]):
        sounds['key'+str(k)]=tone(type_,note,1,hold,.52)
    out={}
    for k,x in sounds.items():
        x=fade_tail(x[:tick(2.79)].copy(),.236 if k.startswith('key') else .017)
        y=peak(resample_poly(x,1,2),.726)
        mono=np.round(y*32767).astype('<i2')
        f=io.BytesIO()
        with wave.open(f,'wb') as w:
            w.setparams((1,2,24000,0,'NONE','NONE'))
            w.writeframes(mono.tobytes())
        out[k]=base64.b64encode(f.getvalue()).decode('ascii')
    return out
def rain_rows():
    station=field()
    # Unmodified excerpt of the real listening field, all times in local seconds.
    ids=np.where(np.hypot(station.x,station.y)<2.12*6.37)[0]
    return [[round(float(station.x[i]),5),round(float(station.y[i]),5),
             [float(t) for t in station.rain[i] if np.isfinite(t)]] for i in ids]
def bind(tag,dest):
    folder=CACHE/'instrument'/tag
    poses=sorted(folder.glob('pose_???.png'))
    assert len(poses)>=3
    def plate(p,quality=94):
        img=Image.open(p) if isinstance(p,Path) else p
        f=io.BytesIO()
        img.save(f,'WEBP',method=5,quality=quality)
        return 'data:image/webp;base64,'+base64.b64encode(f.getvalue()).decode('ascii')
    data={'rain':rain_rows(),'sound':instruments(),'ring':plate(folder/'bezel.png',96),
          'pearls':plate(folder/'planets.png',97),'plates':[plate(p,89) for p in poses]}
    # The exact lettering that appears at the end of the film.
    sheet=ROOT/'assets'/'sign.npz'
    if sheet.is_file():
        with np.load(sheet) as data0:mark=data0['ink']
    else:
        from signature import mark as write_title
        mark=write_title()[0]
    z=np.float32(mark)/mark.max()
    glyph=np.empty((*z.shape,4),'u1');glyph[:,:,:3]=[243,214,164]
    glyph[:,:,3]=np.uint8(255*z**.632)
    letters=Image.fromarray(glyph)
    letters.thumbnail((1488,380),Image.Resampling.LANCZOS)
    data['writing']=plate(letters)
    page=(HERE/'room.html').read_text(encoding='utf8')
    def replace(key,value):
        nonlocal page
        token='<!-- '+key+' -->'
        assert page.count(token)==1,key
        page=page.replace(token,value)
    replace('STYLE','<style>\n'+(HERE/'room.css').read_text(encoding='utf8')+'\n</style>')
    replace('STOCK','<script>const STOCK='+json.dumps(data,separators=(',',':'))+';</script>')
    for k in ['mechanisms','play']:
        replace(k,'<script>\n'+(HERE/(k+'.js')).read_text(encoding='utf8')+'\n</script>')
    dest.parent.mkdir(parents=True,exist_ok=True)
    tmp=dest.with_suffix('.tmp')
    tmp.write_text(page,encoding='utf8')
    os.replace(tmp,dest)
    print(dest,len(data['rain']),'cells',len(poses),'poses',dest.stat().st_size,'bytes',flush=True)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--tag',default='musicbox')
    p.add_argument('--out',type=Path)
    p.add_argument('--photograph',action='store_true')
    p.add_argument('--publish',action='store_true')
    a=p.parse_args()
    if a.photograph:
        sys.path.insert(0,str(ROOT))
        from build import find_blender
        child=os.environ.copy()
        child['ASTRA_ENGRAVE_CPU']='1'
        subprocess.check_call([str(find_blender(None)),'-b','--factory-startup','-t','7','--python-exit-code','1',
                   '-P',str(HERE/'engrave.py'),'--','all','--tag',a.tag],env=child)
    dest=a.out or ((ROOT/'film'/'地雨与合奏.html') if a.publish else CACHE/'instrument'/(a.tag+'.html'))
    bind(a.tag,dest)
if __name__=='__main__':main()
