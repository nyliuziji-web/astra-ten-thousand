"""Assemble one local viewing card. Each of the 8,310 plates has its film coordinates.
    python seat/bind.py --refresh --publish
"""
from pathlib import Path
import os,sys,json,argparse,subprocess,hashlib,base64,io
import numpy as np
from PIL import Image
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'src'))
from locations import ROOT,CACHE
def bits(v):return base64.b64encode(v).decode('ascii')
def webp(im,quality):
    stream=io.BytesIO()
    im.save(stream,format='WEBP',quality=quality,method=5)
    return 'data:image/webp;base64,'+bits(stream.getvalue())
def geometry(dir0):
    with np.load(dir0/'layout.npz') as data:
        assert data['plates'].shape==(8310,13)
        assert data['wires'].shape==(190,24,3)
        assert data['rods'].shape==(433,)
        out={k:bits(np.ascontiguousarray(v,dtype='<f4').tobytes()) for k,v in data.items()}
        for k,v in out.items():
            assert np.array_equal(np.frombuffer(base64.b64decode(v),'<f4'),np.float32(data[k].ravel()))
        return out
def bind(a):
    folder=CACHE/'seat';folder.mkdir(exist_ok=True,parents=True)
    sign=ROOT/'assets/sign.npz';word=ROOT/'assets/word.npz'
    if not sign.is_file() or not word.is_file():
        for f in ['assets','qa']:(ROOT/f).mkdir(exist_ok=True)
        if not sign.is_file():subprocess.check_call([sys.executable,'-B',str(ROOT/'src/signature.py')],cwd=ROOT)
        if not word.is_file():subprocess.check_call([sys.executable,'-B',str(ROOT/'src/inscription.py')],cwd=ROOT)
    bg=folder/(a.hall+'.png')
    def shoot(p,*options):
        sys.path.insert(0,str(ROOT))
        from build import find_blender
        tool=str(find_blender(None))
        subprocess.check_call([tool,'-b','-t','6','--factory-startup','--python-exit-code','1','-P',str(HERE/(p+'.py')),'--',*options],cwd=ROOT)
    if a.refresh or not (folder/'layout.npz').exists():shoot('measure')
    if (a.refresh or not bg.exists()) and a.hall=='hall1':shoot('room','--cpu')
    with np.load(sign) as data:ink=data['ink']
    rgba=np.empty((*ink.shape,4),'u1');rgba[:,:,:3]=[249,220,171]
    rgba[:,:,3]=np.uint8((np.float32(ink)/ink.max())**.65*255)
    glyph=Image.fromarray(rgba);glyph.thumbnail((1270,310),Image.Resampling.LANCZOS)
    parts={'HALL':webp(Image.open(bg),94),'TITLE':webp(glyph,96),'COLUMNS':json.dumps(geometry(folder),separators=(',',':'))}
    for name,f in [('INK','dial.css'),('APP','turn.js'),('STAGE','light.js')]:parts[name]=(HERE/f).read_text(encoding='utf8')
    html=(HERE/'letter.html').read_text(encoding='utf8')
    for name,body in parts.items():
        key='{{'+name+'}}';assert html.count(key)==1
        html=html.replace(key,body)
    assert '{{' not in html
    dest=ROOT/'film/离席.html' if a.publish else folder/(a.name+'.html')
    dest.parent.mkdir(exist_ok=True,parents=True)
    enc=html.encode('utf8')
    tmp=dest.with_suffix('.wip.html')
    tmp.write_bytes(enc);os.replace(tmp,dest)
    print(dest.name,len(enc),hashlib.sha256(enc).hexdigest())
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--name',default='seat')
    p.add_argument('--hall',default='hall1')
    p.add_argument('--publish',action='store_true')
    p.add_argument('--refresh',action='store_true')
    bind(p.parse_args())
