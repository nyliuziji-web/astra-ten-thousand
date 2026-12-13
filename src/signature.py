"""The last line. Brush centreline, pressure and the angle of the hairs
in a 1000-unit opening. Each character has its own advance and baseline.
"""
from pathlib import Path
import math
import cv2 as cv
import numpy as np
from inscription import curve,paths
ROOT=Path(__file__).resolve().parent.parent

def pin(s):
    return [[float(j) for j in x.split()]+([.31] if len(x.split())==3 else []) for x in s.split('/')]
def hand():
    yield '我',1208,1.21,-53,paths(2)
    yield '，',333,.93,10,[pin('79 782 5/125 782 78 .06/130 846 81 .19/63 922 24 .56/14 944 1')]
    yield '及',1034,.984,8,list(map(pin,[
        '246 187 3/288 203 62/385 211 63/485 199 35/644 151 39/715 130 58 .3/764 152 74 .23/737 195 52 .35/636 342 53/626 365 36/677 363 34/777 341 48/815 358 72 .21/799 392 66/641 599 51/404 776 41/147 891 19/63 914 1',
        '368 207 1/381 241 61/344 377 75 .4/271 555 53/167 709 37/62 809 2',
        '311 399 1/366 424 23/483 526 46/637 665 63/814 766 82 .44/927 782 71 .45/981 776 3'
    ]))
    yield '我',1045,1.,-5,paths(1)
    yield '的',1032,.914,20,list(map(pin,[
        '284 67 3/301 98 76 .26/261 166 66/164 274 2',
        '64 258 1/112 282 59/136 379 58/149 603 47/167 786 78 .21/185 824 12',
        '125 315 1/206 291 46/332 256 43/380 254 78 .2/395 289 67/386 466 42/374 693 63/354 790 90 .1/329 739 9',
        '150 521 4/209 501 36/281 488 48/327 489 33/375 504 1',
        '158 743 4/202 722 52/292 696 41/356 690 53/400 710 2',
        '587 57 2/619 116 75/604 165 74/540 312 51/432 477 1',
        '559 321 2/600 333 41/766 283 38/856 252 42/907 264 83 .1/922 321 61/874 674 64/817 850 91 .15/750 916 102 .24/708 890 47/610 794 1',
        '524 469 1/598 488 43/663 533 72 .28/683 584 74/667 612 43 .19/615 599 1'
    ]))
    yield '一',1023,1.006,-25,[pin('45 489 1/86 519 67 .48/179 530 80 .32/417 507 36 .34/693 467 46 .75/822 449 65 .5/897 460 61 .36/953 478 2')]
    yield '万',1050,1.023,25,list(map(pin,[
        '84 191 2/152 215 77/242 211 49/535 169 34/741 135 43/829 116 67/903 127 56/931 143 2',
        '371 411 1/443 426 42/601 395 52/725 358 36/766 366 81 .18/781 417 64 .21/733 646 81/663 836 111 .19/591 892 84/531 849 45/437 753 1',
        '439 190 4/468 229 83 .21/450 317 72 .24/378 520 61/244 741 42/67 895 2'
    ]))
    yield '种',1028,.975,0,list(map(pin,[
        '353 118 2/378 143 58/312 186 75/206 222 42/76 253 1',
        '28 411 1/64 434 61/140 419 39/271 381 43/369 353 51/432 358 4',
        '228 211 1/258 245 56/244 468 41/216 774 69/210 916 76 .09/196 947 1',
        '244 401 1/208 470 52/120 630 37/3 738 2',
        '258 457 1/306 475 47/368 529 72 .44/354 568 4',
        '422 287 1/460 322 71/467 414 48/487 616 68/504 651 4',
        '483 347 3/615 317 43/846 256 54/902 278 71 .07/899 328 61/838 547 67/809 589 5',
        '486 593 1/546 588 56/680 565 44/795 544 53/857 552 17',
        '623 34 1/677 85 78/667 235 53/645 495 39/636 780 70/637 944 43 .21/640 989 2'
    ]))
    yield '可',1032,.954,23,list(map(pin,[
        '41 197 3/94 212 66/151 211 51/535 153 37/791 127 48/875 122 68/948 142 13',
        '176 349 1/226 383 64/253 558 65/263 656 81 .21/282 688 7',
        '228 414 2/387 372 52/496 339 51/550 361 74 .13/539 402 63/484 608 62/472 634 4',
        '249 629 1/310 624 53/435 593 43/509 585 53/534 597 2',
        '684 148 4/743 182 61 .15/759 255 64 .12/766 513 41/770 752 69/757 874 104 .25/726 913 74 .27/682 879 50/541 763 1'
    ]))
    yield '能',1147,1.02,8,list(map(pin,[
        '273 81 4/293 123 83 .17/218 216 51/99 322 34/79 353 38 .14/141 343 55/302 294 31/420 253 2',
        '328 190 1/391 218 38/452 284 73/449 322 31/432 328 1',
        '149 405 2/176 441 66/167 591 42/134 830 56/116 896 48/103 907 1',
        '169 461 1/237 438 34/370 403 43/414 418 76 .14/427 497 56/405 786 60/388 876 88/352 906 51/267 808 1',
        '158 606 3/188 582 42/317 541 32/384 551 2',
        '141 727 1/226 695 46/337 675 41/399 689 1',
        '813 103 3/842 132 62/760 194 53/575 271 3',
        '553 53 3/586 106 79/568 259 49/569 372 60/632 407 55/796 405 48/923 371 84 .06/918 336 47/912 235 2',
        '836 515 4/849 552 69 .5/733 613 46/560 673 1',
        '535 465 2/576 504 63/551 670 42/549 784 59/595 845 57/735 874 49/890 865 64/992 822 99 .08/989 780 46/972 626 2'
    ]))

def mark():
    ink=list(hand())
    height=1310
    width=sum(k for _,k,*args in ink)
    total=np.zeros((height,width),'uint8')
    glint=np.zeros_like(total)
    flow=np.zeros_like(total)
    x=43
    rng=np.random.default_rng(241)
    for index,(c,adv,size,rise,lines) in enumerate(ink):
        for n,segment in enumerate(lines):
            xy,ac=curve(segment,351)
            # A sharper line on the longer downward pulls.
            # Each contact belongs to the preceding motion.
            incline=[.0,0,.012,-.013,.029,-.031,-.024,.006,-.026,-.047][index]
            xy[:,1]+=incline*(xy[:,0]-477)
            xy*=size;xy+=(x,147+rise)
            ac*=size
            speed=np.linalg.norm(np.gradient(xy,axis=0),axis=1)
            phase=np.linspace(0,1,len(xy))
            # Deposit a wedge of ink, with independent fraying on the edges.
            def hairs():
                return np.interp(phase,np.linspace(0,1,58),rng.uniform(-.077,.077,58))
            a,b=hairs(),hairs()
            low=np.rint(xy+ac*(.952+a[:,None])).astype('i')
            high=np.rint(xy-ac*(.945+b[:,None])).astype('i')
            shine=np.uint8(np.clip(150+.46*speed+33*np.sin(2.8*phase+2*n+index)+9*a,0,255))
            for i in range(len(low)-1):
                pts=np.array([low[i],high[i],high[i+1],low[i+1]])
                cv.fillConvexPoly(total,pts,255)
                cv.fillConvexPoly(glint,pts,int(shine[i]))
                cv.fillConvexPoly(flow,pts,round(255*((n+phase[i])/len(lines))))
            # Thinner, skipping channels run with the direction of the wrist.
            for j in range(24):
                side=rng.choice([1.,-1.])*rng.uniform(.13,1.027)
                start=rng.integers(0,298);end=min(351,start+rng.integers(31,126))
                tr=xy+ac*(side*(1+hairs()*.23))[:,None]
                path=np.rint(tr[start:end]).astype('i')
                intensity=int(rng.uniform(48,224))
                cv.polylines(total,[path],False,intensity,1,cv.LINE_AA)
        x+=adv
    # Crop to the actual surface with a breathing allowance.
    l,t,w,h=cv.boundingRect(total)
    s=np.s_[max(0,t-42):t+h+42,max(0,l-31):l+w+31]
    return total[s],glint[s],flow[s]
if __name__=='__main__':
    total,glint,flow=mark()
    np.savez_compressed(ROOT/'assets'/'sign.npz',ink=total,glint=glint,flow=flow)
    g=cv.resize(total,(1820,round(1820*len(total)/total.shape[1])),interpolation=cv.INTER_AREA)
    rgb=np.zeros((len(g)+130,1970,3),'u1')+np.array([10,12,16],'u1')
    rgb[65:-65,75:-75]+=np.uint8(np.minimum(239,g[:,:,None]*np.array([.521,.825,.94])))
    cv.imencode('.png',rgb)[1].tofile(ROOT/'qa'/'hand.png')

