"""Audit camera banking in fixed inertial axes around the overflight of B05."""
import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from stage import *
from worlds import variations
def raw(t):
    u=t/4
    v=path([(1.19,2.54,2.36),(4.86,3.03,3.53),(3.9,1.26,7.89),(-.83,-2.71,8.81),(-3.83,-4.888,3.93)],u)-V((0,.684-1.923*smooth(0,1.91,t)+1.16*smooth(2.5,4.,t),0.))
    R=v.normalized()
    base=V((0.,0.,1.)).rotation_difference(R)
    eye=(-R).to_track_quat('-Z','Y')@Quaternion((0,0,1),radians(12.-27.*sin(u*2.81)))
    dx=base.inverted()@eye@V((1.,0.,0.))
    return R,base,eye,atan2(dx.y,dx.x)
def roll():
    f=list(range(96));v=[raw(i/24.) for i in f]
    phi=np.degrees(np.unwrap([p[3] for p in v]))
    d=np.diff(phi,prepend=phi[0])
    print('RAW',np.round(phi[::8],2),'peak',abs(d).max())
    if hasattr(variations,'bank'):
        change=np.array([variations.bank(i/24.) for i in f])
        print('NEW',np.round((phi+change)[::8],2),'peak',abs(np.diff(phi+change)).max())
    for i in range(16,96):
        if i%4==0 or 57<i<70:
            print('ROLL',i,'%.2f %.2f %.3f'%(phi[i],d[i],math.hypot(*v[i][0][:2])))
if __name__=='__main__':roll()
