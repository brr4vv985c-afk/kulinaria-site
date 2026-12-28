import sys,os; sys.path.insert(0,'src'); import numpy as np, grade as G; from PIL import Image,ImageDraw,ImageFont,ImageFilter
G.hud=lambda A,t:A
r=G.frame(int(36.4*24)); r=r[0] if isinstance(r,tuple) else r; r=np.asarray(r); r=(np.clip(r,0,1)*255).astype('u1') if r.dtype.kind=='f' else r
im=Image.fromarray(r).convert('RGB'); im.save('work/cov_raw.png')
F='/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
for lg,a,b,o in(('ru','КУДА УШЛО','МОРЕ?','oblozhka-kuda-ushlo-more-1.jpg'),('en','WHERE DID','THE SEA GO?','cover-where-did-the-sea-go-1.jpg')):
    c=im.copy(); d0=Image.new('RGBA',c.size); sh=Image.new('L',c.size)
    for t,y,s in((a,1290,128),(b,1290+(170 if lg=='ru' else 150),215 if lg=='ru' else 150)):
        f=ImageFont.truetype(F,s); ImageDraw.Draw(sh).text((540,y),t,font=f,fill=255,anchor='mm',stroke_width=16); ImageDraw.Draw(d0).text((540,y),t,font=f,fill='#fff6e4' if t==a else '#ffd36b',anchor='mm',stroke_width=3,stroke_fill='#1a100a')
    sh=sh.filter(ImageFilter.GaussianBlur(22)).point(lambda v:int(v*.85)); c.paste((10,8,12),(0,0),sh); c.paste(d0,(0,0),d0); c.save('work/'+o,quality=93)
s=Image.new('RGB',(1080,960)); [s.paste(Image.open('work/'+o).resize((540,960)),(540*i,0)) for i,o in enumerate(('oblozhka-kuda-ushlo-more-1.jpg','cover-where-did-the-sea-go-1.jpg'))]; s.save('work/cv.png')
