"""The clock to the first free-flying body. Check the gate with mesh vertices,
not a fixed-radius circle. Coordinates are prior to lens bloom. A gate test
does not measure occlusion. Run from Blender after the flight bake.
"""
import sys,json
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent/'src'),str(here)]
import numpy as np,bpy
from mathutils import Matrix
from cut import FPS,frames
from exposure import OPEN
import stage
from worlds.choir import build
from pen import matrix
from locations import CACHE

def project(camera,world):
    p=np.asarray(matrix(camera).inverted()@world)
    return np.array([1920.,800.])+np.array([-1.,1.])*p[:2]/p[2]*(3840*camera.data.lens/36)

def shape(name):
    o=bpy.data.objects[name]
    v=np.empty((len(o.data.vertices),3),'f')
    o.data.vertices.foreach_get('co',v.ravel())
    return o,v

def edges(camera,group):
    inv=matrix(camera).inverted()
    limits=[]
    for o,v in group:
        m=np.asarray(inv@matrix(o))
        p=v@m[:3,:3].T+m[:3,3]
        assert (p[:,2]<0).all()
        uv= p[:,:2]/p[:,2,None]*(3840*camera.data.lens/36)
        u,w=uv.T
        limits.append([1920-u.max(),800+w.min(),1920+u.min(),800-w.max()])
    return np.min(limits,axis=0)

def align(k):
    sc=stage.start(3840,4,0,6)
    cam=sc.camera
    draw=build(k)
    if k=='C04':
        sc.frame_set(0);draw(0.,0.)
        m=bpy.data.objects['A clock moth']
        core=bpy.data.objects['The clock in a wing']
        return dict(body=project(cam,matrix(m).translation).round(5).tolist(),
                    front=project(cam,matrix(core).translation).round(5).tolist())
    group=[shape(n) for n in ('Record of the pen','Light between nib and dial','Last point written')]
    tip=group[0][0]
    margin=[];guide=[]
    for n in range(frames(k)):
        sc.frame_set(n)
        for dt in (-.5*OPEN[k],0.,.5*OPEN[k]):
            f=n+dt;draw(f/FPS,f/frames(k))
            margin.append([n,dt,*edges(cam,group)])
            if dt==0:guide.append(project(cam,tip.location))
    grid=np.asarray(margin)
    trajectory=np.asarray(guide)
    def spans(start,end,centres=False):
        table=grid[(grid[:,0]>=start)&(grid[:,0]<end)]
        if centres:table=table[table[:,1]==0]
        bands=table[:,2:]
        bad=sorted(set(table[np.min(bands,axis=1)<0,0].astype(int).tolist()))
        return dict(frames=[start,end-1],samples=len(table),clipped=bad,
                    minimumMargin=bands.min(axis=0).round(3).tolist(),
                    framesOfMinimum=table[bands.argmin(axis=0),0].astype(int).tolist())
    return dict(samples=len(grid),outlineVertices=[len(q[1]) for q in group],full=spans(0,168),ride=spans(87,168),
                lastTwoSeconds=spans(120,168,True),landing=trajectory[-4:].round(5).tolist())

def main():
    d=dict(units='4K px from left, top, right, bottom. Bounds before occlusion and optical effects.',
           clock=align('C03'),flight=align('C04'))
    d['joint']=round(float(np.linalg.norm(np.array(d['clock']['landing'][-1])-d['flight']['body'])),6)
    print(d,flush=True)
    archive='--' in sys.argv
    out=Path(sys.argv[sys.argv.index('--')+1]) if archive else here/'carriage.json'
    if not archive:
        assert not d['clock']['ride']['clipped']
        assert d['joint']<.01
    out.write_text(json.dumps(d,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':main()
