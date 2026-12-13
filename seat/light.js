// A05, exposure 75. The actor stands still. Turn the entire object in its own hall.
const $ = id => document.getElementById(id)
const tau=2*Math.PI, pi=Math.PI
const {sin,cos,abs,sqrt,max,min,floor,round,pow} = Math
const clamp=(x,a=0,b=1)=>min(b,max(a,x))
const smooth=x=>clamp(x)*clamp(x)*(3-2*clamp(x))
function vector(s){
 const a=atob(s), out=new Uint8Array(a.length)
 for(let i=0;i<a.length;i++)out[i]=a.charCodeAt(i)
 return new Float32Array(out.buffer)
}
const layout=JSON.parse($('layout').textContent)
const P=vector(layout.plates), wires=vector(layout.wires), ruby=vector(layout.ruby), rods=vector(layout.rods)
const n=P.length/13
function seedRand(k){return ()=>{k=Math.imul(1664525,k)+1013904223|0;return (k>>>0)/4294967296}}
function cross(x,y,z,a,b,c){return [y*c-z*b,z*a-x*c,x*b-y*a]}
function mat(x,y,z){
 const a=cos(x),b=sin(x),c=cos(y),d=sin(y),e=cos(z),f=sin(z)
 return [e*c,f*c,-d,e*d*b-f*a,f*d*b+e*a,c*b,e*d*a+f*b,f*d*a-e*b,c*a]
}
function spin(m,x,y,z){return [x*m[0]+y*m[3]+z*m[6],x*m[1]+y*m[4]+z*m[7],x*m[2]+y*m[5]+z*m[8]]}
function leaves(data){
 const out=new Float32Array(data.length/13*16)
 for(let i=0,j=0;i<data.length;i+=13,j+=16){
   out.set(data.subarray(i,i+3),j)
   let m=mat(data[i+3],data[i+4],data[i+5])
   for(let l=0;l<9;l++)out[j+3+l]=m[l]*data[i+6+floor(l/3)]
   out.set(data.subarray(i+9,i+13),j+12)
 }
 return out
}
const instance=leaves(P)
const eye=new Float32Array([...ruby.subarray(0,3),...mat(...ruby.subarray(3,6)).map(x=>x*ruby[6]),0,0,0,0])
function tiles(){
 const v=[],vtx=(p,q,m)=>v.push(...p,...q,m)
 function face(a,b,c,d,q,m){
   for(let pt of [a,b,d,d,b,c])vtx(pt,q,m)
 }
 function plate(x0,x1,y0,y1,z0,z1,m){
   const V=[[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0],[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]]
   for(const [a,b,c,d,q] of [[0,1,5,4,[0,-1,0]],[2,3,7,6,[0,1,0]],[3,0,4,7,[-1,0,0]],[1,2,6,5,[1,0,0]],[0,3,2,1,[0,0,-1]],[4,5,6,7,[0,0,1]]])face(V[a],V[b],V[c],V[d],q,m)
 }
 plate(-.486,.486,-.071,.38,-.49,.49,0)
 plate(-.12,.12,.38,.59,-.119,.119,1)
 return new Float32Array(v)
}
function jewel(){
 const v=[]
 function lathe(n,m,type,point){
   for(let i=0;i<n;i++)for(let j=0;j<m;j++){
     const a=point(i,j),b=point(i+1,j),c=point(i+1,j+1),d=point(i,j+1)
     for(const pt of [a,b,c,a,c,d])v.push(...pt,type)
   }
 }
 const m=mat(.17,-.43,0)
 lathe(56,32,4,(i,j)=>{
   const a=i*tau/56,b=(j/32-.5)*pi,q=[cos(a)*cos(b),sin(a)*cos(b),sin(b)]
   return [...q,...q]
 })
 lathe(96,12,5,(i,j)=>{
   const a=i*tau/96,b=j*tau/12,r=1.068+.069*cos(b)
   return [...spin(m,r*cos(a),r*sin(a),.069*sin(b)),...spin(m,cos(a)*cos(b),sin(a)*cos(b),sin(b))]
 })
 return new Float32Array(v)
}
function lit(canvas){
 const gl=canvas.getContext('webgl2',{antialias:true,alpha:true,premultipliedAlpha:false,depth:true,preserveDrawingBuffer:false,powerPreference:'low-power'})
 if(!gl)return null
 function shader(type,src){
   const h=gl.createShader(type)
   gl.shaderSource(h,src);gl.compileShader(h)
   if(!gl.getShaderParameter(h,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(h))
   return h
 }
 const program=gl.createProgram()
 gl.attachShader(program,shader(gl.VERTEX_SHADER,`#version 300 es
 precision highp float;
 layout(location=0) in vec3 vertex;
 layout(location=1) in vec3 normal;
 layout(location=2) in float surface;
 layout(location=3) in vec3 pin;
 layout(location=4) in vec3 ax;
 layout(location=5) in vec3 ay;
 layout(location=6) in vec3 az;
 layout(location=7) in vec4 ink;
 uniform mat3 turn;
 uniform vec3 lens;
 uniform float beacon;
 out vec3 paint;
 out vec3 coord;
 out vec3 N;
 out vec3 V;
 flat out float tag;
 flat out float off;
 void main(){
   vec3 world=turn*(pin+mat3(ax,ay,az)*vertex);
   float d=world.y+24.;
   gl_Position=vec4(world.x*lens.x,world.z*lens.y+d*lens.z,d*1.035-1.52,d);
   N=normalize(turn*(mat3(ax,ay,az)*normal));
   V=normalize(vec3(-world.x,-d,-world.z));
   coord=vertex;
   tag=surface;
   off=ink.w;
   float w=dot(normal,vec3(0,-1,0));
   float f=clamp(dot(N,V),0.,1.);
   float a=ink.x*.86+ink.y*3.1;
   float ph=sin(a+ink.z*.53);
   float slant=sin(ink.y*9.+ink.x+1.96*ink.z+ink.w*.24);
   float beam=pow(max(0.,cos(world.x*.97-world.z*.42+world.y*.061+beacon+ink.w*.2)),16.);
   float shine=pow(max(0.,dot(reflect(-V,N),normalize(vec3(-.13,-.8,.37)))),9.);
   float l=0.825+.09*ph+.076*slant+.086*ink.w;
   vec3 gold=vec3(.95,.497,.206);
   vec3 sea=vec3(.127,.55,.619);
   float z=dot(N,normalize(vec3(.673,-.533,.529)));
   float edgeTurn=1.-smoothstep(.04,.83,abs(turn[1].y));
   vec3 edgeLamp=mix(vec3(1.,.49,.149),vec3(.37,.821,.96),smoothstep(-.12,.18,-turn[1].y));
   vec3 edged=mix(vec3(.2,.076,.036),vec3(.84,.58,.265),clamp(.47*slant+.28+.38*z,0.,1.));
   edged+=edgeTurn*(.48+f*.49)*edgeLamp;
   vec3 face=vec3(1.209,.932,.561)*l + vec3(.29,.285,.51)*(.68*shine+.84*beam);
   vec3 back=mix(sea,vec3(.365,.76,.735),.53+.38*slant)*l+vec3(.05,.09,.102)+.34*shine+.49*beam;
   float fog=mix(.655,1.054,smoothstep(-5.9,6.,-world.y));
   float outer=sin(ink.x*1.78+.396*ink.w+ink.y*5.)*.5+.5;
   if(w>.5)paint=mix(edged,face,.57+.43*f)*(.77+.27*fog);
   else if(w<-.5)paint=mix(back,gold,.69*step(.79,outer))*fog;
   else paint=(edged+vec3(.628,.347,.142)*beam+.17*shine)*fog;
   paint+=edgeTurn*edgeLamp*mix(.22,.47,outer);
   if(surface==1.)paint=gold*(.35+.62*abs(z))+.35*beam+edgeLamp*.56*edgeTurn;
   paint+=.1*sea*pow(1.-f,4.);
 }`))
 gl.attachShader(program,shader(gl.FRAGMENT_SHADER,`#version 300 es
 precision highp float;
 in vec3 paint;
 in vec3 coord;
 in vec3 N;
 in vec3 V;
 flat in float tag;
 flat in float off;
 out vec4 final;
 void main(){
   vec3 p=paint;
   if(tag<.5){
     vec2 e=abs(coord.xz);
     float rim=smoothstep(.425,.479,max(e.x,e.y));
     p=mix(p,p*vec3(.724,.573,.425),.7*rim);
     if(coord.y<-.058){
       p+=.13*step(.378,coord.x)*vec3(1.,.785,.604);
       p+=.13*(1.-smoothstep(.016,.078,length(vec2(.31+coord.x,e.y-.313))));
     }else if(coord.y<.376){
       p*=.62+.38*cos(83.*coord.y+off);
       if(coord.y>.146)p=p*vec3(.53,.617,.704)+vec3(.013,.04,.051);
     }else p*=.648+.352*step(.06,abs(coord.z-.247));
   }else if(tag>3.){
     vec3 n=normalize(N),v=normalize(V);
     float f=max(0.,dot(n,v));
     float spec=pow(max(0.,dot(n,normalize(vec3(-.52,-.81,.43)))),52.);
     float edge=pow(max(0.,1.-f),2.86);
     float faint=pow(max(0.,dot(n,normalize(vec3(.7,-.49,-.43)))),17.);
     if(tag<4.5){
       p=mix(vec3(.27,.004,.022),vec3(1.,.103,.016),.23+.76*f);
       p+=vec3(.64,.27,.083)*edge+vec3(1.,.88,.75)*spec+vec3(.89,.29,.12)*faint;
     }else{
       float l=dot(n,normalize(vec3(-.38,-.65,.64)));
       p=vec3(.967,.688,.302)*(.53+.512*l)+.53*edge+.65*spec+.415*faint;
     }
   }
   final=vec4(p,1.);
 }`))
 gl.linkProgram(program)
 if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(program))
 gl.useProgram(program)
 const uniform=n=>gl.getUniformLocation(program,n)
 const turn=uniform('turn'),lens=uniform('lens'),beacon=uniform('beacon')
 function stream(data,width,sizes,offset,div){
   gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer())
   gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW)
   let pos=0
   sizes.forEach((k,i)=>{
     gl.enableVertexAttribArray(offset+i)
     gl.vertexAttribPointer(offset+i,k,gl.FLOAT,false,4*width,4*pos)
     gl.vertexAttribDivisor(offset+i,div);pos+=k
   })
 }
 function buffer(verts,actors){
   const arr=gl.createVertexArray()
   gl.bindVertexArray(arr)
   stream(verts,7,[3,3,1],0,0)
   stream(actors,16,[3,3,3,3,4],3,1)
   return ()=>{gl.bindVertexArray(arr);gl.drawArraysInstanced(gl.TRIANGLES,0,verts.length/7,actors.length/16)}
 }
 const draw=buffer(tiles(),instance),bead=buffer(jewel(),eye)
 gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL)
 gl.clearColor(0,0,0,0)
 return function(state){
   gl.viewport(0,0,canvas.width,canvas.height)
   gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT)
   gl.uniformMatrix3fv(turn,false,state.matrix)
   const {w,h,sc,mid,t,yaw}=state
   gl.uniform3f(lens,48*sc/w,48*sc/h,1.-2.*mid/h)
   gl.uniform1f(beacon,1.7+.39*sin(t*.64)+yaw*.66)
   draw();bead()
 }
}

// The fallback for a browser without WebGL still turns the same 3D data.
// Sort quads by depth. The brass sides are visible even at grazing incidence.
function paper(canvas){
 const g=canvas.getContext('2d')
 const ord=Array.from({length:n},(_,i)=>i*16)
 const q=new Float32Array(n*16)
 const hues=Array.from({length:3},(_,k)=>Array.from({length:44},(_,j)=>{
   const L=.47+j/44*.845
   return 'rgb('+[[255,199,124],[69,163,167],[178,96,48]][k].map(x=>round(x*L)).join(',')+')'
 }))
 return function(state){
   const {w,h,sc,matrix:M,mid,yaw}=state
   g.setTransform(canvas.width/w,0,0,canvas.height/h,0,0)
   g.clearRect(0,0,w,h)
   for(let j=0;j<q.length;j+=16){
     for(let i=j;i<j+12;i+=3){
       const a=instance[i],b=instance[i+1],c=instance[i+2]
       q[i]=M[0]*a+M[3]*b+M[6]*c
       q[i+1]=M[1]*a+M[4]*b+M[7]*c
       q[i+2]=M[2]*a+M[5]*b+M[8]*c
     }
   }
   ord.sort((a,b)=>q[b+1]-q[a+1])
   function face(j,axis,dir,a,b,k,light){
     const depth=q[j+1]+24,ratio=sc*24/depth
     const sx=w*.5+q[j]*ratio,sy=mid-q[j+2]*ratio
     const p=axis+j
     const dx=dir*ratio*q[p],dy=-dir*ratio*q[p+2]
     // Tangents with the perspective term.
     const x=sx+dx,y=sy+dy
     const l=a===6?.212:.496,r=b===6?.212:.496
     const x1=ratio*l*(q[j+a]-q[j]*q[j+a+1]/depth)
     const y1=-ratio*l*(q[j+a+2]-q[j+2]*q[j+a+1]/depth)
     const x2=ratio*r*(q[j+b]-q[j]*q[j+b+1]/depth)
     const y2=-ratio*r*(q[j+b+2]-q[j+2]*q[j+b+1]/depth)
     g.fillStyle=hues[k][clamp(round(light),0,43)]
     g.beginPath();g.moveTo(x-x1-x2,y-y1-y2);g.lineTo(x+x1-x2,y+y1-y2)
     g.lineTo(x+x1+x2,y+y1+y2);g.lineTo(x-x1+x2,y-y1+y2);g.closePath();g.fill()
   }
   for(let i=0;i<ord.length;i++){
     const j=ord[i],r=instance[j+15]
     const l=25+5.1*r+6.5*cos(instance[j+13]*7+instance[j+12]+.74*yaw)+2.*sin(q[j+1]*4.2)+9.*abs(sin(yaw))
     const a=q[j+4],b=q[j+10],side=q[j+7]
     if(abs(a)>.002)face(j,3,a>0?-.489:.489,6,9,2,l-16)
     if(abs(b)>.002)face(j,9,b>0?-.489:.489,6,3,2,l-12)
     face(j,6,side>=0?-.071:.38,3,9,side>=0?0:1,l)
   }
   const r=project(state,ruby[0],ruby[1],ruby[2])
   if(r[2]<2.91){
     const R=24*sc*ruby[6]/(24+r[2])
     const orb=g.createRadialGradient(r[0]-.25*R,r[1]-.28*R,0,r[0],r[1],R)
     orb.addColorStop(0,'#fff2bf');orb.addColorStop(.22,'#ff5527')
     orb.addColorStop(.83,'#ce1b11');orb.addColorStop(1,'#711012')
     g.fillStyle=orb;g.beginPath();g.arc(r[0],r[1],R,0,tau);g.fill()
     g.strokeStyle='#ffd281';g.lineWidth=max(.7,R*.11)
     g.beginPath();g.ellipse(r[0],r[1],R*1.085,R*(.2+.1*sin(yaw)),.47,0,tau);g.stroke()
   }
 }
}
function project(S,x,y,z){
 const m=S.matrix
 const d=x*m[1]+y*m[4]+z*m[7], f=S.sc*24/max(1,24+d)
 return [S.w*.5+f*(x*m[0]+y*m[3]+z*m[6]),S.mid-f*(x*m[2]+y*m[5]+z*m[8]),d]
}
function choose(){
 const canvas=$('brass')
 try{
   const view=lit(canvas)
   if(view){canvas.dataset.light='webgl2';return view}
 }catch(err){canvas.dataset.error=String(err)}
 const leaf=document.createElement('canvas')
 leaf.dataset.light='canvas'
 if(canvas.dataset.error)leaf.dataset.error=canvas.dataset.error
 leaf.id='brass';leaf.setAttribute('aria-hidden','true')
 canvas.replaceWith(leaf)
 return paper(leaf)
}

