"""Read the projected pen positions in the eight changes of body.
Run in Blender. No Eevee/Cycles rendering or external inputs.
"""
from pathlib import Path
import os,sys,math,json
import numpy as np
import bpy
from mathutils import Vector,Matrix
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'src'))
import stage
from locations import CACHE
from cut import frames,FPS
from choir_score import angle,section,take_offset,TAU
objects={'tide':'Whirlpool','birds':'A single member','wheel':'Record of the pen','lens':'Carrier'}
def matrix(o):
    q=o.rotation_quaternion if o.rotation_mode=='QUATERNION' else o.rotation_euler
    local=Matrix.LocRotScale(o.location,q,o.scale)
    return matrix(o.parent)@o.matrix_parent_inverse@local if o.parent is not None else local
def outline(name,n):
    me=bpy.data.objects[name].data
    xyz=np.empty((len(me.vertices),3),'f')
    me.vertices.foreach_get('co',xyz.ravel())
    return xyz[1:n*13*4:4,:2]
def aim(sc,name):
    p=matrix(sc.camera).inverted()@matrix(bpy.data.objects[name]).translation
    assert p.z<0 and sc.camera.data.sensor_fit=='AUTO'
    return np.asarray([1920-p.x/p.z*3840*sc.camera.data.lens/36,800+p.y/p.z*3840*sc.camera.data.lens/36])
def read(k,world,ids,start):
    sc=stage.start(3840,4,0,5)
    from worlds import choir
    draw=choir.build(k,world)
    pairs=[]
    if world=='wheel':
        np.savez(CACHE/'involutes.npz',ring=outline('150 teeth',150),planet=outline('30 teeth',30))
    for i in ids:
        sc.frame_set(i)
        draw(i/FPS,i/frames(k))
        xy=aim(sc,objects[world])
        slip=take_offset(k,i)
        pairs.append([i+start,world,int(slip),float(angle(28+(start+i+slip)/24,world)),*xy.tolist()])
    print('PEN',k,world,len(ids),flush=True)
    return pairs
def run():
    joins=[0,36,72,108,144,156,168,180,192]
    main=set(i+j for i in joins for j in [-2,-1,0,1] if 0<=i+j<192)
    data=read('C04','birds',[166,167],-168)
    for w in objects:
        wanted=sorted(f for f in main if section(f)==w)
        data.extend(read('C05',w,wanted,0))
    data.extend(read('C06','wheel',[0,1],192))
    data.sort()
    by={r[0]:r for r in data}
    output=[]
    for j in joins:
        before,after=by[j-1],by[j]
        pos=lambda t:np.array(by[t][-2:])
        actual=np.linalg.norm(pos(j)-pos(j-1))
        prior=pos(j-1)-pos(j-2);post=pos(j+1)-pos(j)
        eps=pos(j)-pos(j-1)-.5*(prior+post)
        dphase=math.remainder(after[3]-before[3],TAU)/(angle(28+j/24,'wheel')-angle(28+(j-1)/24,'wheel'))-1
        e=dict(join=j,exposure=3984+j,incoming=after[1],outgoing=before[1],jump=round(actual,2),
            extra=round(np.linalg.norm(eps),2),phaseResidual=round(dphase,3))
        output.append(e)
        print('SPLICE',e,flush=True)
    (here/'pen.json').write_text(json.dumps(dict(dimensions=[3840,1600],splices=output,pen=data),indent=2)+'\n','utf8')
if __name__=='__main__':run()
