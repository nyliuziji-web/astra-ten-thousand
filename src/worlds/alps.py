"""Faceted mountains from folded fractional noise, slope-painted snow and shadows."""
from stage import *
def ridged(p):
    rng=np.random.default_rng(2329)
    seed=rng.standard_normal((256,256))
    def field(x,y):
        u=x-np.floor(x);v=y-np.floor(y)
        u=u*u*(3-2*u);v=v*v*(3-2*v)
        i=np.floor(x).astype('i')%255;j=np.floor(y).astype('i')%255
        return (1-v)*((1-u)*seed[j,i]+u*seed[j,i+1])+v*((1-u)*seed[j+1,i]+u*seed[j+1,i+1])
    ny,nx=581,635
    y,x=np.mgrid[-58:81:complex(ny),-78:67:complex(nx)]
    warp=field(x*.099,y*.099)
    u=x*.042+31.84+.074*warp+.051*field(x*.23,y*.23)
    v=y*.055+11.47+.15*field(x*.071+713.,y*.061)
    base=np.zeros_like(x);w=1.
    for k in range(8):
        f=field(u,v)
        r=(1.-np.minimum(abs(f)*.63,1.))**1.27
        q=r*w
        base+=q*.562**k
        w=np.clip(.4+q,0.,1.)
        u,v=2.075*u+.47*v+33.7,2.075*v-.47*u+12.5
    radius=np.hypot(x,y-5.)
    mask=bend((radius-6.)/20.)
    h=-10.+mask*(14.*base-9.8)+warp*.96
    h+=1.3*np.cos(x*.4+y*.23)
    # 3D caps are brightest at an exposed crest, with silver trapped in the valleys.
    m,t,out=shade('Mirabilite in shadow')
    geo=node(t,'ShaderNodeNewGeometry')
    n=node(t,'ShaderNodeSeparateXYZ');link(t,geo,'Normal',n,0)
    z=node(t,'ShaderNodeSeparateXYZ');link(t,geo,'Position',z,0)
    rock=noise(t,1.08,.34,6,.65,geo.outputs['Position'])
    t1=mathnode(t,'MULTIPLY_ADD',n.outputs[2],.47)
    assign(t,t1.node,2,rock)
    t2=mathnode(t,'MULTIPLY_ADD',z.outputs[2],.067)
    assign(t,t2.node,2,t1)
    color=ramp(t,t2,[(.09,'19243D'),(.27,'364262'),(.51,'54627C'),(.589,'9DBACD'),(.621,'B7D5F6'),(.68,'E7EEFB'),(.93,'FFF8F2')])
    bs=node(t,'ShaderNodeBsdfPrincipled');assign(t,bs,'Base Color',color)
    bs.inputs['Roughness'].default_value=.565
    bump=node(t,'ShaderNodeBump');assign(t,bump,'Height',rock)
    bump.inputs['Strength'].default_value=.275;bump.inputs['Distance'].default_value=.136
    link(t,bump,0,bs,'Normal');link(t,bs,0,out,0)
    xyz=np.stack([x,y,h],-1).astype('f')
    u=np.arange((ny-1)*nx,dtype='i').reshape(ny-1,nx)[:,:-1].ravel()
    f=np.stack([u,u+1,u+nx+1,u+nx],-1)
    me=D.meshes.new('Rift valley')
    me.vertices.add(ny*nx);me.vertices.foreach_set('co',xyz.ravel())
    me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel())
    me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype='i'))
    me.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
    me.materials.append(m);me.update()
    obj('Cloud peaks',me)
