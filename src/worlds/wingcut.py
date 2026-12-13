"""Keep the same animal, inside the frame of the next camera.

The last orbit around the clock faces the regulator from below. Rotate
that orbit plus both rigid orientations about the vertical to approach
the gate of the swarm. The perspective and the time of the wingbeat are
identical at the cut. Leave through the camera of the returning traveller.
"""
from stage import *
from worlds.choir import aperture

def passage(f,t,retreat,hero,lift,spread,collect):
    opening=1.-smoother(0.,1.24,f)
    home=smoother(7.94,8.98,f)
    # Time from the lift, in the clock city.
    tail=7.+f
    r=.034+1.2861+1.66-.868*smooth(5.55,7.71,tail)
    dist=mix(2.74+9.53*retreat-10.29*collect,r,opening)
    dz=mix(-1.93-.27*retreat+1.53*collect,-1.783,opening)
    lens=mix(33.+.79*hero+5.24*lift,48.45-15.43-2.93,opening)
    roll=mix(2.7-13.44*sin(2.69*f)*hero*(1.-spread)-1.8*lift+18.*collect,
             aperture(36.)[-1]+6.,opening)
    stop=mix(.421+.72*retreat,.92-.28+.41,opening)
    dist=mix(dist,2.088,home)
    dz=mix(dz,-.67,home)
    lens=mix(lens,39.,home)
    roll=mix(roll,18.9,home)
    stop=mix(stop,1.1,home)
    az=(.68*sin(1.13*f)*hero-.42*hero)*(1.-spread)
    displace=V((dist*sin(az),-dist*cos(az),dz))
    # The winding wheel now inherits the orientation of the thorax.
    turn=-.89-1.71
    yaw=pi-.27*sin(f*3.16)*hero
    yaw=mix(yaw,pi+math.remainder(-.55+turn-pi,TAU),opening)
    pose=(mix(.31+.092*sin(7.87*(t-42.43))+.61*hero,.92,home),
           .19*sin(6.*t)*(1.-lift),mix(yaw,pi,home))
    scale=mix(mix(.671*(1.-.22*retreat),.67101,opening),.523,home)
    return scale,pose,displace,lens,stop,roll,mix(1.,1.1,home)
