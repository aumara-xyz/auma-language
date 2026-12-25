import numpy as np
from handmodel import V,Jt,W,F,JP,NAMES,rot
M=np.array([[0,0,-1],[0,-1,0],[-1,0,0]],float)
V0=V@M.T; P0=JP@M.T
# merge duplicate vertices
key=np.round(V0,5); _,idx,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel()
V0=V0[idx]; Jm=Jt[idx]; Wm=W[idx]; F0=inv[F]; F0=F0[(F0[:,0]!=F0[:,1])&(F0[:,1]!=F0[:,2])&(F0[:,0]!=F0[:,2])]
org=P0[0].copy(); V0-=org; P0=P0-org
SW=np.zeros((len(V0),25)); 
for k in range(4): np.add.at(SW,(np.arange(len(V0)),Jm[:,k]),Wm[:,k])
FING={'T':[1,2,3,4],'I':[5,6,7,8,9],'M':[10,11,12,13,14],'R':[15,16,17,18,19],'P':[20,21,22,23,24]}
def xf(R,p): # rotate about p
    T=np.eye(4);T[:3,:3]=R;T[:3,3]=p-R@p;return T
def restang(ch):
    out=[]
    for a,b in zip(ch[1:-1],ch[2:]):
        d=P0[b]-P0[a]; out.append(np.degrees(np.arctan2(d[2],d[1])))
    d=P0[ch[-1]]-P0[ch[1]]; az=np.degrees(np.arctan2(d[0],d[1]))
    return out,az
REST={k:restang(FING[k]) for k in 'IMRP'}
STR=dict(I=6,M=0,R=-6,P=-13)  # relaxed fan
def pose(fing,thumb):
    """fing: dict finger->(mcp,pip,dip,spreadX) ; thumb: (yaw,pitch,roll,mcp,ip)"""
    T=np.tile(np.eye(4),(25,1,1))
    for k in 'IMRP':
        mcp,pip,dip,sp=fing[k]; ch=FING[k]; (r1,r2,r3),az=REST[k]
        flat=max(0,1-mcp/80)  # fan closes as finger flexes
        Rz=rot([0,0,1],-(sp-az)); 
        d=np.radians(sp); ax=np.array([np.cos(d),-np.sin(d),0])
        T1=xf(rot(ax,mcp-r1)@Rz,P0[ch[1]])
        T2=T1@xf(rot([1,0,0],0),P0[ch[2]])
        # local axis pre-rotation: rotate in finger frame around original axis
        axl=Rz.T@ax
        T2=T1@xf(rot(axl,pip-(r2-r1)),P0[ch[2]])
        T3=T2@xf(rot(axl,dip-(r3-r2)),P0[ch[3]])
        T[ch[1]]=T1;T[ch[2]]=T2;T[ch[3]]=T3;T[ch[4]]=T3
    yaw,pitch,roll,m,i=thumb; ch=FING['T']
    d=P0[2]-P0[1]; d/=np.linalg.norm(d)
    R=rot([0,0,1],yaw)@rot([0,1,0],pitch)@rot(d,roll)
    T1=xf(R,P0[1])
    # thumb flex axis: nail normal approx
    d2=P0[4]-P0[2]; d2/=np.linalg.norm(d2); n=np.cross(d2,[0,0,1.]); n=np.cross(d2,np.cross([0.55,0,.85],d2)); n/=np.linalg.norm(n)
    fa=np.cross(d2,n); 
    T2=T1@xf(rot(fa,m),P0[2]); T3=T2@xf(rot(fa,i),P0[3])
    T[1]=T1;T[2]=T2;T[3]=T3;T[4]=T3
    X=np.einsum('vj,jab,vb->va',SW,T,np.c_[V0,np.ones(len(V0))])[:,:3]
    P=np.einsum('jab,jb->ja',T,np.c_[P0,np.ones(25)])[:,:3]
    return X,P
def subdiv(V,F):
    # one Loop subdivision
    E={};
    ed=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1); op=np.r_[F[:,2],F[:,0],F[:,1]]
    u,iv=np.unique(ed,axis=0,return_inverse=True);iv=iv.ravel();n=len(V)
    s=np.zeros((len(u),3));c=np.zeros(len(u));np.add.at(s,iv,V[op]);np.add.at(c,iv,1)
    mid=(V[u[:,0]]+V[u[:,1]])*.5; ok=c==2
    mid[ok]=(V[u[ok,0]]+V[u[ok,1]])*.375+s[ok]*.125
    nb=np.zeros((n,3));dg=np.zeros(n)
    for a,b in((0,1),(1,0)): np.add.at(nb,u[:,a],V[u[:,b]]);np.add.at(dg,u[:,a],1)
    bd=np.zeros(n,bool); bd[u[~ok].ravel()]=True
    be=3/(8*dg); be[dg==3]=3/16
    Vn=V*(1-dg*be)[:,None]+nb*be[:,None]; Vn[bd]=V[bd]
    m=len(F);a,b,c_=F.T;ab,bc,ca=iv[:m]+n,iv[m:2*m]+n,iv[2*m:]+n
    return np.r_[Vn,mid],np.r_[np.c_[a,ab,ca],np.c_[b,bc,ab],np.c_[c_,ca,bc],np.c_[ab,bc,ca]]
