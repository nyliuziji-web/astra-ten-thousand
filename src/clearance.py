"""Detect set intersections in a small camera frustum before committing a take."""
from pathlib import Path
import sys,collections,os
sys.path.insert(0,str(Path(__file__).resolve().parent))
from stage import *
import stage
from cut import *
key,*index=sys.argv[sys.argv.index('--')+1:]
s=start(960,4)
import importlib
world=importlib.import_module('worlds.'+dict(A='voice',B='fission',C='choir',R='rain',D='returning')[key[0]])
anim=world.build(key)
for idx in map(int,index):
    s.frame_set(idx)
    anim(idx/FPS,idx/frames(key))
    B.context.view_layer.update()
    graph=B.context.evaluated_depsgraph_get();cam=s.camera
    axis=cam.matrix_world.to_3x3()
    cen=cam.location;mm=18./cam.data.lens
    names=[];near=[]
    for x in np.linspace(-1.,1.,21):
        for z in np.linspace(-1.,1.,11):
            d=axis@V((x*mm,z*mm/2.4,-1.))
            hit,xyz,normal,i,o,mat=s.ray_cast(graph,cen,d,distance=float(os.getenv("ASTRA_TRACE",".84")))
            if hit:names.append(o.name);near.append((xyz-cen).length)
    print(idx,tuple(round(v,2) for v in cen),round(min(near+[9.]),2),collections.Counter(names).most_common(4),flush=True)
