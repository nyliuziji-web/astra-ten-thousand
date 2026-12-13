"""A short, centred mechanical shutter for free, fast-changing silhouettes.

The camera, rigid parts, point instances and the vertices of the fine swept
meshes must agree at both ends of the shutter. The EXRs already contain the
time integral. A small marker travels with each of these negatives.
"""
from pathlib import Path
import json,os
import numpy as np
from cut import frames,FPS
from locations import framepath
# Fraction of one 24 fps period. Use true temporal sampling for the
# organic silhouettes, glass and partially specular moving surfaces.
OPEN={'A01':.235,'A02':.196,'A04':.164,'A05':.138,'B05':.246,'B06':.254,'B07':.208,'C01':.19,'C02':.16,'R05':.219,'R06':.263,'R07':.182,
      'C03':.144,'C04':.12,'C05':.113,'C06':.199,'C07':.201,'D01':.19,'D02':.155,'D03':.216}
MARK='exposure.json'

def drifting(z0,zz,hspan,dz,t):
    """A particle is reborn only between exposures, never halfway through one."""
    middle=round(t*FPS)/FPS
    age=np.mod((zz-z0)+dz*middle,hspan)
    z=z0+age+dz*(t-middle)
    d=np.minimum(age,hspan-age)
    q=np.clip((d-.5*abs(dz)/FPS)/(14.*abs(dz)/FPS+1.e-10),0.,1.)
    return z,q*q*(3.-2.*q)

def recipe(k):
    return {'shot':k,'method':'cycles','open':OPEN[k],'position':'center','rate':FPS,'volume':'continuous'}
def integrated(k,tag):
    p=framepath(k,tag)/MARK
    if not p.is_file():return False
    value=json.loads(p.read_text(encoding='utf8'))
    if k not in OPEN or value!=recipe(k):raise ValueError(f'Check shutter, {p}')
    return True

class Exposure:
    def __init__(self,scene,k,draw,tag,proof=False):
        self.s,self.k,self.draw=scene,k,draw
        self.amount=OPEN.get(k,0.)
        self.visited=[]
        self.receipt=None
        if not self.amount:return
        import bpy as B
        if not proof:
            d=framepath(k,tag);p=d/MARK
            self.receipt=d/'shutter.log'
            if not integrated(k,tag):
                if any(d.glob('?????.exr')):raise ValueError(f'Please start a fresh roll, {d}')
                tmp=p.with_suffix('.tmp')
                tmp.write_text(json.dumps(recipe(k),indent=2)+'\n',encoding='utf8')
                os.replace(tmp,p)
        for obj in scene.objects:
            if obj.get('swept'):
                # Give Cycles a deformation stack so it also samples changes
                # to the mesh itself. With no texture and a 1.0 midpoint
                # the displacement is zero.
                m=obj.modifiers.new('Flexible surface','DISPLACE')
                m.direction='Z';m.strength=1.e-8;m.mid_level=1.
                obj.cycles.use_deform_motion=True
        scene['stream_shutter']=True
        r=scene.render
        r.use_motion_blur=True
        r.motion_blur_shutter=self.amount
        if hasattr(r,'motion_blur_position'):r.motion_blur_position='CENTER'
        self.handler=self.move
        B.app.handlers.frame_change_pre.append(self.handler)
    def move(self,sc,*other):
        f=sc.frame_current+sc.frame_subframe
        try:
            self.draw(f/FPS,f/frames(self.k))
            self.visited.append(f)
        except Exception:
            self.visited.append(None)
            raise
    def set(self,n):
        self.visited.clear()
        self.s.frame_set(n)
        if not self.amount:self.draw(n/FPS,n/frames(self.k))
    def check(self,n):
        if not self.amount:return
        v=self.visited
        if not v or None in v or any(min(abs(x-y) for x in v)>5.e-5 for y in (n-self.amount/2,n,n+self.amount/2)):
            raise RuntimeError(f'Missed time sample at {self.k} {n} {v}')
        row=' '.join(map(str,('SHUTTER',self.k,n,round(min(v),6),round(max(v),6))))
        if self.receipt:
            with self.receipt.open('a',encoding='utf8') as h:h.write(row+'\n')
        print(row,flush=True)
    def close(self):
        if self.amount:
            import bpy as B
            B.app.handlers.frame_change_pre.remove(self.handler)
            self.s.render.use_motion_blur=False
            del self.s['stream_shutter']
            self.handler=None
        self.draw=None
