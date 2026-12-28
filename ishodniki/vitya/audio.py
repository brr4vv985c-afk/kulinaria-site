import mido,subprocess,json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; D=46.; N=int(D*SR); W='work/'; R=np.random.default_rng(4); SF='/usr/share/sounds/sf3/MuseScore_General.sf3'
CUE=dict(n1=.25,n2=3.7,n3=5.65,n4=8.7,n5=11.4,n6=15.0,n7=19.5,n8=22.35,n9=25.2,n10=28.45,n11=31.0,n12=33.0,n13=37.3)
if __name__=='__main__':
    json.dump(CUE,open(W+'cue.json','w'))
    ev=[]; ch={}
    def inst(n,p,v,pan):
        c=9 if p=='dr' else [i for i in range(16) if i!=9][len([k for k in ch.values() if k!=9])]; ch[n]=c; ev.extend([(0,'pc',c,0 if p=='dr' else p,0),(0,'cc',c,7,v),(0,'cc',c,10,pan)])
    def n(i,m,t,d,v=80):
        for q in(m if isinstance(m,(list,tuple)) else [m]): a=max(.01,t+R.normal(0,.006)); ev.append((a,'on',ch[i],q,int(np.clip(v+R.normal(0,4),1,127)))); ev.append((a+d,'off',ch[i],q,0))
    for a in(('gt',24,104,46),('bs',32,112,64),('pz',45,104,78),('gl',9,88,84),('cl',71,96,54),('st',48,84,64),('tr',44,84,64),('cel',8,100,74),('fl',73,86,50),('dr','dr',92,64),('mar',12,92,40)): inst(*a)
    M=dict(C=(48,[60,64,67]),Am=(45,[60,64,69]),F=(41,[60,65,69]),G=(43,[59,62,67]),Dm=(38,[62,65,69]),E=(40,[59,64,68]))
    # 120 уд/мин, такт = 2 с
    def groove(t,c,v=70,dr=1,mar=0):
        b,q=M[c]; n('bs',b,t,.45,v+20); n('bs',b+7 if b<43 else b-5,t+1,.45,v+12)
        for k in(.5,1.5): n('gt',q,t+k,.22,v)
        for k in(.75,1.75): n('gt',q,t+k,.12,v-22)
        if dr:
            n('dr',36,t,.1,v+4); n('dr',36,t+1,.1,v); n('dr',37,t+.5,.1,v-6); n('dr',37,t+1.5,.1,v-6)
            for k in range(8): n('dr',70,t+k*.25,.05,40+14*(k%2))
            if dr>1: n('dr',54,t+.5,.1,56); n('dr',54,t+1.5,.1,56)
        if mar:
            for k in range(8): n('mar',q[k%3]+12,t+k*.25,.18,v-14+8*(k%2==0))
    # тема (кларнет/флейта), доли по .25 c
    A=[(67,0,2),(72,2,1),(74,3,1),(76,4,3),(72,7,1),(69,8,2),(72,10,1),(74,11,1),(72,12,4)]
    B=[(67,0,2),(72,2,1),(74,3,1),(76,4,2),(79,6,2),(77,8,2),(76,10,1),(74,11,1),(72,12,4)]
    mel=lambda who,t,L,v,o=0: [n(who,m+o,t+b*.25,d*.25*.92,v) for m,b,d in L]
    n('gl',[84,91],.02,.5,60); groove(0,'C',56,0); groove(2,'F',60,0); mel('cl',0,A[:6],62); n('gl',[79,84,88,91][0],3.5,.2,70); [n('gl',m,4.35+i*.09,.3,72) for i,m in enumerate((79,84,88,91))]
    n('gt',M['G'][1],4.0,.3,60); n('bs',43,4.0,.5,80)
    n('st',[45,57,60],5.4,2.7,44); n('pz',[45,52],5.5,.2,60); n('pz',57,6.25,.2,54); n('pz',56,7.0,.2,54); n('pz',55,7.75,.2,56); n('cl',57,7.75,.5,56)
    # стройка: удары на каждую доску
    for t,c in((8.5,'C'),(10.5,'Am'),(12.5,'F')): groove(t,c,72,2,1)
    mel('cl',8.5,B,76); mel('fl',12.5,[(72,0,1),(74,1,1),(77,2,2),(76,4,1),(74,5,1),(72,6,2)],78); [n('gl',m,13.4+i*.08,.4,80) for i,m in enumerate((76,79,84,88,91))]
    # холод
    n('st',[45,57,60],14.6,1.9,50); n('tr',[64,72],15.0,1.8,56); n('tr',[63,71],16.8,2.0,62); [n('cel',m,14.7+i*.42,1.,58) for i,m in enumerate((88,87,84,83,81,80,76,75,72))]; [n('pz',m,16.9+i*.25,.12,50+2*i) for i,m in enumerate((57,60,57,60,57,60,57))]
    # печка
    n('dr',49,19.24,1.5,60); n('bs',41,19.25,.8,96)
    for i in range(6): n('mar',[65,67,69,72,74,77][i],19.45+.13*i+.2,.15,80)
    groove(20.35,'F',66,1); mel('cl',20.35,[(69,0,2),(72,2,2),(74,4,1),(72,5,1)],74)
    # темно -> гирлянда
    n('st',[43,55,59],22.0,1.2,46); n('pz',[43,50],22.0,.2,70); n('pz',47,22.5,.2,58)
    for i in range(13): n('gl',[72,74,76,79,81,84,86,88,91,93,96,98,100][i],22.72+i*.1,.3,58+2*i); 
    n('st',[48,60,64,67,72],24.05,1.1,70); n('gl',[84,88,91,96],24.65,.9,84)
    for t,c in((25.2,'C'),(27.2,'Am'),(29.2,'F')): groove(t,c,74,2,1)
    mel('cl',25.2,B,80); mel('fl',25.2,B,66,12); mel('cl',29.2,[(72,0,2),(74,2,2)],78)
    n('pz',[60,64,67],30.6,.2,70); n('pz',[72,79],31.05,.2,90); n('cl',[79],31.05,.12,80); n('cl',[76],31.25,.12,74); n('cl',[79],31.45,.35,78)
    # дом
    for t,c in((32.6,'C'),(34.6,'F')): groove(t,c,70,2,0); b,q=M[c]; n('st',[b]+q+[m+12 for m in q],t,2.05,74); 
    mel('fl',32.6,B,84,0); mel('cl',32.6,B,70); [n('gl',m,34.8+i*.25,.6,62) for i,m in enumerate((84,88,91,96,91,88))]; n('st',[48,60,64,67],36.6,1.6,56); n('gl',[84,91,96],36.6,1.,60)
    # ночь
    [n('cel',m,37.2+i*.5,1.2,44) for i,m in enumerate((72,76,79,76))]; n('pz',[45,51],40.62,.3,86); n('tr',[57,63],40.65,.55,60)
    n('pz',[60,64,67,72],41.86,.2,100); n('dr',49,41.86,.8,50); [n('cl',m,42.15+i*.16,.14,84) for i,m in enumerate((67,66,65,64))]; n('cl',60,42.85,.4,80)
    groove(43.2,'C',74,2,1); mel('cl',43.2,[(67,0,2),(72,2,1),(74,3,1),(76,4,2),(79,6,1),(76,7,1)],80); n('gl',[84,88,91,96],45.2,.7,84); n('bs',48,45.2,.5,96); n('gt',[60,64,67,72],45.2,.5,84)
    mf=mido.MidiFile(ticks_per_beat=1000); tr=mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=1000000,time=0)); p=0
    for t,k,c,a,b in sorted(ev,key=lambda e:(e[0],{'pc':0,'cc':1,'off':2,'on':3}[e[1]])):
        q=int(round(t*1000)); d=q-p; p=q; tr.append(mido.Message('program_change',channel=c,program=a,time=d) if k=='pc' else mido.Message('control_change',channel=c,control=a,value=b,time=d) if k=='cc' else mido.Message('note_on',channel=c,note=a,velocity=b if k=='on' else 0,time=d))
    mf.save(W+'m.mid'); subprocess.run(['fluidsynth','-ni','-q','-R','0','-C','0','-g','0.5','-r',str(SR),'-O','float','-T','wav','-F',W+'dry.wav',SF,W+'m.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    x,_=sf.read(W+'dry.wav'); x=np.pad(x,((0,max(0,N-len(x))),(0,0)))[:N]
    f=lambda x,a,k: sosfilt(butter(2,a,k,fs=SR,output='sos'),x)
    m=int(1.6*SR); t=np.arange(m)/SR; ir=np.stack([f(R.normal(size=m),5500,'low')*np.exp(-t*4.2)*np.clip((t-.01)/.01,0,1) for _ in(0,1)],1); ir/=np.sqrt((ir**2).sum(0)); rv=lambda x: np.stack([f(fftconvolve(x[:,c],ir[:,c])[:N],180,'high') for c in(0,1)],1)
    mus=x+rv(x)*.28
    fx=np.zeros((N,2)); wt=np.zeros((N,2)); T=lambda d:np.arange(int(d*SR))/SR; nz=lambda d:R.normal(size=int(d*SR))
    def put(s,t,g=1,pan=0,w=.25):
        i=int(t*SR); s=np.stack([s*np.cos((pan+1)*pi4),s*np.sin((pan+1)*pi4)],1); k=min(len(s),N-i); fx[i:i+k]+=s[:k]*g; wt[i:i+k]+=s[:k]*g*w
    pi4=np.pi/4
    def crunch(): t=T(.22); return f(nz(.22),[900,5200],'band')*np.exp(-t*20)*np.clip(t/.012,0,1)*(R.random(len(t))>.35)*1.3+f(nz(.22),220,'low')*np.exp(-t*26)*1.5
    def tock(a=420,d=30): t=T(.25); return (np.sin(2*np.pi*a*t)+.5*np.sin(2*np.pi*a*2.7*t)*np.exp(-t*30))*np.exp(-t*d)+f(nz(.25),[300,3000],'band')*np.exp(-t*70)*.8+.8*np.sin(2*np.pi*95*t)*np.exp(-t*28)
    def ham(): t=T(.2); return sum(np.sin(2*np.pi*q*t)*np.exp(-t*k) for q,k in((1850,38),(2930,52),(4100,70)))*.4+tock(520,45)[:len(t)]*.7
    def pop(a=500): t=T(.14); return np.sin(2*np.pi*np.cumsum(a*(1+2.2*np.exp(-t*50)*0+t*9))/SR)*np.exp(-t*30)*np.clip(t/.003,0,1)
    def clang(): t=T(.9); return sum(np.sin(2*np.pi*q*t+q)*np.exp(-t*k) for q,k in((310,6),(742,8),(1215,11),(2040,16)))*.35+.9*np.sin(2*np.pi*70*t)*np.exp(-t*14)
    def whoosh(d=.5): t=T(d); return f(nz(d),[300,2600],'band')*np.sin(np.pi*t/d)**2
    def wind(d,c=600): t=T(d); return f(f(nz(d),[150,c*2],'band'),c,'low')*(.6+.4*np.sin(t*1.1)+.25*np.sin(t*2.7))*np.clip(t/.4,0,1)*np.clip((d-t)/.4,0,1)
    def fire(d): t=T(d); s=f(nz(d),500,'low')*.25; [s.__setitem__(slice(i,i+900),s[i:i+900]+R.normal(size=900)*np.exp(-np.arange(900)/120)*R.uniform(.2,1.)) for i in R.integers(0,len(s)-1000,int(d*13))]; return s*np.clip(t/.3,0,1)*np.clip((d-t)/.3,0,1)
    def knock(): t=T(.35); return np.sin(2*np.pi*165*t)*np.exp(-t*24)*1.4+np.sin(2*np.pi*410*t)*np.exp(-t*34)*.6+f(nz(.35),[200,1800],'band')*np.exp(-t*60)
    put(wind(5.4),0,.10); put(wind(2.3,900),34.75,.09); [put(crunch(),.12+i*.383,.34,(-1)**i*.1) for i in range(6)]; [put(crunch(),5.35+i*.37,.34,.4-.1*i) for i in range(3)]; put(whoosh(.6),4.35-.3,.08)
    put(whoosh(.7),8.25,.35,0); [put(tock(300+30*(i%3),26),8.875+.125*i+.275,.34,-.6+.13*i) for i in range(10)]; [put(ham(),q,.13,.35) for q in np.arange(9.25,10.3,.5)]
    for dt in(0,.12,.28): put(tock(210,18),11.125+dt+.275,.45)
    [put(tock(340+20*i,30),11.525+.08*i+.22,.28,-.3+.1*i) for i in range(7)]; put(pop(400),12.13,.3); [put(tock(260,20),12.375+dt+.23,.4) for dt in(0,.25,.35)]; [put(f(nz(.2),500,'low')*np.exp(-T(.2)*18)*2.2,12.375+dt+.23,.4) for dt in(.55,.8,1.05)]; [put(ham(),q,.12,.35) for q in(11.25,11.75,12.25,12.75)]
    put(wind(4.2,900),14.6,.20); [put(tock(2300+R.uniform(-200,200),130)[:1500],15.3+i*.0835,.10,R.uniform(-.1,.1),.1) for i in range(40)]
    put(clang(),19.275,.55,-.4); [put(clang()[:16000]*np.exp(-np.arange(16000)/4000),19.45+.13*i+.2,.22,-.4) for i in range(6)]; [put(tock(240,24),20.35+.23+.05*i,.2,-.6) for i in range(3)]; put(whoosh(.7),20.3,.40,-.4); put(fire(16.3),20.5,.10,-.45); put(fire(3.5),37.0,.05,-.45)
    put(tock(1500,60),22.0,.12); [put(tock(1900+15*i,90)[:3000],23.25+i*.034,.07,np.sin(i)) for i in range(39)]
    [put(tock(280,22),25.25+dt+.23,.4,.4) for dt in(0,.35)]; [put(tock(1300+90*i,40),25.25+dt+.23,.15,.4) for i,dt in enumerate((.6,.7,.8,.9,1.,1.1))]; put(clang()[:20000]*np.exp(-np.arange(20000)/5000),26.38,.18,.3); t=T(.42); put(f(nz(.42),[700,3600],'band')*np.sin(np.pi*t/.42)*(.5+.5*np.sin(2*np.pi*(18+10*t)*t)),27.4,.16)
    put(pop(420),28.5,.35,.3); put(whoosh(.4),29.35,.25); put(f(nz(.25),350,'low')*np.exp(-T(.25)*14)*3,29.75,.4); [put(pop(520+60*i),29.375+q,.16,R.uniform(-.7,.7)) for i,q in enumerate((.35,.47,.59,.7,.8,.9,1.,1.1,1.2))]; put(pop(360),31.0,.4,-.3)
    # мяу и мурчание
    t=T(.62); u=t/.62; f0=560+330*np.sin(np.pi*u**.7)-120*u; ph=2*np.pi*np.cumsum(f0)/SR; fm=900+1300*np.sin(np.pi*u); s=sum(np.sin(h*ph)*np.exp(-((h*f0-fm)/650)**2) for h in range(1,9)); put(s*np.sin(np.pi*u)**.6,31.42,.13,-.25,.3)
    t=T(4.8); put(f(nz(4.8),[60,420],'band')*(.35+.65*np.clip(np.sin(2*np.pi*24*t),0,1))*(.55+.45*np.sin(2*np.pi*.75*t))*np.clip(t/.3,0,1)*np.clip((4.8-t)/.4,0,1),32.0,.10,-.3,.05); t=T(2.5); put(f(nz(2.5),[60,420],'band')*(.35+.65*np.clip(np.sin(2*np.pi*24*t),0,1))*np.clip((2.5-t)/.2,0,1),37.0,.10,-.3,.05)
    [put(knock(),q,.95,0,.5) for q in(39.7,40.05,40.4)]; put(f(nz(.9),[2500,9000],'band')*np.exp(-T(.9)*3),39.8,.05); t=T(.4); cr=np.sin(2*np.pi*np.cumsum(420+160*t/.4+60*np.sin(2*np.pi*31*t))/SR); put(np.sign(cr)*.2*np.sin(np.pi*t/.4)+cr*.1,41.45,.30,0,.4); put(pop(600),41.82,.4); put(whoosh(.3),41.78,.2)
    fx+=rv(wt); vo=np.zeros(N)
    for i,c in CUE.items(): x,_=sf.read(W+i+'.wav'); k=int(c*SR); vo[k:k+len(x)]+=x
    e=np.sqrt(sosfilt(butter(1,5,'low',fs=SR,output='sos'),vo**2).clip(0)); duck=1/(1+7.5*np.clip(e/.12,0,1)*.32); rms=lambda a:np.sqrt((a**2).mean())
    V=vo/rms(vo[np.abs(vo)>.003])*.13; Mx=mus/rms(mus)*.060*duck[:,None]; F=fx*.42; y=V[:,None]*1.+Mx+F; y*=np.clip((D-np.arange(N)/SR)/.5,0,1)[:,None]; y=np.tanh(y*1.3)/1.3; sf.write(W+'raw.wav',y.astype('f'),SR)
    d=lambda a:round(20*np.log10(rms(a)+1e-9)); print('vo',d(V[np.abs(vo)>.003]),'mus',[d(Mx[int(a*SR):int((a+2)*SR)]) for a in range(0,46,2)],'\nfx ',[d(F[int(a*SR):int((a+2)*SR)]) for a in range(0,46,2)],'peak',round(float(np.abs(y).max()),2))
    subprocess.run(['ffmpeg','-y','-v','error','-i',W+'raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar','48000',W+'mix.wav'],check=True)
