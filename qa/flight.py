"""Read the four real wing poses in the rigid-legged scenes."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from alight import *
from mathutils.bvhtree import BVHTree
from worlds.moth import Luna
from worlds.stone import colours
from choir_score import take_offset
def old(p):
    g=Geo()
    for sign in (-1.,1.):
        for j in range(3):
            g.tube(p.hair,[(sign*.04,.171-j*.066,-.051),
                 (sign*(.147+.019*j),.23-.093*j,-.083),
                 (sign*(.104+.02*j),.17-.146*j,-.125),
                 (sign*(.154+.03*j),.223-.17*j,-.141)], [.007,.005,.003,.0007],6)
    return g.build('Before').data
def tree(v,tris):return BVHTree.FromPolygons(v.tolist(),tris.tolist(),all_triangles=True)
def run():
    sc=start(3840,4,0,7)
    p=colours();p.rim=p.soot;p.ink=p.coal
    luna=Luna(p)
    struts=[old(p),luna.held.data]
    hi=np.max(np.concatenate([abs(xyz(q)) for q in struts]),axis=0)+.001
    legs=[tree(xyz(q),cells(q).T) for q in struts]
    wings=[(q.data,cells(q.data).T) for q,*_ in luna.wings]
    def pose(k,f):
        if k=='C04':
            luna.beat(21.+(f+take_offset(k,f))/24,freq=2.1,amp=1.1)
        elif k=='C06':luna.lift(36.+f/24,V((0,0,0)))
        elif k=='C07':
            t=43.+f/24
            luna.beat(t,phase=7.87*(t-42.43)+2.03*smoother(.06,3.12,f/24),amp=.968)
        else:luna.beat(1.,.996,amp=.86,phase=1.047)
    report={}
    for k,idx in [('C04',range(168)),('C06',range(107,168)),('C07',range(216)),('poster',range(1))]:
        before=[];after=[]
        for i in idx:
            pose(k,i)
            hit=np.zeros(2,dtype='i')
            for me,faces in wings:
                v=xyz(me)
                a,b,c=(v[faces[:,p]] for p in range(3))
                lower=np.minimum(np.minimum(a,b),c)
                upper=np.maximum(np.maximum(a,b),c)
                region=faces[((lower<=hi)&(upper>=-hi)).all(axis=1)]
                if not len(region):continue
                mesh=tree(v,region)
                for j,s in enumerate(legs):hit[j]+=len(s.overlap(mesh))
            if hit[0]:before.append(i)
            if hit[1]:after.append(i)
        print(k,len(before),len(after),flush=True)
        report[k]=dict(frames=len(idx),old=before,now=after)
    (HERE/'flight.json').write_text(json.dumps(report,indent=2)+'\n','utf8')
if __name__=='__main__':run()
