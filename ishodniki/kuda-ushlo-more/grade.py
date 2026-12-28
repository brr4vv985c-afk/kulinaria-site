import sys,os,json,math,subprocess,functools; import numpy as np, cv2, OpenEXR
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1); B='/tmp/claude-0/s/358537208412/scratchpad/b5/'; OW,OH,FPS=1080,1920,24; DUR=49.0; LANG=os.environ.get('LANG_','ru')
SH=dict(s01=(0,3.4),s02=(3.4,6.8),s03=(6.8,8.7),s04=(8.7,11.9),s05=(11.9,14.6),s06=(14.6,16.7),s07=(16.7,19.9),s08=(19.9,22.3),s09=(22.3,25.2),s10=(25.2,30.6),s11=(30.6,33.7),s12=(33.7,37.6),s13=(37.6,40.8),s14=(40.8,45.8))
# экспозиция, дымка (плотность 1/м, сила, цвет), сияние солнца
G=dict(s01=(1.12,.006,.55),s02=(1.55,.0075,.8),s03=(1.25,.012,.5),s04=(1.15,.010,.6),s05=(1.05,0,0),s06=(1.08,0,0),s07=(1.25,.03,.35),s08=(1.10,.008,.5),s09=(1.45,.016,.75),s10=(1.30,.0042,.6),s11=(1.10,.008,.5),s12=(1.40,.0055,.7),s13=(1.22,.022,.6),s14=(1.25,.03,.45))
@functools.lru_cache(8)
def meta(s): return json.load(open(B+f'fr/{s}/meta.json')) if os.path.exists(B+f'fr/{s}/meta.json') else None
@functools.lru_cache(6)
def raw(s,i):
    f=OpenEXR.File(B+f'fr/{s}/{i:03d}.exr'); c=z=None
    for p in f.parts:
        for k,v in p.channels.items():
            if k.endswith('Combined'): c=v.pixels[...,:3].astype('f4')
            if k.endswith('Depth.Z'): z=v.pixels.astype('f4')
    return np.nan_to_num(np.minimum(c,60.)),z
def lum(a): return a@np.array([.2126,.7152,.0722],'f4')
def rays(s,i,w,h):
    m=meta(s); c=m['cam'][i]; M=np.array(c['m'],'f4'); hh=18./c['lens']; ww=hh*w/h; y,x=np.mgrid[0:h,0:w].astype('f4'); d=np.stack([(2*(x+.5)/w-1)*ww,(1-2*(y+.5)/h)*hh,-np.ones_like(x)],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True); d=d@M[:3,:3].T; S=np.array(m['sun'],'f4'); q=M[:3,:3].T@S; sp=None
    if q[2]<-.05: sp=((q[0]/-q[2]/ww+1)/2,(1-q[1]/-q[2]/hh)/2)
    return d,d@S,sp
@functools.lru_cache(4)
def base(s,i):
    """кадр в линейном свете: дымка, лучи, сияние — в рабочем размере"""
    c,z=raw(s,i); h,w=z.shape; e,den,st=G[s]; d,cs,sp=rays(s,i,w,h); c=c.copy(); dark=s=='s14'
    if den:
        zz=np.minimum(z,1500.); el=np.clip(d[...,2],-.2,1.); H=1/(1+np.clip(d[...,2]*zz,0,400)*.02); a=1-np.exp(-np.maximum(zz-2.5,0)*den*H); sky=z>5000; a=np.where(sky,np.exp(-np.maximum(el,0)*9)*.55,np.minimum(a,.86)); a=np.where((z>500)&(z<5000)&(d[...,2]>.04),.10+.22*np.exp(-np.maximum(el-.05,0)*7),a)*st
        fw=np.clip(cs,0,1); g=np.array([.50,.34,.27],'f4')*.62+(fw**5)[...,None]*np.array([1.25,.62,.26],'f4')*1.15+(fw**40)[...,None]*np.array([1.6,1.,.55],'f4'); g=g*(.18 if dark else 1.); L=np.median(lum(c[int(h*.55):]))+.05; g=g*np.clip(L*3.2+.25,.3,1.3); c=c*(1-a[...,None])+g*a[...,None]
    if sp and not dark and -.4<sp[0]<1.4 and -.4<sp[1]<1.3:   # объёмные лучи
        sw,sh=w//4,h//4; b=np.maximum(cv2.resize(c,(sw,sh),interpolation=cv2.INTER_AREA)-.55,0); b*=(cv2.resize(z,(sw,sh),interpolation=cv2.INTER_NEAREST)>60)[...,None]; acc=b.copy(); cur=b
        for k in(1,2,4,8,16): 
            sc=1-.011*k*1.4; M=np.array([[sc,0,(1-sc)*sp[0]*sw],[0,sc,(1-sc)*sp[1]*sh]],'f4'); cur=(cur+cv2.warpAffine(cur,np.linalg.inv(np.vstack([M,[0,0,1]]))[:2].astype('f4'),(sw,sh),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP))/2
        c=c+cv2.resize(cur,(w,h))*np.array([1.,.78,.55],'f4')*.55
    return c*e
_f={}
def flow(s,i):
    k=(s,i)
    if k not in _f:
        if len(_f)>3: _f.clear()
        def g(j): a=raw(s,j)[0]; l=lum(a); l=l/(l+.35); return cv2.resize((np.clip(l,0,1)*255).astype('u1'),(432,768),interpolation=cv2.INTER_AREA)
        a,b=g(i),g(i+1); D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); D.setFinestScale(1); D.setVariationalRefinementIterations(8); D.setVariationalRefinementAlpha(24.); F=D.calc(a,b,None); BB=D.calc(b,a,None); _f[k]=(F,BB)
    return _f[k]
GX,GY=np.meshgrid(np.arange(720,dtype='f4'),np.arange(1280,dtype='f4'))
def smp(a,F,k):
    h,w=a.shape[:2]; X,Y=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4')); f=cv2.resize(F,(w,h))*np.array([w/432,h/768],'f4'); return cv2.remap(a,X-f[...,0]*k,Y-f[...,1]*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def at(s,u):
    """кадр в дробный момент u (в кадрах рендера) + смаз движения за 180° затвора"""
    n=round((SH[s][1]-SH[s][0])*12); u=min(max(u,0),n-1e-3); i=int(u); F,Bk=flow(s,i); A,Bb=base(s,i),base(s,i+1); acc=0; T=(-.18,-.06,.06,.18)
    mag=float(np.percentile(np.abs(F),98)); T=T if mag>1.2 else (0.,)
    for q in T:
        a=min(max(u-i+q,0),1)
        if a<.02: acc=acc+A; continue
        if a>.98: acc=acc+Bb; continue
        x=smp(A,F,a); y=smp(Bb,Bk,1-a); w_=a*a*(3-2*a); acc=acc+x*(1-w_)+y*w_
    return acc/len(T)
def film(x):
    x=np.maximum(x,0)*.98; a,b,c,d,e=2.51,.03,2.43,.59,.14; m=np.array([[.90,.07,.03],[.05,.90,.05],[.04,.09,.87]],'f4'); x=x@m.T*.72; y=np.clip(x*(a*x+b)/(x*(c*x+d)+e),0,1); return y**(1/2.2)
R=np.random.default_rng(1); GR=[cv2.GaussianBlur(R.normal(size=(OH,OW)).astype('f4'),(0,0),.8)*9 for _ in range(6)]
y_,x_=np.mgrid[0:OH,0:OW].astype('f4'); VG=(1-.42*np.clip(np.hypot((x_/OW-.5)*1.15,(y_/OH-.5)*1.0)-.33,0,1)**1.35*1.9)[...,None]
FS='/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'; FX='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
TX=dict(ru=dict(a='Океан исчез',b='за одну ночь',w='ВОДА',t1='КУДА УШЛО',t2='МОРЕ',e='серия 1',q='Кто внутри?',c='Пишите версии. Серия 2 скоро'),en=dict(a='The ocean vanished',b='overnight',w='WATER',t1='WHERE DID',t2='THE SEA GO',e='episode 1',q="Who's inside?",c='Tell me your theory. Episode 2 soon'))[LANG]
@functools.lru_cache(200)
def tl(s,f,sz,fill,sp=0,stroke=0,glow=0):
    F=ImageFont.truetype(f,sz); 
    while F.getlength(s)+sp*len(s)>940: sz-=2; F=ImageFont.truetype(f,sz)
    im=Image.new('RGBA',(OW,int(sz*1.9))); d=ImageDraw.Draw(im); W=F.getlength(s)+sp*(len(s)-1); x=(OW-W)/2; y=sz*.95
    sh=Image.new('L',im.size); ds=ImageDraw.Draw(sh)
    for ch in s: ds.text((x,y),ch,font=F,fill=255,anchor='lm',stroke_width=3); d.text((x,y),ch,font=F,fill=fill,anchor='lm'); x+=F.getlength(ch)+sp
    s_=cv2.GaussianBlur(np.asarray(sh,'f4')/255,(0,0),13)*.85; a=np.asarray(im,'f4'); al=a[...,3:]/255; return a[...,:3]*al,al,s_[...,None]
def put(A,l,cy,op):
    if op<=0: return
    c,a,s=l; h=c.shape[0]; y=int(cy-h/2); v=A[y:y+h]; v*=1-s*op; v*=1-a*op; v+=c*op
def ez(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def fade(t,a,b,f=.35): return ez((t-a)/f)*ez((b-t)/f)
def level(t):
    ks=((0,100),(14.95,95),(15.4,90),(15.85,86),(19.9,86),(25,79),(30.6,71),(33.7,69),(37.6,66),(40.8,64)); v=100
    for (a,p),(b,q) in zip(ks,ks[1:]):
        if a<=t: v=p+(q-p)*min(1,(t-a)/(b-a)) if q-p and b-a>1 else p
    return int(round(v if t<40.8 else 64))
def hud(A,t):
    op=fade(t,14.9,40.6,.4)
    if op<=0: return
    p=level(t); L=tl(f"{TX['w']}  {p}%",FX,46,(255,255,255,255) if p>70 else (255,206,120,255),2); put(A,L,250,op*.95); x0,x1,y=390,690,300; v=A[y:y+7,x0:x1]; v*=1-.55*op; k=int((x1-x0)*p/100); A[y:y+7,x0:x0+k]=A[y:y+7,x0:x0+k]*(1-op)+np.array([110,226,240] if p>70 else [255,190,90],'f4')*op
def frame(k):
    t=k/FPS; tt=min(t,45.75); s=next(n for n,(a,b) in SH.items() if a<=tt+1e-6<b); a,b=SH[s]; c=at(s,(tt-a)*12); c=cv2.resize(c,(OW,OH),interpolation=cv2.INTER_CUBIC); c=np.maximum(c,0)
    sm=cv2.resize(c,(270,480),interpolation=cv2.INTER_AREA); hl=np.maximum(sm-.9,0); hl=np.minimum(hl,6); g=cv2.GaussianBlur(hl,(0,0),2.2)*.16+cv2.GaussianBlur(hl,(0,0),9)*.16+cv2.GaussianBlur(hl,(0,0),30)*.12; st=cv2.GaussianBlur(np.maximum(sm-2.2,0),(0,0),sigmaX=34,sigmaY=.7)*np.array([.35,.6,1.],'f4')*.11; c=c+cv2.resize(g+st,(OW,OH),interpolation=cv2.INTER_LINEAR)
    if t>45.5: c=c*(1-.93*ez((t-45.5)/.5))
    y=film(c*VG); l=lum(y)[...,None]; y=y+(1-l)**3*np.array([-.012,.004,.022],'f4')+l**2*np.array([.018,.006,-.022],'f4'); y=l+(y-l)*1.13; y=y+(y-.5)*.06*(4*l*(1-l))
    bl=cv2.GaussianBlur(y,(0,0),1.3); y=y+(y-bl)*.55; A=np.clip(y,0,1)*255
    M=1.0009; A[...,0]=cv2.warpAffine(A[...,0],np.array([[M,0,OW*(1-M)/2],[0,M,OH*(1-M)/2]],'f4'),(OW,OH),borderMode=cv2.BORDER_REPLICATE)
    lm=lum(A)/255; A+=(GR[k%6]*(.35+.9*np.sqrt(np.clip(lm,0,1))*(1-lm)))[...,None]
    if t<.15: A*=.7+.3*t/.15
    for q in(b_ for _,b_ in SH.values()): pass
    if t<3.3: put(A,tl(TX['a'],FS,112,(255,246,228,255)),1500,fade(t,.25,3.3)); put(A,tl(TX['b'],FS,112,(255,214,140,255)),1620,fade(t,.75,3.3))
    hud(A,t)
    if 43.9<t<45.9: put(A,tl(TX['q'],FS,120,(255,226,120,255)),1560,fade(t,44.3,45.9,.25))
    if t>45.7:
        o=min(1,(48.95-t)/.4); put(A,tl(TX['t1'],FS,104,(255,246,228,255),14),800,ez((t-45.8)/.5)*o); put(A,tl(TX['t2'],FS,190,(255,214,140,255),20),960,ez((t-46.0)/.5)*o); put(A,tl(TX['e'],FS,60,(190,225,235,255),6),1110,ez((t-46.4)/.5)*o); put(A,tl(TX['q'],FX,66,(255,255,255,255)),1330,ez((t-46.8)/.4)*o); put(A,tl(TX['c'],FX,44,(200,205,212,255)),1420,ez((t-47.1)/.4)*o)
    return np.clip(A,0,255).astype('u1')
if __name__=='__main__':
    if sys.argv[1]=='still':
        W=int(sys.argv[3]); c=int(sys.argv[4]); ims=[cv2.resize(frame(round(float(x)*FPS)),(W,W*16//9),interpolation=cv2.INTER_AREA) for x in sys.argv[5:]]; ims+=[ims[0]*0]*(-len(ims)%c); Image.fromarray(np.vstack([np.hstack(ims[i:i+c]) for i in range(0,len(ims),c)])).save(sys.argv[2])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]); p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r','24','-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-threads','1',f'{B}work/part_{LANG}_{a:05d}.mp4'],stdin=subprocess.PIPE)
        for k in range(a,b): p.stdin.write(frame(k).tobytes())
        p.stdin.close(); print(a,p.wait())
