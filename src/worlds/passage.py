"""A moving vault of telescoping rods. Retract the heads near the red seed.
At the edge of the aisle the mechanism gradually resumes the choreography
of the letter. The thin supporting wires and the moving plates share the
same displacement, with wire cross sections kept round.
"""
from stage import np,V,place,smoother,path

def run_in(points,u):
    # Only for the negative half-shutter on the first exposure.
    if u>=0.:return path(points,u)
    return V(points[0])+(V(points[1])-V(points[0]))*(.5*(len(points)-1)*u)

class Passage:
    def __init__(self,letter):
        self.wire=letter.root
        self.wire['swept']=True
        me=self.wire.data
        self.xyz=xyz=np.empty((len(me.vertices),3),'f')
        me.vertices.foreach_get('co',xyz.ravel())
        self.rest=xyz.reshape(-1,4,3).mean(axis=1)
        self.reset=True
    def approach(self,t,core,eye):
        level=1.-smoother(6.01,7.26,t)
        if level==0.:
            if not self.reset:place(self.wire.data,self.xyz)
            self.reset=True
            return
        x,y,z=core
        dx,dz=eye.x-x,eye.z-z
        rail=9.+dx*dx+dz*dz
        def offset(pos):
            # Distance to the rod axis. The shift is axial, so a plate can
            # glide away without swinging across its neighbour's track.
            # Oblique viewing lengthens the opening slightly on the near
            # side. The 3-unit damping length also keeps it smooth when the
            # camera crosses the plane of the seed.
            i,j=pos[:,0]-x,pos[:,2]-z
            f=np.clip((i*dx+j*dz)/rail,0.,1.)
            r=np.hypot(i-f*dx,j-f*dz)
            u=np.clip((2.54-r)/(2.54-.47),0.,1.)
            shoulder=(u*u*u)*(u*(u*6.-15.)+10.)
            h=(y+.54)-pos[:,1]
            return (.5*level)*shoulder*(h+np.hypot(h,.75))
        cord=self.xyz.copy()
        cord[:,1]+=np.repeat(offset(self.rest),4)
        place(self.wire.data,cord)
        self.reset=False
        return offset
