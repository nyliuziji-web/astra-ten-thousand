"""Check the animated tooth profiles taken from Blender by qa/pen.py.
Independent audit only. Requires numpy and shapely 2 on the desktop.
"""
import math,os,json
from pathlib import Path
import numpy as np
from shapely import Polygon
ROOT=Path(__file__).resolve().parent.parent
def read():
    with np.load(Path(os.getenv('ASTRA_CACHE',ROOT/'cache'))/'involutes.npz') as f:
        return tuple(f[k][:,0].astype('d')+1j*f[k][:,1] for k in ('ring','planet'))
def poly(z):
    g=Polygon(np.c_[z.real,z.imag])
    assert g.is_valid
    return g
def repetition(v,teeth):
    # Worst deviation of an actual tooth from copies of the first. Twice
    # that error bounds the mismatch after any whole-pitch rotation.
    base=v[:13]*np.exp(2j*np.pi*np.arange(teeth)[:,None]/teeth)
    return 2*float(np.max(abs(v-base.ravel())))
def run(n=360):
    fixed,rotor=read()
    ring=poly(fixed)
    pitch=math.tau/150
    drifts=repetition(fixed,150)+repetition(rotor,30)
    gap=[]
    for a in np.linspace(0.,pitch,n+1):
        z=rotor*np.exp(1j*(math.pi/2-4*a))+1j*np.exp(1j*a)
        inner=poly(z)
        gap.append(inner.distance(ring.exterior) if ring.contains(inner) else -1.)
    # A vertex of the moving polygon travels at most (1+4r) per radian,
    # so neither can an interior point of any moving straight segment
    # travel further. Include the small float mismatch between teeth.
    error=(1+4*max(abs(rotor)))*pitch/(2*n)+drifts
    report=dict(angularSamples=n+1,driverPitchDegrees=360/150,
        ringVertices=len(fixed),planetVertices=len(rotor),minimumSampledGap=min(gap),
        maximumSampledGap=max(gap),worstToothRepetitionError=drifts,
        lowerBoundIdealDrive=min(gap)-error)
    print(report)
    assert report['lowerBoundIdealDrive']>0
    (ROOT/'qa'/'mesh_fit.json').write_text(json.dumps(report,indent=2)+'\n','utf8')
if __name__=='__main__':run()
