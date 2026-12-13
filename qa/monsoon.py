"""A causal and geometric receipt for the actual rain field.

The rain clock is on a different origin from the film clock. Test each
arrival in the cut from R05 to R07 and each centre exposure through R08.
Only the timed (foreground) drops are paired with flowers. Peripheral
spray is made of a second set of lights and carries no observations.
"""
import os,sys,json
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
import stage
from stage import B
from cut import cut,frames,FPS
from worlds.rain import build
from rain_clock import Basin,model

def vector(mesh,name='co'):
    xyz=np.empty((len(mesh.vertices),3),'f')
    if name=='co':mesh.vertices.foreach_get('co',xyz.ravel())
    else:mesh.attributes[name].data.foreach_get('vector',xyz.ravel())
    assert np.isfinite(xyz).all()
    return xyz

def survey(key,deep=False):
    stage.start(3840,4,0,6)
    draw=build(key)
    field=draw.field
    count=field.n
    obs=Basin(field.x,field.y)
    offset=cut['R01'][0]-62
    start=cut[key][0]-offset
    photo=frames(key)
    def expose(t):draw(t,t*FPS/photo)
    def gauge():
        # Read the angle of the copper piston, then read the tilt of
        # the first outer leaf independently. Both come from the point
        # geometry sent to the instancers. Check order against floor XY.
        opening=np.empty(count);top=np.empty(count);tilt=np.empty(count)
        for ids,hub,rings in field.layers:
            p=vector(hub.me)
            assert np.max(abs(p[:,:2]-field.xy[ids]))<4.e-6
            opening[ids]=(vector(hub.me,'rot')[:,2]-field.phase[ids])/.19
            top[ids]=p[:,2]+.226
            outside,inside,indices,azimuths,rad=rings[0]
            assert not inside and np.array_equal(indices[::8],ids)
            tilt[ids]=vector(outside.me,'rot')[::8,1]
        return opening,top,tilt
    clock=obs.rain
    outgoing=obs.forecasts[:,:clock.shape[1]]
    hit=(clock>=start)&(clock<start+photo/FPS)
    cells,events=np.nonzero(hit)
    delta=outgoing[hit]-clock[hit]
    # Move each future arrival in a second copy, starting with the one
    # being tested. Every deliberate perturbation must leave the old
    # predictions up to and including that event unchanged.
    prefixes=0
    for j in np.unique(events):
        alternate=clock.copy()
        alternate[:,j:]+=.412+.013*(np.arange(clock.shape[1]-j))
        altered=model(alternate)[0]
        assert np.array_equal(altered[:,:j+1],obs.forecasts[:,:j+1])
        prefixes+=1
    # Each prediction is made 0.84 s before its expected strike. A fully
    # open aperture starts at 0.64 s and ends at 1.072 s after waking.
    if len(delta):
        assert events.min()>=3 and np.min(.84-delta)>=.64 and np.max(.84-delta)<=1.072
    actors=B.data.objects
    beads=actors['Drops'].data
    count_geometric=len(cells) if deep else min(87,len(cells))
    chosen=np.linspace(0,max(0,len(cells)-1),count_geometric,dtype=int)
    if len(cells):chosen=np.unique(np.r_[chosen,np.argmin(delta),np.argmax(delta),np.argmax(clock[hit])])
    error=[]
    for sample in chosen:
        j,e=int(cells[sample]),int(events[sample])
        when=clock[j,e]
        expose(when-start-1.e-5)
        opening,surface,tilt=gauge()
        point=vector(beads)[j];size=vector(beads,'scl')[j]
        assert np.all(size>.01) and opening[j]>.99995
        lateral=np.linalg.norm(point[:2]-field.xy[j])
        gap=point[2]-1.52*size[2]-surface[j]
        error.append([round(float(when+offset),6),j,round(float(lateral),8),round(float(gap),8)])
    row=dict(cells=count,frames=photo,tests=prefixes,hits=int(len(cells)),probed=len(error))
    if error:
        row.update(meanError=round(float(abs(delta).mean()),7),lastImpact=round(float(clock[hit].max()+offset),7),
                 p95=round(float(np.percentile(abs(delta),95)),7),
                 worstLateral=max(error,key=lambda x:x[2]),worstGap=max(error,key=lambda x:abs(x[3])))
        assert row['worstLateral'][2]<1.e-5 and abs(row['worstGap'][3])<.0001,row
    mesh=['Drops']
    if key!='R08':mesh+=['Virga','Scattering','The foot of the drop','Flung water']
    seen={k:-1 for k in mesh}
    # A zero instance scale makes a singular transform in Cycles. Read
    # each generator's actual non-rendering floor in the same precision
    # as its point attribute. Count any value larger than the floor.
    floor={k:np.float32(1.e-5 if k=='Drops' else 1.e-6) for k in mesh}
    chamber=[];extent=0.;slip=0.;after=0;age=0
    for n in range(photo):
        t=n/FPS;expose(t)
        opening,top,tilt=gauge()
        expected,press,_,_,_,_=obs.response(t+start)
        # The very last note holds one heart open for the closing zoom.
        if key=='R08':expected[0]=opening[0]
        extent=max(extent,float(abs(expected-opening).max()))
        want=(-1.28+1.39*(1-(1-np.clip(expected,0.,1.))**1.53)-.16*press+
              .018*np.sin(field.phase*4.)*expected)
        slip=max(slip,float(abs(want-tilt).max()))
        live={k:int(np.count_nonzero(vector(actors[k].data,'scl')[:,0]>floor[k])) for k in mesh}
        for k,v in live.items():
            if v:seen[k]=n
        if key in ('R07','R08') and t+start>=110.:
            assert not any(live.values()),(n,live)
            # Count the autonomous flowers, including those out of the
            # picture. Remove the single soloist during the last shot.
            v=opening[(1 if key=='R08' else 0):]
            chamber.append(int(np.sum(v>.95)))
            after+=int(np.sum((v>.95)&(prev<=.95))) if age else 0
            age+=1;prev=v.copy()
    assert extent<3.e-6 and slip<5.e-6,(extent,slip)
    row.update(lastParticle=seen,errorAperture=round(extent,8),errorTilt=round(slip,8))
    if chamber:
        assert min(chamber)>0
        row.update(clear=dict(frames=len(chamber),above95=[min(chamber),max(chamber)],roseAbove95=after))
    print(key,row,flush=True)
    return row
if __name__=='__main__':
    allcells='--every' in sys.argv
    stats={k:survey(k,allcells) for k in ('R05','R06','R07','R08')}
    assert -1<stats['R07']['lastParticle']['Drops']<61
    path=root/'qa'/('monsoon_every.json' if allcells else 'monsoon.json')
    path.write_text(json.dumps(stats,indent=2)+'\n',encoding='utf8')
