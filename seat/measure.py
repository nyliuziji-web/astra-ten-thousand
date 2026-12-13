"""Read the actual 8,310 animated instances and drawn wires on the sound stage.
Blender in background mode. There is no screenshot or video texture here.
"""
import sys,os,json
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'src'))
import stage,bpy
from worlds.voice import build
from cut import frames,FPS
from locations import CACHE
dir0=CACHE/'seat';dir0.mkdir(parents=True,exist_ok=True)
def readmesh(name,attr='co'):
    me=bpy.data.objects[name].data
    xyz=np.empty((len(me.vertices),3),dtype=np.float32)
    if attr=='co':me.vertices.foreach_get('co',xyz.ravel())
    else:me.attributes[attr].data.foreach_get('vector',xyz.ravel())
    return xyz
def measure():
    sc=stage.start(960,4)
    k='A05';frame=75
    paint=build(k)
    sc.frame_set(frame);paint(frame/FPS,frame/frames(k))
    name='A word in seven voices'
    papers=np.hstack([readmesh(name,a) for a in ['co','rot','scl']])
    assert papers.shape==(8310,9)
    latent=next(c.cell_contents for c in paint.__closure__ if type(c.cell_contents).__name__=='Letter')
    data=np.hstack([papers,*(np.asarray(x).reshape(-1,1) for x in [latent.strand,latent.distance,latent.v,latent.loose])])
    wires=readmesh('Wiring').reshape(190,24,4,3).mean(axis=2)
    core=bpy.data.objects['An ember in the eye']
    ruby=np.array([*core.location,*core.rotation_euler,*core.scale],dtype='f')
    weights=[np.sum(latent.strand==i).item() for i in range(7)]
    np.savez_compressed(dir0/'layout.npz',plates=np.float32(data),wires=wires,ruby=ruby,rods=latent.ids)
    print('LAYOUT',data.shape,'STRANDS',weights,'WIRES',wires.shape,'RUBY',ruby,'RODS',len(latent.ids))
    print('RANGE',data.min(axis=0),data.max(axis=0))
if __name__=='__main__':measure()
