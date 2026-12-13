"""Mechanisms, optics and shaders for ONE / MYRIAD. Blender 4.5 Python."""
import os, sys, math, time, random, json
from pathlib import Path
from math import sin,cos,sqrt,atan2,tan,pi,exp,log,radians,degrees,acos,asin,floor,ceil
import bpy as B
import numpy as np
from mathutils import Matrix,Vector,Quaternion,Euler

ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(os.environ.get("ASTRA_CACHE", ROOT/'cache'))
S=B.context.scene
D=B.data
TAU=math.tau
V=Vector
FPS=24
def clamp(t): return min(max(t,0.),1.)
def smooth(a,b,t):
    x=clamp((t-a)/(b-a));return x*x*(3-2*x)
def smoother(a,b,t):
    x=clamp((t-a)/(b-a));return x*x*x*(10-15*x+6*x*x)
def mix(a,b,t): return a+(b-a)*t
def ease(x): return .5-.5*cos(pi*clamp(x))
def bez(a,b,c,d,u):
    return a*(1-u)**3+b*3*u*(1-u)**2+c*3*u*u*(1-u)+d*u**3
def path(pts,t):
    p=list(map(V,pts)); u=clamp(t)*(len(p)-1); i=min(int(u),len(p)-2)
    a,b,c,d=p[max(0,i-1)],p[i],p[i+1],p[min(len(p)-1,i+2)]
    return bez(b,b+(c-a)/6,c-(d-b)/6,c,u-i)
def polar(a,r,z=0):return V((r*cos(a),r*sin(a),z))
def rot(angle,axis='Z'):return Matrix.Rotation(angle,4,axis)
def pos(x,y=None,z=None):return Matrix.Translation(x if y is None else (x,y,z))
def sca(x,y=None,z=None):return Matrix.Diagonal((x,x if y is None else y,x if z is None else z,1))
def rgba(c):
    if isinstance(c,str):
        c=c.lstrip('#'); rgb=[int(c[i:i+2],16)/255 for i in (0,2,4)]
        return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in rgb)+(1,)
    if isinstance(c,(float,int)):return (c,c,c,1)
    return tuple(c[:3])+(1,)
def rgb(c):return rgba(c)[:3]
def obj(name,data=None,link=True,parent=None):
    ob=D.objects.new(name,data)
    if link:S.collection.objects.link(ob)
    if parent is not None:ob.parent=parent
    return ob
def parent(name,p=None,at=(0,0,0)):
    o=obj(name,parent=p);o.location=at;return o
def copy(o,at=None,par=None):
    q=o.copy();S.collection.objects.link(q)
    if at is not None:q.location=at
    if par is not None:q.parent=par
    return q
def look(o,at,roll=0):
    d=V(at)-o.location
    q=d.to_track_quat('-Z','Y')
    if roll:q=q@Quaternion((0,0,1),radians(roll))
    o.rotation_mode='QUATERNION';o.rotation_quaternion=q
def camera():
    o=obj('Oculus',D.cameras.new('Wide gate'))
    S.camera=o;c=o.data;c.sensor_width=36;c.clip_start=.008;c.clip_end=1800
    c.dof.aperture_blades=9;c.dof.aperture_rotation=.35
    return o
def shoot(eye,target,lens=50,stop=.32,focus=None,roll=0,shift=0,stretch=1.):
    o=S.camera;o.location=eye;look(o,target,roll)
    c=o.data;c.lens=lens;c.shift_y=shift
    c.dof.use_dof=stop>0
    if stop>0:
        if focus is None:focus=target
        if not isinstance(focus,(float,int,np.float64)):
            focus=(V(focus)-V(eye)).dot((V(target)-V(eye)).normalized())
        c.dof.focus_distance=max(.025,float(focus))
        c.dof.aperture_fstop=stop;c.dof.aperture_ratio=stretch
    return o
def area(name,at,aim,color,power,width,height=None,spread=175,par=None,kind='AREA'):
    l=D.lights.new(name,kind);l.color=rgb(color);l.energy=power
    if kind=='AREA':
        if height is None:l.shape='DISK'; l.size=width
        else:l.shape='RECTANGLE';l.size=width;l.size_y=height
        l.spread=radians(spread)
    elif kind=='SUN':l.angle=radians(width)
    else:l.shadow_soft_size=width
    o=obj(name,l,parent=par);o.location=at
    if aim is not None:look(o,aim)
    return o
def point(at,c,w,r=.1,par=None):
    return area("Light",at,None,c,w,r,par=par,kind='POINT')
def sun(at,c,w,width=5):return area("Daybreak",at,(0,0,0),c,w,width,kind='SUN')
def node(tree,n,**kwargs):
    a=tree.nodes.new(n)
    for k,v in kwargs.items():setattr(a,k,v)
    return a
def link(tree,a,i,b,k):
    tree.links.new(a.outputs[i],b.inputs[k])
def shade(name):
    m=D.materials.new(name);m.use_nodes=True
    t=m.node_tree;t.nodes.clear()
    return m,t,node(t,'ShaderNodeOutputMaterial')
def assign(t,b,key,val):
    if isinstance(val,B.types.NodeSocket):t.links.new(val,b.inputs[key])
    else:b.inputs[key].default_value=val
def noise(t,scale,distort=0,detail=3,rough=.62,coord=None):
    n=node(t,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail
    n.inputs['Roughness'].default_value=rough;n.inputs['Distortion'].default_value=distort
    if coord is not None:assign(t,n,'Vector',coord)
    return n.outputs['Fac']
def ramp(t,x,stops):
    n=node(t,'ShaderNodeValToRGB'); r=n.color_ramp;r.interpolation='EASE'
    for i,(loc,co) in enumerate(stops):
        p=r.elements[i] if i<2 else r.elements.new(loc)
        p.position=loc;p.color=rgba(co)
    assign(t,n,0,x)
    return n.outputs[0]
def mathnode(t,op,a,b=0):
    n=node(t,'ShaderNodeMath',operation=op);assign(t,n,0,a);assign(t,n,1,b);return n.outputs[0]
def metal(name,col,metallic=.86,rough=.27,coat=.1,grain=None,bump=.0,scale=9,emit=None,ior=1.5,glass=0,aniso=0):
    m,t,out=shade(name);b=node(t,'ShaderNodeBsdfPrincipled')
    link(t,b,0,out,0)
    b.inputs['Metallic'].default_value=metallic
    b.inputs['Roughness'].default_value=rough
    b.inputs['IOR'].default_value=ior
    b.inputs['Coat Weight'].default_value=coat
    b.inputs['Coat Roughness'].default_value=rough*.59
    b.inputs['Transmission Weight'].default_value=glass
    b.inputs['Anisotropic'].default_value=aniso
    b.inputs['Base Color'].default_value=rgba(col)
    if grain or bump:
        coord=node(t,'ShaderNodeTexCoord').outputs['Object']
        if grain:
            f=noise(t,scale,.24,4,.62,coord)
            st=grain if isinstance(grain,list) else [(.29,grain),(.64,col)]
            assign(t,b,'Base Color',ramp(t,f,st))
            assign(t,b,'Roughness',ramp(t,f,[(.3,min(.98,rough*1.45)),(.68,rough*.72)]))
        if bump:
            q=node(t,'ShaderNodeBump')
            q.inputs['Strength'].default_value=.32
            q.inputs['Distance'].default_value=bump
            assign(t,q,'Height',noise(t,scale*9,0,2,.61,coord))
            link(t,q,0,b,'Normal')
    if emit:
        b.inputs['Emission Color'].default_value=rgba(emit[0]);b.inputs['Emission Strength'].default_value=emit[1]
    return m
def emission(name,col,pow=1.,mis=False):
    m,t,out=shade(name);q=node(t,'ShaderNodeEmission')
    q.inputs['Color'].default_value=rgba(col);q.inputs['Strength'].default_value=pow
    link(t,q,0,out,0)
    if not mis:m.cycles.emission_sampling='NONE'
    return m
def emitpower(mat,x):
    n=next(n for n in mat.node_tree.nodes if n.type in ['EMISSION','BSDF_PRINCIPLED'])
    n.inputs['Strength' if n.type=='EMISSION' else 'Emission Strength'].default_value=max(0,x)
def water(name='Salty opal',tint='C4E9FF',ior=1.333,rough=.025):
    m,t,out=shade(name);g=node(t,'ShaderNodeBsdfGlass')
    g.inputs['Color'].default_value=rgba(tint);g.inputs['IOR'].default_value=ior;g.inputs['Roughness'].default_value=rough
    lp=node(t,'ShaderNodeLightPath');tr=node(t,'ShaderNodeBsdfTransparent')
    x=node(t,'ShaderNodeMixShader');link(t,lp,'Is Shadow Ray',x,0);link(t,g,0,x,1);link(t,tr,0,x,2);link(t,x,0,out,0)
    return m
def pigment(name,col,rough=.5):return metal(name,col,0,rough,0)
def palette():
    from types import SimpleNamespace
    return SimpleNamespace(
        black=metal('Blackened niobium','263238',.83,.35,.18,'0E1417',.0018,18),
        blue=metal('Gunmetal','547079',.86,.29,.25,'24323B',.00085,13),
        tin=metal('Silver cut','E0E3D8',.93,.21,.1,'8899A1',.0006,24),
        pat=metal('Salt bloom','79A398',.65,.37,.12,[(.18,'201819'),(.33,'684029'),(.44,'164044'),(.57,'398281'),(.72,'8DC0AA')],.004,6.4),
        brass=metal('Drawn bronze','D69B59',.9,.3,.06,'744127',.0016,14),
        gold=metal('Burnished edges','FFCF77',.92,.228,.1,'B96A36',.0005,17),
        clay=metal('Crackle glaze','E6D9BE',.08,.37,.26,'9C9B81',.001,8),
        red=metal('Cinnabar','C7270D',.32,.22,.35,'610908',.0006,16),
        coal=pigment('Ink','080E11',.62),
        ruby=metal('Light under lacquer','F6200D',.37,.19,.55,'8B0A00',.0004,12,('FF2B09',.5)),
        hot=emission('Filament','FF501A',6),sun=emission('Ecru sparks','FFCC83',5))
def sky(zenith='16304B',horizon='ACCFFF',floor='253035',strength=.55,cloud=0):
    w=D.worlds.new('Atmosphere');S.world=w;w.use_nodes=True
    t=w.node_tree;t.nodes.clear()
    out=node(t,'ShaderNodeOutputWorld');b=node(t,'ShaderNodeBackground')
    co=node(t,'ShaderNodeTexCoord');sep=node(t,'ShaderNodeSeparateXYZ')
    link(t,co,'Normal',sep,0)
    h=mathnode(t,'MULTIPLY_ADD',sep.outputs[2],-.5)
    h.node.inputs[2].default_value=.5
    if cloud:
        n=noise(t,3.5,.28,6,.63,co.outputs['Normal'])
        h=mathnode(t,'ADD',h,mathnode(t,'MULTIPLY',mathnode(t,'SUBTRACT',n,.5),cloud))
    col=ramp(t,h,[(.18,floor),(.465,floor),(.504,horizon),(.84,zenith)])
    assign(t,b,'Color',col);b.inputs[1].default_value=strength;link(t,b,0,out,0)
    return b
def bevel(o,w=.01,n=2):
    m=o.modifiers.new('Worn arris','BEVEL');m.width=w;m.segments=n;m.limit_method='ANGLE';m.harden_normals=True
    return o
class Geo:
    def __init__(self):
        self.v=[]; self.f=[];self.m=[];self.ids=[];self.sm=[];self.M=Matrix.Identity(4)
    def mat(self,m):
        if m not in self.m:self.m.append(m)
        return self.m.index(m)
    def faces(self,new,faces,m,sm=True,M=None):
        k=len(self.v);T=self.M if M is None else self.M@M
        self.v.extend(tuple(T@V(p)) for p in new)
        self.f.extend(tuple(i+k for i in f) for f in faces)
        self.ids.extend([self.mat(m)]*len(faces));self.sm.extend([sm]*len(faces))
    def mesh(self,name):
        me=D.meshes.new(name); me.from_pydata(self.v,[],self.f)
        for m in self.m:me.materials.append(m)
        me.polygons.foreach_set('material_index',np.asarray(self.ids,dtype='i'))
        me.polygons.foreach_set('use_smooth',np.asarray(self.sm,dtype='?'))
        me.update();return me
    def build(self,name,at=(0,0,0),par=None,link=True):
        ob=obj(name,self.mesh(name),link,par);ob.location=at;return ob
    def grid(self,m,nx,ny,fn,M=None,loop=False,sm=True,flip=False):
        pts=[fn(i,j) for j in range(ny) for i in range(nx)]
        f=[(j*nx+i,j*nx+(i+1)%nx,(j+1)*nx+(i+1)%nx,(j+1)*nx+i) for j in range(ny-1) for i in range(nx if loop else nx-1)]
        if flip:f=[a[::-1] for a in f]
        self.faces(pts,f,m,sm,M)
    def lathe(self,m,profile,n=64,M=None,start=0,sweep=TAU,sm=True):
        loop=sweep==TAU
        c=[(cos(start+sweep*i/n),sin(start+sweep*i/n)) for i in range(n+int(not loop))]
        self.grid(m,len(c),len(profile),lambda i,j:(c[i][0]*profile[j][0],c[i][1]*profile[j][0],profile[j][1]),M,loop,sm)
    def hoop(self,m,r,z,t,n=64,k=8,M=None,start=0,sweep=TAU):
        self.lathe(m,[(r+t*cos(TAU*i/k),z+t*sin(TAU*i/k)) for i in range(k+1)],n,M,start,sweep)
    def disk(self,m,r,z0,z1,ri=.0001,n=64,e=.003,M=None):
        e=min(e,abs(r-ri)*.4,abs(z1-z0)*.4)
        self.lathe(m,[(ri,z0+e),(ri+e,z0),(r-e,z0),(r,z0+e),(r,z1-e),(r-e,z1),(ri+e,z1),(ri,z1-e),(ri,z0+e)],n,M)
    def box(self,m,center,size,M=None):
        x,y,z=center;a,b,c=[s*.5 for s in size]
        self.faces([(x+i*a,y+j*b,z+k*c) for k in (-1,1) for j in (-1,1) for i in (-1,1)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(3,7,5,1),(2,6,7,3),(0,4,6,2)],m,False,M)
    def ball(self,m,center,r,n=32,k=16,M=None):
        t=pos(center)@ (sca(*r) if hasattr(r,'__iter__') else sca(r))
        self.lathe(m,[(max(.00001,cos(a)),sin(a)) for a in np.linspace(-pi*.5,pi*.5,k+1)],n,t if M is None else M@t)
    def tube(self,m,pts,r,k=7,M=None,sm=True):
        pts=list(map(V,pts));v=[];f=[];last=None
        for i,p in enumerate(pts):
            a=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
            if last is None:last=a.orthogonal().normalized()
            b=a.cross(last).normalized();c=b.cross(a);last=c
            radius=r[i] if hasattr(r,'__len__') else r
            v.extend(p+float(radius)*(c*cos(TAU*j/k)+b*sin(TAU*j/k)) for j in range(k))
            if i>0:f.extend([((i-1)*k+j,(i-1)*k+(j+1)%k,i*k+(j+1)%k,i*k+j) for j in range(k)])
        self.faces(v,f,m,sm,M)
def ball(name,m,center,r,n=40,k=24,par=None):
    g=Geo();g.ball(m,(0,0,0),r,n,k);return g.build(name,center,par)
def box(name,m,center,size,e=0,par=None):
    g=Geo();g.box(m,(0,0,0),size);o=g.build(name,center,par)
    if e:bevel(o,e,3)
    return o
def spinobj(name,m,r,z0,z1,ri=.001,n=64,e=.003,par=None):
    g=Geo();g.disk(m,r,z0,z1,ri,n,e);return g.build(name,par=par)
class Instances:
    """Point instancing with independent, animated location, XYZ Euler and non-uniform scale."""
    def __init__(self,name,geom,count,par=None):
        if isinstance(geom,Geo):geom=geom.build(name+' - positive',link=False)
        self.src=geom;self.n=count
        me=D.meshes.new(name);me.vertices.add(count);me.update();self.me=me
        ob=obj(name,me,parent=par);self.ob=ob
        tree=D.node_groups.new(name,'GeometryNodeTree')
        tree.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
        tree.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        a=node(tree,'NodeGroupInput');b=node(tree,'NodeGroupOutput')
        g=node(tree,'GeometryNodeObjectInfo');g.inputs['Object'].default_value=geom
        inst=node(tree,'GeometryNodeInstanceOnPoints');self.inst=inst
        link(tree,a,0,inst,'Points');link(tree,g,'Geometry',inst,'Instance')
        for prop,socket in [('rot','Rotation'),('scl','Scale')]:
            me.attributes.new(prop,'FLOAT_VECTOR','POINT')
            d=node(tree,'GeometryNodeInputNamedAttribute',data_type='FLOAT_VECTOR')
            d.inputs['Name'].default_value=prop
            link(tree,d,'Attribute',inst,socket)
        link(tree,inst,0,b,0)
        mod=ob.modifiers.new('Individuals','NODES');mod.node_group=tree
        self.set(np.zeros((count,3)),np.zeros((count,3)),1.)
    def set(self,xyz=None,rot=None,scl=None):
        if xyz is not None:self.me.vertices.foreach_set('co',np.ascontiguousarray(xyz,dtype='f').ravel())
        for name,a in [('rot',rot),('scl',scl)]:
            if a is not None:
                a=np.asarray(a,dtype='f')
                if a.ndim==1 and len(a)==self.n:a=a[:,None]
                a=np.ascontiguousarray(np.broadcast_to(a,(self.n,3)))
                self.me.attributes[name].data.foreach_set('vector',a.ravel())
        self.me.update()
def arr(n,*cols):
    return np.stack([np.broadcast_to(a,(n,)) for a in cols],axis=-1)
def bend(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
def place(me,xyz):
    me.vertices.foreach_set('co',np.ascontiguousarray(xyz,dtype='f').ravel());me.update()
def start(width,samples,seed=0,depth=4):
    B.ops.wm.read_factory_settings(use_empty=True)
    global S,D
    D=B.data;S=B.context.scene
    prefs=B.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type='OPTIX';prefs.refresh_devices()
        for d in prefs.devices:d.use=d.type=='OPTIX'
        gpu=any(d.use for d in prefs.devices)
    except:gpu=False
    S.render.engine='CYCLES'
    r=S.render;cc=S.cycles
    if gpu:cc.device='GPU'
    cc.samples=samples;cc.use_adaptive_sampling=samples>14
    cc.adaptive_threshold=.041 if samples>=28 else .06;cc.adaptive_min_samples=12 if samples>=28 else 6
    cc.use_denoising=samples>1
    if gpu:cc.denoiser='OPTIX';cc.denoising_input_passes='RGB_ALBEDO_NORMAL'
    cc.max_bounces=depth;cc.diffuse_bounces=1;cc.glossy_bounces=2
    cc.transmission_bounces=depth;cc.transparent_max_bounces=5
    cc.caustics_reflective=False;cc.caustics_refractive=False
    cc.sample_clamp_indirect=5;cc.sample_clamp_direct=45;cc.blur_glossy=1.
    cc.seed=seed;cc.use_animated_seed=False
    cc.use_auto_tile=False
    r.use_persistent_data=True;r.resolution_percentage=100;r.resolution_x=width;r.resolution_y=round(width/2.4/2)*2
    r.film_transparent=False;r.fps=FPS
    r.image_settings.file_format='OPEN_EXR';r.image_settings.color_depth='16';r.image_settings.color_mode='RGB';r.image_settings.exr_codec='PIZ'
    S.view_settings.view_transform='Standard'
    camera();print("BACKEND", 'OPTIX' if gpu else 'CPU',width,samples,flush=True)
    return S

def mist(col='91A3AA',start=5,depth=25,weight=.92,curve='LINEAR',power=1.):
    s=B.context.scene
    s.view_layers[0].use_pass_mist=True
    w=s.world.mist_settings;w.use_mist=True
    w.start=start;w.depth=depth;w.falloff=curve
    s.use_nodes=True;t=s.node_tree;t.nodes.clear()
    src=node(t,'CompositorNodeRLayers');out=node(t,'CompositorNodeComposite')
    mul=node(t,'CompositorNodeMath',operation='MULTIPLY')
    mul.inputs[1].default_value=weight;link(t,src,'Mist',mul,0)
    mx=node(t,'CompositorNodeMixRGB')
    mx.inputs[2].default_value=tuple(x*power for x in rgb(col))+(1.,)
    link(t,mul,0,mx,0);link(t,src,0,mx,1);link(t,mx,0,out,0)
    return mx,mul
def halo(name,mat,near,far,x0,y0,z0,hspan,count,dia=(.002,.008),seed=22):
    rng=np.random.default_rng(seed);r=rng.uniform(near,far,count);a=rng.random(count)*TAU
    g=Geo();g.ball(mat,(0,0,0),1,6,4)
    halo=Instances(name,g,count)
    xx=x0+r*np.cos(a);yy=y0+r*np.sin(a);zz=z0+rng.random(count)*hspan
    size=rng.uniform(*dia,count);halo.set(arr(count,xx,yy,zz),scl=size)
    def move(t,wind=.1,dz=.1):
        if S.get('stream_shutter',False):
            from exposure import drifting
            z,a=drifting(z0,zz,hspan,dz,t)
            halo.set(arr(count,xx+wind*t+.044*np.sin(zz*12+t),yy+np.cos(t+zz)*.13,z),scl=np.maximum(1.e-7,a*size))
        else:
            halo.set(arr(count,xx+wind*t+.044*np.sin(zz*12+t),yy+np.cos(t+zz)*.13,z0+np.mod(zz-z0+dz*t,hspan)))
    return move


def skydome(path,strength=1.,az=0.):
    w=D.worlds.new('Curtains of ice');B.context.scene.world=w;w.use_nodes=True
    t=w.node_tree;t.nodes.clear();out=node(t,'ShaderNodeOutputWorld');bg=node(t,'ShaderNodeBackground')
    im=node(t,'ShaderNodeTexEnvironment')
    im.image=B.data.images.load(str(path),check_existing=True)
    co=node(t,'ShaderNodeTexCoord');mp=node(t,'ShaderNodeMapping');mp.inputs['Rotation'].default_value[2]=az
    link(t,co,'Generated',mp,'Vector');link(t,mp,'Vector',im,'Vector')
    link(t,im,'Color',bg,'Color')
    bg.inputs[1].default_value=strength;link(t,bg,0,out,0)
    return bg,mp

