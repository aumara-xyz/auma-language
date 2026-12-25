import numpy as np
from scene import *
N=np.array
S={}
def sign(k,fam,hand,arrows=None,**kw): S[k]=dict(fam=fam,hand=hand,arrows=arrows,**kw)
UPL=(-.17,-.14,.17) # neutral spot beside the shoulder, tips reference below uses palm
SP=(-.13,-.27,.20)
# strengths: hand lying on water
WF=(.80,.02,.60);WP=(.05,-1,.30); WY=-.300
def wat(at): return ('loose',WF,WP,'palm',at)
sign('la','strength',wat((-.10,WY,.20)),lambda o:[o.ring((-.05,WY-.03,.20),.12,.07),o.ring((-.05,WY-.03,.20),.19,.11,a=70),o.arrow([(-.19,WY+.05,.22),(-.165,WY+.105,.22),(-.135,WY+.055,.22)],4,13),o.arrow([(-.115,WY+.055,.22),(-.09,WY+.105,.22),(-.06,WY+.055,.22)],4,13)])
sign('ra','strength',wat((-.09,WY-.095,.20)),lambda o:[o.ring((-.05,WY+.02,.20),.14,.08),o.ring((-.05,WY+.02,.20),.21,.12,a=70),o.arrow([(-.03,WY+.03,.24),(-.03,WY-.02,.24),(-.03,WY-.095,.24)],11,30,raw=False),o.line(o.p([(-.10,WY-.150,.24),(.04,WY-.150,.24)]),6*o.ss)],ghosts=[(wat((-.10,WY+.045,.20)),.55)])
sign('na','strength',wat((-.165,WY,.20)),lambda o:[o.ring((-.05,WY-.04,.20),.20,.09,a=80),o.arrow([(.16,WY+.075,.22)]+[(.16-.045*i,WY+.075+(.018 if i%2 else -.018),.22) for i in range(1,8)]+[(-.21,WY+.075,.22)],5,18,n=160)],ghosts=[(wat((.05,WY,.20)),.5)])
# how you know
sign('nuna','know',('one',(.42,.86,-.28),(.25,-.35,-.9),'index',(-.058,-.022,.112)),lambda o:[o.arrow([(-.150,.055,.10),(-.115,.045,.10),(-.075,.026,.10)],4,14)],hint=(-.5,-.8,.35))
sign('udito','know',('cup',(.12,1,.05),(.42,0,.9),'mid',(-.128,.012,.012)),lambda o:[o.arrow([(-.27,.075,.05),(-.215,.055,.04),(-.165,.035,.03)],4,14),o.arrow([(-.28,-.01,.05),(-.225,-.005,.04),(-.172,.0,.03)],4,14)],hint=(-.7,-.4,.7))
sign('padi','know',('chin',(.72,.62,-.20),(.05,.30,-.95),'iprox',(-.012,-.128,.098)),None)
sign('intu','know',('spread',(.95,-.05,-.22),(.0,-.05,-1),'middle',(.065,-.395,.112)),lambda o:[o.arrow([(x,-.355,.13),(x+.014,-.37,.13),(x,-.387,.13),(x+.014,-.404,.13),(x,-.42,.13)],3.5,1,n=40) for x in(.105,.135)])
sign('fabulo','know',('beak',(.05,1,.08),(1,-.02,.28),'mid',(-.165,-.045,.16)),lambda o:[o.arrow([(-.215,.005,.17),(-.19,.035,.17),(-.150,.045,.17)],4,14,both=True),o.arrow([(-.105,-.145,.17),(-.075,-.125,.17),(-.063,-.09,.17)],4,14,both=True)],hint=(-.4,-.9,.4))
sign('korigo','know',('flat',(.20,1,-.10),(.0,-.10,-1),'palm',(-.010,.052,.112)),lambda o:[o.arrow([(-.16,.00,.28),(-.135,.03,.22),(-.09,.045,.16)],6,18)],hint=(-.6,-.5,.75),cam=camera(-.052,-.165,.545))
# fronts
sign('ma','front',('flat',(.12,1,.10),(1,-.10,.30),'mid',(-.04,-.215,.22)),lambda o:[o.arrow([(.0,-.235,.24),(.06,-.235,.24),(.155,-.235,.24)],11,30)],ghosts=[(('flat',(.02,1,.10),(1,0,.30),'mid',(-.20,-.225,.20)),.5)])
def touch(o,c):
    for r,a in((.016,255),(.030,150),(.045,80)):
        t=np.linspace(0,2*np.pi,50); o.line(o.p(np.c_[c[0]+r*np.cos(t),c[1]+r*np.sin(t),np.full(50,c[2])]),2.5*o.ss,a,o.ds)
def loop(c,r,a0,a1,z,n=50): t=np.radians(np.linspace(a0,a1,n));return np.c_[c[0]+r*np.cos(t),c[1]+r*np.sin(t),np.full(n,z)]
sign('re','front',('one',(.97,.15,.18),(0,-.25,-1),'index',(.015,-.245,.24)),lambda o:[o.arrow(loop((.022,-.244),.074,150,-122,.24),6,20,raw=True)])
sign('no-','front',('loose',(.88,.45,-.16),(-.05,-.10,-1),('index','middle'),(.165,-.188,.078)),lambda o:[touch(o,(.158,-.192,.09))],hint=(-.5,-.8,.45))
_a=np.radians(38)
sign('ori','front',('thumb',(-.30,.92,-.12),(.12,-.05,-1),'iprox',(-.185,-.15,.14)),lambda o:[o.arrow([(-.215,-.078,.12),(-.245,-.05,.06),(-.29,-.075,-.06)],7,22)],hint=(-.35,-.9,.45))
# builders
G=-.40
sign('ari','builder',('legs',(.05,-1,.06),(.12,0,-1),('index','middle'),(-.07,G,.21)),lambda o:[o.ring((-.07,G,.21),.075,.035),o.ring((-.07,G,.21),.12,.056,a=70),o.arrow([(-.165,G+.09,.21),(-.165,G+.05,.21),(-.165,G+.005,.21)],6,20)],hint=(-1,-.15,.0))
sign('ina','builder',('flutter',(.03,1,.0),(-.08,0,-1),'mid',(-.205,-.105,.16)),lambda o:[o.arrow([(x,y0,.18),(x+.009,y0+.02,.18),(x-.009,y0+.04,.18),(x,y0+.065,.18)],4,13) for x,y0 in((-.265,-.02),(-.205,.01),(-.145,-.02))],hint=(-.35,-.9,.45))
sign('tano','builder',('dome',(.45,.0,.85),(0,-1,.05),'mid',(.035,G+.105,.22)),lambda o:[o.ring((.035,G-.005,.25),.10,.05),o.ring((.035,G-.005,.25),.15,.075,a=70),o.arrow([(-.095,G+.16,.24),(-.095,G+.10,.24),(-.095,G+.03,.24)],6,20)])
# people
sign('mi','people',('one',(.62,.30,-.72),(-.35,-.55,-.55),'index',(.0,-.300,.108)),lambda o:[touch(o,(.012,-.293,.12))])
sign('tu','people',('flat',(.24,-.50,.80),(.05,.84,.54),'palm',(-.06,-.27,.30)),lambda o:[o.arrow([(.075,-.25,.28),(.09,-.285,.38),(.095,-.345,.50)],7,24)])
sign('we','people',('flat',(.98,.02,.18),(0,.90,.45),'palm',(-.02,-.30,.27)),lambda o:[o.arrow([(.100,-.25,.16),(.115,-.29,.30),(.105,-.35,.46)],6,20,both=True)])
sign('mili','people',('hug',(.80,-.34,-.30),(-.15,-.90,-.25),('index','middle'),(-.112,-.185,.045)),None,hint=(-.5,-.6,.85))
sign('ama','people',('flat',(.90,.42,-.05),(.05,-.05,-1),'palm',(.045,-.305,.122)),None)
# answers
sign('ya','answer',('fist',(0,1,.16),(.05,-.14,1),'palm',(-.005,-.315,.22)),lambda o:[o.arrow([(.075,-.255,.22),(.10,-.29,.26),(.085,-.35,.28)],6,20),o.arrow([(.125,-.255,.22),(.15,-.29,.26),(.135,-.35,.28)],6,20)])
sign('no','answer',('one',(0,1,.05),(.05,0,1),'palm',(-.11,-.26,.22)),lambda o:[o.arrow([(-.185,-.175,.22),(-.10,-.135,.22),(-.005,-.175,.22)],6,20,both=True)])
sign('ka','answer',('open',(-.85,.22,.48),(.10,.93,.38),'palm',(-.185,-.285,.20)),lambda o:[o.arrow([(-.26,-.40,.24),(-.19,-.415,.24),(-.12,-.40,.24)],5,18,both=True)],brow=1)
S['nuna?']=dict(S['nuna'],brow=1)
# strengths carried by another sign: how the hand leaves
def shift(h,d): return h[:4]+(tuple(np.array(h[4])+np.array(d)),)
def exitdemo(k,z=.02,arrowat=(0,0,.05)):
    h=S[k]['hand'];c=np.array(h[4])+np.array(arrowat);kw={x:S[k][x] for x in('hint','brow') if x in S[k]};fam=S[k]['fam'];g=FAM['strength']
    sign(k+'-la',fam,h,lambda o:[o.arrow(c+np.array([(-.05,.03,0),(-.03,.075,0),(-.005,.035,0)]),4,13),o.arrow(c+np.array([(.015,.03,0),(.035,.075,0),(.06,.035,0)]),4,13)],acol=g,**kw)
    sign(k+'-ra',fam,shift(h,(0,-.105,z)),lambda o:[o.arrow(c+np.array([(.0,.03,0),(.0,-.03,0),(.0,-.095,0)]),10,28)],ghosts=[(h,.6)],acol=g,**kw)
    n=6; sign(k+'-na',fam,shift(h,(-.115,0,z)),lambda o:[o.arrow(c+np.array([(.06-.032*i,.055+(.013 if i%2 else -.013),0) for i in range(n+1)]),5,18,n=140)],ghosts=[(h,.6)],acol=g,**kw)
exitdemo('nuna',arrowat=(-.135,-.0,.04)); exitdemo('ama',arrowat=(-.0,.055,.05))
# numbers
CN=camera(0,.0,.34);CU=camera(-.0,.012,.255);CS=camera(.018,-.025,.285);CH=camera(-.0,.012,.36)
def num(k,shape,side=False,**kw):
    if side: h=(shape,(1,.03,.04),(.0,.03,-1),'palm',(.02,-.03,0))
    else: h=(shape,(0,1,.02),(.02,0,1),'palm',(-.008,-.015,0))
    sign(k,'number',h,kw.pop('arrows',None),body=False,cam=CS if side else CU,**kw)
for i,sname in enumerate(['zero','one','two','three','four','open']): num(str(i),sname)
S['0']['cam']=camera(.008,.0,.24);S['0']['hand']=('zero',(-.10,1,.0),(.98,.10,.16),'palm',(-.03,-.015,0))
for i,sname in enumerate(['one','two','three','four','open']): num(str(6+i),sname,True)
def step(n):
    def f(o):
        for j in range(n):
            x=.045*n-.095*j; o.arrow([(x,.095,.03),(x-.038,.135,.03),(x-.078,.098,.03)],4,14)
    return f
for k,n in(('100',2),('1000',3)):
    h=('open',(1,.03,.04),(0,.03,-1),'palm',(-.035,-.045,0)); 
    sign(k,'number',h,step(n),body=False,cam=CH,ghosts=[(('open',(1,.03,.04),(0,.03,-1),'palm',(-.035+.055*j,-.045,-.05*j)),.35/j) for j in range(1,n)])
def draw(k,w=480,h=600,ss=2,arrows=True):
    d=S[k]; kw={x:d[x] for x in('ghosts','brow','body','cam','hint') if x in d}
    if d.get('body') is False: h=w
    img,cam=render(d['hand'],FAM[d['fam']],w=w,h=h,ss=ss,**kw)
    if d['arrows'] and arrows:
        o=Over(img,cam,w,h,ss,d.get('acol',FAM[d['fam']])); d['arrows'](o); img=o.done()
    return fin(img,w,h)
if __name__=='__main__':
    import sys
    from concurrent.futures import ProcessPoolExecutor
    ks=[k for k in S if S[k].get('body',True)]; ks2=[k for k in S if not S[k].get('body',True)]
    if len(sys.argv)>1: ks=sys.argv[1:];ks2=[]
    for name,q in(('c1',ks),('c2',ks2)):
        if not q: continue
        with ProcessPoolExecutor(4) as ex: ims=list(ex.map(draw,q))
        n=min(6,len(q)); W,H=ims[0].size; H=max(i.size[1] for i in ims); sh=Image.new('RGB',(W*n,H*(-(-len(q)//n))))
        for j,(k,im) in enumerate(zip(q,ims)): ImageDraw.Draw(im).text((8,8),k,fill=(255,255,255)); sh.paste(im,(W*(j%n),H*(j//n)))
        sh.save(name+'.png')
