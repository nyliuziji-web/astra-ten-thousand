"""In camera space, keep the same red sphere and the 12 large tick marks.
This compares evaluated 3D assets, not raster centroids or composited frames.
"""
from pathlib import Path
import sys,os,json,math
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import stage
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
from cut import frames,FPS
from locations import CACHE
from worlds import fission

def trace(k,take):
    sc=stage.start(3840,4,0,5)
    anim=fission.build(k)
    tip=stage.B.data.objects['The original moment' if k=='B07' else 'An inherited point']
    steps=[]
    for i in take:
        sc.frame_set(math.floor(i),subframe=i-math.floor(i))
        anim(i/FPS,i/frames(k))
        stage.B.context.view_layer.update()
        rel=sc.camera.matrix_world.inverted()@tip.matrix_world
        def point(pos):
            d=world_to_camera_view(sc,sc.camera,tip.matrix_world@V(pos))
            return [3840*d[0],1600*(1.-d[1])]
        face=stage.rot(-.43,'Y')@stage.rot(.17,'X')
        ring=[point(face@V([1.135*math.cos(t*math.pi/6),1.135*math.sin(t*math.pi/6),0])) for t in range(12)]
        radius=3840/36*sc.camera.data.lens*abs(rel.to_scale().x/rel.translation.z)
        steps.append(dict(f=i,pos=point([0.,0.,0.]),scale=radius,ring=ring,eye=list(sc.camera.location),
                       q=list(rel.to_quaternion()),normal=list(rel.to_quaternion()@face.to_quaternion()@V((0.,0.,1.))),lens=sc.camera.data.lens,
                       focus=sc.camera.data.dof.focus_distance))
    return steps
def delta(p,q):return float(np.linalg.norm(np.array(p)-q))
def atcut(a,b,step):
    k=lambda u,v:np.array(u[v])
    rx=lambda v:(k(b[0],v)-k(a[-2],v))-.5*((k(b[1],v)-k(b[0],v))+(k(a[-2],v)-k(a[-3],v)))
    rd=lambda i,j:np.asarray(a[i]['ring'])-np.roll(b[j]['ring'],step,axis=0)
    return dict(rawPx=delta(a[-2]['pos'],b[0]['pos']),errorPx=float(np.linalg.norm(rx('pos'))),
                arrivalPx=delta(a[-1]['pos'],b[0]['pos']),sizeRatio=a[-1]['scale']/b[0]['scale'],
                ringAtExitMaxPx=float(np.max(np.linalg.norm(rd(-1,0),axis=1))))
if __name__=='__main__':
    a=trace('B07',range(87,121))
    b=trace('B08',range(-33,6))
    step=0
    if '--' in sys.argv:step=int(sys.argv[sys.argv.index('--')+1])
    print('Target',b[33]['q'],b[33]['normal'],b[33]['scale'])
    for p,q in zip(a,b):
        if p['f']%3:continue
        print('FOLLOW',p['f'],np.round(p['pos'],2),round(p['scale'],2),round(p['lens'],2),np.round(p['normal'],2),
             'dot',round(np.dot(p['q'],q['q']),4))
    out=atcut(a,b[33:],step)
    print('ARRIVAL',out,flush=True)
    from worlds import variations
    now=hasattr(variations,'remnant')
    target=CACHE/('inherited' if now else 'erased')
    target.with_suffix('.json').write_text(json.dumps(dict(a=a,b=b,cut=out)),encoding='utf-8')
    if now:
        g=np.array([p['pos'] for p in a]+[p['pos'] for p in b[34:]])
        print('FAST',np.linalg.norm(np.diff(g,axis=0),axis=1).max(),'ACC',np.linalg.norm(np.diff(g,n=2,axis=0),axis=1).max())
        report={'dimensions':[3840,1600],'handover':out,'rollIndex':step,
                'left':[a[-3],a[-2]],'extrapolated':a[-1],'right':[b[33],b[34]]}
        prior=CACHE/'erased.json'
        if prior.exists():report['previous']=json.loads(prior.read_text(encoding='utf8'))['cut']
        (ROOT/'qa/inherit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
