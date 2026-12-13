"""Rebuild a film in a separate, resumable workspace. See README.md.

    python -B build.py check
    python -B build.py proof E:/Astra-proof
    python -B build.py frame E:/Astra-frames --at 02:28.14
    python -B build.py all E:/Astra-film --vault D:/Astra-salt
"""
from pathlib import Path
from importlib import metadata
import os,sys,shutil,json,hashlib,subprocess as sp,argparse
ROOT=Path(__file__).resolve().parent
SRC=ROOT/'src'
sys.path.insert(0,str(SRC))
# Optional local wheel for this workstation. On a fresh machine pip supplies
# everything from requirements.txt. Only subprocesses of this build inherit it.
wheel=ROOT/'.runtime'/f'py{sys.version_info.major}{sys.version_info.minor}'
if wheel.is_dir():
    sys.path.insert(0,str(wheel))
    os.environ['PYTHONPATH']=os.pathsep.join(filter(None,[str(wheel),os.getenv('PYTHONPATH')]))
os.environ.setdefault('PYTHONUTF8','1')
os.environ.setdefault('OPENBLAS_NUM_THREADS','2')
os.environ.setdefault('OMP_NUM_THREADS','3')
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
from cut import cut,frames
GIB=2**30
EXHIBITS=['atelier/'+s for s in ['press.py','engrave.py','room.html','room.css','mechanisms.js','play.js','test.py']]
EXHIBITS.extend('seat/'+s for s in ['measure.py','room.py','bind.py','letter.html','dial.css','turn.js','light.js'])
EXHIBITS.extend('hearing/'+s for s in ['bind.py','room.html','room.css','room.js'])
EXHIBITS.extend('qa/'+s+'.py' for s in ('emulsion','route','camera','bank','twins','aperture','loupe'))
MEASURE=['qa/'+k+'.py' for k in ('droplet','pen','mesh_fit','alight','limbs','flight','inherit','wakes','capillary','wingcut','medley','axle','traffic','descent','scribe','carriage','glide','resonance','meridian','toggle','monsoon','airgap')]
PHASES=('check','proof','frame','geometry','assets','bake','sound','expose','print','poster','stills','release','interactive','listening','review','all')
def find_blender(flag):
    candidates=[flag,os.getenv('BLENDER'),shutil.which('blender'),
        Path(os.getenv('LOCALAPPDATA',''))/'Programs/BlenderPortable/blender-4.5.9-windows-x64/blender.exe',
        Path(os.getenv('PROGRAMFILES',''))/'Blender Foundation/Blender 4.5/blender.exe']
    for name in candidates:
        if name and Path(name).is_file():return Path(name).resolve()
    raise FileNotFoundError('Set BLENDER or pass --blender with the path to Blender 4.5 LTS.')
def info(*args):
    return sp.check_output([str(x) for x in args],stderr=sp.STDOUT).decode('utf8','replace')
def digest(filename):
    with filename.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def preflight(a):
    if not __debug__:raise SystemExit('Do not run with -O: checks are enabled in ordinary Python.')
    if sys.version_info<(3,11):raise SystemExit('Use Python 3.13.14, or at least 3.11.')
    print('Python',sys.version.split()[0])
    for line in (ROOT/'requirements.txt').read_text(encoding='utf8').splitlines():
        if '==' not in line:continue
        name,wanted=line.split('==')
        actual=metadata.version(name)
        print(name,actual,('tested with '+wanted) if actual!=wanted else '')
    b=find_blender(a.blender)
    os.environ['BLENDER']=str(b)
    print(info(b,'--version').splitlines()[0],b,flush=True)
    if a.phase!='frame':
        print(info('ffmpeg','-version').splitlines()[0])
        info('ffprobe','-version')
        require={'aac','libx264','mov_text','hevc_nvenc' if a.encoder=='nvenc' else 'libx265'}
        if a.phase in ('all','check','listening'):require.add('libopus')
        enc=info('ffmpeg','-hide_banner','-encoders')
        if any(x not in enc for x in require):raise RuntimeError('Required: '+', '.join(sorted(require)))
        if 'hevc_metadata' not in info('ffmpeg','-bsfs'):raise RuntimeError('ffmpeg lacks hevc_metadata')
    from glass import filmstock
    from libretto import font
    import cv2,numpy as np
    print('cv2 loaded',cv2.__version__)
    filmstock()
    for fam in ('cjk','roman'):print('type',font(fam,34,500).getname())
    cv2.imencode('.exr',np.zeros((4,4,3),'f'))
    return b
def freeze(out,external,a):
    """Put the exact scripts next to the results, isolate caches from any existing show."""
    out=out.resolve()
    if out==ROOT or out in ROOT.parents:raise ValueError('Use a new output folder.')
    vault=external.resolve() if external else out/'cache'
    if external and (vault==ROOT or vault==out or vault in out.parents or out in vault.parents):
        raise ValueError('Choose a separate empty folder for --vault (or omit it).')
    sources=[ROOT/'build.py',ROOT/'requirements.txt']+sorted(SRC.rglob('*.py'))+[ROOT/f for f in EXHIBITS+MEASURE]
    inventory={f.relative_to(ROOT).as_posix():digest(f) for f in sources}
    lock=dict(sources=inventory,working=str(out),simulation=str(vault),encoder=a.encoder)
    lockfile=out/'production.json'
    if lockfile.exists():
        if json.loads(lockfile.read_text(encoding='utf8'))!=lock:
            raise RuntimeError('Use the same settings and scripts to continue, or start a fresh folder.')
        if any(not (out/k).is_file() or digest(out/k)!=v for k,v in inventory.items()):
            raise RuntimeError('The working scripts have changed. Start a fresh folder.')
    else:
        for folder in [out]+([vault] if external else []):
            if folder.exists() and any(folder.iterdir()):
                raise FileExistsError('Please give a new, empty folder: '+str(folder))
        for folder in [out,out/'cache',out/'assets',out/'work',out/'film',out/'music',out/'qa',vault]:
            folder.mkdir(parents=True,exist_ok=True)
        for key in inventory:
            (out/key).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/key,out/key)
        if external:(vault/'owner.txt').write_text(str(out)+'\n',encoding='utf8')
        lockfile.write_text(json.dumps(lock,ensure_ascii=False,indent=2),encoding='utf8')
    if external and (vault/'owner.txt').read_text(encoding='utf8').strip()!=str(out):
        raise RuntimeError('Archive path differs from the original.')
    os.environ['ASTRA_CACHE']=str(out/'cache')
    os.environ['ASTRA_VAULT']=str(vault)
    return out,vault
def budget(dest,vault,stages,keys,singles=None):
    costs={}
    def add(path,gb):
        device=path.stat().st_dev
        total=costs.get(device,(path,0))[1]
        costs[device]=(path,total+gb)
    add(dest,.45)
    if singles:
        takes,dynamics=singles
        if dynamics:add(vault,3.7)
        for k,ids in takes.items():
            add(vault if k[0] in 'CD' else dest,.03*len(ids))
            add(dest,.043*len(ids))
    if 'geometry' in stages or 'bake' in stages or ('expose' in stages and set(keys)&{'C02','C04','C05','C07'}):add(vault,3.7)
    if 'sound' in stages:add(vault,1.9)
    if 'expose' in stages:
        for k in keys:
            d=vault if k[0] in 'CD' else dest/'cache'
            neg=d/'frames'/'neg1'/k
            left=sum(not (neg/f'{n:05d}.exr').is_file() for n in range(frames(k)))
            add(d,left*.026)
    if 'print' in stages:add(dest,sum(frames(k) for k in keys)*.002)
    if 'release' in stages:add(dest,9.)
    if 'poster' in stages:add(dest,.32)
    if 'stills' in stages:add(dest,.71)
    if 'interactive' in stages:add(dest,.26)
    if 'listening' in stages:add(dest,.14)
    if 'review' in stages:add(dest,.05)
    for path,gb in costs.values():
        free=shutil.disk_usage(path).free/GIB
        reserve=12 if 'expose' in stages or 'print' in stages else 2
        print('Space estimate %.2f GiB + %d GiB reserve. Free %.2f GiB on %s'%(gb,reserve,free,path),flush=True)
        if free<gb+reserve:raise OSError('Insufficient free space for this pass.')
def build(a):
    singles=None
    if a.phase=='frame':
        if not a.at:raise ValueError('Supply a time with --at mm:ss.ff')
        from single import planning
        singles=planning(a.at)
    elif a.at or a.captions:
        raise ValueError('--at and --captions are for the frame command')
    b=preflight(a)
    python=[sys.executable,'-u','-B']
    if a.phase=='check':
        sp.check_call([*python,str(SRC/'checks.py')],cwd=ROOT)
        return
    if not a.output:raise ValueError('Supply an empty destination or a previous production folder.')
    if a.phase=='geometry':
        try:metadata.version('shapely')
        except metadata.PackageNotFoundError as e:
            raise RuntimeError('Cross-section check requires shapely. Tested with shapely==2.1.2.') from e
    if a.shots and a.phase not in ('expose','print'):raise ValueError('--shots applies only to expose or print')
    keys=a.shots or list(cut)
    out,vault=freeze(a.output,a.vault,a)
    plan=['assets','bake','sound','expose','print','poster','stills','release','interactive','listening','review'] if a.phase=='all' else [a.phase]
    budget(out,vault,plan,keys,singles)
    def run(*args):
        print('>',*map(str,args),flush=True)
        sp.check_call([str(x) for x in args],cwd=out)
    def py(name,*args):run(*python,'src/'+name+'.py',*args)
    def camera(name,*args):run(b,'-b','-t','10','--factory-startup','--python-exit-code','1','-P','src/'+name+'.py','--',*args)
    def assets():
        for script,names in [('inscription',['word.npz']),('signature',['sign.npz']),
               ('make_sky',['sky.exr','air.exr']),('make_horizons',['alpine.exr','dusk.exr','aurora.exr']),
               ('make_twilight',['amber.exr','plumes.exr'])]:
            if not all((out/'assets'/n).is_file() for n in names):py(script)
    def bake(need):
        if any(k in need for k in ['C02','C05']):
            import basin
            if not all((vault/'salt_v2'/f'{n:05d}.npz').exists() for n in basin.times()):py('basin')
        if any(k in need for k in ['C04','C05','C07']):
            import murmuration
            if not all((vault/'murmur_v1'/f'{n:05d}.npz').exists() for n in murmuration.frames()):py('murmuration')
    for step in plan:
        if step in ('proof','frame','geometry','assets','expose','poster','print','sound'):assets()
        if step in ('bake','expose','geometry'):bake(keys)
        if step=='frame':
            from reel import film
            takes,dynamics=singles
            bake(dynamics)
            for k,ids in takes.items():
                w,s,d=film(k)
                camera('shoot',k,'-w',w,'-s',s,'--depth',d,'--tag','neg1','--resume','-f',*ids)
            py('single',*a.at,*(['--captions'] if a.captions else []))
        elif step=='proof':
            py('checks','--out','qa/behaviour.json')
            camera('shoot','R04','-w','1440','-s','12','--depth','7','--tag','proof','-f','43')
            py('testprint','R04','--tag','proof','--out','proof_jpeg','-w','1440','-f','43')
            shutil.copyfile(out/'cache/frames/proof_jpeg/R04/00043.jpg',out/'proof.jpg')
            camera('shoot','B07','-w','1440','-s','18','--depth','5','--tag','proof','-f','84')
            py('testprint','B07','--tag','proof','--out','proof_jpeg','-w','1440','-f','84')
            shutil.copyfile(out/'cache/frames/proof_jpeg/B07/00084.jpg',out/'shutter.jpg')
        elif step=='geometry':
            for script in MEASURE:
                if script.endswith('mesh_fit.py'):
                    run(*python,script)
                else:
                    run(b,'-b','-t','4','--factory-startup','--python-exit-code','1','-P',script)
            for script in ('twins','route'):
                run(b,'-b','-t','4','--factory-startup','--python-exit-code','1','-P','qa/'+script+'.py','--','A','B','R','C','D')
            run(*python,'qa/camera.py')
            def read(name):
                return json.loads((out/'qa'/(name+'.json')).read_text(encoding='utf8'))
            contact=read('alight')
            assert contact['maxRestToeError']<2.e-6
            assert all(contact[k]['min']>0 for k in ('body','legs','wings','clock','rotor','spindle'))
            gait=read('limbs')
            assert not gait['crossings'] and not gait['strutIntersections'] and gait['maxRange']<1.e-6
            assert all(not group['now'] for group in read('flight').values())
            assert all(abs(d['phaseResidual'])<=.5 for d in read('pen')['splices'])
            iris=read('inherit')['handover']
            assert iris['errorPx']<1. and iris['ringAtExitMaxPx']<1.
            assert all(s['wrapsInsideExposure']==0 for s in read('wakes').values())
            assert read('capillary')['minOrientedAreaInCells']>.8
            traffic=read('traffic')
            assert sum(g['poses'] for g in traffic.values())==1296
            assert all(not g['insideBead'] and all(d['min']>0. for d in g['bounds'].values()) for g in traffic.values())
            journey=read('descent')
            assert journey['samples']==504 and journey['minimum']>0
            clock=read('carriage')
            assert clock['joint']<.01 and not clock['clock']['full']['clipped']
            exposure=read('glide')
            assert all(v['positions']==3*v['exposures'] for v in exposure.values())
            assert exposure['D03']['first'][-1]<.1
            string=read('resonance')
            assert string['samples']==504 and not string['contacts']
            assert string['lettering']['highestEdge'][2]>string['lettering']['measuredInkY'][1]
            pupil=read('meridian')
            assert pupil['count']==1512 and not pupil['overlapOfBounds']
            assert pupil['optical']['pupilToRing']>0 and min(pupil['optical']['armillary'])>0
            assert pupil['gate']['top'][2]>60 and pupil['gate']['bottom'][3]<1540
            assert pupil['wetContact']['samples']>750 and not pupil['wetContact']['lost']
            assert pupil['landing']['positions']==102 and pupil['landing']['lowestMargin'][2]>80
            gap=read('airgap')
            assert sum(gap[k]['positions'] for k in ('A04','A05','A06','D03'))==1368
            assert min(r[0] for k in ('A04','A05','A06','D03') for r in gap[k]['gap'].values())>0.
            assert gap['A04']['cone']['possibleOcclusions']==0
            assert gap['D03']['worstProjectionPx'][0]<.002
            opening=read('toggle')
            assert opening['samples']==360 and not opening['hits'] and not opening['thread']['outside']
            sky=read('monsoon')
            assert sum(s['hits'] for s in sky.values())==18189
            assert sky['R07']['lastParticle']['Drops']==59 and sky['R08']['lastParticle']['Drops']==-1
            assert sky['R08']['clear']['frames']==216
            assert not any(exposure[k]['above1px'] for k in ('R05','R06','R07'))
            assert max(x['maxChange'] for x in read('camera')['bridges'])<10.
            machine=read('scribe')
            assert sum(q['samples'] for q in machine.values())==1152
            assert all(q['pairs']==66 and not q['overlap'] for q in machine.values())
            rotor=read('axle')
            for k in ('C06','C07','D'):
                assert not any(rotor[k]['contactFrames'].values()) and rotor[k]['axialDrift']<.0001
            assert sum(rotor[k]['samples'] for k in ('C06','C07','D'))==2337
            wing=read('wingcut')
            assert all(st['errorMaxPx']<.02 for cutName in ('fromWheel','toCity') for st in wing[cutName].values())
            print('GEOMETRY',contact['states'],'samples,',gait['frames'],'moth frames checked.',flush=True)
        elif step=='sound':
            py('sound','A','B','R','C','D','--reuse')
            py('mixdown','--out','printA','--measure','--stems')
            py('master','--sound')
        elif step=='expose':py('reel',*keys)
        elif step=='print':py('finish',*keys,'--out','rush','--pair','quiet','--encoder',a.encoder,'--resume','--scope','0')
        elif step=='poster':
            for orientation,pixels in [('wide',3840),('tall',4320)]:
                camera('frontispiece','--views',orientation,'-v','8','-w',pixels,'-s','112','--tag','royal')
            py('jacket','royal','--publish')
        elif step=='stills':py('portfolio')
        elif step=='interactive':
            run(*python,'atelier/press.py','--photograph','--publish')
            run(*python,'seat/bind.py','--refresh','--publish')
        elif step=='release':
            py('checks','--out','qa/behaviour.json')
            py('master','--release')
        elif step=='listening':
            run(*python,'hearing/bind.py','--publish')
        elif step=='review':
            py('master','--inspect')
            py('projector')
            py('gate','film/我，及我的一万种可能_4K.mp4','rebuild','--frames',5232,'--scope',12)
    print('COMPLETED',*plan,out,flush=True)
def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('phase',choices=PHASES)
    p.add_argument('output',nargs='?',type=Path)
    p.add_argument('--vault',type=Path)
    p.add_argument('--shots',nargs='+',choices=list(cut))
    p.add_argument('--encoder',choices=['nvenc','x265'],default='nvenc')
    p.add_argument('--blender')
    p.add_argument('--at',nargs='+',metavar='MM:SS.FF',help='Timecodes shown in the listening room, 24 frames per second')
    p.add_argument('--captions',action='store_true',help='Print the Chinese verse over single frames')
    build(p.parse_args())
if __name__=='__main__':main()
