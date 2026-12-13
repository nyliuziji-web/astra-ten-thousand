"""Deforming swept tubes and flexible plates. Topology is frozen for the shot."""
from stage import *
def unit(v,axis=-1):
    return v/np.sqrt(np.maximum(1e-17,(v*v).sum(axis=axis,keepdims=True)))
class Strands:
    def __init__(self,name,m,n,nodes,k=5,par=None):
        self.n=n;self.nodes=nodes;self.k=k
        me=D.meshes.new(name)
        a=np.arange(k)*TAU/k
        self.c=np.cos(a)[None,None,:,None];self.s=np.sin(a)[None,None,:,None]
        # Only allocate positions once; the deformation updates a contiguous array.
        u=np.arange(n*(nodes-1)*k)
        u+=k*(u//((nodes-1)*k))
        v=u+1-(u%k==k-1)*k
        f=np.stack([u,v,v+k,u+k],-1).astype('i')
        me.vertices.add(n*nodes*k);me.loops.add(f.size)
        me.loops.foreach_set('vertex_index',f.ravel())
        me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype='i'))
        me.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
        me.materials.append(m);me.update()
        self.me=me;self.ob=obj(name,me,parent=par)
        self.ob['swept']=1
    def set(self,xyz,r,normal=(0.,0.,1.)):
        center=np.asarray(xyz)
        d=unit(np.gradient(center,axis=1))
        a=unit(np.cross(d,normal));b=np.cross(d,a)
        if np.ndim(r):
            r=np.broadcast_to(r,(self.n,self.nodes))[:,:,None,None]
        ring=center[:,:,None,:]+r*(a[:,:,None,:]*self.c+b[:,:,None,:]*self.s)
        place(self.me,ring)
class Film:
    def __init__(self,name,m,w,h,par=None,flip=False):
        g=Geo()
        g.grid(m,w,h,lambda i,j:(i,j,0),flip=flip)
        self.ob=g.build(name,par=par);self.me=self.ob.data
        self.ob['swept']=1
    def set(self,xyz):place(self.me,xyz)
