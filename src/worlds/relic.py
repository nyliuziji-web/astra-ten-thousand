"""One instrument, on one key, loaded with everything it remembers."""
from stage import *
from worlds.abbey import seed
from worlds.garden import Garden
from worlds.throat import Cable,collar,keycap,harp
from worlds.lens import bank,gyre,spectrum
from worlds.moth import Luna
from worlds.planetary import sprocket
from worlds.birds import farwing,farbody,shade_wings,compound
from worlds.stone import colours
from filaments import Strands
from worlds.miniature import Weather

class Relic:
    def __init__(self,p):
        self.p=p
        self.clock=colours();self.clock.rim=self.clock.soot
        self.opt=spectrum()
        self.corner=V((0.,-4.327,-1.184))
        self.root=parent('The last garden',at=self.corner)
        self.root.rotation_euler.x=.321
        self.axis=rot(.321,'X').to_3x3()
        prior=set(B.context.scene.objects)
        self.flower=Garden(p,0,2)
        for o in B.context.scene.objects:
            if o not in prior:o.parent=self.root
        p.line=self.clock.line
        self.luna=Luna(p,flex=True)
        self.crown=sprocket(self.clock,.181,24,.038).build('A small escapement')
        from worlds.carrier import Carrier
        self.traveller=Carrier(self.luna,self.crown,self.clock)
        self.dew=ball('A remembered drop',water("An entire season","F9FFFF",rough=.004),(0,0,0),1.,109,80,par=self.root)
        self.recall=Weather(p,self.dew)
        self.ember=seed(p).build('The iris of the flower')
        self.punch=point((0,-5.6,-1.51),'FF530E',.0,.116)
        self.filament=area('The plucked string',(-.046,-5.84,-.741),(0,-5.726,-1.14),'9BE9FF',.0,1.72,.066)
        self.beam=point((0,-.3,.79),'56D9FC',2.91,.11,self.root)
        self.band=point((-.43,-.26,.92),'FFBC64',.96,.057,self.root)
        self.echo=point((.21,.74,.82),'FF8D4C',.74,.17,self.root)
        # All the old sounding levers, with a window left for one new key.
        keys=[];gear=[]
        for j in range(7):
            for i in range(-12,13):
                x=.773*i+.327*(j%2)
                if abs(x)<1.23 and j<3:continue
                keys.append((x,-4.77+.771*j,-1.91+.073*j))
                gear.append((x,-4.93+.771*j,-1.782+.073*j))
        self.cells=np.array(keys);self.gpos=np.array(gear)
        self.presses=Instances('Keys with a memory',keycap(p),len(keys))
        self.cogs=Instances('A windlass on each key',sprocket(self.clock,.223,24,.051),len(keys))
        self.cord=Cable(p,l=8.,nr=951)
        self.string=B.data.objects['The breathing string']
        self.string.location=(0.,-5.57,-1.361)
        self.ferrules=[]
        for i in (-1,1):
            self.ferrules.append(collar(p).build('An old friend',(i*1.209,-5.57,-1.361)))
        self.wheel=gyre(self.opt,1.38).build('The lens ring')
        self.wheel2=gyre(self.opt,1.56).build('The thin ring')
        self.wheel.location=(0.,-3.586,-.414)
        self.wheel2.location=(0.,-3.534,-.423)
        self.spyglass=bank(self.opt).build('Revolving specimen')
        self.needle=parent('Rotating hinge',at=(.813,-3.384,-.084))
        self.station=self.needle.location.copy()
        self.spyglass.parent=self.needle
        self.spyglass.scale=(.305,)*3
        g=Geo()
        # A second gimbal around the glass, with its own marked meridian.
        meridian=rot(pi/2,'X')
        g.hoop(p.silk,.357,.0,.005,112,8,meridian)
        g.hoop(self.opt.rose,.372,.0,.0028,112,7,meridian)
        for n in range(72):
            step=meridian@rot(TAU*n/72)
            g.box(self.opt.gold if n%3 else self.opt.rim,(.365,0,0),(.0168,.0046,.005),step)
            if n%9==0:
                g.disk(self.opt.gold,.018,-.007,.007,.008,16,.0013,step@pos(.361,0.,0.))
                g.ball(self.opt.ruby,(.361,0.,0.),.0098,18,9,step)
        self.meridian=g.build('On the balcony',par=self.needle)
        rng=np.random.default_rng(8122)
        g=Geo();g.ball(p.dew,(0,0,0),1,16,9)
        self.dots=Instances('Salt on the glass',g,106,self.spyglass)
        a=rng.random(106)*TAU;r=.745*np.sqrt(rng.random(106))
        self.dots.set(arr(len(a),np.cos(a)*r,np.sin(a)*r,.308-.318*r*r),scl=rng.uniform(.006,.029,106))
        self.strike=ball('A question, again',p.sun,(0.,0.,0.),.048,20,8)
        self.charge=point((0,0,0),'FF9837',.0,.09)
        # The flakes in the dust have already started to make a colony.
        shade_wings(self.opt,True)
        n=223
        self.shoal=Instances('Colony - abdomen',farbody(self.opt),n)
        self.sw=[Instances('Colony - wings',farwing(self.opt,0,sign),n) for sign in (-1,1)]
        self.phi=rng.random(n)*TAU;self.delay=rng.random(n)
        self.lt=.54*rng.standard_normal((n,3))
        self.balcony=parent('Last notes')
        for o in [self.needle,self.shoal.ob,self.wheel,self.wheel2,self.string,*self.ferrules,self.sw[0].ob,self.sw[1].ob]:
            o.parent=self.balcony
        ss=Geo()
        ss.ball(p.alive,(0,0,0),1.,9,5)
        self.sparks=Instances('From the first syllable',ss,361)
        self.timer=rng.uniform(-.03,.29,361)
        self.jump=rng.uniform(.043,2.431,361)
        self.rangle=rng.random(361)*TAU
        self.dust=rng.uniform(.00083,.0064,361)
        self.scan=Strands('A coming word',p.alive,8,128,5)
    def draw(self,t):
        opening=smoother(4.82,6.842,t)
        reset=smoother(11.2,13.76,t)
        return_t=smooth(14.69,17.2,t)
        excitement=smooth(15.68,18.02,t)
        press=.8*exp(-((t-7.285)/.23)**2)+.43*exp(-((t-16.17)/.22)**2)+.302*exp(-((t-8.48)/.136)**2)
        pose=.06+.938*opening-.53*reset+.489*return_t
        self.flower.move(np.array([pose]),np.array([press]))
        h=float(self.flower.h[0])+.216
        fall=smoother(8.73,10.92,t)
        bend_t=.043*sin(t*3.71)-.031
        shape=.109*(1.+.142*sin(7.*t))-.086*press+.061*exp(-((t-7.51)/.21)**2)
        size=.187*opening*(1.-fall)+.094*fall
        vz=h+.185+.291*(1.-opening)
        wet=V((-.063*opening,.063,vz))
        self.dew.scale=(size*(.98-shape)+.0001,size*(.88+.076*fall+.061*press)+.0001,size*(1.042+shape)+.0001)
        if fall:
            # The last drop leaves the centre and clings to a particular
            # inner vane. Follow its local ridge as the mechanism closes.
            landing=smoother(8.86,10.373,t)
            ridge=self.flower.layers[0][2][1][0].me
            leaf=ridge.vertices[3].co
            basis=Euler(ridge.attributes['rot'].data[3].vector).to_matrix()
            u=.324+.476*landing+.028*sin(7.6*t)*smooth(10.1,10.32,t)*smooth(12.28,10.31,t)
            z=.232*(.70*u**3+.30*u**2)-.023*sin(u*pi)**.6
            grad=(.232*u*(2.10*u+.60)-.023*.6*pi*cos(pi*u)*sin(pi*u)**(-.4))/.518
            normal=basis@V((-grad,0.,1.)).normalized()
            contact=leaf+basis@V((.518*u,0.,z))
            reach=V(tuple(x*y for x,y in zip(self.dew.scale,normal))).length
            wet=wet.lerp(contact+normal*(reach*.89),landing)
            wet.z+=.061*sin(pi*landing)
        self.dew.location=wet
        self.recall.fly(t,fall)
        self.ember.rotation_euler=(.21,.04,1.61*t)
        self.ember.scale=(.127+.018*press,)*3
        self.bound=self.corner+self.axis@wet
        self.focus=self.corner+self.axis@V((0.,0.,h+.126))
        self.under=self.corner+self.axis@V((0.,0.,h-.047))
        self.mouth(t)
        self.beam.data.energy=opening*(.94+.35*cos(2*t)+.91*excitement)*(1.-.82*reset*(1-return_t))
        self.band.data.energy=opening*(1.62+.47*cos(3.8*t))*(1.-.82*reset*(1-return_t))
        self.echo.data.energy=opening*.83*(1.-.55*reset*(1-return_t))
        self.wheel.rotation_euler=(pi/2+.16*sin(t*1.67),.16*sin(t),.21*cos(t*1.145))
        self.wheel2.rotation_euler=(pi/2+.24*sin(t*1.43),-.19*t,.37*sin(t*1.14))
        self.spyglass.rotation_euler=(1.36+.34*sin(t*1.42),.14*cos(t*1.93),t*2.161)
        self.needle.rotation_euler=(0.,.15*sin(t*2.71),-.31)
        # Follow the inner sphere from the zenith. During the landing
        # the clear sky behind the moth belongs to the two fine tails.
        self.needle.location=self.station
        if t<10.226:
            pivot=self.wheel.location
            a=V((.427,-3.56,.354)).lerp(V((.241,-3.579,.441)),smoother(5.63,6.97,t))-pivot
            b=self.station-pivot
            s=smoother(8.652,10.226,t)
            self.needle.location=pivot+a.lerp(b,s).normalized()*mix(a.length,b.length,s)
        self.spyglass_point=self.needle.location.copy()
        n=len(self.cells);x,y,z=self.cells.T
        deflection=(.179*np.exp(-((t-6.5-.15*abs(x)-.133*(y+4.))/.216)**2)
                     +.174*np.exp(-((t-16.042-.194*abs(x)-.181*(y+4.))/.214)**2))
        # Two sides of the keyboard fold away in a staggered wave.
        sink=bend((t-17.37-.104*abs(x)-.079*(y+4.8))/1.67)
        sign=np.sign(x+.0001)
        dx=sign*(.782+4.38*np.exp(-.49*abs(x)))*sink
        dy=.36*sink*(y+4.71)
        dz=-(3.71+1.53*np.cos(.4*x)+.147*(y+4.))*sink+.19*np.sin(sink*pi*2.)
        spin=.86*sink*sign
        self.presses.set(arr(n,x+dx,y+dy,z-deflection+dz),arr(n,.017*np.sin(3*x)+.49*sink,.02*np.cos(y)+spin,.12*x))
        self.cogs.set(self.gpos+arr(n,dx,dy,dz),arr(n,pi/2,spin,t*np.sign(x+.1)*.7))
        self.root.location.z=self.corner.z-3.89*smoother(18.17,20.86,t)
        self.balcony.location.z=-4.89*smoother(18.057,20.736,t)
        along=(t-16.075)*4.54
        self.cord.pulse(along,t,.091+.98*smooth(15.915,16.24,t))
        self.strike.location=(along,-5.59,-1.28+.039*sin(t*19.))
        if t>14.15:self.cradle(t,along)
        self.strike.scale=(.001+.49*smooth(15.471,15.894,t)*(1-smooth(16.81,17.41,t)),)*3
        self.charge.location=self.strike.location+V((0.,-.031,.116))
        self.charge.data.energy=2.8*smooth(15.53,15.91,t)*smooth(17.41,16.97,t)
        # Approach from the iris of the hall. The landing is relative to the
        # articulated flower, so weight transfers to its stem before take-off.
        onset=smoother(-.19,6.636,t)
        approach=smoother(3.56,7.23,t)
        airborne=V((.95*sin(t*2.1)*sin(t*pi/7),16.88-21.11*onset,
                     .25+2.07*sin(clamp(t/6.94)*pi)**1.37+.37*sin(t*3.6)*sin(min(1.,t/6.94)*pi)))
        torso=smoother(6.51,7.251,t)*(1.-smoother(8.39,9.153,t))
        weight=smoother(6.725,7.201,t)*(1.-smoother(8.39,8.724,t))
        perch=self.bound+self.axis@V((-.023,.004,self.dew.scale.z+.046-.018*press+.003*sin(8.26*t)))
        free=smoother(8.483,10.07,t)
        flutter=V((-.17+.39*sin(2.87*t),.233*cos(4.3*t),.107*sin(4.5*t)))
        tail=V((-.407,-4.35,.003))+flutter
        away=smoother(10.26,12.59,t)
        nest=V((.686,-3.965,.241))
        fn=airborne.lerp(perch,approach).lerp(tail,free).lerp(nest,away)
        # The long hindwings have to clear the near side before the feet
        # find their purchase. Hold an arc through the last two strokes.
        brake=smoother(5.37,6.346,t)*(1.-smoother(6.51,7.235,t))
        push=smoother(8.465,9.019,t)*(1.-smoother(9.481,10.297,t))
        cushion=.0068*smoother(6.7,7.183,t)*(1.-smoother(8.61,9.06,t))
        fn+=self.axis@V((0.,0.,.143*brake+.199*push+cushion))
        self.flight=fn
        self.luna.root.location=fn
        face=1.-smoother(.26,3.15,t)
        shift=smooth(6.46,7.182,t)
        fold=.653*smoother(6.51,7.347,t)*(1.-smooth(8.32,8.983,t))
        fly=(rot(pi+.33*sin(2.17*t)*sin(.71*t)-.69*shift+.9*free)@rot(.23*sin(t*4.1)*sin(.31*t),'Y')@rot(mix(.625,.92,face)+.246*sin(2*t)*sin(t*.33),'X')).to_quaternion()
        land=(rot(.321,'X')@rot(pi-1.17+.104*sin(3.31*t))@rot(.179+.094*sin(6.*t),'X')).to_quaternion()
        flutter_a=.968-.77*smoother(6.46,7.81,t)+.79*free-.72*away
        flutter_a-=.28*smoother(5.906,6.314,t)*(1.-smoother(6.492,6.951,t))
        scale=.523+.191*smooth(.31,2.72,t)-.439*approach-.153*free-.071*away
        self.luna.root.scale=(scale,)*3
        self.luna.alight(t,weight,self.bound,self.dew.scale,fly.slerp(land,torso),self.axis,torso)
        self.luna.beat(t+52.,open=1.-fold,amp=flutter_a,phase=7.87*(t+52-42.43)+2.03+.96*t*t/(t+2))
        self.traveller.turn(t+52.)
        self.colony(t,away,reset,return_t)
    def colony(self,t,away,quiet,return_t):
        a=self.phi;delay=self.delay
        n=len(a)
        rise=bend((t-8.19-1.41*delay)/3.526)
        pulse=rise*(1.-quiet*.761)*(1.-.54*return_t)
        size=(.5+delay)*.0112*rise*(1.-.52*quiet*(1.-return_t))+.00001
        spread=.023+.241*pulse+.071*quiet
        u=a+t*(1.71+.84*delay)
        ring=.134+.31*delay+.066*np.sin(2*t+a)
        ctr=np.array([.813,-3.841,-.087])
        coord=arr(n,np.cos(u)*ring,.036*np.sin(5*u),np.sin(u)*ring)
        ds=self.lt*spread[:,None]+coord
        z=arr(n,-.21,-4.39,.101)
        xyz=z+(ctr+ds-z)*rise[:,None]
        # Lift the little colony out of the path swept by the lens. A
        # paraboloid tangent to the outer sphere lets them drift past it.
        def part(pivot,radius):
            dx=xyz[:,0]-pivot[0];dz=xyz[:,2]-pivot[2]
            wall=pivot[1]-radius+(dx*dx+dz*dz)/(.2+2.*radius)
            xyz[:,1]-=.037*np.logaddexp((xyz[:,1]-wall)/.037,0.)
        part(self.needle.location,.406)
        if t>8.16:
            pos=self.flight-V((0.,0.,self.balcony.location.z))
            part(pos,1.77*self.luna.root.scale.x+.027)
        pitch=.17*np.sin(3*t+a);yaw=np.mod(u+.6,TAU)
        w=TAU*t*(3.15+.43*delay)+a
        self.shoal.set(xyz,arr(n,pi/2+.15*np.sin(a),u,.27*np.sin(w)),size)
        for sign,obj_ in zip([-1,1],self.sw):
            obj_.set(xyz,arr(n,1.52+.22*np.sin(a),-u+.43*np.sin(w)*sign,.82*np.sin(w)*sign),size)

    def cradle(self,t,along):
        # The winding goes still where it enters each ferrule. The loaded
        # span deflects as a single bundle. Use a soft jaw at the contact.
        cord=self.cord
        v=np.empty(cord.points.shape,'f')
        cord.me.vertices.foreach_get('co',v.ravel())
        x=v[:,0]
        clampzone=1.-bend((np.abs(np.abs(x)-1.209)-.274)/.244)
        v+=(cord.points-v)*(clampzone*smoother(14.15,14.94,t))[:,None]
        if 15.15<t<16.86:
            ctr=self.ember.location-self.string.location
            radius=self.ember.scale.x*1.002+.0019
            delta=x-ctr.x
            m=abs(delta)<radius
            gap=radius*radius-delta[m]**2-(v[m,1]-ctr.y)**2
            spread=np.maximum(0.,1.-(np.sqrt(delta*delta+.0256)-.16)/.79)
            w=spread*(1.-clampzone)
            limit=(v[m,2]-ctr.z+np.sqrt(np.maximum(0.,gap)))/np.maximum(.10,w[m])
            pressure=max(0.,float(np.max(np.where(gap>0.,limit,0.))))
            v[:,2]-=pressure*w
        # Let the point of light ride the braid. Weight the cross-section
        # continuously, even as it passes from one ring of vertices to the next.
        if abs(along)<2.:
            m=abs(x-along)<.107
            weights=np.exp(-((x[m]-along)/.022)**2)
            near=np.average(v[m],axis=0,weights=weights)
            light=V((along,self.string.location.y+float(near[1])-.041,
                     self.string.location.z+float(near[2])+.054))
            self.strike.location=self.strike.location.lerp(light,smoother(2.,1.54,abs(along)))
        place(cord.me,v)
    def mouth(self,t):
        def point0(t):
            rise=smoother(13.88,15.89,t)
            rest=self.under.lerp(V((0.,-5.622,-1.346)),rise)
            arc=sin(pi*rise)
            extra=arc**1.42*smoother(14.02,14.46,t)
            rest.z+=.593*arc+.306*extra
            rest.y=mix(rest.y+.106*extra,-5.622,smoother(.288,.771,rise))
            d=max(0.,t-16.075)
            take=smoother(16.04,17.94,t)
            turn=smoother(17.19,20.936,t)
            widen=smooth(16.94,18.95,t)*smooth(21.85,19.09,t)
            orbit=V((.687-1.34*sin(d*2.07),-5.088+4.497*turn,1.013+1.11*cos(d*2.07)))
            orbit.x+=.467*sin(3.715*t)*widen
            bob=exp(-3.*d)*sin(d*13.4)*.27
            rest.z+=bob+.051*smoother(14.85,15.87,t)
            return rest.lerp(orbit,take)
        fire=smoother(14.36,16.06,t)
        strike=exp(-((t-16.075)/.11)**2)
        self.core=here=point0(t)
        self.ember.location=here
        self.ember.scale=(self.ember.scale.x+.037*fire+.019*strike+.084*smooth(17.15,20.777,t),)*3
        self.ember.rotation_euler=(.21+.27*fire,.04-.31*fire,1.61*t+1.77*smooth(16.18,17.41,t))
        self.punch.location=here+V((-.086,-.256,.21))
        self.punch.data.energy=.655*fire+4.819*strike+1.728*smooth(17.22,18.9,t)
        self.filament.data.energy=(16.*fire+15.*strike)*smooth(18.37,16.4,t)
        age=t-16.075-self.timer
        dis=age*self.jump
        h=np.sin(self.rangle)
        points=arr(361,dis*1.65*h,-5.633+dis*np.cos(self.rangle),-1.29+.217*h+dis-.784*age**2)
        self.sparks.set(points,scl=.000001+self.dust*bend(age/.046)*bend((1.87-age)/1.27))
        if t<16.077:
            # No residue from a subsequent exposure when scrubbing backwards.
            place(self.scan.me,np.zeros((len(self.scan.me.vertices),3),'f'))
            return
        v=np.arange(8)[:,None];u=np.linspace(0,1,128)
        tz=t-.889*u
        base=np.array([point0(w) for w in tz])
        radius=.021+.13*u+.081*u*u
        omega=v*TAU/8.+t*7.21-u*(5.37+v*.91)
        rx=radius*np.cos(omega)
        ry=radius*np.sin(omega+u*1.24)
        rz=radius*np.cos(omega-.89)
        track=base+np.stack([rx,ry,rz],axis=-1)
        width=.000001+(.0016+.0012*np.sin(omega+v))*(1.-u)*bend((tz-16.16)/.67)
        self.scan.set(track,width)

