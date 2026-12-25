import numpy as np, os
from skimage.measure import marching_cubes
from rast import vnorm
def ell(p,c,r):
    q=(p-np.array(c))/np.array(r);k0=np.linalg.norm(q,axis=-1);k1=np.linalg.norm(q/np.array(r),axis=-1);return k0*(k0-1)/np.maximum(k1,1e-6)
def cap(p,a,b,r1,r2=None):
    a=np.array(a,float);b=np.array(b,float);r2=r1 if r2 is None else r2
    t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1);return np.linalg.norm(p-a-t[...,None]*(b-a),axis=-1)-(r1+(r2-r1)*t)
def su(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def grid(lo,hi,s):
    ax=[np.arange(l,h,s) for l,h in zip(lo,hi)];return np.stack(np.meshgrid(*ax,indexing='ij'),-1)
def mesh(f,lo,hi,s):
    g=grid(lo,hi,s).astype(np.float32);d=f(g);v,F,_,_=marching_cubes(d,0,spacing=(s,)*3);
    v=v+np.array(lo);F=F.astype(int);c=v-v.mean(0)
    vol=np.einsum('ij,ij->i',c[F[:,0]],np.cross(c[F[:,1]],c[F[:,2]])).sum()
    return v,(F if vol>0 else F[:,::-1])
def head(p):
    d=ell(p,(0,.035,-.01),(.078,.092,.093))
    d=su(d,ell(p,(0,-.045,.022),(.055,.066,.066)),.04)
    d=su(d,cap(p,(0,.0,.082),(0,-.026,.098),.007,.011),.014) # nose
    d=su(d,cap(p,(-.035,.022,.066),(.035,.022,.066),.012),.02) # brow
    for s in(-1,1): d=su(d,ell(p,(s*.081,-.008,-.008),(.011,.032,.020)),.008)
    return d
def hair(p):
    d=ell(p,(0,.052,-.022),(.090,.092,.098))
    cut=(.066+.35*np.abs(p[...,0])*0 - p[...,1]) # keep above forehead at front
    front=np.where(p[...,2]>-.01,.060-p[...,1]+.0*p[...,2],-.03-p[...,1])
    return np.maximum(d,front)
def torso(p):
    d=cap(p,(0,-.07,-.02),(0,-.20,-.025),.050,.056)
    b=cap(p,(-.150,-.252,-.02),(.150,-.252,-.02),.058)
    b=su(b,ell(p,(0,-.38,-.01),(.172,.19,.105)),.09)
    b=su(b,ell(p,(0,-.62,-.01),(.145,.22,.10)),.08)
    return d,b
def neck(p): return torso(p)[0]
def trunk(p):
    n,b=torso(p); b=su(b,cap(p,(0,-.20,-.02),(0,-.24,-.02),.064),.07); return b
def build():
    fn='body.npz'
    if os.path.exists(fn): z=np.load(fn);return [(z[f'v{i}'],z[f'f{i}']) for i in range(4)]
    m=[mesh(head,(-.12,-.14,-.13),(.12,.15,.13),.0035),mesh(hair,(-.12,-.05,-.15),(.12,.17,.12),.004),mesh(neck,(-.08,-.30,-.1),(.08,-.0,.06),.005),mesh(trunk,(-.24,-.80,-.16),(.24,-.14,.14),.006)]
    np.savez(fn,**{f'v{i}':a for i,(a,_) in enumerate(m)},**{f'f{i}':b for i,(_,b) in enumerate(m)});return m
def tube(pts,rad,n=20):
    pts=np.array(pts,float);rad=np.array(rad,float);T=np.gradient(pts,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)
    u=np.cross(T[0],[0,0,1.]);u/=np.linalg.norm(u);V=[];
    for p,t,r in zip(pts,T,rad):
        u=u-t*(u@t);u/=np.linalg.norm(u);w=np.cross(t,u);a=np.linspace(0,2*np.pi,n,endpoint=False)
        V.append(p+r*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w))
    V=np.concatenate(V);F=[]
    for i in range(len(pts)-1):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n;F+=[(a,b,a+n),(b,b+n,a+n)]
    # caps
    V=np.r_[V,[pts[0]],[pts[-1]]];c0=len(V)-2;c1=c0+1;e=(len(pts)-1)*n
    for j in range(n):F+=[(c0,(j+1)%n,j),(c1,e+j,e+(j+1)%n)]
    F=np.array(F);c=V-V.mean(0);vol=np.einsum('ij,ij->i',c[F[:,0]],np.cross(c[F[:,1]],c[F[:,2]])).sum()
    return V,(F if vol>0 else F[:,::-1])
SH=np.array([-.165,-.255,-.02])
def leftarm():
    y=np.linspace(-.255,-.60,12); return tube(np.c_[.168+.05*np.sin((y+.255)/-.345*1.4),y,np.full(12,-.02)],np.linspace(.057,.043,12))
def arm(wrist,elbow_hint,hand_dir):
    """returns elbow and sleeve mesh; hand_dir = finger direction (unit)"""
    L1,L2=.285,.250; d=wrist-SH; D=np.linalg.norm(d); D2=min(max(D,abs(L1-L2)+.02),L1+L2-.004)
    u=d/D; a=(L1**2-L2**2+D2**2)/(2*D2); h=np.sqrt(max(L1**2-a**2,0)); e=np.array(elbow_hint,float); e=e-u*(e@u); e/=np.linalg.norm(e)
    E=SH+u*a+e*h
    # smooth path: shoulder - elbow - wrist
    t=np.linspace(0,1,14)[:,None]; A=SH+(E-SH)*np.linspace(0,.86,8)[:,None]; k=.86
    P1=SH+(E-SH)*k;P3=E+(wrist-E)*.14; C=(1-t)**2*P1+2*t*(1-t)*E+t**2*P3
    Bp=P3+(wrist-P3)*np.linspace(0,.95,10)[:,None]
    pts=np.r_[A[:-1],C,Bp[1:]]; n=len(pts); s=np.linspace(0,1,n)
    rad=np.interp(s,[0,.08,.35,.6,1],[.057,.056,.046,.043,.034])
    cuff=(P3+(wrist-P3)*np.linspace(.88,1.02,4)[:,None],np.array([.0355,.036,.036,.0355]))
    fore=(P3+(wrist-P3)*np.linspace(.85,1.03,5)[:,None],np.array([.027,.026,.0255,.025,.025]))
    return E,tube(pts,rad),tube(*cuff),tube(*fore)
