import sys,os,subprocess; sys.path.insert(0,'src'); from tl import *; import numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1); OW,OH=1080,1920; F='v2/osw.ttf'; W=words(); BD=np.array([.52,1.05,1.92],'f4'); LW=np.array([.3,.59,.11],'f4')
E=lambda u:(lambda v:v*v*(3-2*v))(max(0,min(1,u)))
_r={}
def raw(n,i):
    if (n,i) not in _r:
        im=cv2.imread(f'fr/{n}/{i:03d}.png').astype('f4')[...,::-1]; m=f'mk/{n}/{i:03d}.png'
        if os.path.exists(m):
            k=cv2.GaussianBlur(cv2.imread(m,0).astype('f4')/255,(0,0),.6)[...,None]; L=(im@LW)[...,None]; q=L/255; b=BD*L*(.60+.10*q); b=b+(255-b)*np.clip((q-.72)/.28,0,1)**2*.55; im=im*(1-k)+np.clip(b,0,255)*k
        if len(_r)>12: _r.pop(next(iter(_r)))
        _r[(n,i)]=im
    return _r[(n,i)]
_f={}
def flow(n,i):
    if (n,i) not in _f:
        g=[cv2.cvtColor(np.clip(raw(n,j),0,255).astype('u1'),cv2.COLOR_RGB2GRAY) for j in(i,i+1)]; D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        if len(_f)>4: _f.clear()
        _f[(n,i)]=(D.calc(g[0],g[1],None),D.calc(g[1],g[0],None))
    return _f[(n,i)]
YY,XX=np.mgrid[0:960,0:540].astype('f4')
def mid(n,x,N):
    i=int(min(N-1,x)); u=x-i
    if u<.08 or i+1>=N: return raw(n,i)
    if u>.92: return raw(n,i+1)
    a,b=flow(n,i); A=raw(n,i); C=raw(n,i+1); w0=cv2.remap(A,XX-a[...,0]*u,YY-a[...,1]*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); w1=cv2.remap(C,XX-b[...,0]*(1-u),YY-b[...,1]*(1-u),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    e=cv2.GaussianBlur(np.abs(w0-w1).max(2),(0,0),2.5); mg=cv2.GaussianBlur(np.hypot(a[...,0],a[...,1]),(0,0),3); bad=np.clip(np.maximum((e-14)/14,(mg-26)/12),0,1)[...,None]; m=w0*(1-u)+w1*u; return m*(1-bad)+(A if u<.5 else C)*bad
OLD=[s[0] for s in SEG[:16]]; WARM={'s7','s8','s9','s9b','s10','s11','s12','s13','s14','n1','n2','n3','n4','n5','n6'}; EXT={'s1','s2','s12b','n7'}
rs=np.random.default_rng(5); FL=[(rs.uniform(0,OW),rs.uniform(0,OH),rs.uniform(.3,1.)**2,rs.uniform(0,6)) for _ in range(150)]
Y,X=np.mgrid[0:OH,0:OW].astype('f4'); VG=1-.42*np.clip(((X/OW-.5)**2*1.5+(Y/OH-.5)**2*1.35)*2-.10,0,1)[...,None]; GR=[rs.normal(0,2.0,(OH//2,OW//2)).astype('f4') for _ in range(6)]
SH=[(nt(q),g) for q,g in((19.275,16),(12.6,8),(39.7,13),(40.05,13),(40.4,15),(29.75,8),(11.4,8))]+[(38.05,14),(46.1,0)]
_t={}
def tx(s):
    if s not in _t:
        sz=104; f=ImageFont.truetype(F,sz)
        while f.getlength(s)>900: sz-=2; f=ImageFont.truetype(F,sz)
        w,h=int(f.getlength(s))+90,200; a=Image.new('L',(w,h)); ImageDraw.Draw(a).text((w/2+3,h/2+5),s,font=f,fill=255,anchor='mm',stroke_width=9); a=cv2.GaussianBlur(np.asarray(a,'f4'),(0,0),6)*.62; im=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(im); d.text((w/2,h/2),s,font=f,fill='#fdfbf6',anchor='mm',stroke_width=4,stroke_fill='#15100d'); _t[s]=(np.asarray(im,'f4'),a[...,None]/255)
    return _t[s]
def frame(k):
    t=k/24; n,a,b,c,d,z0,z1,cx,cy=[s for s in SEG if s[3]<=t+1e-6][-1]; N=round((b-(SEG0[n]))*12) if 0 else len(FN[n]); u=(t-c)/(d-c); x=(a-ST[n]+(b-a)*u)*12; x=max(0,min(N-1,x)); im=mid(n,x,N)
    z=(z0+(z1-z0)*E(.15+.7*u))*1.012; ox=2.2*np.sin(t*1.7)+1.2*np.sin(t*3.9); oy=2.4*np.sin(t*1.35+1)+1.1*np.sin(t*4.3)
    for q,g in SH:
        if 0<=t-q<.32: v=t-q; oy+=g*np.exp(-v*12)*np.sin(v*72)*.55; z*=1+.012*np.exp(-v*12)
    s=OW/540*z; M=np.float32([[s,0,-cx*OW*(z-1)+ox*min(1,(z-1)*60)],[0,s,-cy*OH*(z-1)+oy*min(1,(z-1)*60)]]); lo=cv2.GaussianBlur(im,(0,0),1.1); im=np.clip(im+(im-lo)*.6,0,255); A=np.clip(cv2.warpAffine(im,M,(OW,OH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,255); lo=cv2.GaussianBlur(A,(0,0),1.9); A=np.clip(A+(A-lo)*.5,0,255)
    sm=cv2.resize(A,(270,480),interpolation=cv2.INTER_AREA); mx=sm.max(2,keepdims=True); hl=sm*np.clip((mx-172)/60,0,1)*(.25 if n in('s1','s2','n7') else 1); g=cv2.resize(cv2.GaussianBlur(hl,(0,0),4)*.36+cv2.GaussianBlur(hl,(0,0),17)*.40,(OW,OH)); A=255-(255-A)*(255-np.clip(g,0,255))/255
    L=(A@LW)[...,None]; A=np.clip(L+(A-L)*1.14,0,255)/255
    if n in('s3','s4','s5','s6'): A=np.clip(A*1.05,0,1)**.92
    elif n in('s7','s8'): A=A**.86; A=A*.75+(A*A*(3-2*A))*.25
    else: A=A*.65+(A*A*(3-2*A))*.35
    if n in WARM: lum=(A@LW)[...,None]; A=A*(1-(1-lum)**3*.10*np.array([.9,.35,-.9],'f4'))
    A=A*255*VG
    if n in EXT or n=='s3' and t<5.4:
        m=np.zeros((OH,OW),'f4')
        for x_,y,zz,p in FL: cv2.circle(m,(int(((x_+30*np.sin(t*.8+p)+t*18*zz)%OW)*8),int(((y+t*(90+260*zz))%OH)*8)),int((1.6+6*zz)*8),float(.35+.55*zz),-1,cv2.LINE_AA,3)
        m=cv2.GaussianBlur(m,(0,0),1.6)[...,None]*(1 if n!='s3' else max(0,(5.4-t)/.55)); A=A*(1-m*.8)+np.array([244,248,255],'f4')*m*.8
    if n=='s6':
        m=np.zeros((OH,OW),'f4')
        for j in range(4):
            v=(t-10.05-j*.55)/.85
            if 0<v<1:
                for q in range(5): cv2.circle(m,(int(OW*.505+30+(80+q*22)*v*1.6+q*9),int(OH*.43-(50+q*14)*v)),int(14+52*v),float(.14*(1-v)*min(1,v*6)),-1)
        m=cv2.GaussianBlur(m,(0,0),20)[...,None]; A=A*(1-m)+np.array([215,228,250],'f4')*m
    A=A+cv2.resize(GR[k//2%6],(OW,OH))[...,None]
    for a0,b0,w in W:
        if a0-.02<=t<b0-.02:
            q,sh=tx(w); o=min(1,.35+(t-a0+.02)/.10); h,w_=q.shape[:2]; y=1335-h//2; x_=(OW-w_)//2; R=A[y:y+h,x_:x_+w_]; R*=1-sh*o; al=q[...,3:]/255*o; R[:]=R*(1-al)+q[...,:3]*al
    return np.clip(A,0,255).astype('u1')
FN={s[0]:sorted(os.listdir('fr/'+s[0])) if os.path.isdir('fr/'+s[0]) else [] for s in SEG}
ST={'s1':0,'s2':3.3,'s3':5.3,'s4':8.5,'s5':11.,'s6':14.6,'s7':18.8,'s8':22.,'s9':25.,'s9b':27.1,'s10':28.2,'s11':30.6,'s12':32.6,'s12b':34.8,'s13':37.,'s14':41.}; ST.update({f'n{i}':0 for i in range(1,8)})
if sys.argv[1]=='still': T=[float(x) for x in sys.argv[3:]]; Image.fromarray(np.concatenate([cv2.resize(frame(int(t*24)),(400,711),interpolation=cv2.INTER_AREA) for t in T],1)).save(sys.argv[2])
else:
    a,b=int(sys.argv[2]),int(sys.argv[3]); p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r','24','-i','-','-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p',f'v2/part_{a:05d}.mp4'],stdin=subprocess.PIPE)
    for k in range(a,b): p.stdin.write(frame(k).tobytes())
    p.stdin.close(); p.wait()
