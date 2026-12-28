import sys; sys.path.insert(0,'src'); from tl import *; import mido,subprocess,textwrap,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; D=DUR; N=int(D*SR); W='v2/'; R=np.random.default_rng(4); SF='/usr/share/sounds/sf3/MuseScore_General.sf3'
ev=[]; ch={}
def inst(n,p,v,pan):
    c=9 if p=='dr' else [i for i in range(16) if i!=9][len([k for k in ch.values() if k!=9])]; ch[n]=c; ev.extend([(0,'pc',c,0 if p=='dr' else p,0),(0,'cc',c,7,v),(0,'cc',c,10,pan)])
def n(i,m,t,d,v=80):
    for q in(m if isinstance(m,(list,tuple)) else [m]): a=max(.01,t+R.normal(0,.005)); ev.append((a,'on',ch[i],q,int(np.clip(v+R.normal(0,4),1,127)))); ev.append((a+d,'off',ch[i],q,0))
for a in(('gt',24,96,46),('bs',32,114,64),('pz',45,110,78),('gl',9,80,84),('cl',71,84,54),('st',48,84,64),('tr',44,84,64),('cel',8,100,74),('dr','dr',84,64),('mar',12,96,40),('bsn',70,96,60)): inst(*a)
M=dict(C=(48,[60,64,67]),Am=(45,[60,64,69]),F=(41,[60,65,69]),G=(43,[59,62,67]),Dm=(38,[62,65,69]),E=(40,[59,64,68]))
B=.4545   # 132 уд/мин
def bar(t,c,v=70,dr=1,mel=1):
    b,q=M[c]; r=b if b>42 else b+12
    for k,x in enumerate((r,r+7,r,r+7)): n('pz',x-12,t+k*B,.2,v+14); n('bs',x-12,t+k*B,.25,v-6)
    for k in range(4): n('gt',q,t+(k+.5)*B,.14,v-10)
    if mel:
        for k,i in enumerate((0,2,1,2,0,2,1,2)): n('mar',q[i]+12,t+k*B/2,.14,v-20+8*(k%4==0))
    if dr:
        for k in range(8): n('dr',70,t+k*B/2,.05,34+16*(k%2))
        for k in(0,2): n('dr',36,t+k*B,.1,v-8)
        for k in(1,3): n('dr',37,t+k*B,.1,v-14)
def run(t0,t1,P,v=70,dr=1,mel=1):
    t=t0; i=0
    while t<t1-.3:
        m0=len(ev); bar(t,P[i%len(P)],v,dr,mel); ev[m0:]=[e for e in ev[m0:] if e[1]!='on' or e[0]<t1-.05]; t+=4*B; i+=1
run(0,4.85,['C','Am','F'],66,1,0); [n('gl',m,3.95+i*.08,.3,66) for i,m in enumerate((79,84,88,91))]
n('st',[45,57,60],4.85,1.5,44); n('bsn',45,4.95,.5,70); n('bsn',44,5.75,.5,68)
run(6.45,10.,['F','G'],74,1,1); [n('gl',m,9.2+i*.07,.4,70) for i,m in enumerate((76,79,84,88))]
n('tr',[64,72],10.,1.1,58); n('tr',[63,71],11.1,1.1,62); [n('cel',m,10.05+i*.24,.8,56) for i,m in enumerate((88,87,84,83,81,80,76,75,72))]
run(12.2,15.1,['F','C'],72); n('st',[43,55,59],15.1,1.1,44); n('bsn',43,15.15,.4,72); [n('gl',72+[0,2,4,7,9,12,14,16,19,21,24,26,28][i],nt(23.25)+i*.09,.3,56+2*i) for i in range(13)]
run(nt(24.05),22.15,['C','Am','F','G'],76); n('pz',[72,79],nt(31.05),.2,92); n('bsn',[60],nt(31.05)+.25,.15,76); run(22.9,24.75,['C'],56,0,0)
run(24.75,27.3,['F','C'],70); n('st',[48,60,64,67,72],25.9,1.5,64); n('gl',[84,91,96],26.5,.8,60)
[n('cel',m,27.35+i*.3,.8,46) for i,m in enumerate((72,75,78))]; n('pz',[45,51],nt(40.62)+.1,.3,84); n('tr',[57,63],29.2,1.,54); n('pz',[60,64,67,72],nt(41.86),.2,100)
[n('bsn',m,31.2+i*.227,.2,82) for i,m in enumerate((48,47,48,43,48,47,48,43,46))]; 
run(33.2,37.5,['C','Am','F'],74); run(37.5,38.,['C'],50,0,0); n('pz',[45,51],37.95,.2,90); [n('bsn',m,38.3+i*.227,.2,80) for i,m in enumerate((48,47,48,43,48,47,48,43,46))]
run(40.5,43.,['F','C'],70); [n('mar',60+i,43.1+i*.095,.1,60+2*i) for i in range(16)]; n('bsn',43,45.0,.35,92); n('bsn',42,45.45,.5,90)
run(46.1,50.1,['C','Am','F'],72,1,1); [n('gl',m,48.3+i*.08,.4,74) for i,m in enumerate((79,84,88,91))]
mf=mido.MidiFile(ticks_per_beat=1000); tr=mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=1000000,time=0)); p=0
for t,k,c,a,b in sorted(ev,key=lambda e:(e[0],{'pc':0,'cc':1,'off':2,'on':3}[e[1]])):
    q=int(round(t*1000)); d=q-p; p=q; tr.append(mido.Message('program_change',channel=c,program=a,time=d) if k=='pc' else mido.Message('control_change',channel=c,control=a,value=b,time=d) if k=='cc' else mido.Message('note_on',channel=c,note=a,velocity=b if k=='on' else 0,time=d))
mf.save(W+'m.mid'); subprocess.run(['fluidsynth','-ni','-q','-R','0','-C','0','-g','0.5','-r',str(SR),'-O','float','-T','wav','-F',W+'dry.wav',SF,W+'m.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
x,_=sf.read(W+'dry.wav'); x=np.pad(x,((0,max(0,N-len(x))),(0,0)))[:N]
exec(textwrap.dedent(open('v2/defs.txt').read()))
o=nt; P=lambda s,t,g=1,pan=0,w=.25: put(s,t,g,pan,w) if t is not None else None
put(wind(4.9),0,.10); [put(crunch(),.12+i*.383,.34,(-1)**i*.1) for i in range(6)]; put(whoosh(.3),3.25,.12); [P(crunch(),o(5.35+i*.37),.34,.4-.1*i) for i in range(3)]; put(whoosh(.6),6.2,.4)
[P(tock(300+30*(i%3),26),o(8.875+.125*i+.275),.36,-.6+.13*i) for i in range(10)]; [put(ham(),6.7+i*.32,.15,.35) for i in range(4)]
for dt in(0,.12,.28): P(tock(210,18),o(11.125+dt+.275),.45)
[P(tock(340+20*i,30),o(11.525+.08*i+.22),.28,-.3+.1*i) for i in range(7)]; [P(tock(260,20),o(12.375+dt+.23),.4) for dt in(0,.25,.35)]; [P(f(nz(.2),500,'low')*np.exp(-T(.2)*18)*2.2,o(12.375+dt+.23),.4) for dt in(.55,.8,1.05)]
put(wind(2.4,900),9.95,.22); [put(tock(2300+R.uniform(-200,200),130)[:1500],10.25+i*.0835,.11,0,.1) for i in range(23)]
P(clang(),o(19.275),.55,-.4); [P(clang()[:16000]*np.exp(-np.arange(16000)/4000),o(19.45+.13*i+.2),.22,-.4) for i in range(6)]; P(whoosh(.7),o(20.3),.40,-.4); put(fire(11.),o(20.4),.09,-.4); put(tock(1500,60),15.1,.12); [P(tock(1900+15*i,90)[:3000],o(23.25+i*.034),.08,np.sin(i)) for i in range(39)]
[P(tock(280,22),o(25.25+dt+.23),.4,.4) for dt in(0,.35)]; [P(tock(1300+90*i,40),o(25.25+dt+.23),.15,.4) for i,dt in enumerate((.6,.7,.8,.9,1.,1.1))]; P(clang()[:20000]*np.exp(-np.arange(20000)/5000),o(26.38),.18,.3); t=T(.42); P(f(nz(.42),[700,3600],'band')*np.sin(np.pi*t/.42)*(.5+.5*np.sin(2*np.pi*(18+10*t)*t)),o(27.4),.2)
P(pop(420),o(28.5),.35,.3); P(whoosh(.4),o(29.35),.25); [P(pop(520+60*i),o(29.375+q),.16,0) for i,q in enumerate((.35,.47,.59,.7,.8,.9,1.,1.1,1.2))]; P(pop(360),o(31.0),.4,-.3)
def meow(g=1,hi=1): t=T(.62); u=t/.62; f0=hi*(560+330*np.sin(np.pi*u**.7)-120*u); ph=2*np.pi*np.cumsum(f0)/SR; fm=900+1300*np.sin(np.pi*u); return sum(np.sin(h*ph)*np.exp(-((h*f0-fm)/650)**2) for h in range(1,9))*np.sin(np.pi*u)**.6*g
def hoot(p=1.,L=(.16,.42)):   # уху
    o_=[]; 
    for d in L: t=T(d); f0=p*(330+40*np.sin(np.pi*t/d)); ph=2*np.pi*np.cumsum(f0)/SR; o_+=[(np.sin(ph)+.18*np.sin(2*ph)+.05*f(nz(d),[300,900],'band'))*np.sin(np.pi*t/d)**.5,np.zeros(int(.07*SR))]
    return np.concatenate(o_)
def flap(k=5): s=np.zeros(int(.11*SR*k+9000)); [s.__setitem__(slice(int(i*.11*SR),int(i*.11*SR)+4800),s[int(i*.11*SR):int(i*.11*SR)+4800]+f(nz(.1),900,'low')*np.sin(np.pi*T(.1)/.1)**2*2) for i in range(k)]; return s
put(meow(),24.1,.13,-.25,.3); put(wind(1.5),25.9,.10)
[P(knock(),o(q),1.,0,.5) for q in(39.7,40.05,40.4)]; t=T(.4); cr=np.sin(2*np.pi*np.cumsum(420+160*t/.4+60*np.sin(2*np.pi*31*t))/SR); P(np.sign(cr)*.2*np.sin(np.pi*t/.4)+cr*.1,o(41.45),.30,0,.4); P(pop(600),o(41.82),.4)
put(hoot(1.1,(.12,.12,.3)),32.35,.17,0,.4); [put(pop(480+70*i),at('n2',.34+.30*i),.3,-.2) for i in range(4)]; [put(f(nz(.14),700,'low')*np.exp(-T(.14)*26)*2.4,at('n3',.20+.075*i),.3,R.uniform(-.5,.5)) for i in range(20)]; [put(pop(380+20*i),at('n3',.20+.15*i),.10,0) for i in range(10)]
put(flap(5),37.55,.35,-.3); put(tock(200,20),38.05,.3,-.3); put(hoot(1.,(.14,.14,.36)),40.0-.35,.0,0); t=T(.5); put(f(nz(.5),[400,3200],'band')*np.sin(np.pi*t/.5)*(.5+.5*np.sin(2*np.pi*20*t)),41.2,.2); put(hoot(1.05,(.35,)),42.55,.15,-.2,.4)
[put(flap(3),43.05+i*.17,.16,R.uniform(-.8,.8)) for i in range(7)]; [put(hoot(R.uniform(.85,1.35)),43.3+i*.13,.07,R.uniform(-.8,.8),.5) for i in range(9)]; put(hoot(.9,(.3,)),45.65,.12,.3,.5)
put(wind(4.1),46.0,.10); [put(crunch(),46.2+i*.383,.32,-.4+.1*i) for i in range(5)]; put(meow(1,1.1),49.3,.09,.1,.3)
fx+=rv(wt); vo=np.zeros(N)
for i,c in CUE.items(): x_,_=sf.read(W+i+'.wav'); k=int(c*SR); m=min(len(x_),N-k); vo[k:k+m]+=x_[:m]
rms=lambda a:np.sqrt((a**2).mean()); mus=x+rv(x)*.22; e=np.sqrt(sosfilt(butter(1,5,'low',fs=SR,output='sos'),vo**2).clip(0)); duck=1/(1+1.1*np.clip(e/.12,0,1))
V_=vo/rms(vo[np.abs(vo)>.003])*.13; Mx=mus/rms(mus)*.040*duck[:,None]; F=fx*.40; y=V_[:,None]+Mx+F; y[-1200:]*=np.linspace(1,0,1200)[:,None]; y=np.tanh(y*1.3)/1.3; sf.write(W+'raw.wav',y.astype('f'),SR); d=lambda a:round(20*np.log10(rms(a)+1e-9)); print('vo',d(V_[np.abs(vo)>.003]),'mus',[d(Mx[int(a*SR):int((a+2)*SR)]) for a in range(0,50,2)],'\nfx ',[d(F[int(a*SR):int((a+2)*SR)]) for a in range(0,50,2)],'peak',round(float(np.abs(y).max()),2))
subprocess.run(['ffmpeg','-y','-v','error','-i',W+'raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=8','-ar','48000',W+'mix.wav'],check=True)
