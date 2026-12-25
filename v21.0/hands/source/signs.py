import numpy as np, functools
from scipy.optimize import minimize
from hand import pose,subdiv,F0,rot
from rast import vnorm
C=(84,102,62,0)
def c4(I=C,M=C,R=C,P=C): return dict(I=I,M=M,R=R,P=P)
OPEN=c4((0,4,3,13),(0,3,2,3),(0,4,3,-9),(0,6,4,-22)); FLAT=c4((2,5,3,-1),(2,5,3,0),(2,5,3,1),(2,6,4,1))
FIST=c4()
IDX=c4(I=(0,3,2,3))
SHAPES={ # fingers , thumb target (canonical, wrist origin) or None=rest angles
 'open':(OPEN,None),'flat':(FLAT,(26,-6,0,0,0)),'fist':(FIST,(.000,.084,.068)),
 'one':(IDX,(-.004,.078,.050)),
 'two':(c4(I=(0,3,2,11),M=(0,3,2,-6)),(-.018,.076,.048)),
 'three':(c4(I=(0,3,2,12),M=(0,3,2,1),R=(0,3,2,-10)),(-.030,.078,.046)),
 'four':(c4((0,4,3,11),(0,3,2,3),(0,4,3,-6),(0,6,4,-16)),(-.012,.070,.030)),
 'zero':(c4((40,72,52,0),(38,74,52,0),(42,72,52,0),(48,68,50,-1)),(.004,.078,.090)),
 'chin':(c4(I=(16,14,8,8),M=(72,95,55,0),R=(80,98,58,0),P=(82,98,58,0)),(0,24,0,6,10)),
 'cup':(c4((24,20,12,2),(24,20,12,0),(24,20,12,-1),(24,22,14,-3)),(24,18,0,4,4)),
 'tips':(c4((42,28,14,16),(42,28,14,4),(42,28,14,-8),(42,30,14,-20)),(-4,40,0,8,14)),
 'beak':(c4((62,8,6,1),(62,8,6,0),(62,8,6,-1),(62,10,6,-2)),(-.004,.052,.105)),
 'dome':(c4((52,34,20,18),(50,34,20,4),(52,34,20,-10),(56,34,20,-24)),(-10,48,0,4,10)),
 'spread':(c4((26,20,12,19),(24,20,12,5),(26,20,12,-10),(30,22,12,-25)),(-8,22,0,4,8)),
 'legs':(c4(I=(4,4,3,12),M=(4,3,2,-8)),(-.016,.076,.048)),
 'thumb':(FIST,(-6,-10,0,-8,-8)),
 'burst':(c4((22,14,8,20),(20,12,8,5),(20,14,8,-11),(22,16,10,-27)),(-8,16,0,0,0)),
 'bud':(c4((62,42,22,-2),(64,42,22,-1),(64,42,22,2),(66,44,22,5)),(.010,.100,.070)),
 'loose':(c4((8,10,6,4),(9,10,6,1),(10,11,6,-3),(12,13,8,-7)),(14,6,0,4,6)),
 'flutter':(c4((4,8,4,14),(26,16,8,3),(4,8,4,-9),(28,18,8,-22)),(0,12,0,4,4)),
 'hug':(c4((44,24,12,4),(44,24,12,1),(44,24,12,-3),(44,26,14,-7)),(14,20,0,4,6)),
}
import json,os
CACHE='thumb.json'; TH=json.load(open(CACHE)) if os.path.exists(CACHE) else {}
@functools.lru_cache(None)
def shape(name):
    f,t=SHAPES[name]; th=np.zeros(5)
    if t is not None and len(t)==5: th=np.array(t,float)
    elif t is not None and TH.get(name,[0])[0] in(list(t),t): th=np.array(TH[name][1])
    elif t is not None:
        t=np.array(t)
        def cost(a):
            X,P=pose(f,a);return ((P[4]-t)**2).sum()*4e4+ (a/np.array([60,60,80,50,60])).__pow__(2).sum()*.12
        best=min((minimize(cost,x0,method='Powell',bounds=[(-35,60),(-55,75),(-90,90),(-12,60),(-12,75)]) for x0 in([5,0,0,5,5],[25,-20,20,20,20],[25,30,-30,20,20])),key=lambda r:r.fun)
        th=best.x; TH[name]=[SHAPES[name][1],list(map(float,th))]; json.dump({k:[list(v[0]),v[1]] for k,v in TH.items()},open(CACHE,'w'))
    X,P=pose(f,th); X,FF=subdiv(X,F0); X=X+vnorm(X,FF)*.0017
    return X,FF,P,th
def frame(f,p):
    f=np.array(f,float);f/=np.linalg.norm(f);p=np.array(p,float);p=p-f*(p@f);p/=np.linalg.norm(p);return np.c_[np.cross(f,p),f,p]
LM=dict(wrist=0,thumb=4,index=9,middle=14,ring=19,pinky=24,palm=11,mid=12,iprox=6)
def place(name,f,p,lm,at):
    X,FF,P,_=shape(name);R=frame(f,p);
    a=P[LM[lm]] if isinstance(lm,str) else np.mean([P[LM[k]] for k in lm],0)
    o=np.array(at,float)-R@a
    return X@R.T+o,FF,P@R.T+o
