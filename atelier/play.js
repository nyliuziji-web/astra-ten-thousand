/* A small, playable exhibition of two mechanisms from the picture.
   Entirely offline. Clock and prediction code lives in mechanisms.js. */
(()=>{
'use strict';
const {turn,mod,clip,smooth,Flower,Quartet}=Sounding;
const PI=Math.PI, sin=Math.sin, cos=Math.cos, exp=Math.exp;
const $=id=>document.getElementById(id),tab=[$('rains'),$('gears')],Q=$('wheel'),T=$('track');
const E=Q.getContext('2d',{alpha:false}),F=T.getContext('2d'),C=$('back').getContext('2d',{alpha:false});
const serif='"Noto Serif SC","Source Han Serif SC","Songti SC","SimSun",serif';
let art=[],pearl=null,light=null,puddle=null,ghost=null,sparks=[];

let mode=0, paused=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
let moved=false,state=null, clocks=null;
let then=0,axis=0,canvasSize=0,nextRead=0;
let pointer=null,buf=null,ready=false;
const colour=['#bbdbff','#6fd4c4','#ff8056','#ffcf6b'];
function setName(id,icon,text,label){
 const b=$(id),s=b.querySelector('span');
 b.querySelector('use').setAttribute('href','#i-'+icon);
 if(s)s.textContent=text;
 b.setAttribute('aria-label',label||text);
}
function write(id,text){const el=$(id);if(el.textContent!==text)el.textContent=text}
function message(lines,detail,hint){
 if($('verses').dataset.value!==lines){
   $('verses').dataset.value=lines;
   const [one,two]=lines.split('|');
   $('verses').replaceChildren(document.createTextNode(one),document.createElement('br'),document.createTextNode(two));
 }
 write('line',detail);write('hint',hint);
}
function mark(id,label){$(id).setAttribute('aria-label',label)}
function getIcon(url,el=new Image()){
 return new Promise((resolve,reject)=>{
   el.onload=()=>resolve(el);
   el.onerror=()=>reject(new Error('Plate could not be loaded'));
   el.src=url;
 });
}
function seeded(n){
 let v=n>>>0;
 return ()=>{v=(Math.imul(1664525,v)+1013904223)>>>0;return v/4294967296}
}
function disc(c,x,y,r,fill,edge,width=1){
 c.beginPath();c.arc(x,y,r,0,turn);
 if(fill){c.fillStyle=fill;c.fill()}
 if(edge){c.strokeStyle=edge;c.lineWidth=width;c.stroke()}
}
function stroke(c,x0,y0,x1,y1,style,width=1){
 c.beginPath();c.moveTo(x0,y0);c.lineTo(x1,y1);c.strokeStyle=style;c.lineWidth=width;c.stroke();
}
function crescent(c,x,y,r,start,length,col,w){
 c.beginPath();c.arc(x,y,r,start,start+length);c.strokeStyle=col;c.lineWidth=w;c.stroke();
}
function windowPane(size,draw){
 const img=document.createElement('canvas');img.width=img.height=size;
 const ctx=img.getContext('2d');ctx.translate(size/2,size/2);ctx.scale(size*.5,size*.5);
 draw(ctx);return img;
}
function glare(rgb,factor=1){
 return windowPane(176,c=>{
   let g=c.createRadialGradient(0,0,0,0,0,1);
   for(let [at,level] of [[0,1],[.06,.95],[.156,.593],[.35,.267],[.625,.062],[1,0]])
     g.addColorStop(at,'rgba('+rgb+','+level*factor+')');
   c.fillStyle=g;c.fillRect(-1,-1,2,2);
 });
}
function glint(c,source,x,y,r,alpha=1){
 if(r<=0||alpha<=0)return;
 c.globalAlpha=clip(alpha);c.drawImage(source,x-r,y-r,r*2,r*2);c.globalAlpha=1;
}
function pearlAt(c,p,x,y,size,angle=0){
 let w=pearl.naturalWidth/2;
 c.save();c.translate(x,y);if(angle)c.rotate(angle);
 c.drawImage(pearl,w*(p%2),w*(p>>1),w,w,-size*.5,-size*.5,size,size);c.restore();
}
// No microphone and no network. One stereo bus, a short hall and the original instruments.
const audio={ctx:null,open:false,loaded:false,library:{},voices:[],wet:null,master:null};
function acoustic(){
 if(audio.ctx)return;
 let ctx=new (window.AudioContext||window.webkitAudioContext)({latencyHint:'interactive'});
 audio.ctx=ctx;
 const room=ctx.createConvolver(),rate=ctx.sampleRate,n=Math.floor(rate*2.721);
 const ir=ctx.createBuffer(2,n,rate),rng=seeded(4591);
 for(let i=0;i<2;i++){
   const r=ir.getChannelData(i);
   let lp=0;
   for(let j=0;j<n;j++){
     let t=j/rate;lp=.72*lp+.28*(2*rng()-1);
     r[j]=lp*exp(-2.72*t)*smooth(.019,.06,t);
   }
   for(let k=0;k<11;k++){r[Math.round(rate*(.023+k*.007+rng()*.005))]+=2.6*exp(-k*.22)}
 }
 room.buffer=ir;
 const gain=ctx.createGain(),wet=ctx.createGain(),compress=ctx.createDynamicsCompressor();
 gain.gain.value=.71;wet.gain.value=.45;wet.connect(room).connect(gain);
 compress.threshold.value=-21;compress.ratio.value=4;compress.attack.value=.005;
 compress.release.value=.31;gain.connect(compress).connect(ctx.destination);
 audio.bus=gain;audio.wet=wet;
 // PCM mono, exactly the WAV written by wave in press.py. Read it in the
 // gesture so that even the first finger tap can sound.
 for(const [name,s] of Object.entries(STOCK.sound)){
   let data=atob(s),count=(data.length-44)/2;
   let sample=ctx.createBuffer(1,count,24000),y=sample.getChannelData(0);
   for(let i=0,x=44;i<count;i++,x+=2){
    let k=data.charCodeAt(x)+256*data.charCodeAt(x+1);
    y[i]=(k>=32768?k-65536:k)/32768;
   }
   audio.library[name]=sample;
 }
 audio.loaded=true;
}
function setAudio(want){
 try{
   if(want)acoustic();
   audio.open=want;
   if(audio.ctx){
     const a=audio.ctx,now=a.currentTime;
     audio.bus.gain.cancelScheduledValues(now);
     audio.bus.gain.setTargetAtTime(want?.71:0,now,.031);
     if(want&&!paused&&!document.hidden)a.resume();
     if(!want)silence();
   }
   $('son').setAttribute('aria-pressed',String(want));
   setName('son',want?'sound':'quiet',want?'声音已开':'开启声音',want?'关闭声音':'开启声音');
 }catch(err){audio.open=false;write('hint','当前浏览器无法打开声音。仍可演奏画面。');console.warn(err)}
}
function silence(){
 if(!audio.ctx)return;
 let now=audio.ctx.currentTime;
 for(let q of audio.voices){q.gain.gain.setTargetAtTime(0,now,.047);q.src.stop(now+.32)}
 audio.voices.length=0;
}
function sound(key,vel=.25,pan=0,pitch=1,send=.5,offset=0){
 const cc=audio.ctx;
 if(!audio.open||!audio.loaded||paused||!cc||document.hidden||!audio.library[key]||$('notes').open)return;
 const t=cc.currentTime+offset,src=cc.createBufferSource(),am=cc.createGain(),space=cc.createStereoPanner(),wet=cc.createGain();
 src.buffer=audio.library[key];src.playbackRate.value=pitch;
 space.pan.value=Math.max(-1,Math.min(1,pan));am.gain.value=vel;wet.gain.value=send;
 src.connect(am).connect(space).connect(audio.bus);
 space.connect(wet).connect(audio.wet);
 src.start(t);
 const voice={src,gain:am};
 audio.voices.push(voice);
 src.onended=()=>{
   const i=audio.voices.indexOf(voice);if(i>=0)audio.voices.splice(i,1);
   src.disconnect();am.disconnect();space.disconnect();wet.disconnect();
 };
}
function autoListen(){
 if(!moved&&!audio.open)setAudio(true);
 moved=true;
}
function setPause(want){
 paused=want;then=performance.now();
 if(paused){if(audio.ctx)audio.ctx.suspend()}
 else if(audio.ctx&&audio.open&&!document.hidden)audio.ctx.resume();
 setName('pause',paused?'resume':'freeze',paused?'继续':'暂停');
}
function gesture(){
 if(paused)setPause(false);
 if(audio.open&&audio.ctx?.state!=='running')audio.ctx.resume();
}
// I. Feed rain to a small group of real receivers. Only the visible droplets
// may know their future arrivals; the mechanism receives the strike alone.
const scale=.096;
const grid=STOCK.rain.map(([x,y,list],i)=>{
 const j=Math.floor(mod(sin(39.53*x+11.42*y+.342)*7946.33,4));
 return {x:x*scale,y:-y*scale,dist:Math.hypot(x,y)*scale,list,i,j,wx:x,wy:y};
});
function resetRain(localTime=90.1,manual=false){
 const r=state={time:0,scale:1,cells:grid.map(p=>({p,flower:new Flower(),drops:manual?[]:p.list,nextIndex:0,note:-99,hit:-99})),
   manual,playing:!manual,stop:manual?Infinity:108.48,impulses:[],notes:[],presses:[],taps:0,which:0,
   measured:0,start:0,lastTime:0,firstInterval:0,far:-99,lastKnock:-99,pattern:false};
 advanceRain(localTime,true);
 if(!mode)rainWords();
}
function rainWords(){
 const r=state;
 if(r.manual){
   const f=r.cells[r.which].flower;
   const fresh=r.taps===0;
   const repeat=r.taps>=3&&f.period>0;
   message(fresh?'换你来，|敲一场雨。':(repeat?'现在，|把手停下。':'我在听。|再敲一下。'),
     fresh?'按同一个节奏敲三次。花瓣只凭落点之间的间隔，猜下一滴。':(repeat?'听，铜花学会了刚才的节奏。等不到下一滴，也会按时开花。':'我会守在刚才的落点，记住每一次敲击。'),
     repeat?'继续敲可以改节奏。按「重来」清空记忆。':'点铜花、按下方按钮或敲空格键，每秒一下。');
   setName('action','knock',fresh?'敲第一下':'再敲一下');
   setName('other','droplet','片中的雨');
 }else{
   message(r.playing?'我想接住|下一滴雨。':'雨停了。|可我还在下雨。',
     r.playing?'我看不见天空，只记得雨碰到我的时刻。听过三滴，我就试着提前开花。':'我还在等那些没落下的雨滴。每一声轻响，都是一次猜测。',
     r.playing?'让天空停下，听一听地面。':'点一朵花，换你来敲一场雨。');
   setName('action',r.playing?'stop':'droplet',r.playing?'停雨':'重新下雨');
   setName('other','knock','亲手下雨');
 }
}
function rainNote(cell,t,wet){
 const r=state, p=cell.p, i=p.i;
 const main=i===r.which;
 if(p.dist>.88&&!main)return;
 const size=exp(-3.7*p.dist*p.dist);
 if(wet){
   if(main)sound('rain0',.526,p.x*.6,.931,1.);
   else if(i%6===2&&t>r.far+.09){
     sound('rain'+(1+(i*13)%3),.097*size+.034,p.x,.9+.02*(i%11),.47);
     r.far=t;
   }
   if(main&&cell.flower.n<=3)sound('click'+(i%4),.27,p.x,.763,1,.024);
 }else{
   const k=cell.flower.notes, notes=[0,7,14,15,10,7,12];
   if(main){
     sound('key4',.183,p.x*.32,Math.pow(2,(notes[(k-1)%7]-12)/12),1.33);
     sound('click1',.066,p.x*.59,.713,1.05);
   }else if(i%7===3&&t>r.lastKnock+.112){
     sound('key1',.029+size*.138,p.x,Math.pow(2,(notes[(k+i)%7])/12),1.33);
     r.lastKnock=t;
   }
 }
}
function advanceRain(t,initial=false){
 const r=state;r.time=t;
 const active=r.cells[r.which].flower;
 for(const c of r.cells){
   const f=c.flower,id=c.p.i;
   const note=when=>{
     c.note=when;
     if(id===r.which)r.notes.push(when);
     if(!initial&&when>t-.22)rainNote(c,when,false);
   };
   while(c.nextIndex<c.drops.length&&c.drops[c.nextIndex]<=t&&c.drops[c.nextIndex]<=r.stop){
     const impact=c.drops[c.nextIndex++];
     f.advance(impact,note); f.receive(impact);c.hit=impact;
     if(id===r.which)r.impulses.push(impact);
     if(!initial&&impact>t-.22)rainNote(c,impact,true);
   }
   f.advance(t,note);
 }
 while(r.notes.length>18)r.notes.shift();
 while(r.impulses.length>18)r.impulses.shift();
 if(r.manual){
   if((active.period>0)!==r.pattern){
     r.pattern=active.period>0;
     if(!mode)rainWords();
   }
 }else if(t>=r.stop&&r.playing){
   r.playing=false;
   if(!mode)rainWords();
 }
}
function dry(){
 if(!state.playing){resetRain(72.541);sound('click1',.16);return}
 state.playing=false;state.stop=state.time;
 sound('click0',.14,.1,.712);
 rainWords();
}
function hand(which=0){
 gesture();autoListen();
 if(!state.manual)resetRain(0,true);
 else if(then)advanceRain(state.time+Math.min(.43,Math.max(0,(performance.now()-then)*.001))*state.scale);
 then=performance.now();
 let r=state;
 if(r.taps>0){
   let gap=(r.time-r.lastTime)/r.scale;
   if(gap<.17)return;
   if(gap>3.26){resetRain(0,true);r=state}
   else if(r.taps===1){
     // Calibrate the personal clock to the first two taps. The same slope
     // and the same timing gates as in the film apply in the new units.
 
     r.scale=Math.min(6.5,Math.max(.51,1.86/gap));r.firstInterval=gap;
     r.time=gap*r.scale;r.lastTime=0;r.start=0;
     for(const c of r.cells){
       const prior=c.drops[0];c.flower=new Flower();c.nextIndex=0;c.hit=-99;c.note=-99;c.drops=[prior];
     }
     r.impulses=[];r.notes=[];
     advanceRain(r.time,true);
   }
 }
 if(!r.taps){r.which=which;r.time=0;r.start=0}
 r.lastTime=r.time;r.taps++;
 const source=grid[r.which];
 for(let c of r.cells){
   // The finger sets the centre. Transmission lags are a property of the
   // surface. The forecaster has no access to them.
   const d=Math.hypot(c.p.x-source.x,c.p.y-source.y);
   let fall=d*.653+.058*sin(d*6);
   c.drops.push(r.time+fall);
 }
 advanceRain(r.time);rainWords();
}
function lamp(c,x,y,k,local){
 const draw=local?1:.6;
 if(k>0){
   glint(c,light,x,y,.172,k*.63*draw);
   disc(c,x,y,.0105+.006*k,'rgba(255,242,188,'+k*draw+')');
 }
}
function rainPicture(c){
 const r=state,t=r.time;
 let d=.5*scale*2.5;
 c.fillStyle='#031417';c.fillRect(-1,-1,2,2);
 c.imageSmoothingQuality='medium';
 for(const q of r.cells){
   const {p,flower}=q;
   if(p.dist>1.135)continue;
   const age=Math.max(0,t-q.hit),z=flower.high;
   const frame=Math.round((art.length-1)*z);
   const sprite=art[frame];let size=sprite.naturalWidth/2;
   let stroke=age<=.7?sin(age*20)*exp(-age*5.5):0;
   let u=d*(1-.026*stroke);
   c.globalAlpha=.397+.067*(p.j/3)+.521*z;
   c.drawImage(sprite,size*(p.j%2),size*(p.j>>1),size,size,p.x-u,p.y-u,u*2,u*2);
 }
 c.globalAlpha=1;
 for(let q of r.cells){
   const p=q.p,x=p.x,y=p.y;
   if(p.dist>1.12)continue;
   let age=t-q.hit;
   let when=t-q.note;
   const next=q.drops[q.nextIndex];
   if(next<=r.stop&&next-t<.478){
     const z=clip(1-(next-t)/.478),a=z*z;
     let v=.032+(.139-r.manual*.03)*(1-a);
     let hy=y-.214*(1-a);
     glint(c,ghost,x,hy,v,Math.min(1.,2*z));
     disc(c,x,hy,.022-.009*a,'rgba(151,226,238,'+(.594*z)+')','#d9ffff',.002);
     disc(c,x-.005,hy-.007,.0049,'#fffffa');
   }
   if(age<.544){
     let v=smooth(0,.54,age);
     glint(c,puddle,x,y,.187,(1.-v)*.732);
     disc(c,x,y,.022+v*.121,null,'rgba(165,232,238,'+(.86*(1-v))+')',.0024);
   }
   if(when<.67)lamp(c,x,y,exp(-4.9*when),p.i===r.which);
 }
 let pin=grid[r.which];
 const phase=r.cells[r.which].flower.high;
 c.lineCap='round';
 for(let i=0;i<4;i++){
   const x=turn*i/4+axis*.117;
   crescent(c,pin.x,pin.y,.122+phase*.009,x-.252,.504,'#fce3a48a',.0025);
 }
 if(pointer&&!r.taps){
   const p=grid[pointer.index];
   disc(c,p.x,p.y,.131,null,'#ffdd9fea',.0039);glint(c,light,p.x,p.y,.216,.62);
 }
}

// II. Four mutually coupled clocks. The music reads the crossings;
// it never sends an impulse to the solver.
function resetClocks(time=24.32){
 const sim=new Quartet(false,true);
 clocks={sim,fast:false,linked:true,age:time,driven:false,last:-99,points:[[],[],[],[]],
         pulse:[-99,-99,-99,-99],bars:[[],[],[],[]],count:[0,0,0,0]};
 sim.tick(Math.max(0,time-7));
 for(let i=0;i<4;i++)clocks.count[i]=Math.floor(5*sim.phi[i]/turn);
 advanceClocks(0,true);
 clockWords();
}
function clockWords(){
 const u=clocks;
 if(!u.linked)message('谁还跟得上|谁的拍子？','钟与钟之间的传动断开了。没有人催促，它们各走各的。','接回传动后，留一点时间给它们。');
 else if(u.fast)message('有一只钟，|走快了一倍。','红色齿轮越过了同伴。多听几圈，试着找出新的重音。','齿轮每转两圈，其他钟会转几圈？');
 else message('四只钟，|同一朵花。','我给每只钟装上同样的笔。笔尖到达花瓣的最远处，就敲响一个音。','拨快红色齿轮，或者把钟与钟分开。');
 setName('action','fast',u.fast?'恢复原速':'加快一倍');
 setName('other',u.linked?'separate':'link',u.linked?'断开传动':'接回传动');
}
function turnWheel(which){
 const u=clocks;
 u.last=u.sim.t;
 if(which===0){u.fast=!u.fast;u.sim.fast(u.fast)}
 else {u.linked=!u.linked;u.sim.link(u.linked)}
 sound('click'+(which===0?1:3),.34,0,u.fast?1.07:.72,.84);
 clockWords();
}
function trace(phi,arm){
 const a=phi-PI/2,b=-4*phi-PI/2;
 const s=.496-(arm-1.5)*.0103;
 const x=s*cos(a),y=s*sin(a);
 return [x+.716*s*cos(b),y+.716*s*sin(b),x,y];
}
function phrase(i,n,t){
 const key=[0,7,12,10,7,3,0,7,14,12,5,7];
 const shift=[0,2,-3,-2][Math.floor((t-1)/9)&3];
 const above=[7,14,0,-5][i];
 const interval=key[mod(n,12)]+above;
 const root=[12,7,0,7][i];
 const pitch=[0,2,3,5,7,10][mod(Math.floor(interval*.5),6)]+12*Math.floor(interval/12)+shift-root;
 const v=[.166,.276,.209,.182][i];
 let pan=.65*sin(turn*n*.2);
 sound('key'+i,v*(.926+.129*sin(n*3.612)),pan,Math.pow(2,pitch/12),1.27);
 if(i===2){
  sound('click1',.117,pan,.96,.83);
  if(n%5===0)sound('key5',.235,-.17,Math.pow(2,(shift-12)/12),1.17);
 }
}
function advanceClocks(dt,init=false){
 const k=clocks;
 k.age+=dt;
 k.sim.tick(k.age,sim=>{
   for(let i=0;i<4;i++){
     let p=sim.phi[i];
     let n=Math.floor(5*p/turn);
     if(n!==k.count[i]){
       k.count[i]=n;k.pulse[i]=sim.t;
       if(!init)phrase(i,n,sim.t);
       let line=k.bars[i];line.push(sim.t);if(line.length>25)line.shift();
     }
     if(sim.at%2===0){
       let pts=k.points[i];let xy=trace(p,i);
       pts.push([xy[0],xy[1],sim.t]);
       if(pts.length>726)pts.shift();
     }
   }
 });
}
function pinion(c,x,y,rad,angle,count,m){
 c.save();c.translate(x,y);c.rotate(angle);
 disc(c,0,0,rad,null,m,.0035);disc(c,0,0,rad*.914,null,m,.001);
 for(let j=0;j<count;j++){
   let a=j*turn/count;
   stroke(c,rad*cos(a),rad*sin(a),rad*1.057*cos(a),rad*1.057*sin(a),m,.0063);
 }
 for(let i=0;i<5;i++){
   c.rotate(turn/5);
   stroke(c,.011,.001,rad*.903,.039,m,.0061);
   disc(c,rad*.613,.027,.011,null,m,.003);
 }
 c.restore();
}
function arm(c,x1,y1,x2,y2,i){
 const w=.0061+(i===2?.0024:0);
 stroke(c,x1,y1,x2,y2,'#0009',w*2.1);
 stroke(c,x1,y1,x2,y2,'#98755b',w);
 stroke(c,x1,y1,x2,y2,'#ead299',w*.31);
}
function plate(c){
 const r=c.createRadialGradient(-.28,-.53,.04,.05,.17,1.11);
 r.addColorStop(0,'#153737');r.addColorStop(.654,'#0a2026');r.addColorStop(1,'#060f14');
 c.fillStyle=r;c.fillRect(-1,-1,2,2);
 const pick=seeded(1218);
 for(let i=0;i<2409;i++){
    const x=pick()*2-1,y=pick()*2-1,z=pick()**3;
    disc(c,x,y,.00038+z*.00211,'rgba(209,195,159,'+(.034+.32*z)+')');
 }
 for(let k=0;k<19;k++)disc(c,0,0,(k+1)*.049,null,k%5===4?'#b0ad6d43':'#c8ce891c',.00129);
 for(let n=0;n<120;n++){
   let a=n*turn/120;
   let d=n%6===0?.051:.019;
   stroke(c,cos(a)*(.963-d),sin(a)*(.963-d),cos(a)*.963,sin(a)*.963,'#cfaf7f81',n%6===0?.0037:.0021);
   if(n%6===0)stroke(c,cos(a)*.078,sin(a)*.078,cos(a)*.903,sin(a)*.903,'#caa66631',.0014);
 }
 for(let i=0;i<5;i++){
   let a=turn*i/5-PI/2;
   disc(c,.5*cos(a),.5*sin(a),.5,null,'#d0b68238',.0015);
   for(let u of [-1,1])crescent(c,.613*cos(a),.613*sin(a),.417,a+(u>0?.49:-1.12),.63,'#d0b6822e',.002);
   disc(c,.864*cos(a),.864*sin(a),.031,'#080b0c','#d1a873c9',.0047);
   disc(c,.864*cos(a),.864*sin(a),.008,'#edc07f');
 }
 c.beginPath();
 for(let n=0;n<=850;n++){
   let [x,y]=trace(turn*n/850,1.5);c.lineTo(x,y);
 }
 c.strokeStyle='#e1c17b54';c.lineWidth=.002;c.stroke();
 disc(c,0,0,.939,null,'#e5c58251',.0017);
}
function clockPicture(c){
 const k=clocks,t=k.sim.t;
 c.drawImage(buf,-1,-1,2,2);
 const speed=smooth(.01,.92,k.sim.exchange.value(t));
 pinion(c,0,0,.153,-k.sim.phi[0]*1.23,47,'rgba(225,188,132,'+(.17+.26*speed)+')');
 for(let i=0;i<4;i++){
   let phi=k.sim.phi[i], [x,y,px,py]=trace(phi,i);
   const opacity=(i===2?.61:.45)*(.389+.611*speed);
   c.globalAlpha=opacity;
   pinion(c,px,py,.139,-4*phi,35,i===2?'#ffae65':'#d8b479');
   arm(c,0,0,px,py,i);arm(c,px,py,x,y,i);
   disc(c,px,py,.042,'#090e0d','#a88156',.009);
   disc(c,px,py,.019,colour[i]);
   c.globalAlpha=1;
 }
 c.globalCompositeOperation='lighter';
 for(let i=0;i<4;i++){
   const pts=k.points[i];if(pts.length<2)continue;
   const col=colour[i],n=pts.length-1;
   const steps=17,spread=6.05;
   for(let j=0;j<steps;j++){
     const a=Math.max(0,n-Math.round(120*(spread-j*spread/steps)));
     const b=Math.min(n,n-Math.round(120*(spread-(j+1)*spread/steps)));
     if(b<=a)continue;
     const v=(j+1)/steps;
     c.strokeStyle=col;c.lineJoin='round';c.lineCap='round';
     c.beginPath();c.moveTo(pts[a][0],pts[a][1]);
     for(let l=a+1;l<=b;l++)c.lineTo(pts[l][0],pts[l][1]);
     c.globalAlpha=.079*v*v;c.lineWidth=.026;c.stroke();
     c.globalAlpha=(.084+.659*v**1.86)*(i===2?1:.8);c.lineWidth=.0017+.0046*v;c.stroke();
   }
   c.globalAlpha=1;
   for(let n0=pts.length-1;n0>0;n0-=5){
     let q=pts[n0],age=t-q[2];
     if(age>3.53)break;
     let z=1-age/3.53;
     let f=(n0+Math.round((t-pts.length/120)*120))*2.81+i*334.65;
     let dx=.021*age*sin(f*.932),dy=.018*age*cos(f);
     c.globalAlpha=z*.7;
     disc(c,q[0]+dx,q[1]+dy,.001+.0037*sin(f*3.77)**2,col);
   }
   c.globalAlpha=1;
 }
 c.globalCompositeOperation='source-over';
 // Four small minute hands read phases even when pen tips coincide.
 for(let i of [3,0,1,2]){
   const p=k.sim.phi[i],a=p-PI*.5;
   const [x,y]=trace(p,i);
   let burst=exp(-5.437*(t-k.pulse[i]));
   glint(c,sparks[i],x,y,.23+burst*.14,.74);
   const r=.89+.020*i;
   crescent(c,0,0,r,a-.243,.24,colour[i],.0033);
   disc(c,r*cos(a),r*sin(a),.014,colour[i],'#050908',.0044);
   pearlAt(c,i,x,y,i===2?.146:.102);
   glint(c,light,x,y,.127,burst);
 }
 disc(c,0,0,.059,'#10191a','#a57b4f',.009);
 disc(c,0,0,.045,'#192020','#e5bd72',.0026);
 disc(c,0,0,.029,'#0b2330','#bd8b52',.003);
 disc(c,-.005,-.011,.009,'#98e1d8');
 let alpha=1-smooth(.2,1.8,t-k.last);
 if(alpha)disc(c,0,0,.12+.822*(1.-alpha),null,'rgba(255,202,138,'+alpha*.61+')',.004);
}
function scope(){
 const c=F,w=T.clientWidth,h=T.clientHeight;
 if(!w||!h)return;
 c.setTransform(T.width/w,0,0,T.height/h,0,0);
 c.clearRect(0,0,w,h);
 let marks,labels,inks,span,t;
 if(mode){
   marks=clocks.bars;labels=['透镜','液体','齿轮','飞蛾'];inks=colour;t=clocks.sim.t;span=5.61;
 }else{
   marks=[state.impulses,state.notes];labels=['落雨','预期'];
   inks=['#97d9e6','#ebc076'];t=state.time;span=9.6;
 }
 let left=49,end=w-2,listen=left+(end-left)*.863;
 c.font='500 '+Math.max(12,Math.min(14,w*.035))+'px '+serif;
 c.textBaseline='middle';c.textAlign='left';c.lineCap='round';
 for(let j=0;j<marks.length;j++){
   const list=marks[j],col=inks[j],step=h/marks.length,y=(j+.5)*step;
   c.globalAlpha=1;c.fillStyle=col;c.fillText(labels[j],0,y+.3);
   stroke(c,left,y,end,y,'#becfbb4f',.75);
   for(let tm of list){
     let d=t-tm;
     if(d<0||d>span)continue;
     const x=listen-d/span*(listen-left);
     let strength=(1-smooth(.73,1,d/span));
     let size=(mode?.72:1)*Math.min(9,step*.31);
     c.globalAlpha=.87*strength;
     stroke(c,x,y-size,x,y+size,col,1.03);
     disc(c,x,y,mode?1.85:2.86,col);
     c.globalAlpha=strength*.3;disc(c,x,y,mode?3.2:5.51,col);
     if(d<.42){c.globalAlpha=.5*(1.-d/.42);disc(c,x,y,8.37,col)}
     c.globalAlpha=1;
   }
   if(!mode&&j===1){
     let f=state.cells[state.which].flower,goal=Math.min(f.tone,f.next);
     if(goal-t<1.23&&goal>=t){
       let x=listen+(goal-t)/span*(listen-left);
       disc(c,x,y,3.32,null,col,1.1);
     }
   }
 }
 stroke(c,listen,1,listen,h-1,'#efd7a7c1',1.);
 if(mode){
   const s=clocks.sim,fast=s.frequency[2],slow=(s.frequency[0]+s.frequency[1]+s.frequency[3])/3.;
   write('info',clocks.linked?'传动相连':'自由转动');
   if(axis>nextRead||nextRead===0){
     write('value','齿轮与其余三钟　'+(fast/slow).toFixed(2)+' ∶ 1');
     nextRead=axis+.174;
   }
 }else{
   let f=state.cells[state.which].flower;
   write('info',state.manual?('手敲 '+state.taps+' 次'):(state.playing?'天上还在下雨':'天空已停雨'));
   write('value',f.period>0?'预期间隔　'+(f.period/state.scale).toFixed(2)+' 秒':'已听见　'+Math.min(3,f.n)+' / 3');
 }
}


function backgroundPlate(){
 const c=C,w=innerWidth,h=innerHeight;
 const b=$('body').getBoundingClientRect();
 let x=b.x+b.width*.5,y=b.y+b.height*.5,r=b.width*.5;
 c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,C.canvas.width,C.canvas.height);
 c.setTransform(C.canvas.width/w,0,0,C.canvas.height/h,0,0);
 const field=c.createRadialGradient(x-.31*r,y-.4*r,.1,x,y,Math.hypot(w,h)*.79);
 field.addColorStop(0,'#15373a');field.addColorStop(.44,'#081a20');field.addColorStop(.89,'#040a0e');field.addColorStop(1,'#02070b');
 c.fillStyle=field;c.fillRect(0,0,w,h);
 const rng=seeded(14734);
 // Brass meridians and their swept area. Static, well behind the reading plane.
 c.save();c.translate(x,y);c.rotate(-.468);
 for(let i=0;i<21;i++){
   c.beginPath();c.ellipse(0,0,r*(1.61+i*.069),r*(.874+i*.015),.006*i,0,turn);
   c.lineWidth=i%7===0?.97:.53;c.strokeStyle=i%7===0?'#c1ae6f18':'#77cab911';c.stroke();
 }
 for(let i=0;i<7;i++)disc(c,0,0,r*[1.024,1.036,1.051,1.074,1.102,1.113,1.312][i],null,i===0?'#eda34f39':'#d4b3711e',.81);
 for(let i=0;i<288;i++){
   let a=i*turn/288,u=i%12===0;
   stroke(c,r*1.075*cos(a),r*1.075*sin(a),r*(u?1.112:1.084)*cos(a),r*(u?1.112:1.084)*sin(a),u?'#dbbb724b':'#dbbb7229',u?.85:.63);
 }
 for(let i=0;i<4800;i++){
   let a=rng()*turn,d=r*(.87+Math.pow(rng(),2.27)*2.1),s=rng()**6;
   let alpha=(.032+s*.69)*exp(-.421*(d/r));
   if(s>.97&&rng()<.31)glint(c,light,d*cos(a),d*sin(a),2.3+s*4,alpha*.86);
   disc(c,d*cos(a),d*sin(a),.18+s*.84,'rgba(234,190,113,'+alpha+')');
 }
 c.restore();
 let shade=c.createLinearGradient(0,0,w,0);
 shade.addColorStop(0,'#030b10ad');shade.addColorStop(.32,'#02050975');shade.addColorStop(.62,'#060d1000');shade.addColorStop(1,'#08070920');
 c.fillStyle=shade;c.fillRect(0,0,w,h);
 const grain=document.createElement('canvas');grain.height=grain.width=226;
 let v=grain.getContext('2d'),px=v.createImageData(226,226);
 for(let i=0;i<px.data.length;i+=4){
   let level=Math.floor(255*rng());
   px.data[i]=level;px.data[i+1]=level;px.data[i+2]=level;px.data[i+3]=5;
 }
 v.putImageData(px,0,0);
 c.fillStyle=c.createPattern(grain,'repeat');c.fillRect(0,0,w,h);
}
function fit(){
 const ratio=Math.max(1,Math.min(2,devicePixelRatio||1));
 const logical=Q.getBoundingClientRect().width;
 const dim=Math.max(240,Math.min(1520,Math.round(logical*Math.max(1.45,ratio))));
 if(dim!==canvasSize){
   canvasSize=dim;Q.width=Q.height=dim;
   buf=windowPane(dim,plate);
 }
 E.setTransform(dim/2,0,0,dim/2,dim/2,dim/2);
 T.width=Math.round(T.clientWidth*ratio);T.height=Math.round(T.clientHeight*ratio);
 C.canvas.width=Math.round(innerWidth*ratio);C.canvas.height=Math.round(innerHeight*ratio);
 backgroundPlate();if(ready)draw();
}
function draw(){
 const c=E;
 c.globalAlpha=1;c.globalCompositeOperation='source-over';c.lineCap='round';
 if(mode)clockPicture(c);else rainPicture(c);
 scope();
}
function animate(now){
 let dt=Math.max(0,Math.min((now-then)*.001,.21));
 if(!then)dt=0;
 const sleep=paused||document.hidden||$('notes').open;
 if(dt>=.013||then===0||sleep){
   then=now;
   if(!sleep){
     axis+=dt;
     if(mode)advanceClocks(dt);else advanceRain(state.time+dt*state.scale);
     draw();
   }
 }
 requestAnimationFrame(animate);
}
function notePage(){
 let verses=mode?[
 '透镜、液体、齿轮、飞蛾各有一只钟。每一只都带着同样的两节笔臂。长臂正转一周，短臂反转四周，短臂长约为长臂的七成。五瓣花的形状是我选的。',
 '我给了四只钟不同的初速。它们会轻轻地推拉彼此，一种力偏向齐步，另一种力偏向二比一。它们何时相遇，能不能一直合拍，由这组运动方程决定。',
 '点一下表盘，红色齿轮自身的自由转速会在 1.2 秒内提高到约两倍。看看红点何时再次追上同伴。下方的比值取齿轮的即时转速，除以另三只钟的平均转速。',
 '试试断开传动。即使笔尖还在画同一朵花，声音会怎样？'
 ]:[
 '花园中央有一朵铜花，四周做了小小的金色标记。两行刻痕记下这朵花真正等到的雨滴，和它以为会落下的雨滴。空心圆标记下一次预期。',
 '花只知道自己被碰到的时刻。前三次来不及接，先开花作答。听到第三次，它用落点的次序和时间估一个周期，把下一次的预测向最近那一滴靠拢。它会提前 0.84 个片中秒开始开花。',
 '试着停雨。再次点击表盘，按相仿的节奏敲三次。头两次敲击决定这场雨的时间尺度。停下手，听铜花自己走下去。间隔太乱时，试着重来。',
 '这里取自片中雨场中心的 151 个单元。每朵花的预测都在本地重新计算。片中的雨从中途开始播放，按「重来」可以从第一轮听起。'
 ];
 write('notetitle',mode?'花形是给定的，合拍呢？':'一滴还没落下的雨');
 $('inside').replaceChildren(...verses.map(s=>{let p=document.createElement('p');p.textContent=s;return p}));
 $('notes').showModal();if(audio.ctx&&audio.open)audio.ctx.suspend();
}
function select(i,replay=false){
 mode=i;pointer=null;nextRead=0;
 silence();then=performance.now();
 tab.forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));
 write('number',mode?'第四幕':'第三幕');write('subject',mode?'四只钟的合奏':'听雨的铜花');
 mark('wheel',mode?'四支笔尖和它们留下的五瓣花形轨迹':'片中金属平原的中央，水珠与提前开放的铜花');
 Q.title=mode?'拨动齿轮':'在这里敲击雨滴';
 if(mode)resetClocks(replay?0:26.5);
 else resetRain(replay?72.51:89.6);
 if(ready){
   if(!replay&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
     Q.animate([{opacity:.44},{opacity:1}],{duration:499,easing:'ease-out'});
   }
   fit();
 }
}
function hit(e){
 let box=Q.getBoundingClientRect();
 let x=(e.clientX-box.left)/box.width*2-1,y=(e.clientY-box.top)/box.height*2-1;
 if(x*x+y*y>.976)return null;
 let nearest=2,k=0;
 for(let p of grid){
   let d=(p.x-x)**2+(p.y-y)**2;
   if(d<nearest){nearest=d;k=p.i}
 }
 return {x,y,index:k};
}
function primary(){gesture();autoListen();if(mode)turnWheel(0);else if(state.manual)hand(state.which);else dry();draw()}
function secondary(){
 gesture();autoListen();
 if(mode)turnWheel(1);
 else {silence();if(state.manual)resetRain(72.541);else {resetRain(0,true);$('action').focus({preventScroll:true})}sound('click1',.107)}
 draw();
}
function install(){
 $('son').onclick=()=>{
   moved=true;
   if(paused&&!audio.open)gesture();
   setAudio(!audio.open);
   if(audio.open)sound('key0',.135,.03,1,1);
 };
 $('action').onclick=primary;
 $('other').onclick=secondary;
 $('pause').onclick=()=>setPause(!paused);
 $('reset').onclick=()=>{
   gesture();silence();
   if(!mode&&state.manual){resetRain(0,true);$('action').focus({preventScroll:true});draw()}
   else select(mode,true);
 };
 tab.forEach((b,i)=>b.onclick=()=>{if(mode!==i){gesture();select(i)}});
 $('details').onclick=notePage;$('close').onclick=()=>$('notes').close();
 $('notes').addEventListener('click',e=>{if(e.target===$('notes'))$('notes').close()});
 $('notes').addEventListener('close',()=>{
   then=performance.now();
   if(audio.open&&!paused&&!document.hidden)audio.ctx.resume();
 });
 Q.onpointermove=e=>{pointer=hit(e)};
 Q.onpointerleave=()=>pointer=null;
 Q.onpointerdown=e=>{
   if(e.button!==0)return;
   const p=hit(e);
   if(!p)return;
   e.preventDefault();Q.focus({preventScroll:true});
   gesture();autoListen();
   if(mode)turnWheel(0);
   else hand(p.index);
   draw();
 };
 window.addEventListener('keydown',e=>{
   if($('notes').open||e.altKey||e.metaKey||e.ctrlKey)return;
   if(e.code==='Escape'){setPause(!paused);return}
   if((e.code==='Enter'||e.code==='Space')&&e.target===Q){e.preventDefault();if(!e.repeat){if(mode)primary();else hand(state.manual?state.which:0)}return}
   if(e.code==='Space'&&!mode&&state.manual){
     if(e.target.tagName==='BUTTON'&&e.target.id!=='action')return;
     e.preventDefault();if(!e.repeat){hand(state.which);draw()}return;
   }
   if(e.code==='Space'&&e.target===document.body){e.preventDefault();if(!e.repeat)setPause(!paused)}
 });
 document.addEventListener('visibilitychange',()=>{
   then=performance.now();
   if(audio.ctx){
     if(document.hidden)audio.ctx.suspend();else if(audio.open&&!paused&&!$('notes').open)audio.ctx.resume();
   }
 });
 let next=0;
 window.addEventListener('resize',()=>{clearTimeout(next);next=setTimeout(fit,90)});
}
async function open(){
 const [tiles,gems]=await Promise.all([
   Promise.all(STOCK.plates.map(url=>getIcon(url))),
   getIcon(STOCK.pearls),getIcon(STOCK.ring,$('rim')),getIcon(STOCK.writing,$('signature'))
 ]);
 art=tiles;pearl=gems;
 light=glare('255,189,98');puddle=glare('104,226,255',.92);ghost=glare('206,238,249',.92);
 sparks=['128,184,248','55,216,196','255,85,28','255,221,89'].map(x=>glare(x,.91));
 install();setPause(paused);select(0);ready=true;fit();
 requestAnimationFrame(animate);
}
open().catch(e=>{$('problem').hidden=false;console.error(e)});
})();

