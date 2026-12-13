"""A small ocean where the past is visible in a column of ink."""
from stage import *
from worlds.abbey import seed
from worlds.choir import headon,figure,xy
from choir_score import angle,RAD,trace
from filaments import Strands
from meniscus import surface,slope,transport,ages
L=6.4
VAULT=Path(os.getenv('ASTRA_VAULT',CACHE))
def frame(t):
    return VAULT/'salt_v2'/f'{round(t*24):05d}.npz'
def varnish(ink,full=True):
    m,t,out=shade('Old liquid lapis')
    q=node(t,'ShaderNodeBsdfPrincipled')
    link(t,q,0,out,0)
    v=node(t,'ShaderNodeAttribute');v.attribute_name='basin_map'
    scale=node(t,'ShaderNodeMapping')
    scale.inputs['Location'].default_value=(.5+.5/1536,.5+.5/1536,0.)
    scale.inputs['Scale'].default_value=(1./L,1./L,1./L)
    link(t,v,'Vector',scale,'Vector')
    im=node(t,'ShaderNodeTexImage');im.image=ink;im.extension='MIRROR';im.interpolation='Cubic'
    link(t,scale,0,im,'Vector')
    d=node(t,'ShaderNodeSeparateXYZ');link(t,im,'Color',d,0)
    f=d.outputs[0]
    colour=ramp(t,f,[(0.,'030A11'),(.163,'061225'),(.228,'0B343B'),(.239,'AB7952'),(.255,'263F3C'),
                     (.32,'006085'),(.382,'022137'),(.442,'050B12'),(.483,'122F41'),(.5,'87AAAD'),(.523,'041F29'),
                     (.577,'286964'),(.608,'C99046'),(.62,'F7D996'),(.682,'863C13'),(.737,'FFCF73'),(.829,'C86728'),(1.,'210D19')])
    c=ramp(t,d.outputs[1],[(.06,'2F4650'),(.22,'FFFFFF'),(.8,'D1775D')])
    mixc=node(t,'ShaderNodeMixRGB');mixc.blend_type='MULTIPLY';mixc.inputs[0].default_value=.29
    assign(t,mixc,1,colour);assign(t,mixc,2,c)
    link(t,mixc,0,q,'Base Color')
    assign(t,q,'Metallic',ramp(t,f,[(.25,.32),(.437,.63),(.58,.46),(.75,.88)]))
    rough=ramp(t,f,[(.261,.204),(.39,.197),(.41,.147),(.52,.17),(.648,.281),(.92,.28)])
    assign(t,q,'Roughness',rough)
    q.inputs['Coat Weight'].default_value=.37;q.inputs['Coat Roughness'].default_value=.102
    q.inputs['Specular IOR Level'].default_value=.403
    q.inputs['IOR'].default_value=1.42
    q.inputs['Anisotropic'].default_value=.34
    light=ramp(t,f,[(.3,'05161A'),(.373,'025378'),(.392,'031B30'),(.605,'001019'),(.621,'FFAC32'),(.635,'813402'),(.759,'974519'),(.84,'0C0100')])
    assign(t,q,'Emission Color',light);q.inputs['Emission Strength'].default_value=.162 if full else .025
    if not full:
        layer=node(t,'ShaderNodeMixRGB');layer.blend_type='MULTIPLY'
        layer.inputs[0].default_value=.86
        assign(t,layer,1,colour);assign(t,layer,2,(.016,.085,.119,1.))
        dye=mathnode(t,'MULTIPLY',d.outputs[2],1.)
        pigment=ramp(t,dye,[(0.,'000000'),(.09,'000000'),(.19,'057797'),(.29,'644F1C'),(.4,'FFC477'),(.53,'F3D19E'),(.68,'AE4C25'),(.88,'FFCA66'),(1.,'FFFEEA')])
        factor=ramp(t,dye,[(.03,.0),(.16,.93),(.61,1.)])
        stir=node(t,'ShaderNodeMixRGB');assign(t,stir,0,factor)
        link(t,layer,0,stir,1);assign(t,stir,2,pigment)
        link(t,stir,0,q,'Base Color')
        assign(t,q,'Emission Color',pigment);q.inputs['Emission Strength'].default_value=.51
    relief=node(t,'ShaderNodeBump')
    relief.inputs['Strength'].default_value=.3;relief.inputs['Distance'].default_value=.0048
    assign(t,relief,'Height',f)
    link(t,relief,0,q,'Normal')
    return m

def film(mat,n):
    u=np.arange(n-1,dtype='i')[None]+np.arange(n-1,dtype='i')[:,None]*n
    u=u.ravel()
    f=np.stack([u,u+1,u+n+1,u+n],-1)
    me=D.meshes.new('Dye on top of dye');me.vertices.add(n*n)
    me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel())
    me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype='i'))
    me.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
    me.materials.append(mat);me.update()
    obj('La mer',me)['swept']=1
    return me
def bilinear(field,x,y):
    j,i=np.broadcast_arrays((y/L+.5)*len(field),(x/L+.5)*len(field))
    a,b=i.astype(int),j.astype(int)
    f=i-a;g=j-b
    aa=(a+1)%len(field);bb=(b+1)%len(field);a=a%len(field);b=b%len(field)
    return (field[b,a]*(1-f)+field[b,aa]*f)*(1-g)+(field[bb,a]*(1-f)+field[bb,aa]*f)*g
class Lake:
    def __init__(self,n=512,m=1536,full=True):
        self.ink=D.images.new('Turbulence',width=m,height=m,float_buffer=True,alpha=False)
        self.ink.colorspace_settings.name='Non-Color'
        self.inkbuf=np.ones((m,m,4),dtype='f')
        self.mat=varnish(self.ink,full)
        # Pad the surface with progressively less dense waves, far from the seed.
        margin=115
        axis=np.linspace(-L*.5,L*.5,n,endpoint=False,dtype='f')
        edge=np.arange(1,margin+1,dtype='f')/margin
        extra=edge*margin*(L/n)+edge**3*16.
        ext=np.r_[axis[0]-extra[::-1],axis,axis[-1]+extra]
        self.x,self.y=np.meshgrid(ext,ext)
        self.xy=np.stack([self.x,self.y,np.zeros_like(self.x)],axis=-1)
        self.r=np.hypot(self.x,self.y)
        self.me=film(self.mat,len(ext))
        self.full=full;self.margin=margin
        self.taper=bend((3.14-self.r)/.8)
        # Stretch, never mirror, the perimeter of the tank out to the horizon.
        co=self.xy.copy()
        shrink=2.185+.993*np.tanh((self.r-2.185)/.993)
        co*=np.where(self.r>2.185,shrink/(self.r+.0001),1.)[:,:,None]
        whirl=bend((self.r-2.13)/3.87)*(.92+.128*np.sin(4.25*self.x-1.23*self.y)+.093*np.cos(3.14*self.y+.71*self.x))
        unit=(co[:,:,0]+1j*co[:,:,1])*np.exp(1j*whirl)
        co[:,:,0]=unit.real;co[:,:,1]=unit.imag
        a=self.me.attributes.new('basin_map','FLOAT_VECTOR','POINT')
        a.data.foreach_set('vector',co.ravel())
        if not self.full:
            m=slice(margin,-margin);w=self.x[m,m];v=self.y[m,m]
            dd=np.full((n,n),100.,'f')
            ph=np.zeros_like(dd)
            for a in np.linspace(0,TAU,2400):
                z=figure(a)
                j=int((.5+z.imag/L)*n);i=int((.5+z.real/L)*n)
                region=np.s_[j-15:j+16,i-15:i+16]
                loc=(w[region]-z.real)**2+(v[region]-z.imag)**2
                swap=dd[region]>loc
                dd[region][swap]=loc[swap]
                ph[region][swap]=a
            self.dd=np.sqrt(dd);self.ph=ph
    def wave(self,t):
        d,p,self.ux,self.uy,fluid=surface(frame(t))
        dt=t-round(t*FPS)/FPS
        if abs(dt)>1.e-7:
            fluid=fluid+slope(frame,t,FPS,self.full)*dt
        else:dt=0.
        self.inkbuf[:,:,0]=d
        self.inkbuf[:,:,1]=np.repeat(np.repeat(p,3,0),3,1)
        if not self.full:
            th=angle(t,'tide')
            g=.081+.008*np.sin(19.*self.ph-8*th)+.012*np.sin(9*self.ph+2*th)
            crest=np.exp(-(self.dd/g)**2)
            pressure=.11*crest+np.exp(-((self.dd-.096)/.032)**2)*.041
            foam=crest*(.74+.10*np.sin(44*self.ph+11*th)+.08*np.sin(91*self.dd+3*th))
            idx=np.arange(1536);u=(idx//3)%512;v=(u+1)%512
            f=(idx%3).astype('f')/3.
            up=foam[:,u]*(1-f)+foam[:,v]*f
            up=up[u,:]*(1-f)[:,None]+up[v,:]*f[:,None]
            self.inkbuf[:,:,2]=up+np.clip(d-.32,0.,.72)*.45*up
        else:self.inkbuf[:,:,2]=0.
        self.ink.pixels.foreach_set(self.inkbuf.ravel());self.ink.update()
        x,y=self.x,self.y
        m=self.margin;sm=np.s_[m:-m,m:-m]
        waves=np.zeros_like(self.r)
        waves[sm]=fluid
        sw=.0061*np.sin(8.2*x-2.2*y+t*2.2+.93*np.sin(4.8*y+t))
        sw+=.0041*np.sin(4.8*x+16.2*y+t*3.93+1.5*np.cos(.42*x+5.56*y))
        sw+=.003*np.sin(22.8*y+8.3*x-5.4*t)
        front=1j*trace(t,'tide')
        dist=(x-front.real)**2+(y-front.imag)**2
        focal=.116*np.exp(-dist/.018)-.021*np.exp(-dist/.199)
        coeff=1. if self.full else .49
        z=coeff*(waves*self.taper+sw*(1.0-.65*self.taper))+focal
        z+=np.sin(self.r*9.1+2.07*np.sin(1.9*x+y)+4.*t)*.0127*bend((self.r-2.05)/1.37)
        if not self.full:z[sm]+=pressure
        self.heights=z[sm].copy()
        self.xy[:,:,2]=z
        if dt:
            xp,yp,zp=transport(x[sm],y[sm],self.heights,self.taper[sm],self.ux,self.uy,dt,L)
            self.xy[sm]=np.stack((xp,yp,zp),axis=-1)
        else:
            self.xy[:,:,0]=x;self.xy[:,:,1]=y
        place(self.me,self.xy)
        return front
    def level(self,z):
        return bilinear(self.heights,z.real,z.imag)
def shimmer(p,sea,full):
    rng=np.random.default_rng(486)
    n=481;m=162
    # The bead skims the surface, sheds a raised crest and a cloud of hot droplets.
    a1=rng.random(n)
    life=rng.uniform(.14,.56,n)
    rr=rng.lognormal(-5.46,.61,n).clip(.00056,.022)
    speed=rng.exponential(.35,n)
    theta=rng.random(n)*TAU
    scatter=rng.uniform(.1,1.4,n)
    g=Geo();g.ball(p.gold,(0,0,0),1.,10,6)
    spray=Instances('Gold and salt',g,n)
    ruby=seed(p).build('Whirlpool')
    glow=point((0,0,0),'FF6C29',4,.115)
    plume=Strands('The shore',p.foam,5,m,7)
    twine=Strands('The gilt edge',p.fire,2,m,6)
    def draw(t):
        head=sea.wave(t)
        a=angle(t,'tide')
        h=sea.level(head)
        ruby.location=xy(head,h+.031)
        ruby.rotation_euler=(.77*sin(t),-.44,a)
        ruby.scale=(.097 if full else .132,)*3
        glow.location=xy(head,h+.234)
        glow.data.energy=4.+1.4*cos(10*a)
        u,u0=ages(a1,life,t,FPS)
        ap=angle(t-u*life,'tide')
        z=figure(ap)+u*speed*life*np.exp(1j*theta)
        lev=sea.level(z)+.139*(1-u)**2+.89*scatter*life*u*(1-u)
        rad=rr*bend(u0/.16)*bend((1.-u0)/.31)*(.84 if full else .45)
        rad=np.maximum(1.e-7,rad)
        spray.set(xy(z,lev),arr(n,.5*np.sin(theta),.95*(u*2.-1.),theta),arr(n,rad,rad,rad*1.29))
        j=np.linspace(.0,1,m)
        k=np.arange(5)[:,None]*.5-1
        a0=angle(t-(.52 if full else .81)*j,'tide')
        tangent=-(np.exp(1j*a0)-4*RAD*np.exp(-4j*a0))
        tangent/=np.abs(tangent)
        half=.047+j*.17
        track=figure(a0)+1j*tangent*k*half
        track+=j*(bilinear(sea.ux,track.real,track.imag)+1j*bilinear(sea.uy,track.real,track.imag))*.19
        trail=xy(track,sea.level(track)+.043*(1-j)**2+.003)
        plume.set(trail,(1-j)**1.42*.012)
        twine.set(trail[::4]+np.array([0.,0.,.009]),(1-j)*.0081)
    return draw
def calligraphy(p,sea):
    # A geometric standing wave driven at five return points, bright enough
    # to cut on the same shape across the very different fluids and solids.
    n=1101
    crest=Strands('Pressure node',p.cream,9,n,6)
    dark=Strands('Channels',p.obs,2,n,7)
    edge=Strands('Gold wave wall',p.fire,2,n,5)
    s=np.linspace(0,TAU,n)
    u=figure(s)
    tan=-(np.exp(1j*s)-4*RAD*np.exp(-4j*s));normal=1j*tan/np.abs(tan)
    j=np.arange(9)[:,None]*.25-1
    def draw(t):
        a=angle(t,'tide')
        b=.08+.012*np.cos(3*s+5*a)
        off=.013*np.sin(32*s+2*j+8*a)
        z=u+normal*(b*j+off)
        h=sea.level(z)+.028+(.035+.035*np.sin(5*s))*np.sqrt(1.-j*j)
        xyz=xy(z,h)
        crest.set(xyz,.0024+.0017*np.cos((s-a)*11+j))
        dark.set(xyz[::8]-[0.,0.,.025],.016)
        edge.set(xyz[1::6]+[0.,0.,.008],.0042)
    return draw
def build(k):
    # Every centre has a different buffer in a Blender-generated image.
    # A retained Cycles session can sample the previous texture even after
    # Image.update(). Rebuild the texture for every exposure of this lake.
    B.context.scene.render.use_persistent_data=False
    full=k=='C02'
    p=palette()
    p.foam=metal('Glass wake','D0EBE6',.71,.15,.4,'A2866F',.0012,7,('FFBF83',.19))
    p.fire=emission('Gilt','FFC35A',3.45)
    p.cream=metal('Sea glass','FFDD9C',.74,.17,.31,'D57C38',.00045,8,('FFBE68',.75))
    p.obs=metal('Ink','192329',.64,.18,.23)
    bg,mp=skydome(ROOT/'assets/dusk.exr',.331,az=-1.81)
    area('Overhead',(-.27,3.,3.12),(0,0,0),'F0F8FF',142 if full else 48,6.6,1.47)
    area('Pale blue',(4.,.12,2.),(0,0,0),'71DDFF',159 if full else 38,4.83,2.16)
    area('Gold blade',(-3.3,-.3,.82),(0,0,0),'FF993A',195 if full else 36,4.1,.48)
    area('Soft box',(-.38,-2.9,4.6),(0,0,0),'FFDFB3',69 if full else 42,5.38,2.07)
    sea=Lake(full=full)
    act=shimmer(p,sea,full)
    if not full:show=calligraphy(p,sea)
    def shootall(t,f,u):
        act(t)
        if not full:
            show(t);headon(t)
            return
        reveal=smoother(.09,5.67,f)
        follow=1.-smoother(.26,4.38,f)
        velocity=smooth(.0,5.56,f)
        a=angle(t,'tide')
        track=1j*np.mean(trace(t+np.linspace(-.093,.118,12),'tide'))
        aim=V(xy(track*follow-.048j,.142*follow+.034))
        arm=V((sin(1.12-velocity*2.14),-cos(1.12-velocity*2.14),0))
        eye=aim+arm*(1.49+2.35*sin(pi*reveal)+.472*reveal)
        eye.z=.72+5.61*reveal+.24*u
        near=1j*trace(t,'tide')
        focus=V(xy(near*follow,.144))-.075*(eye-aim).normalized()*(-1)*follow
        shoot(eye,aim,42.-15.1*reveal,.54+.39*reveal,focus,roll=11.1*cos(u*pi*1.65)-.52-56.*smooth(3.84,7.83,f),stretch=1.31)
    return shootall
