"""A rotating pupil above the garden. All measurements in world-space Blender units.
The optic and its two ruby meridians turn about one pivot. Enclose the
entire assembly in a sphere and test the two large armillary wheels,
the blades, water and the returning moth against this sphere. If the
bound is insufficient, inspect the actual geometry. Sample at the takes,
not an assertion about infinitesimal time or the whole model.
"""
from pathlib import Path
import sys,json
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from resonance import *
from alight import radial_bound
from stage import B
def length(v):
    return np.sqrt((v*v).sum(-1))
def inner(v,f):
    return max(0.,radial_bound(v,f.T)+1.)
def study(path,fast=False):
    s=stage.start(3840,4,0,6)
    r=Relic(lacquer(lightboxes()))
    shells=[(u[0],*data(u[0].src)) for l,h,layer in r.flower.layers for u in layer]
    root_r=[float(length(v).max()) for _,v,f in shells]
    ruby_r=float(length(data(r.ember)[0]).max())
    needle=data(r.meridian)
    pupil,facets=data(r.spyglass)
    shell_r=float(length(needle[0]).max())
    pupil_r=float(length(pupil*r.spyglass.scale.x).max())
    clearance=inner(*needle)-pupil_r
    eye=r.needle
    limits=dict(housing=shell_r,glass=pupil_r,pupilToRing=clearance)
    wheels=[(m,inner(*data(m))) for m in [r.wheel,r.wheel2]]
    offsets=[z-(m.location-eye.location).length-shell_r for m,z in wheels]
    limits['armillary']=offsets
    moth=[r.luna.body,r.luna.front,*[j[0] for j in r.luna.wings],r.luna.limbs.ob,r.crown,*r.luna.foot]
    moth.extend(B.data.objects[key] for key in ('End stone','Axle of the traveller','Seat of the axle'))
    moth=[(m,*data(m)) for m in moth]
    hits={};audit={};counts=0
    spots=r.shoal.me
    crowd=np.empty((len(spots.vertices),3),'f')
    wing_r=max(float(length(data(u.src)[0]).max()) for u in [r.shoal,*r.sw])
    cscale=np.empty_like(crowd)
    film=[];grip=[];balance=[]
    def check(k,d):
        val=[round(float(d)-shell_r,6),shot,n,dt]
        if val[0]<audit.get(k,[float('inf')])[0]:audit[k]=val
        if val[0]<0:hits.setdefault(k,[]).append([shot,n,dt,val[0]])
    for j,shot in enumerate(['D01','D02','D03']):
        for n in range(0,168,2 if fast else 1):
            for dt in ([0.] if fast else [-.5*OPEN[shot],0.,.5*OPEN[shot]]):
                t=7*j+(n+dt)/24;r.draw(t)
                for ix,(hoop,near) in enumerate(wheels):
                    offsets[ix]=min(offsets[ix],near-(hoop.location-eye.location).length-shell_r)
                counts+=1
                c=np.asarray(mat(eye).translation,'f')
                spots.vertices.foreach_get('co',crowd.ravel())
                spots.attributes['scl'].data.foreach_get('vector',cscale.ravel())
                tiny=length(crowd-np.array(eye.location,'f'))-wing_r*cscale.max(axis=1)
                check('colony',float(tiny.min()))
                if shot=='D02' and n<=33:
                    camera_reprise(t,r)
                    view=mat(s.camera).inverted()
                    def project(a,m):
                        q=moved(a,view@mat(m))
                        return 800.+q[:,1]/q[:,2]*(3840*s.camera.data.lens/36.)
                    top=1600.
                    for m,v,f in moth:
                        if m in [r.luna.body,r.luna.limbs.ob,*[wing[0] for wing in r.luna.wings]]:
                            m.data.vertices.foreach_get('co',v.ravel())
                        top=min(top,float(project(v,m).min()))
                    low=float(project(needle[0],r.meridian).max())
                    balance.append([n,dt,round(top-low,3),round(top,3),round(low,3)])
                if shot=='D02' and 94<=n<=132:
                    camera_reprise(t,r)
                    gate=mat(s.camera).inverted()@mat(r.meridian)
                    co=moved(needle[0],gate)
                    y=800.+co[:,1]/co[:,2]*(3840*s.camera.data.lens/36.)
                    film.append([n,dt,round(float(y.min()),3),round(float(y.max()),3)])
                check('rain',np.linalg.norm(np.asarray(mat(r.dew).translation,'f')-c)-max(r.dew.scale))
                check('pearl',np.linalg.norm(np.asarray(mat(r.ember).translation,'f')-c)-ruby_r*max(r.ember.scale))
                for index,(g,v,f) in enumerate(shells):
                    for i,m in enumerate(poses(g)):
                        p=np.asarray(m.translation,'f')
                        # Bounding radius of each blade about its root.
                        radius=root_r[index]
                        low=np.linalg.norm(c-p)-radius
                        if index==1 and i==3 and t>=10.373:
                            local=moved(v,mat(r.dew).inverted()@m)
                            patch=length(local)
                            grip.append([shot,n,dt,round(float(patch.min()),5),round(float(patch.max()),5)])
                        if low<.48:
                            q=moved(v,m)-c
                            low=inner(q,f)
                        check('blade'+str(index),low)
                for m,v,f in moth:
                    if m in [r.luna.body,r.luna.limbs.ob,*[wing[0] for wing in r.luna.wings]]:
                        m.data.vertices.foreach_get('co',v.ravel())
                    a=mat(m)
                    low=np.linalg.norm(np.asarray(a.translation,'f')-c)-max(a.to_scale())*float(length(v).max())
                    if low<.47:low=inner(moved(v,a)-c,f)
                    check('moth',low)
        print(shot,counts,limits,audit,flush=True)
    diag=dict(count=counts,optical=limits,clearance=audit,overlapOfBounds=hits)
    diag['landing']=dict(positions=len(balance),lowestMargin=min(balance,key=lambda v:v[2]),atPrint=min(balance,key=lambda v:abs(v[0]+v[1]-27.)))
    print('BALANCE',diag['landing'],flush=True)
    diag['gate']=dict(positions=len(film),top=min(film,key=lambda v:v[2]),bottom=max(film,key=lambda v:v[3]))
    diag['wetContact']=dict(samples=len(grip),lowest=min(grip,key=lambda v:v[3]),highest=max(grip,key=lambda v:v[3]),
            lost=sum(1 for v in grip if v[3]>=1 or v[4]<=1))
    print('RIM',diag['gate'],diag['wetContact'],flush=True)
    path.write_text(json.dumps(diag,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    study(here/'meridian.json','--fast' in args)
