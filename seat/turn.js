// One hall, one fixed sculpture. Only the view moves.
let W,H,D,mid,front,draw=choose()
const stars=$('stars'),silk=$('silk'),passage=$('passage'),room=$('room')
const high=silk.getContext('2d'),low=stars.getContext('2d')
const reduce=window.matchMedia('(prefers-reduced-motion: reduce)')
const R=seedRand(1997),embers=Array.from({length:790},()=>[(R()-.5)*20,R()*17-8,(R()-.5)*8.86,.43+R()*.71,R()])
let destination=0,altitude=0,yaw=0,pitch=0,last=-1,time=0,clock=0
let finger=null,anim=null,tour=null,back=false,rest=0,user=false
function shape(){
  const w=W=room.clientWidth,h=H=room.clientHeight
  D=min(max(1,window.devicePixelRatio||1)*1.37,2.67,3584/max(w,h),sqrt(5100000/(w*h)))
  if($('brass').dataset.light==='canvas')D=min(2.14,D)
  const shape=w/h,px=shape<=.75?.42:shape<=1.2?.44:.456
  mid=px*h
  front=min(w*.785/6.13,h*(shape<=.75?.486:shape<=1.2?.533:.599)/6.10)
  for(const id of ['stars','brass','silk']){
    const c=$(id)
    c.width=round(w*D);c.height=round(h*D)
  }
  for(const c of [low,high])c.setTransform(D,0,0,D,0,0)
  awaken()
}
function state(){
  const c=cos(yaw),s=sin(yaw),u=cos(pitch),v=sin(pitch)
  const m=[c,s*u,s*v,-s,c*u,c*v,0,-v,u]
  const dull=abs(sin(.5*yaw))
  // Keep all seven strokes in frame as the apparent width changes at the side.
  let extentX=3.17,extentY=3.15
  for(let j=0;j<P.length;j+=13*5){
    const x=P[j],y=P[j+1],z=P[j+2],f=24/(24+x*m[1]+y*m[4]+z*m[7])
    extentX=max(extentX,abs(f*(x*c-y*s)));extentY=max(extentY,abs(f*(x*m[2]+y*m[5]+z*u)))
  }
  const sc=min(front*(1.-.06*dull),.446*W/extentX,(W/H<=1.2?.27:.313)*H/extentY)
  return {w:W,h:H,matrix:m,sc,mid,t:time,yaw,pitch}
}
function pool(g,x,y,r,rgb,k){
 const a=g.createRadialGradient(x,y,0,x,y,r)
 const s='rgba('+rgb+','
 a.addColorStop(0,s+k+')');a.addColorStop(.126,s+k*.72+')')
 a.addColorStop(.458,s+k*.173+')');a.addColorStop(1,s+'0)')
 g.fillStyle=a;g.fillRect(x-r,y-r,r*2,r*2)
}
function echo(g,x0,y0,x1,y1,col,lw){
 g.strokeStyle=col;g.lineWidth=lw;g.beginPath();g.moveTo(x0,y0);g.lineTo(x1,y1);g.stroke()
}
function mechanics(s){
 const g=low,m=s.matrix,f=s.sc
 g.clearRect(0,0,W,H)
 const a=abs(sin(yaw)),c=cos(yaw)
 const blend=smooth(.5+.77*c),copper=[54+round(187*blend),174-round(54*blend),167-round(125*blend)].join(",")
 const bow=sin(pitch)*.6
 pool(g,W*.5,mid,front*5.7,copper,.17)
 // The 190 wires terminate in the fixed balconies. Each end at the pen is
 // attached to its original plate. The remote end is paid out while turning.
 g.lineWidth=max(.36,.0061*f)
 for(let part=0;part<3;part++){
   g.globalAlpha=1.-.4*a*a
   g.strokeStyle=['rgba(255,184,101,.34)','rgba(247,161,78,.17)','rgba(120,197,202,.128)'][part]
   g.beginPath()
   for(let j=part;j<190;j+=3){
     const k=j*72,r=project(s,wires[k],wires[k+1],wires[k+2])
     g.moveTo(r[0],r[1])
     for(let i=1;i<24;i++){
       const b=k+3*i,x=wires[b],y=wires[b+1],z=wires[b+2],t=i/23
       const glide=smooth(t*1.19)
       const q=project(s,x,y,z),d=clamp(24./(24+y),.5,1.23)
       const X=W/2+x*front*d*(1.35+.51*t)
       const Y=mid-front*d*(z*(1.+.44*t)+bow*.4)
       g.lineTo(q[0]+(X-q[0])*glide,q[1]+(Y-q[1])*glide)
     }
   }
   g.stroke()
 }
 // Return rods. Their physical lengths are compressed on this small model.
 g.globalAlpha=1.
 g.strokeStyle='rgba(233,147,63,.238)';g.lineWidth=max(.45,.0056*f)
 g.beginPath()
 for(const j of rods){
    const k=13*j,x=P[k],y=P[k+1],z=P[k+2]
    const r=project(s,x,y,z),p=project(s,x,y+(10-y)*.27,z)
    g.moveTo(...r.slice(0,2));g.lineTo(...p.slice(0,2))
 }
 g.stroke()
 // Broad, out-of-focus gilt in the hall. The hairline is drawn over it.
 const p=front/108
 g.fillStyle='rgba('+copper+','+(.25+.33*a*a)+')'
 for(let j=0;j<P.length;j+=91){
   const r=project(s,P[j],P[j+1],P[j+2])
   g.beginPath();g.arc(r[0],r[1],max(.8,3.75*p),0,tau);g.fill()
 }
}
function dust(s){
 const h=high
 h.clearRect(0,0,W,H)
 const r=project(s,ruby[0],ruby[1],ruby[2])
 const yes=smooth((cos(yaw)+.14)*1.13)
 if(yes>0){
   h.globalCompositeOperation='lighter'
   pool(h,r[0],r[1],front*.669,'255,43,3',.37*yes)
   h.globalCompositeOperation='source-over'
 }
 for(let j=0;j<embers.length;j++){
    const [x,y,z,r,f]=embers[j],p=project(s,x,y,z)
    if(p[0]<0||p[0]>W||p[1]<0||p[1]>H)continue
    const sz=max(.395,r*r*s.sc*.0095),glint=.54+.4*sin(f*54+1.45*yaw+.45*s.t)
    h.fillStyle=(f>.15?'rgba(255,200,115,':'rgba(164,216,240,')+glint*(j%5===0?1:.55)+')'
    h.beginPath();h.arc(p[0],p[1],sz,0,tau);h.fill()
    if(f>.94&&glint>.65){
      pool(h,p[0],p[1],sz*9,'255,169,63',.51*glint)
      echo(h,p[0]-4*sz,p[1],p[0]+4*sz,p[1],'#ffd78075',.526)
    }
 }
}
function paint(){
 const s=state()
 $('hall').style.transform='translate(calc(-50% + '+(-sin(yaw)*1.3).toFixed(2)+'%), calc(-50% + '+(sin(pitch)*1.48).toFixed(2)+'%))'
 mechanics(s);draw(s);dust(s)
 const deg=round(yaw*180/pi),tilt=round(pitch*180/pi)
 const side=((deg%360)+540)%360-180
 const away=side!==0||tilt!==0
 if(away){
   $('az').textContent=(side===-180?'180':String(side).replace('-','−'))+'°　·　'+String(tilt).replace('-','−')+'°'
 }
 room.classList.toggle('away',away)
 room.classList.toggle('seen',user||away)
}
function awaken(){
 if(!anim)anim=requestAnimationFrame(render)
}
function endShow(){
 tour=null
 $('run').setAttribute('aria-pressed','false')
 $('run').querySelector('span').textContent='环视'
 $('run').title='放映一次 · 空格'
}
function reset(){
 endShow()
 user=true
 destination=round(yaw/tau)*tau;altitude=0
 back=true
 awaken()
}
function survey(){
 if(tour){endShow();destination=yaw;altitude=pitch;return}
 $('run').setAttribute('aria-pressed','true')
 $('run').querySelector('span').textContent='停下'
 $('run').title='停在这里 · 空格'
 user=true
 back=false
 tour={start:clock,a:yaw,b:pitch,delta:tau*(1+round(yaw/tau))-yaw}
 awaken()
}
function render(stamp){
 anim=null
 let dt=last<0?1/60:clamp((stamp-last)*.001,0,.076);last=stamp
 if($('cover').open||document.hidden)return
 clock+=dt
 let t=tour
 if(t){
   let u=clamp((clock-t.start)/17.1)
   const v=.73*u+.27*smooth(u)
   yaw=destination=t.a+v*t.delta
   pitch=altitude=t.b*(1-smooth(u*4))+.414*sin(v*tau)*sin(v*pi)+.16*sin(v*2*tau)
   if(u===1){endShow();reset()}
 }else{
   let alpha=reduce.matches?1:1-Math.exp(-dt*(finger?32:back?5.38:12.48))
   yaw+=(destination-yaw)*alpha;pitch+=(altitude-pitch)*alpha
   if(abs(destination-yaw)<.00009)yaw=destination
   if(abs(altitude-pitch)<.00009)pitch=altitude
 }
 if(!reduce.matches)time+=dt
 paint()
 const active=finger||tour||yaw!==destination||pitch!==altitude
 if(active)rest=0
 else rest+=dt
 if((active&&!finger)||yaw!==destination||pitch!==altitude||(!reduce.matches&&!finger&&rest<.39))awaken()
 else last=-1
}
function moving(){
 user=true;back=false;endShow();awaken()
}
passage.addEventListener('pointerdown',e=>{
 if(finger||e.button!==0)return
 e.preventDefault();moving()
 passage.setPointerCapture(e.pointerId);passage.classList.add('drag')
 finger={id:e.pointerId,x:e.clientX,y:e.clientY,a:yaw,b:pitch,deg:0}
 destination=yaw;altitude=pitch
})
passage.addEventListener('pointermove',e=>{
 if(!finger||e.pointerId!==finger.id)return
 const dx=e.clientX-finger.x,dy=e.clientY-finger.y
 finger.deg=max(finger.deg,abs(dx)+abs(dy))
 const aperture=min(W,H*1.39)
 destination=finger.a+pi*1.376*dx/aperture
 altitude=clamp(finger.b+dy*2.7/min(H,W*1.245),-1.353,1.353)
 awaken()
})
function leave(e){
 if(!finger||e.pointerId!==finger.id)return
 passage.classList.remove('drag')
 const tap=finger.deg<5
 finger=null
 if(tap&&e.type==='pointerup'){
   if(abs(yaw-round(yaw/tau)*tau)>.053||abs(pitch)>.045)reset()
   else{destination+=pi*.349;altitude=.164}
 }
 awaken()
}
for(const kind of ['pointerup','pointercancel','lostpointercapture'])passage.addEventListener(kind,leave)
$('return').onclick=reset;$('run').onclick=survey
$('story').onclick=()=>{endShow();$('cover').showModal()}
$('cover').addEventListener('close',()=>{last=-1;awaken()})
$('close').onclick=()=>$('cover').close()
$('cover').addEventListener('click',e=>{if(e.target===$('cover'))$('cover').close()})
async function full(){
 try{if(document.fullscreenElement)await document.exitFullscreen();else if(document.fullscreenEnabled)await document.documentElement.requestFullscreen()}
 catch(e){$('expand').hidden=true}
}
$('expand').hidden=!document.fullscreenEnabled;$('expand').onclick=full
document.addEventListener('fullscreenchange',()=>{
 const label=document.fullscreenElement?'退出全屏':'全屏'
 $('expand').setAttribute('aria-label',label);$('expand').title=label+' · F'
})
window.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||$('cover').open)return
 if((e.code==='Enter'||e.code==='Space')&&document.activeElement.tagName==='BUTTON')return
 if(e.key==='Home'||e.key==='Enter'||e.key==='0')reset()
 else if(e.code==='Space'){if(!e.repeat)survey()}
 else if(e.code==='KeyF'){if(!e.repeat)full()}
 else if(/^Arrow(Left|Right|Up|Down)$/.test(e.key)){
   moving()
   const d=(e.shiftKey?1:9)*pi/180
   if(e.key==='ArrowLeft')destination-=d
   if(e.key==='ArrowRight')destination+=d
   if(e.key==='ArrowUp')altitude=clamp(altitude-d,-1.353,1.353)
   if(e.key==='ArrowDown')altitude=clamp(altitude+d,-1.353,1.353)
 }else return
 e.preventDefault()
})
document.addEventListener('visibilitychange',()=>{last=-1;if(!document.hidden)awaken()})
$('brass').addEventListener('webglcontextlost',e=>{e.preventDefault()})
$('brass').addEventListener('webglcontextrestored',()=>{draw=choose();shape()})
window.addEventListener('resize',shape)
shape()
