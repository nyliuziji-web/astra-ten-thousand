"""Independent fixed-length and membrane crossing checks on the photographed rig."""
from pathlib import Path
import sys
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from alight import *
def test(name):
    sc=start(3840,4,0,7)
    relic=Relic(lacquer(lightboxes()))
    luna=relic.luna
    log=[];angles=[];overlap=[];selfmeet=[]
    ts=cells(luna.limbs.me).T.tolist()
    wings=[(q.data,cells(q.data).T) for q,*_ in luna.wings]
    lo,hiTime=(156,215) if name.startswith("rest") else (0,21*24)
    for i in range(lo,hiTime):
        t=i/24;relic.draw(t)
        loc=xyz(luna.limbs.me)
        joints=loc.reshape(6,9,6,3).mean(axis=2)[:,[0,3,6,8],:]
        span=np.linalg.norm(joints[:,0]-joints[:,-1],axis=1)
        lengths=np.linalg.norm(np.diff(joints,axis=1),axis=2)
        log.append(np.c_[span,lengths,lengths.sum(axis=1)])
        angles.append(joints)
        # All triangles that could be over the six struts in plan.
        mech=BVHTree.FromPolygons(loc.tolist(),ts,all_triangles=True)
        crossing=[(fa,fb) for fa,fb in mech.overlap(mech) if ts[fa][0]//54!=ts[fb][0]//54]
        if crossing:selfmeet.append([i,len(crossing)])
        hi=abs(loc).max(axis=0)+.002
        for j,(me,faces) in enumerate(wings):
            v=xyz(me)
            # Remove only cells wholly outside the symmetric box on a side.
            a,b,c=(v[faces[:,p]] for p in range(3))
            lower=np.minimum(np.minimum(a,b),c)
            upper=np.maximum(np.maximum(a,b),c)
            region=faces[((lower<=hi)&(upper>=-hi)).all(axis=1)]
            if not len(region):continue
            mesh=BVHTree.FromPolygons(v.tolist(),region.tolist(),all_triangles=True)
            pairs=mech.overlap(mesh)
            if pairs:
                who=np.array([int(ts[fi][0]/54) for fi,_ in pairs])
                overlap.append([i,j,len(pairs),list(map(int,np.unique(who)))])
        if (i+1)%120==0:print('EXPOSURES',i+1,'MEMBRANE',len(overlap),flush=True)
    log=np.array(log)
    coords=np.array(angles)
    shift=np.linalg.norm(np.diff(coords,axis=0),axis=-1)
    idx=np.unravel_index(shift.argmax(),shift.shape)
    lengths=log[:,:,1:4]
    report=dict(frames=len(log),lengths=lengths[0].round(5).astype('d').round(5).tolist(),
        maxRange=float(np.ptp(lengths,axis=0).max()),fastestLocalMovement=float(shift.max()),peakAt=list(map(int,idx)),
        maxReach=log[:,:,0].max(axis=0).astype('d').round(5).tolist(),crossings=overlap,strutIntersections=selfmeet)
    print('LENGTH',report['maxRange'],'MOVE',report['fastestLocalMovement'],idx,flush=True)
    print('MEMBRANE',len(overlap),overlap[:5],'LEGS',len(selfmeet),selfmeet[:5],flush=True)
    np.save(CACHE/(name+'.npy'),coords)
    (HERE/'limbs.json').write_text(json.dumps(report,indent=2)+'\n','utf8')
if __name__=='__main__':test(sys.argv[-1] if '--' in sys.argv else 'limbs')
