"""Check the moving pen and all eight cuts in the four-material passage."""
from pathlib import Path
import sys,json,math
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from pen import stage,objects,aim,frames,FPS,section,take_offset
from exposure import Exposure,OPEN
from choir_score import section_id
from worlds import choir
def run(which):
    indexes=[i for i in range(frames('C05')) if section(i)==which]
    s=stage.start(3840,4,0,7)
    draw=choir.build('C05',which)
    e=Exposure(s,'C05',draw,'none',True)
    if which=='tide':assert not s.render.use_persistent_data
    widths=[];bends=[];samples={}
    def read(frame):
        assert section_id(round(frame))==section_id(i)
        v=math.floor(frame);s.frame_set(v,subframe=frame-v)
        assert len(e.visited) and e.visited[-1]!=None and abs(e.visited[-1]-frame)<.00005
        return aim(s,objects[which])
    half=OPEN['C05']*.5
    for i in indexes:
        pre=read(i-half);mid=read(i);post=read(i+half)
        assert np.all(mid>0) and np.all(mid<[3840,1600])
        widths.append(np.linalg.norm(post-pre))
        bends.append(np.linalg.norm(.5*(pre+post)-mid))
        # Repeated centres must be independent of the sampled endpoint.
        if i in (indexes[0],indexes[-1]) or section(i)!=section(i-1) or section(i)!=section(i+1):
            samples[i]=float(np.linalg.norm(mid-read(i)))
    e.close()
    head=dict(frames=len(indexes),minLengthPx=float(min(widths)),maxLengthPx=float(max(widths)),
              midArcErrorPx=float(max(bends)),repeatErrorPx=max(samples.values()))
    print('MEDLEY',which,head,flush=True)
    assert max(samples.values())<.02 and max(bends)<2. and max(widths)<80.
    return head
out={k:run(k) for k in objects}
assert sum(q['frames'] for q in out.values())==192
(here/'medley.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
