"""A tiny, working garden, kept inside one lens of rain."""
from stage import *
from worlds.garden import Garden
from rain_clock import Basin

class Weather:
    def __init__(self,p,dew):
        self.sphere=dew
        axis=parent('A cloud in the hand',p=dew)
        self.axis=axis
        plates=parent('Recollection',p=axis,at=(0,0,-.223))
        self.plates=plates
        prior=set(B.context.scene.objects)
        bed=Garden(p,3,1)
        for o in B.context.scene.objects:
            if o not in prior:o.parent=plates
        # Same receptors, same history as in the early rain.
        self.bed=bed
        self.model=Basin(bed.x,bed.y)
        self.n=bed.n
        g=Geo()
        star=emission('Rain kept in amber','D9F8FF',3.71)
        self.star=star
        g.ball(star,(0.,0.,0.),1.,8,5)
        self.glints=Instances('Falling amongst receptors',g,self.n,plates)
        self.lt=point((-.143,.216,.343),'ACEEFF',.05,.037,axis)
        self.edge=point((.312,.354,.174),'FFEED1',.073,.025,axis)
        for o in (self.lt,self.edge):
            o.visible_transmission=False
            o.visible_glossy=False
        self.heights=np.sqrt(np.maximum(.01,(.877/.109)**2-bed.x**2-bed.y**2))+1.3
    def fly(self,t,fall):
        appear=smooth(5.83,7.55,t)*(1.-smooth(10.18,11.73,t))
        self.axis.rotation_euler=(.392+.046*sin(2.131*t),.044+.03*sin(3.72*t),1.63+.423*t+1.36*fall)
        self.plates.scale=(.109,)*3
        when=87.43+(t-7.)*1.141
        a,press,_,until,_,_=self.model.response(when)
        # Keep the falling drop's identity within an exposure. The next
        # event can be a full rain column away.
        mid=87.43+(round(t*FPS)/FPS-7.)*1.141
        if abs(when-mid)>1.e-7:
            until=np.maximum(0.,self.model.response(mid)[3]-(when-mid))
        self.bed.move(a,press)
        z=self.bed.h+.229+until*(13.73-2.41*np.minimum(1.,until))
        scale=.103*bend((self.heights-z)/1.56)*bend((z-.39)/.213)+.00001
        self.glints.set(arr(self.n,self.bed.x,self.bed.y,np.minimum(z,self.heights)),scl=arr(self.n,scale,scale,scale*1.63))
        emitpower(self.star,4.4*appear)
        self.lt.data.energy=.437*appear*(1.-.76*fall)
        self.edge.data.energy=.251*appear*(1.-.76*fall)
