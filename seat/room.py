"""Separate, empty background pass of the hall. The suspended piece can now turn.
Run with Blender. Built solely out of the movie's procedural scenery and lights.
"""
import os,sys,argparse
from pathlib import Path
import bpy, numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'src'))
from locations import CACHE
import stage
from stage import *
from worlds.abbey import lightboxes,chamber_lights,vaulted

def plate(w,samples,cpu,tag,which):
    sc=stage.start(w,samples,0,5)
    sc.render.resolution_y=round(w/2.02)
    if cpu:
        sc.cycles.device='CPU'
        sc.cycles.denoiser='OPENIMAGEDENOISE'
        sc.cycles.denoising_use_gpu=False
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.color_depth='8';sc.render.image_settings.compression=10
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    p=lightboxes();bg,lights=chamber_lights(p)
    space=CACHE/'seat';space.mkdir(parents=True,exist_ok=True)
    retract=vaulted(p)
    T=9.125;retract(T)
    for l,w0 in lights:l.data.energy=w0*.43
    bg.inputs[1].default_value=.13
    emitpower(p.candle,4.1)
    area('Green blue counterlight',(-8.,-3.,8.94),(3.,1.,.5),'55B9BB',790,6.7,2.8)
    area('The staircase',(7.23,3.,-6.48),(-2.,4.,1.2),'EB6029',512,2.5,7.6)
    area('High wall',(-1.,-9.,-2.),(4.,1.5,5.4),'FFDB95',260,5.4,1.5)
    mx,mul=mist('653522',16.,28,.67,power=.096)
    for v in which:
        eye=(0,-24.,0)
        if v==1:shoot(eye,(0,0,0),35,1.71,focus=23.4)
        if v==2:shoot(eye,(0,0,0),26,1.03,focus=19.7)
        if v==3:shoot((0,-16.1,0),(0,0,0),23,1.43,focus=14.1)
        sc.render.filepath=str(space/(tag+str(v)+'.png'))
        bpy.ops.render.render(write_still=True)
        print('ROOM',v,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('-w',type=int,default=3840);p.add_argument('-s',type=int,default=48)
    p.add_argument('--cpu',action='store_true');p.add_argument('--tag',default='hall')
    p.add_argument('--which',nargs='+',type=int,default=[1])
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    plate(a.w,a.s,a.cpu,a.tag,a.which)
