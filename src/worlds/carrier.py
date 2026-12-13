"""The last moving part of the proof. A moth unfolds from beneath its rotor.

One clock, including its bearing, survives two changes of camera. For the
return flight the axis and the depth of the bore are in thorax coordinates.
"""
from stage import *
from choir_score import angle

class Carrier:
    def __init__(self,luna,clock,p):
        self.root=luna.root
        self.clock=clock
        self.clock.rotation_mode='QUATERNION'
        # The ivory case already has a 0.017 central hole in its back plate.
        # Its face is at z=.095. Mount the little spindle in this bearing.
        g=Geo()
        g.disk(p.line,.0168,.074,.0958,.0042,36,.00063)
        g.disk(p.gold,.0094,.095,.096,.0038,32,.00028)
        g.build('Seat of the axle',(0,.033,0.),self.root)
        g=Geo()
        g.disk(p.gold,.00445,0.,1.,.0001,28,.001)
        self.rod=g.build('Axle of the traveller',(0,.033,.079),self.root)
        g=Geo()
        g.disk(p.rim,.013,0,.005,.002,32,.0011)
        g.ball(p.gold,(0,0,.0045),(.009,.009,.0054),19,8)
        self.tip=g.build('End stone',par=self.root)
        self.zero=2.5*angle(39.73,'wheel')+.18
    def turn(self,t,hub=None):
        actor=self.root
        body=actor.rotation_quaternion if actor.rotation_mode=='QUATERNION' else actor.rotation_euler.to_quaternion()
        wheel=self.clock
        s=actor.scale.x
        age=max(t-40.43,0.)
        # Engage gradually; limit the advance per frame of the 24 teeth.
        spin=self.zero+.44*smooth(39.73,42.21,t)+1.493*(age-.47*(1.-exp(-age/.47)))
        axis=body@Quaternion((0,0,1),spin)
        if hub is not None:
            # The old regulator still has its own tilt as it leaves the tower.
            connect=smoother(39.94,40.43,t)
            axis=wheel.rotation_euler.to_quaternion().slerp(axis,connect)
        wheel.rotation_quaternion=axis
        close=smoother(40.63,41.44,t)
        ratio=mix(1.,.414*s,close)
        wheel.scale=(ratio,)*3
        # Height profile from the clearance of the folded membranes within
        # the solid outside radius of the descending wheel. At 41.12 s
        # the channel must stay open by at least .033 scene units.
        reach=s*(.051+.038*smoother(40.851,41.109,t))*(1.-smoother(41.123,41.408,t))
        z=.097*s+.029*ratio+reach
        offset=body@V((0,.033*s,z))
        if hub is not None:
            actor.location=hub-offset*(1.-smoother(41.045,41.585,t))
        wheel.location=actor.location+offset
        summit=(z+.029*ratio)/s
        self.rod.scale.z=summit-.079
        self.tip.location=(0,.033,summit)