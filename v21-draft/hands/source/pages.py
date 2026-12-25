import sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from defs import *; from text import T
FD='/usr/share/fonts/opentype/inter/'
def ft(n,s): return ImageFont.truetype(FD+n+'.otf',s)
BG=(9,11,30); W,H=1080,1350
def wrap(d,t,f,w):
    out=[];cur=''
    for x in t.split():
        if d.textlength((cur+' '+x).strip(),font=f)<=w: cur=(cur+' '+x).strip()
        else: out.append(cur);cur=x
    return out+[cur]
def tile(k,w,ih,th):
    d0=S[k]; num=d0.get('body') is False; im=IM[(k,w,ih)]
    t=Image.new('RGB',(w,ih+th),(15,17,44)); t.paste(im,(0,0)); d=ImageDraw.Draw(t); col=tuple(d0.get('acol') if '-' in k[1:-1] and k not in('no-',) else FAM[d0['fam']])
    a,b,c=T[k][:3]
    if num:
        f=ft('InterDisplay-Bold',34); d.text((w/2,ih+8),b,font=f,fill=(255,255,255),anchor='ma'); d.text((w/2,ih+52),a,font=ft('Inter-SemiBold',25),fill=col,anchor='ma')
        if c: d.text((w/2,ih+86),c,font=ft('Inter-Medium',21),fill=(198,204,235),anchor='ma')
    else:
        s=min(1,w/330); big=w>400; f=ft('InterDisplay-Bold',50 if big else 42); d.text((18,ih+8),a,font=f,fill=col)
        if d0.get('acol'):
            q,r=a.split('-'); d.rectangle((0,ih,w,ih+60),fill=(15,17,44)); d.text((18,ih+8),q,font=f,fill=FAM[d0['fam']]); d.text((18+d.textlength(q,font=f),ih+8),r,font=f,fill=FAM['strength']); a=q+r
        x=18+d.textlength(a,font=f)+14; fm=ft('Inter-SemiBold',30 if big else 25)
        y=ih+8+(50 if big else 42)+10
        if x+d.textlength(b,font=fm)<w-10: d.text((x,ih+8+(18 if big else 16)),b,font=fm,fill=(255,255,255))
        else: d.text((18,y),b,font=fm,fill=(255,255,255)); y+=34
        fs=ft('Inter-Medium',26 if big else 22)
        for i,l in enumerate(wrap(d,c,fs,w-30)): d.text((18,y+i*(32 if big else 27)),l,font=fs,fill=(190,197,232))
    m=Image.new('L',t.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,ih+th-1),22,fill=255); return t,m
def page(title,sub,rows,ih,th,foot):
    p=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(p); d.text((36,34),title,font=ft('InterDisplay-Bold',58),fill=(255,255,255))
    for i,l in enumerate(wrap(d,sub,ft('Inter-Medium',29),W-72)): d.text((36,110+i*37),l,font=ft('Inter-Medium',29),fill=(186,194,232))
    y=198
    for r in rows:
        n=len(r); g=16; w=(W-72-g*(n-1))//n
        for j,k in enumerate(r):
            t,m=tile(k,w,ih,th); p.paste(t,(36+j*(w+g),y),m)
        y+=ih+th+16
    d.text((36,H-46),foot,font=ft('Inter-Medium',21),fill=(140,148,190)); return p
F0='Draft, 25 Dec 2026. Not a sign language. Deaf signers need to check it before anyone teaches it.'
PG=[('Three moves, any sign','Imagine your hand on water. The way a sign ends says how strong it is.',[['la','ra','na'],['nuna-la','nuna-ra','nuna-na']],395,140),
('How do you know?','Raise your eyebrows and any of these is a question. The word fabulo is new and not agreed yet.',[['nuna','udito','padi'],['intu','fabulo','korigo']],395,140),
('Fronts','These come before the word. Sign one, then say or sign the word.',[['ma','re'],['no-','ori']],400,130),
('Builders and answers','A builder comes after the word: -ari turns learn into learner.',[['ari','ina','tano'],['ya','no','ka']],395,140),
('People','Point only at yourself. Give other people an open hand.',[['mi','tu','we'],['mili','ama','ama-ra']],395,140),
('Count on one hand','Fingers up: 1 to 5. Turn the hand sideways: add five. Then one hop for each zero.',[['1','2','3','4','5'],['6','7','8','9','10'],['0','100','1000']],0,0)]
def job(a):
    k,w,ih=a; d=S[k]
    if d.get('body') is False:
        im=draw(k,w=max(w,240),ss=2)
        if im.size[0]!=w: im=im.resize((w,w),Image.LANCZOS)
        return a,im
    if w>400: # wide tile: closer crop of the same view
        h=int(w*1.25); full=draw(k,w=w,h=h,ss=2); top=0 if k in('nuna','udito','padi') else (h-ih-90 if k=='ori' else h-ih-20)
        return a,full.crop((0,top,w,top+ih))
    im=draw(k,w=w,h=int(w*1.25),ss=2); top=0 if im.size[1]-ih<6 else (0 if k.startswith(('nuna','udito','padi','fabulo','korigo')) else (im.size[1]-ih)//2); return a,im.crop((0,top,w,top+ih))
if __name__=='__main__':
    jobs=[]
    for t,s,rows,ih,th in PG:
        for r in rows:
            n=len(r); w=(W-72-16*(n-1))//n; jobs+= [(k,w,w if not ih else ih) for k in r]
    with ProcessPoolExecutor(4) as ex: IM=dict(ex.map(job,jobs))
    P=[]
    for i,(t,s,rows,ih,th) in enumerate(PG):
        if ih: p=page(t,s,rows,ih,th,F0)
        else:
            p=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(p); d.text((36,34),t,font=ft('InterDisplay-Bold',58),fill=(255,255,255))
            for q,l in enumerate(wrap(d,s,ft('Inter-Medium',29),W-72)): d.text((36,110+q*37),l,font=ft('Inter-Medium',29),fill=(186,194,232))
            y=206
            for r in rows:
                n=len(r); w=(W-72-16*(n-1))//n; x0=36
                for j,k in enumerate(r):
                    tt,m=tile(k,w,w,92 if n==5 else 122); p.paste(tt,(x0+j*(w+16),y),m)
                y+=w+(92 if n==5 else 122)+16
            d.text((36,H-46),F0,font=ft('Inter-Medium',21),fill=(140,148,190))
        p.save(f'page-{i+1}.png'); P.append(p)
    c=Image.new('RGB',(W*3,H*2+170),BG); d=ImageDraw.Draw(c); d.text((36,40),'Auma hands',font=ft('InterDisplay-Bold',104),fill=(255,255,255)); d.text((700,84),'One hand. 37 signs. Three moves that change them.',font=ft('Inter-Medium',52),fill=(186,194,232))
    for i,p in enumerate(P): c.paste(p,((i%3)*W,170+(i//3)*H))
    c.save('chart.png')
