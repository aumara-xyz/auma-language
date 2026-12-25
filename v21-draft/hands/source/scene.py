import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter as gf, maximum_filter, sobel
from rast import *; from body import *; from signs import *
BODY=build();LA=leftarm();SPH=mesh(lambda p:ell(p,(-.145,-.238,-.02),(.066,.050,.056)),(-.23,-.32,-.1),(-.06,-.16,.06),.005)
FAM=dict(strength=(255,196,84),builder=(94,240,180),front=(255,122,104),know=(84,214,255),people=(255,140,214),answer=(186,150,255),number=(150,190,255))
def eyes(brow):
    P=[]
    for s in(-1,1):
        g=lambda p,s=s: ell(p,(s*.032,.006,.0855),(.0105,.0125 if brow else .0095,.006))
        P.append((mesh(g,(s*.032-.02,-.02,.07),(s*.032+.02,.03,.1),.0016),3))
        # brow: a soft arch, level at rest, clearly lifted for a question
        q=[(.018,.0265,.094),(.033,.0288,.0895),(.047,.0258,.081)] if not brow else [(.017,.0415,.091),(.033,.0480,.087),(.048,.0425,.078)]
        q=[(s*x,y,z) for x,y,z in q]
        g2=lambda p,q=q: np.minimum(cap(p,q[0],q[1],.0030,.0031),cap(p,q[1],q[2],.0031,.0022))
        P.append((mesh(g2,(s*.032-.03,.012,.06),(s*.032+.03,.065,.11),.0013),3))
    # mouth: a small calm smile
    m=[(-.021,-.0585),(-.011,-.0632),(0,-.0648),(.011,-.0632),(.021,-.0585)]
    def zz(x): return .0915-9.0*x*x
    g3=lambda p: np.min([cap(p,(m[i][0],m[i][1],zz(m[i][0])),(m[i+1][0],m[i+1][1],zz(m[i+1][0])),.0019) for i in range(4)],0)
    P.append((mesh(g3,(-.03,-.075,.075),(.03,-.05,.105),.0011),7))
    return P
EY={0:eyes(False),1:eyes(True)}
HINT=(-.5,-.8,.05)
def render(hand,color,ghosts=(),brow=0,body=True,cam=None,w=480,h=600,ss=2,hint=HINT,bg=True):
    """hand: placement tuple; returns float RGB image at w*ss"""
    W_,H_=w*ss,h*ss; cam=cam or camera(-.052,-.200,.545)
    s=Scene()
    if body:
        s.add(*BODY[0],1).add(*BODY[2],1).add(*BODY[1],4).add(*BODY[3],2).add(*LA,5)
        for (v,f),i in EY[brow]: s.add(v,f,i)
    X,F,P=place(*hand)
    s.add(X,F,10)
    if body:
        s.add(*SPH,2); E,sl,cf,fo=arm(P[0],hint,None); s.add(*sl,5).add(*cf,6).add(*fo,10)
    else:
        f=np.array(hand[1],float);f/=np.linalg.norm(f); s.add(*tube([P[0]+f*.012,P[0]-f*.03,P[0]-f*.06],[.0258,.0262,.028]),10).add(*tube([P[0]-f*.05,P[0]-f*.08,P[0]-f*.16],[.036,.038,.042]),6)
    z,n,ib=s.render(cam,W_,H_)
    col=np.array(color)/255.
    img=np.zeros((H_,W_,3))
    yy,xx=np.mgrid[0:H_,0:W_]
    if bg:
        t=(yy/H_)[...,None]; img[:]=np.array([.030,.036,.105])*(1-t)+np.array([.045,.030,.110])*t
        r=np.hypot((xx-W_*.5)/W_,(yy-H_*.45)/H_); img+=np.exp(-(r/.38)**2)[...,None]*col*.13
    nz=n[...,2].clip(0,1); fr=(1-nz)**2.6
    li=(n@np.array([-.45,.55,.70])).clip(0,1)
    side=n[...,0:1]*.5+.5
    rim=(1-side)*np.array([.10,.85,.80])+side*np.array([1.,.62,.36])
    hx=np.exp(0)
    for i,b0,b1,rk in((1,(.050,.050,.150),(.105,.100,.260),.75),(4,(.024,.024,.080),(.055,.052,.150),.7),(2,(.036,.036,.115),(.075,.072,.205),.75),(5,(.046,.046,.140),(.098,.094,.250),.8),(6,(.10,.10,.24),(.18,.17,.36),.8)):
        m=ib==i; img[m]=(np.array(b0)+(np.array(b1)-np.array(b0))*li[m][:,None])+rim[m]*fr[m][:,None]*rk
    m=ib==3; img[m]=np.array([.80,.88,1.])*(.95 if brow else .72)
    m=ib==7; img[m]=np.array([.42,.47,.66])
    m=ib==10; sk0=col*.16+np.array([.05,.045,.13]); sk1=col*.50+np.array([.20,.18,.27])
    img[m]=sk0+(sk1-sk0)*(li[m][:,None]**1.1)+col*fr[m][:,None]*.9
    # contour lines
    def edges(zb,idb,thr):
        e=np.zeros_like(zb,bool)
        for a in(0,1):
            d=np.abs(np.diff(zb,axis=a))>thr; k=np.diff(idb,axis=a)!=0; q=d|k
            if a==0: e[1:]|=q; e[:-1]|=q
            else: e[:,1:]|=q; e[:,:-1]|=q
        return e
    g=np.where(ib==10,1,0); zc=np.where(ib>0,z,-3)
    eh=edges(zc,g,.0045)&(maximum_filter(g,3)>0)&(ib==10)
    eb=edges(zc,np.where((ib==3)|(ib==7),1,ib),.02)&(ib>0)&(ib!=10)&(ib!=3)&(ib!=7)
    lh=gf(maximum_filter(eh.astype(float),ss),.55*ss); lb=gf(eb.astype(float),.6*ss)
    lc=(1-side)*np.array([.25,.95,.92])+side*np.array([1.,.74,.52])
    glow=np.zeros_like(img)
    # ghosts
    for gh,al in ghosts:
        Xg,Fg,_=place(*gh); zg,ng,ig=Scene().add(Xg,Fg,1).render(cam,W_,H_)
        vis=(ig>0)&(zg>z-.03)&(ib!=10); fg=(1-ng[...,2].clip(0,1))**1.6
        img[vis]=img[vis]*(1-.18*al)+(col*.18+col*fg[vis][:,None]*.55)*al
        eg=gf((edges(np.where(ig>0,zg,-3),ig,.0045)&vis).astype(float),.6*ss)[...,None]
        img=img*(1-eg*.6*al)+col*eg*.8*al
    img=img*(1-lb[...,None]*.55)+lc*lb[...,None]*.55; glow+=lc*lb[...,None]*.35
    lh3=np.clip(lh,0,1)[...,None]; hc=col*.45+.55
    img=img*(1-lh3)+hc*lh3; glow+=col*lh3*1.0
    for sg,k in((3*ss,.55),(9*ss,.55)):
        img+=np.stack([gf(glow[...,c],sg) for c in range(3)],-1)*k*(2.2 if sg>10 else 1)
    return img,cam
def smooth(pts,n=60,closed=False):
    from scipy.interpolate import splprep,splev
    pts=np.array(pts,float); k=min(3,len(pts)-1); tck,u=splprep(pts.T,s=0,k=k); return np.array(splev(np.linspace(0,1,n),tck)).T
class Over:
    """glowing 2D drawing in 3D positions"""
    def __init__(s,img,cam,w,h,ss,color):
        s.img=img;s.cam=cam;s.w=w*ss;s.h=h*ss;s.ss=ss;s.col=np.array(color)/255.
        s.L=Image.new('L',(s.w,s.h));s.d=ImageDraw.Draw(s.L); s.S=Image.new('L',(s.w,s.h)); s.ds=ImageDraw.Draw(s.S)
    def p(s,P): return s.cam(np.array(P,float),s.w,s.h)[:,:2]
    def line(s,q,wd,a=255,layer=None):
        d=layer or s.d; q=[tuple(x) for x in q]; d.line(q,fill=a,width=int(wd),joint='curve')
        for x,y in(q[0],q[-1]): d.ellipse((x-wd/2,y-wd/2,x+wd/2,y+wd/2),fill=a)
    def arrow(s,P,wd=5,head=17,n=60,both=False,raw=False):
        q=s.p(P if raw else smooth(P,n)); wd*=s.ss;head*=s.ss
        def tip(q):
            e=q[-1]; j=len(q)-1
            while j>0 and np.hypot(*(q[j]-e))<head*.8: j-=1
            u=(e-q[j])/(np.hypot(*(e-q[j]))+1e-9); v=np.array([-u[1],u[0]]); b=e-u*head
            s.d.polygon([tuple(e+u*head*.15),tuple(b+v*head*.62),tuple(b+u*head*.25),tuple(b-v*head*.62)],fill=255); return j
        j=tip(q); i0=0
        if both: i0=len(q)-1-tip(q[::-1])
        s.line(q[i0:j+1],wd)
    def dots(s,P,r=3):
        for x,y in s.p(P): r2=r*s.ss; s.d.ellipse((x-r2,y-r2,x+r2,y+r2),fill=255)
    def ring(s,c,rx,rz,wd=2,a=130,back=None):
        t=np.linspace(0,2*np.pi,90); P=np.c_[c[0]+rx*np.cos(t),np.full(90,c[1]),c[2]+rz*np.sin(t)]
        s.line(s.p(P),wd*s.ss,a,s.ds)
    def done(s):
        for lay,k,white in((s.S,.8,.15),(s.L,1.,.55)):
            a=np.asarray(lay,float)/255; g=sum(gf(a,x*s.ss)*y for x,y in((3,.9),(9,1.1)))
            sh=gf(maximum_filter(a,5*s.ss),2*s.ss)[...,None].clip(0,1) if lay is s.L else 0
            s.img=s.img*(1-.45*sh); s.img+=g[...,None]*s.col*.7*k
            c=s.col*(1-white)+white; s.img=s.img*(1-a[...,None]*k)+c*a[...,None]*k
        return s.img
def fin(img,w,h): 
    im=Image.fromarray((np.clip(img,0,1)**.92*255).astype('uint8')); return im.resize((w,h),Image.LANCZOS)
