/* The two small machines inside the film, written a second time for live play.
   Test the port against the film's Python integration with atelier/test.py.
   Seconds here start 12 seconds before the displayed time in the rain sequence. */
(function(global){
'use strict';
const turn=Math.PI*2;
const clip=x=>Math.min(1,Math.max(0,x));
const smooth=(a,b,x)=>{let u=clip((x-a)/(b-a));return u*u*(3-2*u)};
const mod=(x,n)=>x-n*Math.floor(x/n);

// Online affine fit of arrival time vs. ordinal. No weather or future times in this object.
class Flower {
  constructor(){
    this.n=0; this.sum=0; this.cross=0;
    this.period=0; this.previous=-Infinity;
    this.guess=Infinity; this.next=Infinity; this.reaction=Infinity;
    this.trigger=-Infinity; this.ready=false; this.strike=-Infinity;
    this.tone=Infinity; this.notes=0; this.high=0;
  }
  receive(t) {
    this.cross+=t*this.n; this.sum+=t;
    this.n++; this.strike=t;
    const n=this.n;
    if(n<=3)this.reaction=t+.13;
    if(n>=3){
      const mid=(n-1)*.5;
      const slope=(this.cross-mid*this.sum)/(n*(n*n-1)/12);
      const fit=.17*(this.sum/n+slope*(n-mid))+.83*(t+slope);
      if(slope>1 && slope<3 && fit-t>1.01) {
        this.period=slope; this.guess=fit; this.next=fit;
      }
    }
    return this.guess;
  }
  advance(t,signal=null){
    if(this.reaction<=t){
      this.trigger=this.reaction; this.ready=false; this.reaction=Infinity;
    }
    // Separate gear for the note. A real hit can correct the next time
    // without snipping the aperture that was already moving.
    if(this.tone<=t){
      this.notes++;
      if(signal)signal(this.tone);
      this.tone=Infinity;
    }
    while(this.next-.84<=t){
      this.trigger=this.next-.84; this.ready=true;
      this.tone=this.next;
      this.previous=this.next;
      this.next+=this.period;
      if(this.tone<=t){
        this.notes++;
        if(signal)signal(this.tone);
        this.tone=Infinity;
      }
    }
    const age=t-this.trigger;
    this.high=smooth(0,this.ready?.64:.38,age)*(1-smooth(this.ready?1.072:.62,this.ready?1.732:1.28,age));
    return this.high;
  }
}
const native=[.299,.173,.263,.225].map(x=>.245+(x-.24)*.55);
function torque(out,t,y,speed,link) {
  let c=Math.cos(y[0])+Math.cos(y[1])+Math.cos(y[2])+Math.cos(y[3]);
  let s=Math.sin(y[0])+Math.sin(y[1])+Math.sin(y[2])+Math.sin(y[3]);
  let aa=Math.sin(2*y[0]-y[2]),bb=Math.sin(2*y[1]-y[2]),dd=Math.sin(2*y[3]-y[2]);
  for(let i=0;i<4;i++){
    let fund=.25*(s*Math.cos(y[i])-c*Math.sin(y[i]));
    let harm=i===2?(aa+bb+dd)/3:-.19*(i===0?aa:(i===1?bb:dd));
    out[i]=turn*(native[i]+(i===2?.258*speed:0))+y[i+4];
    out[i+4]=(link*(1.15*fund+.31*harm)-y[i+4])/1.32;
  }
}
class Curve {
  constructor(a,b,lo,hi){
    this.a=a; this.b=b; this.lo=lo; this.hi=hi;
  }
  value(t){return this.lo+(this.hi-this.lo)*smooth(this.a,this.b,t)}
  set(t,want,d){
    this.lo=this.value(t); this.hi=want; this.a=t; this.b=t+d;
  }
}
class Quartet {
  constructor(changed=true,coupled=true) {
    this.phi=new Float64Array([.24,3.34,2.42,5.32,0,0,0,0]);
    this.change=new Curve(37.32,38.52,0,changed?1:0);
    this.exchange=new Curve(12,23,0,coupled?1:0);
    this.d1=new Float64Array(8);this.d2=new Float64Array(8);
    this.mid=new Float64Array(8);
    this.at=0; this.t=0;
    this.frequency=new Float64Array(4);
  }
  fast(enabled){this.change.set(this.t,enabled?1:0,1.2)}
  link(enabled){this.exchange.set(this.t,enabled?1:0,1.28)}
  step(){
    const y=this.phi, h=1/240, t=this.at/240, half=t+h*.5;
    torque(this.d1,t,y,this.change.value(t),this.exchange.value(t));
    for(let j=0;j<8;j++)this.mid[j]=y[j]+h*.5*this.d1[j];
    torque(this.d2,half,this.mid,this.change.value(half),this.exchange.value(half));
    for(let j=0;j<8;j++)y[j]+=h*this.d2[j];
    for(let j=0;j<4;j++)this.frequency[j]=this.d2[j]/turn;
    this.t=(++this.at)/240;
  }
  tick(time,fn=null){
    const goal=Math.round(time*240);
    while(this.at<goal){this.step();if(fn)fn(this);}
  }
}
global.Sounding={turn,mod,clip,smooth,Flower,Quartet};
})(globalThis);
