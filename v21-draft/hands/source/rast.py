import numpy as np
from numba import njit
@njit(cache=True)
def raster(P,N,F,ids,w,h,zb,nb,ib):
    for t in range(len(F)):
        a,b,c=F[t]
        x0,y0,z0=P[a];x1,y1,z1=P[b];x2,y2,z2=P[c]
        ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(ar)<1e-9: continue
        xa=max(0,int(np.floor(min(x0,x1,x2))));xb=min(w-1,int(np.ceil(max(x0,x1,x2))))
        ya=max(0,int(np.floor(min(y0,y1,y2))));yb=min(h-1,int(np.ceil(max(y0,y1,y2))))
        for y in range(ya,yb+1):
            for x in range(xa,xb+1):
                l1=((x-x0)*(y2-y0)-(x2-x0)*(y-y0))/ar
                l2=((x1-x0)*(y-y0)-(x-x0)*(y1-y0))/ar
                l0=1-l1-l2
                if l0<-1e-6 or l1<-1e-6 or l2<-1e-6: continue
                z=l0*z0+l1*z1+l2*z2
                if z>zb[y,x]:
                    zb[y,x]=z; ib[y,x]=ids[t]
                    for k in range(3): nb[y,x,k]=l0*N[a,k]+l1*N[b,k]+l2*N[c,k]
def vnorm(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=np.zeros_like(V)
    for k in range(3): np.add.at(N,F[:,k],n)
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
class Scene:
    def __init__(s): s.V=[];s.F=[];s.I=[];s.n=0
    def add(s,V,F,i):
        s.V.append(V);s.F.append(F+s.n);s.I.append(np.full(len(F),i));s.n+=len(V);return s
    def render(s,cam,w,h):
        V=np.concatenate(s.V);F=np.concatenate(s.F).astype(np.int64);I=np.concatenate(s.I).astype(np.int64)
        N=np.concatenate([vnorm(v,(f-o)) for v,f,o in zip(s.V,s.F,np.cumsum([0]+[len(v) for v in s.V[:-1]]))])
        P=cam(V,w,h)
        zb=np.full((h,w),-1e9);nb=np.zeros((h,w,3));ib=np.zeros((h,w),np.int64)
        raster(P,N,F,I,w,h,zb,nb,ib)
        nb/=np.linalg.norm(nb,axis=2,keepdims=True)+1e-12
        return zb,nb,ib
def camera(cx,cy,width,dist=1.6):
    def f(V,w,h):
        V=np.atleast_2d(V); s=dist/(dist-V[:,2]); k=w/width
        return np.c_[w/2+(V[:,0]-cx)*s*k,h/2-(V[:,1]-cy)*s*k,V[:,2]]
    return f
