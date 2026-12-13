"""An additional photographic plate of the same cast, lit for the cover."""
from pathlib import Path
import os,sys,argparse
sys.path.insert(0,str(Path(__file__).resolve().parent))
import stage
from stage import *
from worlds.garden import Garden,lacquer
from worlds.abbey import seed,lightboxes
from worlds.moth import Luna
from worlds.miniature import Weather
from worlds.planetary import sprocket
from worlds.stone import colours
from worlds.rain import Pearl

def orbit(p,clock,ctr,style):
    # Engraving the escapement around the flying subject.
    z=1.556
    hoop=parent('a circumference',at=ctr)
    hoop.rotation_euler=(1.43,.07,-.101)
    g=Geo()
    leaf=metal('Gilding','C19357',.92,.267,.251,'44190D',.00043,85.,('F5A245',.026))
    edge=metal('Old bleached metal','B4895E',.85,.262,.46,'543422',.00046,71.,('EE9841',.067))
    shade=metal('Bronze copper','5E735E',.793,.363,.31,'142522',.00051,61.)
    g.hoop(leaf,.893,0.,.0045,240,8)
    g.hoop(shade,.855,.007,.0069,240,8)
    g.hoop(edge,.866,.006,.001,240,5)
    g.hoop(leaf,.911,-.001,.001,240,6)
    g.hoop(leaf,.64,.013,.0016,200,6)
    g.hoop(shade,.65,.009,.0034,200,6)
    # The same fivefold figure as the four clocks, repeated in two scales.
    for j in range(3):
        u=np.linspace(0,TAU,600)
        z=(.482+.006*j)*1j*(np.exp(1j*u)+.716*np.exp(-4j*u))
        g.tube(edge if j==1 else shade,[(v.real,v.imag,.014+j*.006) for v in z],.0013 if j else .0047,5)
    for i in range(300):
        a=i*TAU/300
        g.box(leaf if i%5 else edge,(.876,.0,.0),(.008 if i%5 else (.064 if i%15==0 else .027),.0023,.0021),rot(a))
        if i%15==0:
            g.ball(p.tin,polar(a,.806),.0098,12,7)
            g.hoop(leaf,.022,.0,.003,24,6,pos(polar(a,.806)))
    for i in range(20):
        a=i*TAU/20+pi/2
        if i%4!=0:
            g.hoop(shade,.053,.016,.006,42,6,pos(polar(a,.704)))
            g.ball(leaf,polar(a,.704,.007),.017,16,8)
            g.ball(p.blue,polar(a,.704),.034,16,10)
    g.build('One orbit',par=hoop)
    wheel=sprocket(clock,.337,36,.07)
    if style in (1,2,4):
        for j in range(5):
            d=wheel.build('Satellite',par=hoop)
            d.location=polar(TAU*j/5+.67,1.234,.077)
            d.rotation_euler.z=-j*.57
    return hoop
def silk(p,mat,side,count,rng):
    # Moving copper wires from the original string, gathered into two bundles.
    g=Geo();x=np.linspace(0.,1.,87)
    for i in range(count):
        a=TAU*(i+.16)/count+side*.37
        s=rng.uniform(.0011,.0047)
        xx=side*(.082+x*2.276+.051*sin(a))
        v=.441+.271*np.sin(x*4.11+a)+.33*x+.349*x*np.cos(6*x-a)
        zz=.634+.464*np.sin(x*3.61-.571)+x*.313*np.sin(a-5*x)+.096*x*np.sin(a+7.44*x)
        pts=np.stack([xx,v,zz],-1)
        g.tube(mat if i%6 else p.brass,pts,s,6)
        for _ in range(2):
            sel=rng.integers(1,87)
            g.ball(p.dew,pts[sel],rng.uniform(.006,.024),14,9)
    g.build('Singing silk')
def photograph(s,variant,vertical=False):
    rng=np.random.default_rng(321)
    p=lacquer(lightboxes());clock=colours();clock.rim=clock.soot
    p.line=clock.line
    if variant==0:world=sky('051825','334147','050E15',.189,.039)
    elif variant<3:world=sky('021320','427D8A','081B21',.32,.093)
    else:
        bg,mp=skydome(ROOT/'assets'/'plumes.exr',.062 if variant<5 else .035,az=-1.693 if variant!=5 else 1.453)
        mp.inputs['Rotation'].default_value.x=.293 if variant<5 else .466
        if variant>=6:
            bg.inputs[1].default_value=[.106,.075,.134,.115,.071][variant-6]
            mp.inputs['Rotation'].default_value=(.486 if variant!=7 else .431,-.179,[1.453,-1.867,.711,-2.583,2.853][variant-6])
    # The bearing is turned toward the light so a bead inside the drop can be read.
    root=parent('Left behind')
    root.rotation_euler=(.3,.08,.73)
    prior=set(B.context.scene.objects)
    g=Garden(p,0,2)
    for ob in B.context.scene.objects:
        if ob not in prior:ob.parent=root
    g.move(np.array([.744 if variant!=2 else .517]),np.array([.258]))
    silk(p,p.hair,-1,36 if variant else 21,rng)
    silk(p,p.hair,1,27,rng)
    ring=orbit(p,clock,(0.,.66,1.584),variant)
    # Hero is airborne here. Reflect the same glint in the body and the water.
    luna=Luna(p)
    luna.root.rotation_euler=(1.51,.077,.18+pi)
    luna.root.scale=(.644,)*3
    luna.root.location=(.0,-.048,1.699)
    luna.beat(1.,.994,amp=.825,phase=(1.34,1.01,4.96)[variant%3])
    luna.front.scale=(.142,)*3
    luna.front.rotation_euler=(.197,.122,-.619)
    # A lens full of very small functioning receivers.
    liquid=water("A drop of saturated air","EBFCFF",rough=.0031)
    dew=ball('The rain remembered',liquid,(.034,-.126,1.023),1.,120,84)
    r=.237
    dew.scale=(r*1.05,r,r*1.09)
    small=Weather(p,dew)
    small.fly(7.56,.012)
    if variant:
        small.axis.rotation_euler=(.574,.114,-.36)
        small.plates.location.z=-.303
        small.plates.scale=(.109,)*3
        small.lt.data.energy=.091
        small.edge.data.energy=.098
        luna.front.rotation_mode='QUATERNION'
        luna.front.rotation_quaternion=(luna.root.rotation_euler.to_quaternion().inverted()@
                 Euler((.011,-.179,.434)).to_quaternion())
        luna.front.location.z=-.067
        luna.root.location.x=-.02
        luna.root.location.z=1.667
        luna.root.scale=(.609,)*3
        if variant>=6:
            luna.root.rotation_euler.z=pi-.057
            luna.front.rotation_quaternion=(luna.root.rotation_euler.to_quaternion().inverted()@
                   Euler((.11,-.114,-.184)).to_quaternion())
            luna.beat(1.,.996,amp=.86,phase=1.047)
            ring.location.z=1.578
            ring.scale=(.951,)*3
    # Smaller satellites climb from the cup of the instrument.
    for i in range(92):
        z=rng.uniform(.577,1.44)
        k=(z-.58)/.861
        rad=(.213+.386*rng.random())*(1-.254*k)
        v=polar(rng.random()*TAU,rad,z)
        if v.y<-.173 and abs(v.x)<.251:continue
        size=.0027+.034*(rng.random()**4)
        ball('Spindrift',liquid,v,(size,size,size*(1+.53*rng.random())),18,12)
    emitpower(p.ruby,1.07 if variant else 2.1)
    emitpower(p.sun,1.41)
    area('Vertical reflection',(-2.716,-2.1,2.781),(0.,0.,1.),'FFC685',81.,.48,2.93)
    area('Strip',(-1.41,.34,2.13),(0,0,1.39),'ECF3FF',133.,1.21,.073)
    area('Peach',(1.87,2.16,2.53),(0,0,1.2),'FFBB64',227.,1.178,1.747)
    area('The house beyond',(1.28,-.813,2.719),(0,.01,1.269),'6BDEE9',56.,1.313,.89)
    spot=point((.023,-.17,1.727),'FF2711',1.316,.133)
    point((-.087,-.034,.67),'FFA348',1.4,.13)
    point((-.196,.571,1.43),'156782',3.3,.366)
    # A narrow night sky interspersed with minute copper particles.
    g=Geo();g.ball(p.candle,(0,0,0),1,8,6)
    N=1391
    cluster=Instances('Descending motes',g,N)
    xyz=rng.normal((0.,1.22,1.34),(.899,1.09,.733),(N,3))
    xyz[:,1]=np.maximum(xyz[:,1],-.811)
    rad=rng.lognormal(-6.133,.793,N).clip(.00031,.024)
    rad*=.19+.826*bend((xyz[:,0]+1.553)/.957)
    if variant:
        rad*=.619
        rad*=.311+.689*bend((1.01-xyz[:,2]+1.28)/.72) if vertical else 1.
        emitpower(p.candle,2.374)
        point((.97,.4,.08),'127993',14.,.38)
        point((-.63,-1.44,.36),'99E6F2',2.71,.31)
        smallbox=area('Rain rim',(-.48,-.16,1.471),(0.,0.,1.021),'C9ECFF',.616,.036,.337)
        smallbox.visible_camera=False
    cluster.set(xyz,scl=rad)
    if variant>=6:
        stars=Geo()
        stars.ball(p.drops,(0,0,0),1,6,4)
        M=3613
        galaxy=Instances('A far shell',stars,M)
        pos=rng.normal((-2.22,5.6,1.45),(3.1,1.2,2.3),(M,3))
        sizes=rng.lognormal(-6.821,.831,M).clip(.00018,.0062)
        if not vertical:
            sizes*=.17+.683*bend((pos[:,0]+2.5)/2.17)
        else:sizes*=.17+.71*bend((3.31-pos[:,2])/1.87)
        galaxy.set(pos,scl=sizes)
    # The two gates place the same cast differently and use different lenses.
    if not vertical:
        shoot((0,-5.81,2.257),(0.,0.,1.27),55.8,1.67,(0.,-.077,1.383),roll=-4.36)
        s.camera.data.shift_x=-.216
        if variant:
            s.camera.data.shift_y=.049 if variant>=6 else .031
            s.camera.data.lens=54.311
            s.camera.data.dof.aperture_fstop=.96
    else:
        shoot((.34,-5.24,2.189),(-.028,.0,1.279),54.4,2.1,(0.,-.071,1.296),roll=2.3,shift=.137 if variant>=6 else .122)
    s.camera.data.dof.aperture_ratio=1.09
    return luna
def make(a):
    d=CACHE/'portrait'
    d.mkdir(exist_ok=True,parents=True)
    for orientation in a.views:
        for v in a.variants:
            s=stage.start(a.w,a.s,0,9)
            if a.s>72:
                s.cycles.adaptive_threshold=.016
                s.cycles.adaptive_min_samples=48
            s.render.resolution_x=a.w if orientation=='wide' else round(a.w*2/3)
            s.render.resolution_y=round(a.w*9/16) if orientation=='wide' else a.w
            if a.jpg:
                s.render.image_settings.file_format='JPEG'
                s.render.image_settings.quality=98
                s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
            s.frame_set(0)
            photograph(s,v,orientation=='tall')
            f=d/(a.tag+'_'+orientation+str(v)+('.jpg' if a.jpg else '.exr'))
            s.render.filepath=str(f)
            B.ops.render.render(write_still=True)
            print('PLATE',f,flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--views',nargs='+',default=['wide','tall'])
    ap.add_argument('-v','--variants',type=int,nargs='+',default=[0])
    ap.add_argument('-w',type=int,default=1112)
    ap.add_argument('-s',type=int,default=9)
    ap.add_argument('--tag',default='iron')
    ap.add_argument('--jpg',action='store_true')
    make(ap.parse_args(sys.argv[sys.argv.index('--')+1:]))
