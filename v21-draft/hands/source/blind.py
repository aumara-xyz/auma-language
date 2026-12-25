import random,json
from pages import *; from text import T
ks=['la','ra','na','nuna','udito','padi','intu','fabulo','korigo','ma','re','no-','ori','ari','ina','tano','ya','no','ka','mi','tu','we','mili','ama']
random.seed(29); random.shuffle(ks)
with ProcessPoolExecutor(4) as ex: ims=list(ex.map(draw,ks,[480]*24,[600]*24))
w,h=128,160; sh=Image.new('RGB',(8*(w+6),3*(h+26)),(0,0,0)); d=ImageDraw.Draw(sh)
for i,im in enumerate(ims): x,y=(i%8)*(w+6),(i//8)*(h+26); sh.paste(im.resize((w,h),Image.LANCZOS),(x,y+20)); d.text((x+4,y+2),str(i+1),font=ft('Inter-Bold',15),fill=(255,255,255))
sh.save('blind.png'); json.dump(ks,open('blind-key.json','w'))
o=list(ks);random.shuffle(o); open('blind-sentences.txt','w').write('\n'.join(f"{chr(65+i)}. {T[k][3]}" for i,k in enumerate(o))); json.dump(o,open('blind-order.json','w'))
