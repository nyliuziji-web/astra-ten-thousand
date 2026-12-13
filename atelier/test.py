"""Numerical comparison of the two in-browser machines with the picture's clocks."""
from press import *
from choir_score import run
from rain_clock import Basin
def crosscheck():
    seen=rain_rows()
    js=r"""
    require('./mechanisms.js');
    const {Quartet,Flower}=Sounding;
    const coords=JSON.parse(require('fs').readFileSync(0,'utf8'));
    const grid=coords.map(()=>new Flower());
    const predictions=coords.map(([x,y,times],i)=>{
        let f=grid[i];
        return times.map(t=>{f.advance(t);return f.receive(t)});
    });
    const poses=coords.map(([x,y,times],i)=>{
        let f=new Flower(),j=0,out=[];
        for(let k=0;k<24*64;k++){
            let t=62+k/24;
            while(j<times.length&&times[j]<=t){f.advance(times[j]);f.receive(times[j++])}
            out.push(f.advance(t));
        }
        return out;
    });
    const signals=coords.map(([x,y,times],i)=>{
        const f=new Flower(),notes=[];
        for(let time of times){
            f.advance(time,t=>notes.push(t)); f.receive(time);
        }
        f.advance(126,t=>notes.push(t));return notes;
    });
    const clocks=[];
    for(let mode of [[true,true],[false,true],[true,false]]){
       const gear=new Quartet(...mode);
       let pass=[];
       for(let f=0;f<=24*52;f++){
           gear.tick(f/24);
           pass.push(Array.from(gear.phi.slice(0,4)));
       }
       clocks.push(pass);
    }
    process.stdout.write(JSON.stringify({predictions,poses,clocks,signals}));
    """
    result=json.loads(subprocess.check_output(['node','-e',js],input=json.dumps(seen).encode(),cwd=HERE))
    xy=np.array([s[:2] for s in seen])
    grid=Basin(xy[:,0],xy[:,1])
    errs=[]
    for i,(_,_,ts) in enumerate(seen):
        for j in range(2,len(ts)):
            errs.append(abs(result['predictions'][i][j]-grid.forecasts[i,j+1]))
    assert max(errs)<1e-8
    samples=np.array([grid.response(62+f/24)[0] for f in range(24*64)])
    gap=abs(samples-np.array(result['poses']).T)
    test=dict(cells=len(xy),estimates=len(errs),maxTimeError=float(max(errs)),apertureTests=int(gap.size),
              maxPetalError=float(gap.max()),framesPerClock=52*24+1)
    assert gap.max()<1e-8,np.unravel_index(gap.argmax(),gap.shape)
    total=0;peak=0.
    for signal,original in zip(result['signals'],grid.forecasts):
        events=original[original<=126]
        assert len(events)==len(signal)
        peak=max(peak,float(np.max(abs(events-signal))))
        total+=len(events)
    assert peak<1e-8
    test.update(tones=total,maxNoteError=peak)
    errors=[]
    for i,params in enumerate([(True,True),(False,True),(True,False)]):
        y=run(*params)[1][0:52*240+1:10]
        errors.append(float(np.max(abs(y-result['clocks'][i]))))
    assert max(errors)<1e-8
    test['maxAngleError']=errors
    return test
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--record',type=Path)
    a=p.parse_args()
    v=crosscheck()
    if a.record:a.record.write_text(json.dumps(v,indent=2)+'\n',encoding='utf8')
    print(v)
