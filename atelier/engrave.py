"""Extra photography for the two playable instruments. No external artwork.
Use from Blender via press.py. Source coordinates and metals belong to the film.
"""
from pathlib import Path
import sys,os,argparse
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'src'))
import stage
from stage import *
from worlds.garden import Garden,lacquer

def booth(w,samples,span,tag):
    scene=stage.start(w,samples,0,7)
    if os.environ.get('ASTRA_ENGRAVE_CPU')=='1':
        scene.cycles.device='CPU';scene.cycles.denoiser='OPENIMAGEDENOISE'
        if hasattr(scene.cycles,'denoising_use_gpu'):scene.cycles.denoising_use_gpu=False
        print('PLATE WITH CPU',flush=True)
    scene.render.resolution_y=w
    scene.render.film_transparent=True
    im=scene.render.image_settings
    im.file_format='PNG';im.color_mode='RGBA';im.color_depth='8'
    im.compression=15
    if samples>=38:
        scene.cycles.adaptive_threshold=.023
        scene.cycles.adaptive_min_samples=19
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    o=scene.camera;o.data.type='ORTHO';o.data.ortho_scale=span
    o.data.dof.use_dof=False
    o.location=(0,0,15)
    o.rotation_euler=(0,0,0)
    dest=CACHE/'instrument'/tag
    dest.mkdir(parents=True,exist_ok=True)
    def take(name):
        scene.render.filepath=str(dest/(name+'.png'))
        B.ops.render.render(write_still=True)
        print('ORNAMENT',name,flush=True)
    return take

def lamps(size=1.,morning=False):
    sky('193352','ABDFF7' if morning else '9FC8E4','1D1513',.44 if morning else .21,.12)
    def light(name,x,y,z,c0,w,a,b):
        ob=area(name,(x*size,y*size,z*size),(0,0,.02),c0,w*size*size,a*size,b*size)
        ob.visible_camera=False
    light('Parasol',-3.,3.66,3.7,'FFF0C1',548 if morning else 432,3.38,.71)
    light('Sky',.89,3.55,4.,'B3F4FF',241 if morning else 73,4.67,1.39)
    light('Horizon',3.77,-2.05,1.27,'A7D2FF',197 if morning else 97,1.36,5.72)
    light('Fire',-.68,-4.86,2.1,'FFB55B',117,4.18,.56)
    light('Eye',-1.,.8,6.32,'FFD7AA',117,1.77,2.3)
    light('A dot',-3.12,-1.,.766,'F4CA93',71,.29,2.9)
    if morning:sun((-2.,5.,6.),'FFE2BD',1.65,12)

def dial(dim,samples,tag):
    # lathe in cm, circular aperture with an exact radius of 4.000
    take=booth(dim,samples,10.,tag)
    p=lacquer(palette())
    lamps(1.72)
    p.gold2=metal('Worn gilt','FAD195',.87,.26,.21,[(.26,'3E2116'),(.49,'C38543'),(.613,'E9B272'),(.8,'F7D697')],.0011,11)
    p.night=metal('Dial','224045',.64,.34,.29,[(.22,'06131B'),(.41,'0B2432'),(.74,'386267')],.0011,5)
    p.ivory=metal('Chisel marks','C09C6D',.45,.33,.11,'DAB589',.0012,6,('AF935C',.247))
    p.teeth=metal('Minute train','8E5D36',.83,.33,.16,'503521',.0016,19.)
    p.blueStone=metal('Iolite','078792',.45,.126,.82,'033050',.00036,12,('2DE2CF',.04))
    p.pearl=metal('Pearl','F7DBB4',.21,.19,.53,'ABBFBE',.00016,11)
    g=Geo()
    # Concentric cylinders support an outer creeping wheel.
    g.disk(p.black,4.858,-.211,-.079,4,432,.018)
    g.disk(p.teeth,4.849,-.087,-.054,4.636,432,.005)
    g.disk(p.black,4.769,-.03,.011,4.61,432,.006)
    g.disk(p.gold2,4.628,-.091,.087,4.571,480,.025)
    g.disk(p.night,4.572,-.084,.066,4.334,480,.012)
    g.disk(p.gold2,4.358,-.092,.08,4.292,480,.011)
    g.disk(p.night,4.313,-.097,.069,4.247,480,.003)
    g.disk(p.ivory,4.258,-.089,.048,4.138,480,.007)
    g.disk(p.brass,4.148,-.091,.024,4.049,480,.008)
    g.disk(p.black,4.117,-.09,.0,3.985,480,.007)
    g.disk(p.teeth,4.014,-.027,-.012,3.98,480,.006)
    for r,h,q,m in [(4.867,-.052,.014,p.teeth),(4.836,-.032,.006,p.gold),
        (4.779,.005,.008,p.gold),(4.729,.011,.022,p.gold2),(4.671,.008,.009,p.blue),
        (4.604,.078,.017,p.gold),(4.564,.071,.008,p.brass),(4.531,.061,.004,p.ivory),
        (4.381,.067,.004,p.ivory),(4.324,.089,.009,p.gold),(4.291,.087,.007,p.black),
        (4.248,.067,.008,p.gold),(4.122,.049,.012,p.gold),(4.064,.018,.014,p.brass),
        (4.03,.006,.004,p.black),(4.,.002,.007,p.gold)]:
        g.hoop(m,r,h,q,484,6)
    for i in range(300):
        a=TAU*i/300;g.M=rot(a)
        # Rhythmic serrations in the rim, a separate drum for half-minutes.
        g.box(p.teeth,(4.855,0,-.054),(.119,.055,.057),rot(.0))
        g.box(p.black,(4.804,0,-.026),(.054,.016,.011))
        k=1 if i%5==0 else 0
        g.box(p.coal,(4.149+.031*k,0,.051),(.083 if k else .033,.011 if k else .008,.004))
        g.box(p.ivory if k else p.teeth,(4.431,.0,.07),(.126 if k else .048,.016 if k else .01,.006))
        if i%5==0:g.ball(p.pearl if i%25==0 else p.gold,(4.518,0,.068),.019 if i%25==0 else .012,12,5)
        if i%3==0:
            g.ball(p.brass,(4.668,0,.006),.035,10,6)
            g.ball(p.gold,(4.668,0,.031),.012,9,4)
    # Woven filigree at twelve ports. Four larger earrings mark the poles.
    def setting(x,r,z,mat):
        g.disk(p.black,r*1.30,z-.097,z-.011,.011,28,.008,pos(x,0,0))
        g.disk(p.brass,r*1.191,z-.076,z+.011,.013,28,.006,pos(x,0,0))
        g.hoop(p.gold,r*.965,z+.019,r*.124,32,7,pos(x,0,0))
        g.ball(mat,(x,0,z+.019),(r*.866,r*.866,r*.551),32,13)
    for i in range(12):
        g.M=rot(TAU*i/12)
        main=i%3==0
        for s in [-1,1]:
            size=1 if main else .66
            g.tube(p.gold2,[(4.305+.405*t,s*.132*size*sin(pi*t)**1.59,.08+.035*math.sin(t*pi)) for t in np.linspace(0,1,24)],.011,6)
            g.tube(p.brass,[(4.368+.265*t,s*(.086+.158*t)*size,.08+.022*math.sin(t*pi)) for t in np.linspace(0,1,18)],.008,6)
            g.ball(p.brass,(4.633,s*.244*size,.08),.024,9,5)
            g.tube(p.gold,[(4.279+.183*t,s*.121*sin(t*pi)**1.29*size,.086) for t in np.linspace(0,1,15)],.007,6)
        setting(4.538,.132 if main else .082,.11,p.ruby if i==3 else (p.blueStone if main else p.pearl))
        setting(4.749,.074 if main else .052,.009,p.blueStone if main else p.black)
        if main:
            g.box(p.black,(4.227,0,.059),(.161,.038,.011))
            g.box(p.ivory,(4.227,0,.075),(.091,.013,.009))
        g.M=rot(TAU*(i+.5)/12)
        g.disk(p.black,.081,.048,.076,.004,18,.005,pos(4.478,0,0))
        g.disk(p.tin,.058,.068,.09,.001,24,.011,pos(4.478,0,0))
        g.box(p.black,(4.478,0,.091),(.11,.018,.003))
    g.build('Calendar on the case')
    take('bezel')

def petals(dim,samples,count,tag):
    # Four high-detail real instruments, staggered hinges and lighting.
    take=booth(dim,samples,5.,tag)
    p=lacquer(palette());lamps(1.33,True)
    cells=[Garden(p,rad=0,near=1,offset=(sx,sy)) for sy in [1.25,-1.25] for sx in [-1.25,1.25]]
    # Rotate the actual two crowns at assembly time. Bases stay interlocked.
    for k,cell in enumerate(cells):
        phase=.073+TAU*k/4.+.245*k
        twist=phase-cell.phase[0]
        cell.phase[:]=phase
        for l,hubs,rings in cell.layers:
            for _,_,_,axis,_ in rings:axis+=twist
    for i in range(count):
        stage.S.frame_set(i)
        for flower in cells:flower.move(np.array([i/(count-1)]),np.array([0.]))
        take('pose_%03d'%i)
def planets(dim,samples,tag):
    take=booth(dim,samples,5.,tag)
    p=lacquer(palette());lamps(1.15,True)
    p.aqua=metal('Lacuna','42E6DF',.42,.17,.64,'16476C',.001,13,('44FDC8',.46))
    p.blueGem=metal('Lapis','5291FF',.31,.22,.55,'F8FDFF',.00042,13,('929CFF',.38))
    p.ivory=metal('Sunstone','DDA035',.31,.17,.61,'FFE871',.00057,22,('E9B338',.31))
    g=Geo()
    for i,mat in enumerate((p.blueGem,p.aqua,p.ruby,p.ivory)):
        g.M=pos(1.25 if i%2 else -1.25,1.25 if i<2 else -1.25,0)
        g.ball(mat,(0,0,0),.818,96,48)
        m=rot(-.653)@rot(-1.4,'Y')
        g.disk(p.gold,.88,-.029,.029,.807,112,.007,m)
        g.hoop(p.brass,.858,.021,.015,104,7,m)
        for j in range(56):
            g.ball(p.gold,polar(TAU*j/56,.889,0),.021,9,6,m)
        g.disk(p.gold,.128,.79,.824,.078,48,.004,m@rot(pi/2,'X'))
    g.build('Worlds with a scar')
    take('planets')
def main(a):
    if a.part in ('dial','all'):dial(a.plate,a.samples,a.tag)
    if a.part in ('planets','all'):planets(a.tile,a.samples,a.tag)
    if a.part in ('roses','all'):petals(a.tile,a.samples,a.steps,a.tag)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('part',choices=['all','dial','planets','roses'])
    ap.add_argument('--plate',type=int,default=2304)
    ap.add_argument('--tile',type=int,default=560)
    ap.add_argument('--samples',type=int,default=64)
    ap.add_argument('--steps',type=int,default=33)
    ap.add_argument('--tag',default='musicbox')
    main(ap.parse_args(sys.argv[sys.argv.index('--')+1:]))
