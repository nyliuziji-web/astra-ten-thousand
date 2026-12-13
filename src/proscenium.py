"""Listening tests for the families. Never included in the film."""
from score.instruments import *
def phrase():
    mix=Desk('A','orchestra',531)
    for j,p in enumerate(('wire','enamel','celesta','slate','brass')):
        for i,(at,n) in enumerate(zip([0,.427,.649,1.071,1.501], ('D4','A4','E5','F5','C5'))):
            strike(mix,.3+2.86*j+at,n,.75-.204*(i%2),pan=math.sin(i*3.41)*.37,spec=p,dec=.866,
                    hall=.71,vel=.474+.33*(i%2))
    audition('touch.wav',mix.print()[:tick(16.6)])
def orchestra():
    m=Desk('A','orchestra',301)
    t=.35
    for j,kind in enumerate(('cello','viola','choir','horn','pipe','flute')):
        a=.427 if j not in (0,3) else .391
        chord(m,t,'D2 A2 F3 E4' if j in (0,3) else 'D3 A3 F4 E5',2.829,a,kind,voices=5,hall=.89,attack=1.12,
            release=.508,grow=.73,intensity=.58,shape=[(0,.29),(2.44,1.19),(3.31,.3)])
        t+=3.64
    audition('stage.wav',m.print()[:tick(25.)])
if __name__=='__main__':
    t=time.monotonic()
    phrase()
    print('struck',time.monotonic()-t,flush=True)
    orchestra()
    print('sustained',time.monotonic()-t)
