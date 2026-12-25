import sys,os,numpy as np
from concurrent.futures import ProcessPoolExecutor
from defs import *; from pages import ft
FPS=24; W,H=720,900; OUT='frames'; os.makedirs(OUT,exist_ok=True)
h0=S['nuna']['hand']; at=np.array(h0[4]); rest=np.array([-.13,-.40,.16]); hint=S['nuna']['hint']; GOLD=FAM['strength']
e=lambda t:t*t*(3-2*t)
def la(t):  # two quick small bounces
    return np.array([-.034*abs(np.sin(2*np.pi*t)),.012*abs(np.sin(2*np.pi*t)),.01*abs(np.sin(2*np.pi*t))])
ra=lambda t:np.array([0,-.115*(1-(1-t)**2.2),.02*t])
na=lambda t:np.array([-.150*t,.013*np.sin(5*np.pi*t),.02*t])
SEG=[('nuna','I was there',None,0,.9),('nuna-la','I caught a little of it',la,.55,.7),('nuna-ra','I caught all of it',ra,1.3,1.1),('nuna-na','again and again',na,1.6,.7)]
FR=[]
for w,m,mv,d,hold in SEG:
    n=int(.5*FPS); FR+=[(w,m,tuple(rest+(at-rest)*e(i/n)),(),i/n) for i in range(n)]
    n=int(.45*FPS); FR+=[(w,m,tuple(at),(),1)]*n
    if mv:
        n=max(int(d*FPS),2); P=[tuple(at+mv(i/n)) for i in range(n+1)]; FR+=[(w,m,P[i],tuple(P[:i+1]),1) for i in range(n+1)]
        end=P[-1];tr=tuple(P)
    else: end=tuple(at);tr=()
    FR+=[(w,m,end,tr,1)]*int(hold*FPS)
    n=int(.4*FPS); FR+=[(w,m,tuple(np.array(end)+(rest-np.array(end))*e(i/n)),(),1-i/n) for i in range(n)]
def fr(i):
    w,m,p,tr,a=FR[i]; hand=h0[:4]+(p,)
    img,cam=render(hand,FAM['know'],w=W,h=H,ss=2,hint=hint)
    if len(tr)>2:
        o=Over(img,cam,W,H,2,GOLD); q=np.array(tr)+np.array([-.075,-.02,.03]); 
        if w.endswith('la'):
            for j in range(1+(len(tr)>8)):
                c=at+np.array([-.085,.028-.045*j,.03]); o.line(o.p([c,c+np.array([-.028,.010,0])]),9)
        else: o.line(o.p(q),9 if not w.endswith('ra') else 18)
        img=o.done()
    im=fin(img,W,H); L=Image.new('RGB',(W,H),(9,11,30)); g=Image.new('L',(1,H),0)
    for y in range(H): g.putpixel((0,y),int(255*np.clip((y-H*.70)/(H*.12),0,1)*.92))
    im=Image.composite(L,im,g.resize((W,H))); d=ImageDraw.Draw(im); a=float(np.clip(a*1.3,0,1)); mix=lambda c:tuple(int(b+(x-b)*a) for x,b in zip(c,(9,11,30)))
    col=FAM['know']; x=44; f=ft('InterDisplay-Bold',92); d.text((x,H-190),'nuna',font=f,fill=mix(col))
    if '-' in w: d.text((x+d.textlength('nuna',font=f),H-190),w.split('-')[1],font=f,fill=mix(GOLD))
    d.text((x+4,H-82),m,font=ft('Inter-SemiBold',42),fill=mix((255,255,255))); return im
def job(i): fr(i).save(f'{OUT}/{i:04d}.png')
if __name__=='__main__':
    if len(sys.argv)<2: print(len(FR),len(set(FR))); sys.exit()
    a,b=int(sys.argv[1]),int(sys.argv[2]); seen={}; todo=[]
    for i in range(len(FR)):
        seen.setdefault(FR[i],i)
    todo=[i for i in sorted(seen.values()) if a<=i<b and (len(sys.argv)<4 or FR[i][0]==sys.argv[3])]
    with ProcessPoolExecutor(4) as ex: list(ex.map(job,todo))
