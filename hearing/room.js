'use strict';
const $=id=>document.getElementById(id),all=s=>[...document.querySelectorAll(s)];
const v=$('film'),desk=$('desk'),jacket=$('poster'),F=FPS*DURATION;
const last=(F-.55)/FPS, bound=(x,a,b)=>Math.min(b,Math.max(a,x)),two=n=>('0'+n).slice(-2);
const tc=t=>two(Math.floor(t/60))+':'+two(Math.floor(t%60));
const memo=s=>Math.max(0,Math.min(F-1,Math.floor(s*FPS+.0001)));
const fq=f=>tc(Math.floor(f/FPS))+'.'+two(f%FPS);
function bytes(t){
  if(Uint8Array.fromBase64)return Uint8Array.fromBase64(t);
  const raw=atob(t),x=new Uint8Array(raw.length);for(let i=0;i<x.length;i++)x[i]=raw.charCodeAt(i);return x;
}
const tones=['#e6bd79','#ee9265','#80c5cc','#ddc7ed'];
const reel=VOICES.map((s,i)=>({...s,i,ink:bytes(s.ink),level:1,off:false}));
let index=0,hold=-1,opener=true,selected=null,ready=false,mode=false,solo=-1,mute=false,
 volume=+$('volume').value/100,notifyId=0,moveId=0,seek=null,cold=true,tabbed=false;
const stage=document.querySelector('#aperture'),strip=$('strip');
const pressed=(b,x)=>b.setAttribute('aria-pressed',String(x));
function icon(b,name){b.querySelector('use').setAttribute('href','#p-'+name)}
const form=(tag,cl,p,txt)=>{const n=document.createElement(tag);n.className=cl;if(txt)n.textContent=txt;p.append(n);return n};
function say(t,d=2070){
  clearTimeout(notifyId);$('message').textContent=t;
  $('message').classList.toggle('show',!!t);if(t&&d)notifyId=setTimeout(()=>say(''),d);
}
const find=t=>CONTACTS.findIndex((s,i)=>s.end>t||i===CONTACTS.length-1);
// The playback counter is driven by the video frame, not by a second free-running clock.
// Measure waveform geometry only on layout changes. Each needle has its own layer.
const pointers=new Map(),number=$('now');
let head=0;
function markPointer(i,w){i.style.transform='translateX('+(w*head).toFixed(3)+'px)'}
function stamp(t,force=false){
  const f=memo(t),k=hold>=0?hold:find(t);
  if(force||k!==index){
    index=k;
    const s=CONTACTS[k];
    $('shot').innerHTML='<em>'+s.key+'</em>'+s.title;
    for(const [i,b] of all('.card').entries())b.setAttribute('aria-current',i===k?'true':'false');
  }
  const code=fq(t>=DURATION?F:f);
  if(code!==number.textContent){
    if(number.firstChild.nodeValue!==code.slice(0,5))number.firstChild.nodeValue=code.slice(0,5);
    number.lastChild.firstChild.nodeValue=code.slice(5);
    strip.setAttribute('aria-valuenow',String(f));
    strip.setAttribute('aria-valuetext',code+' '+CONTACTS[k].title);
  }
  head=bound(t/DURATION,0,1);
  for(const [i,w] of pointers)markPointer(i,w);
}
function intro(on){
  opener=on;desk.classList.toggle('credits',on);
  $('nudge').hidden=on||!v.paused||!ready;
  jacket.hidden=!on;$('debut').hidden=!on||!ready;
}
function light(){
  const on=!v.paused&&!v.ended;
  $('nudge').hidden=on||opener||!ready;
  icon($('run'),on?'pause':'play');
  const action=on?'暂停':'播放';
  $('run').title=action+' · 空格';$('run').setAttribute('aria-label',action);
  if(!on){wake();if(!seek)stamp(v.currentTime)}
}
function wake(){
  clearTimeout(moveId);
  desk.classList.remove('dim');
  if(document.fullscreenElement&&!v.paused&&$('mixer').hidden){
    moveId=setTimeout(()=>{
      if(!v.paused&&!seek&&!document.querySelector('dialog[open]')&&!document.querySelector('footer:hover')&&$('mixer').hidden)
        desk.classList.add('dim');
      else if(!v.paused)wake();
    },2350);
  }
}
function lost(str){
  stop();ready=false;v.pause();intro(true);
  $('missing').hidden=false;$('reason').textContent=str;
  $('fmt').textContent='MP4';say('');
}
async function play(){
  if(!ready){$('file').click();return}
  if(mode&&ac?.state!=='running')ac?.resume().catch(()=>{});
  intro(false);
  if(v.ended||v.currentTime>=DURATION-.001)v.currentTime=hold>=0?CONTACTS[hold].start:0;
  try{await v.play()}catch(e){if(e.name!=='AbortError')say('点一下播放继续。')}
}
function toggle(){if(waiting){resumeAfterLoad=!resumeAfterLoad;return}if(v.paused)play();else v.pause()}
function loop(k){
  hold=k;
  pressed($('loop'),k>=0);
  $('loop').title=k<0?'只循环这一镜 · L':'取消循环 · L';
  paint(strip);stamp(v.currentTime,true);
}
function at(t,follow=true){
  if(!ready)return;
  t=bound(t,0,last);cold=true;
  if(hold>=0&&follow&&find(t)!==hold)loop(find(t));
  intro(false);stop();v.currentTime=t;stamp(t);
}
function go(k,autoplay=true){
  if(!ready){$('file').click();return}
  k=bound(k,0,CONTACTS.length-1);
  if(hold>=0)loop(k);
  at(CONTACTS[k].start);
  if(autoplay&&!waiting)play();
}
function step(n){
  if(!ready)return;
  v.pause();
  const f=v.ended?F:memo(v.currentTime);
  const next=bound(f+n,0,F-1);
  at((next+.14)/FPS);
}
function jump(dir){
  if(!ready)return;
  const k=dir<0&&v.currentTime>CONTACTS[index].start+1.5?index:index+dir;
  go(bound(k,0,CONTACTS.length-1),!v.paused||opener);
}
// A four-track deck. Original film audio stays on its own media clock.
// Its image is always the transport. AudioBufferSource.start is scheduled
// against the *speaker's* position, not the time at the far end of the queue.
let ac=null,master=null,promise=null,waiting=false,resumeAfterLoad=false,runset=null,dropCount=0,errors=0,rewinds=0;
const gains=[],buffers=[];
function sounding(i){return solo<0?!reel[i].off:solo===i}
function glide(param,value,t=.009){param.cancelScheduledValues(ac.currentTime);param.setTargetAtTime(value,ac.currentTime,t)}
function controls(){
  v.volume=volume;v.muted=mute||mode;
  const quiet=mute||volume===0;
  icon($('mute'),quiet?'silent':'speaker');$('mute').title=quiet?'恢复声音 · M':'静音 · M';
  $('mute').setAttribute('aria-label',quiet?'恢复声音':'静音');
  $('volume').style.setProperty('--val',(mute?0:100*volume)+'%');
  if(master)glide(master.gain,quiet?0:volume);
  for(const s of reel){
    if(gains[s.i])glide(gains[s.i].gain,sounding(s.i)?s.level:0);
    const row=$('row'+s.i),a=row.querySelector('.solo'),b=row.querySelector('.gag');
    const audible=sounding(s.i);
    pressed(a,solo===s.i);pressed(b,!audible);
    a.title=(solo===s.i?'退出独听':'只听')+' · '+s.name;
    const muteName=(audible?'关掉':'打开')+' · '+s.name;
    b.title=muteName;b.setAttribute('aria-label',muteName);
    icon(b,audible?'speaker':'silent');
    const r=row.querySelector('input'),val=Math.round(s.level*100);
    r.value=val;r.style.setProperty('--val',val+'%');r.setAttribute('aria-valuetext',val+'%');
    row.querySelector('.pct').textContent=val;
    row.querySelector('.wave').classList.toggle('quiet',!audible||val===0);
  }
  pressed($('main'),!mode&&!waiting);pressed($('separate'),mode||waiting);
  $('stems').classList.toggle('changed',mode);
  $('legend').textContent=waiting?'正在载入':mode?(solo>=0?'独听中':'点轨名独听'):'点轨名独听';
}
function stop(){
  dropCount=0;
  if(!runset)return;
  const {nodes,bus}=runset;
  runset=null;
  const now=ac.currentTime;
  bus.gain.cancelScheduledValues(now);bus.gain.setTargetAtTime(0,now,.003);
  for(const n of nodes){try{n.stop(now+.021)}catch{}}
  setTimeout(()=>{for(const n of nodes)n.disconnect();bus.disconnect()},100);
}
function ear(){
  if(ac.getOutputTimestamp){
    const s=ac.getOutputTimestamp(),ms=performance.now()-s.performanceTime;
    if(s.contextTime>0&&ms>=-30&&ms<100)return Math.min(ac.currentTime,s.contextTime+ms/1000);
  }
  return ac.currentTime-(ac.outputLatency||0)-(ac.baseLatency||.008);
}
function start(){
  if(!mode||runset||v.paused||v.ended||v.seeking||v.readyState<2||ac.state!=='running')return;
  const audible=ear(),when=ac.currentTime+.008;
  // On a fresh play/seek both clocks have to clear the speaker queue.
  // While splicing in over an already rolling take the picture is live.
  const ahead=when-audible-(cold?ac.outputLatency||0:0);
  const where=v.currentTime+bound(ahead,0,.55);
  cold=false;
  if(where>=DURATION)return;
  const nodes=[],bus=ac.createGain();
  bus.gain.value=0;
  // Each channel has its own smooth fader. This bus fades the whole take.
  const temps=[];
  for(let i=0;i<4;i++){
    const n=ac.createBufferSource(),t=ac.createGain();n.buffer=buffers[i];n.connect(t);t.connect(gains[i]);
    t.gain.value=0;temps.push(t);nodes.push(n);
  }
  // A control signal drives all four splice envelopes in sample lockstep.
  const env=ac.createConstantSource();env.offset.value=1;env.connect(bus);
  for(const t of temps)bus.connect(t.gain);
  bus.gain.setValueAtTime(0,when);bus.gain.linearRampToValueAtTime(1,when+.010);
  env.start(when);
  for(const n of nodes)n.start(when,where);
  nodes.push(env);
  runset={nodes,bus,when,where};rewinds++;
}
function delta(){return runset?runset.where+(ear()-runset.when)-v.currentTime:0}
function motor(){
  if(!mode||v.paused||v.seeking||v.ended)return;
  if(!runset){start();return}
  if(ac.currentTime-runset.when<.1)return;
  const d=delta();
  if(Math.abs(d)>.029)dropCount++;else dropCount=0;
  if(dropCount>7){errors++;cold=false;stop();start()}
}
async function openDesk(){
  if(!ac){
    ac=new AudioContext({sampleRate:SR,latencyHint:'interactive'});
    master=ac.createGain();master.connect(ac.destination);
    for(const x of reel){const g=ac.createGain();g.connect(master);gains.push(g)}
    ac.onstatechange=()=>{if(ac.state==='running')start();else stop()};
  }
  if(ac.state!=='running')await ac.resume();
  for(const s of reel){
    if(buffers[s.i])continue;
    say('分轨载入　'+(s.i+1)+' / 4',0);
    const tag=$('stem'+s.i);
    const buf=await ac.decodeAudioData(bytes(tag.textContent).buffer);
    if(buf.numberOfChannels!==2||Math.abs(buf.duration-DURATION)>.05)
      throw new Error('解码长度不匹配');
    buffers[s.i]=buf;tag.remove();
  }
}
async function split(){
  if(mode||waiting)return promise;
  if(buffers.length===4&&ac?.state==='running'){
    mode=true;cold=v.paused||v.seeking;
    controls();start();return;
  }
  waiting=true;
  resumeAfterLoad=!v.paused;
  if(resumeAfterLoad)v.pause();
  controls();
  promise=(async()=>{
    try{
      await openDesk();
      mode=true;say('');
    }catch(e){
      mode=false;
      say('此浏览器无法分轨试听，已保留影片原声。',4000);
    }finally{
      waiting=false;controls();
      if(resumeAfterLoad&&ready&&!document.querySelector('dialog[open]'))await play();
    }
  })();
  return promise;
}
function original(){
  if(waiting)return;
  stop();mode=false;controls();
}
function rack(open){
  $('mixer').hidden=!open;
  desk.classList.toggle('openMix',open);$('stems').setAttribute('aria-expanded',String(open));
  if(open){wake();for(const lane of all('.track .wave'))paint(lane)}
}
function clear(){
  solo=-1;for(const t of reel){t.off=false;t.level=1}
  controls();
}
async function cue(n){
  if(!ready){$('file').click();return}
  const picks=[[116,[0,1,1,1]],[171,[0,1,0,1]],[194,[0,1,.64,1]]];
  const [time,mix]=picks[n];
  returnOnClose=false;
  for(const d of all('dialog[open]'))d.close();
  v.pause();loop(-1);rack(true);clear();
  for(const s of reel){s.off=mix[s.i]===0;s.level=mix[s.i]||1}
  controls();at(time);await split();
  if(!waiting)play();
}

// An overview and four stereo traces. Each bin covers at least one complete
// picture frame. Left and right peak envelopes are drawn above and below.
function paint(lane){
  if(!lane)return;
  const c=lane.firstElementChild;
  const {width:w,height:h}=lane.getBoundingClientRect();
  const needle=lane.querySelector('.needle');
  if(w<1||h<1){pointers.delete(needle);return}
  const width=lane===strip?w:w-1;
  pointers.set(needle,width);
  markPointer(needle,width);
  const ratio=Math.min(devicePixelRatio||1,3);
  c.width=Math.ceil(w*ratio);c.height=Math.ceil(h*ratio);
  const g=c.getContext('2d');g.scale(ratio,ratio);
  const mid=h*.51,overview=lane===strip;
  const a=overview?reel:[reel[+lane.dataset.i]];
  if(overview&&hold>=0){
    const s=CONTACTS[hold];
    g.fillStyle='#e6bb7536';g.fillRect(s.start*w/DURATION,0,(s.end-s.start)*w/DURATION,h);
  }
  const unit=overview?1.55:1.35;
  g.fillStyle=overview?'#9b8774':tones[a[0].i];
  for(let j=0;j<w;j+=unit){
    let top=0,bottom=0;
    const stop=Math.min(F,Math.ceil((j+unit)*F/w));
    for(let f=Math.floor(j*F/w);f<stop;f++){
      for(const s of a){top=Math.max(top,s.ink[f*2]);bottom=Math.max(bottom,s.ink[f*2+1])}
    }
    const k=.535*h/255;
    g.fillRect(j,mid-top*k,unit-.33,Math.max(.5,(top+bottom)*k));
  }
  for(const s of CONTACTS){
    const x=Math.round(s.start*w/DURATION)+.5;
    const act=s.key.endsWith('01');
    g.fillStyle=act?(overview?'#cdb68ccb':'#cdb68c66'):(overview?'#fdf1cd65':'#fdf1cd16');
    g.fillRect(x,0,act?1:.7,act?h:h*(overview?.27:1));
  }
}
const sizes=new ResizeObserver(arr=>{for(const e of arr)paint(e.target)});
function hit(e,lane){
  const r=lane.getBoundingClientRect();
  return bound((e.clientX-r.left)/r.width*DURATION,0,last);
}
function shuttle(lane){
  sizes.observe(lane);
  lane.addEventListener('pointerdown',e=>{
    if(!ready||!e.isPrimary||e.button!==0||seek||waiting)return;
    const t=hit(e,lane);
    seek={id:e.pointerId,rolling:!v.paused,t};
    v.pause();lane.setPointerCapture(e.pointerId);
    at(t);e.preventDefault();
  });
  lane.addEventListener('pointermove',e=>{
    if(!e.isPrimary)return;
    const t=hit(e,lane);
    if(seek&&seek.id===e.pointerId){
      seek.t=t;
      if(Math.abs(v.currentTime-t)>.018&&!v.seeking)at(t);
      stamp(t);
    }
    if(lane===strip){
      const tip=$('hint'),s=CONTACTS[find(t)];
      tip.textContent=fq(memo(t))+'　'+s.title;
      tip.style.display='block';
      tip.style.left=bound(t/DURATION*strip.clientWidth-tip.offsetWidth/2,0,strip.clientWidth-tip.offsetWidth)+'px';
    }
  });
  function release(e){
    $('hint').style.display='none';
    if(seek&&e.pointerId===seek.id){
      const {rolling,t}=seek;seek=null;at(t);
      if(rolling)play();
    }
  }
  lane.addEventListener('pointerleave',()=>{$('hint').style.display='none'});
  for(const ev of ['pointerup','pointercancel','lostpointercapture'])lane.addEventListener(ev,release);
}
shuttle(strip);strip.setAttribute('aria-valuemin','0');strip.setAttribute('aria-valuemax',F-1);
for(const s of reel){
  const row=form('div','track',$('reels'));row.id='row'+s.i;
  row.style.setProperty('--tone',tones[s.i]);
  const a=form('button','solo',row);
  form('em','',a,two(s.i+1));a.append(s.name);
  const b=form('button','gag',row);b.innerHTML='<svg><use href="#p-speaker"/></svg>';
  const lane=form('div','wave',row);lane.dataset.i=s.i;
  lane.innerHTML='<canvas></canvas><i class="needle"></i>';
  shuttle(lane);
  const range=form('input','',row);range.type='range';range.min=0;range.max=100;range.value=100;
  range.setAttribute('aria-label',s.name+'音量');range.title=s.name+' · 双击复原';
  form('span','pct',row);
  a.onclick=()=>{solo=solo===s.i?-1:s.i;controls();split()};
  b.onclick=()=>{
    if(solo>=0){
      for(const t of reel)t.off=solo!==t.i;
      solo=-1;
    }
    s.off=!s.off;controls();split();
  };
  range.oninput=()=>{s.level=+range.value/100;controls();split()};
  range.ondblclick=()=>{s.level=1;controls();split()};
}
let group,returnOnClose=false,chosen=null;
const acts=[['I','回答'],['II','分裂'],['III','地雨'],['IV','重逢'],['V','返回']];
for(const [i,s] of CONTACTS.entries()){
  if(s.key.endsWith('01')){
    const [r,n]=acts['ABRCD'.indexOf(s.key[0])];
    const title=form('h3','',$('list'));form('span','',title,r);title.append(n);
    group=form('div','act',$('list'));
  }
  const card=form('button','card',group);
  const pic=form('img','',card);pic.src=s.photo;pic.alt='';
  form('time','',card,tc(s.start));form('em','',card,s.key);card.append(s.title);
  card.onclick=()=>{chosen=i;returnOnClose=false;$('gallery').close()};
}
function volumeToggle(){
  if(!volume){volume=.8;$('volume').value=80;mute=false}else mute=!mute;
  controls();
}
v.addEventListener('error',()=>{
  lost(selected?'无法播放这个文件。可尝试 H.264 的 HD 版。':'请把听片室和 HD 版放在同一文件夹，或从本机选择影片。');
});
v.onloadedmetadata=()=>{
  if(!isFinite(v.duration)||Math.abs(v.duration-DURATION)>.056||Math.abs(v.videoWidth/v.videoHeight-2.4)>.01){
    lost('本页对应 3 分 38 秒的宽银幕版本，请选择相应影片。');return;
  }
  ready=true;
  $('fmt').textContent=v.videoWidth>=3000?'4K':'HD';
  intro(true);$('missing').hidden=true;
  stamp(0,true);
};
v.onplaying=()=>{intro(false);light();start();wake()};
v.onplay=()=>{if(!runset)cold=true;intro(false);light()};
v.onpause=()=>{cold=true;stop();light()};
v.onwaiting=v.onseeking=()=>{cold=true;stop()};
v.onseeked=()=>{if(!seek)stamp(v.currentTime);start()};
v.onended=()=>{stop();light();if(hold>=0)go(hold)};
v.onratechange=()=>{if(v.playbackRate!==1)v.playbackRate=1};
$('file').onchange=e=>{
  const file=e.target.files[0];if(!file)return;
  v.pause();stop();loop(-1);ready=false;
  if(selected)URL.revokeObjectURL(selected);
  selected=URL.createObjectURL(file);
  v.src=selected;v.load();e.target.value='';say('');
};
$('choose').onclick=$('locate').onclick=()=>{$('file').click()};
$('debut').onclick=e=>{e.stopPropagation();if(!waiting)play()};
stage.onclick=e=>{if(ready&&e.target===v)toggle()};
$('main').onclick=original;$('separate').onclick=split;
$('stems').onclick=()=>rack($('mixer').hidden);$('clear').onclick=()=>clear();
$('run').onclick=toggle;$('prev').onclick=()=>jump(-1);$('next').onclick=()=>jump(1);
$('stepBack').onclick=$('left').onclick=()=>step(-1);
$('stepAhead').onclick=$('right').onclick=()=>step(1);
$('loop').onclick=()=>{
  loop(hold<0?index:-1);
  say(hold<0?'循环已关闭':'循环　'+CONTACTS[index].title,1080);
};
$('volume').oninput=e=>{volume=+e.target.value/100;mute=false;controls()};
$('mute').onclick=volumeToggle;
for(const b of all('[data-cue]'))b.onclick=()=>cue(+b.dataset.cue);
function view(id){
  returnOnClose=!v.paused;v.pause();wake();
  const d=$(id);d.showModal();
  d.scrollTop=0;
  if(id==='gallery'){
    const card=d.querySelector('[aria-current=true]');
    if(card){card.focus({preventScroll:true});card.scrollIntoView({block:'center'})}
  }
}
$('help').onclick=()=>view('book');$('takes').onclick=()=>view('gallery');
function getMark(s){
  const m=/^(\d{2}):?(\d{2})\.?(\d{2})$/.exec(s.trim());
  if(!m||+m[2]>=60||+m[3]>=FPS)return -1;
  const f=(60*Number(m[1])+Number(m[2]))*FPS+Number(m[3]);
  return f<F?f:-1;
}
function refreshMark(){
  const n=getMark($('mark').value),valid=n>=0;
  $('land').disabled=!valid||!ready;
  $('remake').hidden=!valid;
  $('mark').setAttribute('aria-invalid',String(!valid));
  $('command').value=valid?'python -B build.py frame Astra-frames --at '+fq(n):'';
  if(valid){
    const s=CONTACTS[find(n/FPS)];
    $('marked').textContent=s.key+'　'+s.title+'　 ·　'+fq(n);
  }else $('marked').textContent='输入六位数字，范围 00:00.00 至 03:37.23';
  return n;
}
$('pickTime').onclick=()=>{
  view('locator');
  $('mark').value=fq(memo(v.currentTime));
  $('remake').open=false;refreshMark();
  $('mark').select();
};
$('mark').oninput=refreshMark;
$('mark').onchange=()=>{
  const n=refreshMark();
  if(n>=0)$('mark').value=fq(n);
};
$('goFrame').onsubmit=e=>{
  e.preventDefault();
  const n=refreshMark();
  if(n<0||!ready)return;
  returnOnClose=false;
  $('locator').close();
  at((n+.14)/FPS);
};
$('command').onclick=e=>e.currentTarget.select();
for(const d of all('dialog')){
  d.querySelector('.dismiss').onclick=()=>d.close();
  d.addEventListener('click',e=>{
    if(e.target!==d)return;
    const r=d.getBoundingClientRect();
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)d.close();
  });
  d.onclose=()=>{
    if(chosen!==null){const k=chosen;chosen=null;go(k);return}
    if(returnOnClose&&!waiting)play();
    returnOnClose=false;
  };
}
$('expand').onclick=async()=>{
  try{
    if(document.fullscreenElement)await document.exitFullscreen();
    else if(desk.requestFullscreen)await desk.requestFullscreen();
    else if(v.webkitEnterFullscreen){original();v.webkitEnterFullscreen()}
    else say('这个浏览器不支持全屏。');
  }catch{say('这个浏览器没有进入全屏。')}
};
document.onfullscreenchange=()=>{
  const full=!!document.fullscreenElement;
  icon($('expand'),full?'normal':'full');wake();
  $('expand').title=(full?'退出全屏':'全屏')+' · F';
};
document.addEventListener('keydown',e=>{
  if(e.key==='Tab')tabbed=true;
  if(e.altKey||e.metaKey||e.ctrlKey||document.querySelector('dialog[open]'))return;
  const key=e.key.toLowerCase();
  if(e.target instanceof HTMLInputElement&&(key.startsWith('arrow')||key==='home'||key==='end'))return;
  if(tabbed&&key===' '&&e.target instanceof HTMLButtonElement&&e.target.matches(':focus-visible')&&e.target.id!=='run')return;
  if(key==='arrowleft'||key==='arrowright'){
    const dir=key==='arrowleft'?-1:1;
    if(e.shiftKey)jump(dir);else step(dir);
  }else if(key==='home')at(0);
  else if(key==='end'){v.pause();at(last)}
  else if(key===' '||key==='k')toggle();
  else if(Object.hasOwn({t:1,c:1,l:1,m:1,f:1,g:1},key))$(({t:'stems',c:'takes',l:'loop',m:'mute',f:'expand',g:'pickTime'})[key]).click();
  else return;
  e.preventDefault();wake();
});
desk.addEventListener('pointerdown',()=>{tabbed=false});
for(const n of ['pointermove','pointerdown','focusin'])desk.addEventListener(n,wake);
const perFrame=typeof v.requestVideoFrameCallback==='function';
if(perFrame){
  v.requestVideoFrameCallback(function shown(_,m){
    if(!document.hidden&&!v.paused&&!v.seeking&&!seek&&ready&&Math.abs(m.mediaTime-v.currentTime)<.16)
      stamp(m.mediaTime);
    v.requestVideoFrameCallback(shown);
  });
}
// Audio drift and loop ends still follow the media clock on every display refresh.
function advance(){
  const t=v.currentTime;
  if(hold>=0&&!v.paused&&!v.seeking&&!seek&&t>=CONTACTS[hold].end-.005)at(CONTACTS[hold].start,false);
  else if(!perFrame&&!seek&&ready&&!v.paused)stamp(t);
  motor();
}
function draw(){if(!document.hidden)advance();requestAnimationFrame(draw)}
document.addEventListener('visibilitychange',()=>{if(document.hidden&&mode&&!v.paused)v.pause()});
window.addEventListener('pagehide',()=>{stop();v.pause()});
stamp(0,true);controls();intro(true);draw();v.src=MOVIE;

