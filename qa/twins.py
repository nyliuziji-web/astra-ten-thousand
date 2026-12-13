"""Measure the two inherited rubies across the change of scale at frame 1056."""
import sys,os,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import stage
from stage import *
from mathutils import Euler
from bpy_extras.object_utils import world_to_camera_view
from cut import frames
import worlds.fission as shootB
# The inherited chamber carries its bead .184 above the instance origin.
def trace(k,fs):
    sc=start(3840,4,0,6)
    anim=shootB.build(k)
    data=[]
    for f in fs:
        sc.frame_set(f)
        anim(f/24.,f/frames(k))
        B.context.view_layer.update()
        if k=='B03':
            me=B.data.objects['Inherited detail'].data
            beads=[]
            for i in [0,8]:
                rot=me.attributes['rot'].data[i].vector
                scl=me.attributes['scl'].data[i].vector
                beads.append(me.vertices[i].co+Euler(rot,'XYZ').to_matrix()@V((0.,0.,scl.z*.184)))
        else:
            beads=[a.matrix_world.translation.copy() for a in B.data.objects if a.name.startswith('An inherited point')]
        def project(v):
            p=world_to_camera_view(sc,sc.camera,v);return [3840.*p.x,1600.*(1.-p.y)]
        data.append(sorted([project(v) for v in beads]))
    return np.array(data)
def evalcut(end,start):
    d=(start[0]-end[-1])-.5*((start[1]-start[0])+(end[-1]-end[-2]))
    return np.round(np.linalg.norm(d,axis=-1),3).tolist()
a=trace('B01',range(140,144));idx=list(range(20))+list(range(102,145));b=trace('B02',idx)
c=trace('B03',range(24))
print('before first split',np.round(a[-2:],2),np.round(b[:2,0],2))
p=evalcut(a,b[:2,:1]);print('first splice',p)
for i in [-4,-3,-2,-1]:print('B02',145+i,np.round(b[i].ravel(),2))
for i in range(6):print('B03',i,np.round(c[i].ravel(),2))
o=evalcut(b[:-1],c)
print('DISPLACEMENT ERROR',o)
path=CACHE/('twins'+('After' if hasattr(shootB,'match_in') else 'Before')+'.json')
path.write_text(json.dumps({'idx':idx,'a':a.tolist(),'b':b.tolist(),'c':c.tolist(),'first':p,'second':o},indent=2),encoding='utf8')
