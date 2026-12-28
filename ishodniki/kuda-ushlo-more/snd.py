import numpy as np, soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; D=49.0; N=int(D*SR); R=np.random.default_rng(5); mus=np.zeros((N,2)); fx=np.zeros((N,2)); rv=np.zeros((N,2))
T=lambda d:np.arange(int(d*SR))/SR
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a): return sosfilt(butter(2,a,'low',fs=SR,output='sos'),x)
def hp(x,a): return sosfilt(butter(2,a,'high',fs=SR,output='sos'),x)
def put(bus,x,t,g=1.,pan=0.,r=.3):
    i=int(t*SR); 
    if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    n=min(len(x),N-i)
    if n>0: bus[i:i+n]+=x[:n]*g; rv[i:i+n]+=x[:n]*g*r
hz=lambda m:440*2**((m-69)/12)
def env(n,a,r): t=np.arange(n)/SR; d=n/SR; return np.clip(t/a,0,1)**1.3*np.clip((d-t)/r,0,1)**1.3
def strings(ms,d,a=1.2,r=1.5,br=1400,swell=0):
    n=int(d*SR); t=np.arange(n)/SR; o=np.zeros((n,2))
    for m in ms:
        for k in range(5):
            f=hz(m)*(1+R.normal(0,.0028)); vib=1+.0035*np.sin(2*np.pi*(4.8+R.random())*t+R.random()*6); ph=2*np.pi*np.cumsum(f*vib)/SR+R.random()*6; s=sum(np.sin(h*ph)/h**1.25*np.exp(-h*f/br/1.6) for h in range(1,9)); p=(k-2)/2.6; o[:,0]+=s*np.cos((p+1)*np.pi/4); o[:,1]+=s*np.sin((p+1)*np.pi/4)
    e=env(n,a,r); 
    if swell: e*=(.35+.65*(t/d)**swell)
    return o*e[:,None]/len(ms)/3
def piano(m,d=3.2,v=1.):
    t=T(d); f=hz(m); s=sum(np.sin(2*np.pi*f*h*np.sqrt(1+.0004*h*h)*t+h)*np.exp(-t*(.9+.55*h)*(f/260)**.4)/h**(1.5-.25*v) for h in range(1,10)); return (s+.18*lp(R.normal(size=len(t)),1800)*np.exp(-t*60))*np.clip(t/.003,0,1)*np.clip((d-t)/.3,0,1)
def choir(ms,d,a=1.6,r=2.):
    n=int(d*SR); t=np.arange(n)/SR; o=np.zeros((n,2))
    for m in ms:
        for k in range(4):
            f=hz(m)*(1+R.normal(0,.004)); ph=2*np.pi*np.cumsum(f*(1+.006*np.sin(2*np.pi*(5+R.random())*t+R.random()*6)))/SR; s=np.sin(ph)*1.+sum(np.sin(h*ph)*(np.exp(-((h*f-650)/160)**2)*.9+np.exp(-((h*f-1080)/200)**2)*.5+np.exp(-((h*f-2600)/300)**2)*.12) for h in range(2,14)); p=(k-1.5)/2; o[:,0]+=s*np.cos((p+1)*np.pi/4); o[:,1]+=s*np.sin((p+1)*np.pi/4)
    return o*env(n,a,r)[:,None]/len(ms)/3
def boom(d=4.,f=38): t=T(d); return np.sin(2*np.pi*(f*t+14*(1-np.exp(-t*9))/9))*np.exp(-t*1.2)+.25*lp(R.normal(size=len(t)),160)*np.exp(-t*3)
def braam(d=4.,m=33): t=T(d); s=sum(np.tanh(2.2*np.sin(2*np.pi*hz(m+q)*(1+.002*k)*t)) for q in(0,12,7) for k in(-1,1)); return lp(s,520)*np.exp(-t*.75)*np.clip(t/.06,0,1)/4
def rise(d): t=T(d); return hp(R.normal(size=len(t)),900)*(t/d)**3*.5+np.sin(2*np.pi*np.cumsum(180+500*(t/d)**2)/SR)*(t/d)**2*.12
def step(): 
    t=T(.42); return lp(R.normal(size=len(t)),190)*np.exp(-t*20)*2.6+bp(R.normal(size=len(t)),900,4200)*np.exp(-t*24)*.28*(R.random(len(t))>.55)+np.sin(2*np.pi*62*t)*np.exp(-t*22)*1.0
def clank(): t=T(.5); return sum(np.sin(2*np.pi*f*t+f)*np.exp(-t*k) for f,k in((612,13),(1433,19),(2310,26),(3127,34)))*.25
def slosh(d=.9): t=T(d); f=260+170*np.sin(2*np.pi*2.2*t+R.random()*6); x=lp(R.normal(size=len(t)),900); return bp(x,180,900)*np.sin(np.pi*t/d)**1.5*1.3+np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d)**3*.05
def bub(f=None): f=f or R.uniform(420,1000); t=T(.10); return np.sin(2*np.pi*np.cumsum(f*(1+4.5*t))/SR)*np.exp(-t*34)*np.clip(t/.004,0,1)
def plink(f=1250): t=T(.7); return np.sin(2*np.pi*np.cumsum(f*(1+.9*np.exp(-t*42)))/SR)*np.exp(-t*15)+.3*np.sin(2*np.pi*f*2.7*t)*np.exp(-t*26)
def crackle(d,n): 
    x=np.zeros(int(d*SR))
    for _ in range(n): i=int(R.random()**1.4*(len(x)-3000)); t=np.arange(2600)/SR; x[i:i+2600]+=(np.sin(2*np.pi*R.uniform(2600,7200)*t)*np.exp(-t*R.uniform(110,300))+R.normal(size=2600)*np.exp(-t*500))*R.uniform(.2,1)
    return x
def wind(d,c=420): n=int(d*SR); t=np.arange(n)/SR; return np.stack([lp(bp(R.normal(size=n),90,c*2),c)*(.6+.4*np.sin(t*.8+p)+.2*np.sin(t*2.3+p*2)) for p in(0,1.3)],1)*env(n,.5,.6)[:,None]
def whale(d=3.6,a=150,b=240): t=T(d); f=a+(b-a)*np.sin(np.pi*t/d)**2+14*np.sin(2*np.pi*5*t)*(t/d); ph=2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+.45*np.sin(2*ph)+.2*np.sin(3*ph))*np.sin(np.pi*t/d)**1.2
# --- среда
put(fx,wind(41.),3.2,.55,r=.05); put(fx,wind(8.,260),40.6,.7,r=.05); t=T(3.5); put(fx,lp(R.normal(size=len(t)),240)*env(len(t),.05,.5)*1.3,0,.55,r=.05)
for a,b,k in((0,3.4,16),(8.7,11,9),(11.9,14.6,7),(19.9,22.3,8),(30.6,33.7,14),(37.6,40.8,9)):
    for _ in range(k): put(fx,bub(),R.uniform(a,b-.15),R.uniform(.05,.13),R.uniform(-.4,.4),.4)
for q in(.9,2.0,8.9,9.8,20.7,38.2,39.4): put(fx,slosh(),q,.24,r=.3)
def steps(t0,n,g,p=.75,off=0):
    for i in range(n): put(fx,step(),t0+off+i*p,g,(-1)**i*.12,.18); put(fx,clank(),t0+off+i*p+.03,g*.13,(-1)**i*.2,.3)
steps(3.55,4,.40); steps(6.95,3,.95); steps(8.95,3,.55); steps(22.6,4,.40); steps(25.5,4,.45); steps(34.0,3,.38); steps(37.9,4,.55)
# --- трещина, датчик, капля
for q,d,n,g in((10.75,.35,9,.55),(12.25,.35,12,.55),(12.95,.4,16,.65),(13.65,.5,26,.8)): put(fx,crackle(d,n),q,g,.2,.35)
put(fx,plink(2300),10.75,.22,.1,.6)
for q in(14.95,15.4,15.85): put(fx,clank()[:9000]*np.exp(-np.arange(9000)/1500),q,.30,0,.3)
t=T(2.1); put(fx,hp(R.normal(size=len(t)),4200)*env(len(t),.1,.5),14.6,.035,.2,.1)
put(fx,plink(980),17.12,.75,0,.9); put(fx,plink(1500),17.25,.22,.2,.9)
for i in range(16): put(fx,bub(700+45*i),18.35+i*.095,.10,.1,.7)
for i in range(34): put(fx,bub(R.uniform(800,1900)),22.4+i*.083,.055,R.uniform(-.7,.7),.7)
put(fx,whale(3.8,120,205),27.6,.20,-.3,1.4); put(fx,whale(3.,170,290),30.9,.13,.4,1.4); put(fx,whale(3.6,105,170),34.3,.16,-.2,1.4)
# --- финал
for q in(41.8,42.05,42.3): put(fx,clank()*1.,q,.32,0,.5); t=T(.10); put(fx,np.sign(np.sin(2*np.pi*100*t))*np.exp(-t*30),q,.10,0,.3)
t=T(1.7); cr=np.sin(2*np.pi*np.cumsum(88+40*np.sin(2*np.pi*.7*t)+26*R.normal(size=len(t)).cumsum()/900)/SR); put(fx,bp(np.sign(cr)*.5+cr,160,1700)*env(len(t),.2,.4),40.95,.17,0,1.)
put(fx,rise(1.6),41.9,.36,0,.5); put(fx,boom(4.5,34),43.5,1.0,0,.4); put(fx,braam(4.8,28),43.5,.42,0,.7); put(fx,whale(1.6,70,52),43.55,.30,0,1.2)
for i in range(4): put(fx,boom(.6,52),44.5+i*.62,.42-.04*i,0,.1)
# --- музыка (ля минор → фа мажор на открытии)
put(mus,boom(),0,.5); put(mus,strings([45,52,57,64],4.0,.25,1.2),0,.42)
for q,m in((.35,76),(1.05,72),(1.75,69),(2.45,71),(3.4,76),(4.3,79),(5.2,77),(6.1,72)): put(mus,piano(m),q,.20,.1,.7)
put(mus,strings([41,48,57,60,65],4.4,1.,1.4),3.2,.46); put(mus,choir([57,60],3.8),3.4,.09,r=.9); put(mus,strings([43,50,55,62],3.,.6,1.),6.7,.38)
for i in range(8): put(mus,piano([57,64,69,72,71,69,64,60][i],2.),8.7+i*.26,.13,.2,.6)
put(mus,strings([40,46,52,58],4.3,.05,1.),10.75,.42,r=.4); put(mus,boom(2.5,42),10.75,.45); put(mus,strings([82,83],3.6,1.6,.3,3000),11.0,.07)
for i in range(6): put(mus,boom(.5,50),14.6+i*.42,.35)
put(mus,strings([38,45,53],2.4,.4,.8),14.5,.30)
for q,m in((17.5,84),(18.1,88),(18.7,91),(19.3,95),(20.2,88),(20.9,91),(21.6,96)): put(mus,piano(m,3.),q,.13,.2,1.1)
put(mus,strings([57,64,71],3.4,1.5,1.),19.4,.22)
for i in range(22): put(mus,piano([57,64,69,72,76,72,69,64][i%8]+(0 if i<8 else 3 if i<16 else 5),1.6),22.3+i*.2,.10+.006*i,np.sin(i)*.4,.6)
put(mus,strings([45,52,57,60],3.6,.6,.5,1500,1.5),22.3,.46); put(mus,rise(2.2),25.0,.20,0,.5)
put(mus,boom(5.,36),27.2,.85); put(mus,strings([41,48,53,57,60,65,69,72],4.6,.35,1.6,2600),27.2,1.0,r=.6); put(mus,choir([60,65,69,72,77],5.2,.8,1.8),27.2,.42,r=1.); put(mus,braam(4.,29),27.2,.18,0,.6)
for q,m in((27.3,77),(28.0,81),(28.7,84),(29.5,89),(30.6,84),(31.4,88),(32.2,91),(33.0,84)): put(mus,piano(m,3.5),q,.20,.1,.9)
put(mus,strings([36,43,52,60,64,67],3.8,.8,1.4,2200),30.5,.72); put(mus,choir([64,67,72],3.6),30.5,.24,r=.9)
put(mus,strings([38,45,50,57,65],4.4,1.,1.2,1300),33.6,.62); put(mus,choir([57,62,65],4.2),33.6,.26,r=1.); put(mus,boom(4,36),35.2,.45)
put(mus,strings([40,47,52,55],3.6,.8,1.),37.4,.42); put(mus,strings([76,77],3.4,1.8,.5,2600),37.4,.05)
for q,m in((37.8,64),(38.8,63),(39.8,60)): put(mus,piano(m,3.),q,.18,-.1,.9)
put(mus,strings([28,34,40],4.0,.8,.3,500),40.6,.42); put(mus,strings([28,35,41,47],5.2,.05,2.2,700),43.5,.46)
for q,m in((46.0,76),(46.6,72),(47.2,69)): put(mus,piano(m,3.),q,.17,0,1.)
n=int(3.2*SR); t=np.arange(n)/SR; ir=np.stack([lp(R.normal(size=n),5200)*np.exp(-t*2.0)*np.clip(t/.012,0,1) for _ in(0,1)],1); ir/=np.sqrt((ir**2).sum(0)); wet=np.stack([fftconvolve(rv[:,c],ir[:,c])[:N] for c in(0,1)],1)
x=mus+fx*1.05+hp(wet[:,0],120)[:,None]*np.array([.55,0])+hp(wet[:,1],120)[:,None]*np.array([0,.55]); x*=np.clip((D-np.arange(N)/SR)/.7,0,1)[:,None]; x/=np.abs(x).max()/.98; x=np.tanh(x*1.7)/np.tanh(1.7)*.95; sf.write('work/m0.wav',x.astype('f'),SR); r=[20*np.log10(np.sqrt((x[int(a*SR):int((a+2)*SR)]**2).mean())+1e-9) for a in range(0,48,2)]; print([round(q) for q in r])
