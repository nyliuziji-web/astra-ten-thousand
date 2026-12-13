"""Conducting score for 我. Seven hand-set paths, in a 1000 by 1000 aperture.
Coordinates are x, y, contact width, shear along the path. The pressure order
is an artistic decision. No optical tracing or font conversion is involved.
"""
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
import cv2 as cv
import os,math
ROOT=Path(__file__).resolve().parent.parent
def paths(v=0):
    if v==2:
        return [
          [(365,85,3,.09),(391,113,57,.22),(317,169,53,.72),(189,224,27,.62),(102,256,1,.3)],
          [(49,433,3,-.22),(102,452,67,.29),(225,413,45,.38),(472,360,29,.12),(748,311,39,.67),(841,297,57,.35),(897,307,43,.33),(923,322,1,.36)],
          [(262,206,4,.32),(308,249,48,.28),(312,338,51,.42),(291,555,43,.4),(276,758,76,.29),(267,834,95,.24),(246,857,63,.16),(222,825,39,.32),(140,756,1,.74)],
          [(77,668,2,.15),(112,684,82,.24),(171,639,57,.35),(326,544,30,.53),(469,454,1,.46)],
          [(470,44,3,.13),(508,80,59,.09),(515,192,40,.27),(546,396,51,.46),(645,663,58,.33),(762,793,100,.44),(861,850,103,.19),(882,841,79,.08),(893,799,53,.07),(906,625,1,.5)],
          [(748,405,3,.13),(761,446,62,.23),(701,556,63,.37),(580,672,44,.39),(455,752,31,.16),(333,805,1,.34)],
          [(654,113,1,0),(724,125,42,.27),(777,166,78,.29),(777,202,42,.27),(707,219,2,.16)]]
    if v==0:
        return [
          [(372,88,5,0),(393,130,74,.5),(309,182,61,.6),(193,225,37,.3),(103,246,2,.25)],
          [(47,422,1,-.6),(91,435,74,.54),(233,401,52,.38),(467,367,40,.45),(757,324,52,.89),(845,307,74,.46),(915,328,26,.29),(917,340,2,.24)],
          [(265,209,4,.13),(313,241,59,.22),(316,328,61,.1),(308,526,55,.4),(308,740,77,.3),(305,829,106,.4),(282,866,79,.2),(253,830,50,.22),(158,761,1,.62)],
          [(82,637,6,.09),(109,662,87,.23),(169,634,68,.53),(319,554,51,.44),(480,459,1,.38)],
          [(473,56,3,.13),(513,85,72,.43),(524,186,57,.31),(555,397,64,.32),(658,686,76,.72),(763,795,100,.28),(856,839,119,.1),(885,826,83,.18),(892,771,58,.16),(916,606,2,.36)],
          [(732,411,3,.2),(750,449,79,.2),(713,519,69,.51),(600,646,55,.35),(483,738,35,.12),(367,803,2,.25)],
          [(654,100,1,0),(751,134,69,.27),(793,193,82,.18),(782,214,45,.85),(719,214,2,1.)]]
    return [
          [(369,96,2,.2),(389,127,79,.35),(267,209,52,.45),(109,286,3,.18)],
          [(51,459,4,.16),(120,473,73,.64),(242,425,48,.35),(571,349,29,.19),(811,291,67,.59),(933,310,2,.05)],
          [(277,228,1,.12),(307,260,52,.3),(294,394,53,.34),(263,632,62,.63),(229,877,88,.1),(194,844,48,.53),(124,751,2,.36)],
          [(70,704,6,.05),(104,734,80,.21),(199,643,47,.21),(482,444,2,.41)],
          [(467,33,2,.11),(503,77,60,.13),(501,207,49,.73),(556,546,59,.28),(692,778,85,.21),(879,909,118,.12),(904,858,76,.15),(892,638,1,.39)],
          [(759,360,2,.11),(768,407,61,.3),(653,594,60,.55),(435,779,29,.28),(315,836,1,.39)],
          [(626,104,2,.0),(732,110,60,.4),(805,158,74,.43),(766,188,45,.31),(694,212,2,.28)]]
def curve(data,n):
    a=np.array(data,dtype='d');s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a[:,:2],axis=0),axis=1))]
    s/=s[-1];p=np.linspace(0,1,n)
    xy=CubicSpline(s,a[:,:2],bc_type='natural')(p)
    weights=PchipInterpolator(s,a[:,2:])(p)
    d=np.gradient(xy,axis=0)
    d/=np.linalg.norm(d,axis=1)[:,None]
    across=(np.c_[-d[:,1],d[:,0]]+d*weights[:,1,None])*weights[:,0,None]*.5
    return xy,across
def etch(v=0,size=2048):
    mark=np.zeros((size,size),np.uint8)
    phases=np.zeros_like(mark)
    for i,seg in enumerate(paths(v)):
        a,b=curve(seg,400)
        edges=[]
        for j in [-1,1]:
            x=np.linspace(0,1,len(b));contour=1.+.023*np.sin(x*43+j+3*i)+.021*np.sin(125*x+.02*i)
            edges.append(np.int32((a+j*b*contour[:,None])*size/1000))
        l,r=edges
        for k in range(len(l)-1):
            q=np.array([l[k],r[k],r[k+1],l[k+1]])
            cv.fillConvexPoly(mark,q,i+1)
            cv.fillConvexPoly(phases,q,round(k/399*255))
    return mark,phases
def make(version):
    variants=[etch(i) for i in range(3)]
    m,p=variants[version]
    out=ROOT/'assets';out.mkdir(exist_ok=True,parents=True)
    lines=[]
    for line in paths(version):
        a,b=curve(line,600)
        lines.append(np.c_[a,b])
    np.savez_compressed(out/'word.npz',mark=m,phase=p,brush=np.array(lines))
    board=np.full((582,1816,3),(20,16,13),'u1')
    for j,(m,p) in enumerate(variants):
        mask=cv.resize((m>0).astype('f'),(536,536),interpolation=cv.INTER_AREA)
        tile=board[23:559,34+j*604:570+j*604]
        tile[:]=np.uint8(np.float32(tile)+mask[:,:,None]*np.array([108,187,224]))
    cv.imencode('.png',cv.resize(board,(1271,407),interpolation=cv.INTER_AREA))[1].tofile(ROOT/'qa'/'inscriptions.png')
if __name__=='__main__':make(2)
