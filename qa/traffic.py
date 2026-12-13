"""Measure the actual detailed moth and moving pen against the far swarm.
Each of the 6 low-poly wings fits in a ball about its own animated instance.
Disjoint balls prove separation. Overlapping balls alone do not prove contact.
We also count points whose centres lie strictly inside the red sphere.
"""
import sys,json,math
from pathlib import Path
import numpy as np
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'src'))
from cut import frames
from exposure import Exposure,OPEN
from choir_score import section
import stage
from worlds import choir
def coords(me):
    v=np.empty((len(me.vertices),3),'f')
    me.vertices.foreach_get('co',v.ravel())
    return v
def scale(me):
    v=np.empty((len(me.vertices),3),'f')
    me.attributes['scl'].data.foreach_get('vector',v.ravel())
    assert np.array_equal(v[:,0],v[:,1]) and np.array_equal(v[:,0],v[:,2])
    return v[:,0].astype(float)
def radius(me):
    v=coords(me)
    return math.sqrt(float(np.einsum('ij,ij->i',v,v).max()))
def run(k,old=False,brief=False):
    s=stage.start(3840,4,0,6)
    draw=choir.build(k,'birds')
    e=Exposure(s,k,draw,'none',True)
    o=stage.B.data.objects
    patient=o.get('A clock moth')
    ruby=o.get('A single member')
    hand=o.get('One wheel of the city')
    swarm=o['A little bronze']
    P=swarm.data
    assert abs(swarm.parent.rotation_euler.x-math.pi/2)<.0001
    n=len(P.vertices)
    wings=[o['Insect %d %d - positive'%(sp,side)] for sp in range(3) for side in (-1,1)]
    far=max([radius(t.data) for t in wings]+[radius(o['A little bronze - positive'].data)])
    rr=radius(ruby.data) if ruby else 0.
    clock=radius(hand.data) if hand else 0.
    fixed=0.;moving=0.;near=[]
    if patient:
        for m in patient.children:
            if m.name.startswith('Flight membrane'):
                near.append(m)
                continue
            fixed=max(fixed,m.location.length+radius(m.data)*max(m.scale))
        assert len(near)==4
    samples=0;span=0;exacts=[];peak=0
    data={}
    def observe(name,gaps,sample):
        d=data.setdefault(name,dict(min=1.e3,at=None,frames=set(),maxCount=0))
        distance=float(np.min(gaps));num=int(np.count_nonzero(gaps<=0))
        if distance<d['min']:d.update(min=distance,at=sample)
        if num:
            d['frames'].add(round(sample))
            d['maxCount']=max(d['maxCount'],num)
    for f in range(frames(k)):
        if k=='C05' and section(f)!='birds':continue
        span+=1
        begin=None
        for dt in ([0.] if brief else [-OPEN[k]/2,0.,OPEN[k]/2]):
            sample=f+dt
            i=math.floor(sample)
            s.frame_set(i,subframe=sample-i)
            assert e.visited and e.visited[-1] is not None and abs(e.visited[-1]-sample)<5.e-5
            samples+=1
            points=coords(P)[:,[0,2,1]].astype(float);points[:,1]*=-1.
            if begin is None:begin=points
            else:peak=max(peak,float(np.linalg.norm(points-begin,axis=1).max()))
            radii=far*scale(P)
            if patient:
                rm=patient.scale.x
                center=np.array(patient.location)
                rmot=max(radius(m.data) for m in near)
                moving=max(moving,rmot)
                R=rm*max(fixed,rmot)
                if hand:R=max(R,(hand.location-patient.location).length+clock*hand.scale.x)
                gap=np.linalg.norm(points-center,axis=1)-R-radii
                if old and k=='C04':gap[45]=np.inf
                observe('body',gap,sample)
            if ruby and not ruby.hide_render and ruby.scale.x>1.e-5:
                pen=np.array(ruby.location)
                r=rr*ruby.scale.x
                gap=np.linalg.norm(points-pen,axis=1)
                if old and k=='C04':gap[45]=np.inf
                observe('ruby',gap-r-radii,sample)
                if np.any(gap<ruby.scale.x):exacts.append(f)
                if patient:observe('carrier',np.linalg.norm(pen-center)-R-r,sample)
    e.close()
    for d in data.values():d['frames']=sorted(d['frames'])
    report=dict(frames=span,poses=samples,agents=n,agentRadius=far,maxWing=moving,maxFixed=fixed,penRadius=rr,
                insideBead=sorted(set(exacts)),bounds=data,shutterTravel=peak)
    print('AIRSPACE',k,n,'sweeps',samples,round(peak,4),'radii',far,max(fixed,moving),rr,'inside',len(set(exacts)),
          'envelopes',[(name,len(v['frames']),v['min'],v['at']) for name,v in data.items()],flush=True)
    return report
if __name__=='__main__':
    old='--initial' in sys.argv
    brief='--quick' in sys.argv
    results={k:run(k,old,brief) for k in ('C04','C05','C07')}
    dst=base/'qa'/('traffic_before.json' if old else 'traffic_test.json' if brief else 'traffic.json')
    dst.write_text(json.dumps(results,indent=2)+'\n',encoding='utf8')
