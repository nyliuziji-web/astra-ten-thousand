"""Reunion. Four clocks seen through four different cameras."""
from stage import *
from choir_score import RAD,angle,trace
from cut import cut

def aperture(t):
    # The same gate for all eight edits. One point at twelve o'clock.
    swing=smooth(27,36,t)
    h=(4.24-.40*swing)
    dist=10.9+.64*cos(.58*t)
    return h,dist,15*dist/h,.146,1.84-5.38*swing

def headon(t,root=False):
    h,d,l,y,r=aperture(t)
    if root:
        return shoot((0.,-d,y),(0.,0,y),l,.69,roll=r)
    return shoot((0.,y-.034,d),(0.,y,0.),l,.69,roll=r)
def figure(a,s=RAD):
    return 1j*(np.exp(1j*a)+s*np.exp(-4j*a))
def xy(z,h=0.):
    return np.stack(np.broadcast_arrays(np.real(z),np.imag(z),h),axis=-1)
def rear(z,dy=0.):
    return np.stack(np.broadcast_arrays(np.real(z),dy,np.imag(z)),axis=-1)

def build(k,which=None):
    name=which or dict(C01='lens',C02='tide',C03='wheel',C04='birds',C06='wheel',C07='birds')[k]
    import importlib
    m=importlib.import_module('worlds.'+name)
    fun=m.build(k)
    start=cut[k][0]-cut['C01'][0]
    def draw(t,u):
        from choir_score import take_offset
        slip=take_offset(k,round(t*24))/24
        fun(t+start+slip,t,u)
    return draw
