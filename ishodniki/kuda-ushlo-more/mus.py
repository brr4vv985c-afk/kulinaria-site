import sys,mido,subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; D=49.0; N=int(D*SR); BAR=2.0375; Z=27.2   # такт 0 = океан в небе, такт 8 = глаза (43.5)
SF='/usr/share/sounds/sf3/MuseScore_General.sf3'; V=sys.argv[1]
T=lambda bar,b=0,n=4: Z+BAR*(bar+b/n)
ev=[]; ch={}; PAN={}
def inst(name,prog,vol=100,pan=64,bank=0):
    c=9 if prog=='dr' else [i for i in range(16) if i!=9][len([k for k in ch.values() if k!=9])]; ch[name]=c
    if prog=='dr': ev.append((0,'pc',c,48,0))
    else: ev.append((0,'pc',c,prog,0))
    ev.append((0,'cc',c,7,vol)); ev.append((0,'cc',c,10,pan)); ev.append((0,'cc',c,11,127))
H=np.random.default_rng(3)
def n(i,m,t,d,v=80,hum=.008):
    for q in (m if isinstance(m,(list,tuple)) else [m]):
        a=max(.01,t+H.normal(0,hum)); ev.append((a,'on',ch[i],q,int(np.clip(v+H.normal(0,3),1,127)))); ev.append((a+d,'off',ch[i],q,0))
def sw(i,t0,t1,a,b):   # крещендо
    for k in range(25): ev.append((t0+(t1-t0)*k/24,'cc',ch[i],11,int(a+(b-a)*k/24)))
M=dict(Am=[45,57,60,64],F=[41,57,60,65],C=[48,55,60,64],G=[43,55,59,62],Dm=[38,57,62,65],E=[40,56,59,64],Bd=[47,53,56,62],Em=[40,55,59,64],FM=[41,57,60,64])
if V=='1':   # сказка: вальс, челеста, арфа, пиццикато, большой оркестр
    B=lambda k,b=0: T(k,b,3); b1=BAR/3
    for a in(('cel',8,112,74),('box',10,70,50),('harp',46,105,40),('pz',45,112,56),('str',48,104,60),('vc',42,104,80),('fl',73,92,54),('hn',60,96,44),('cho',52,84,64),('trm',44,84,64),('tim',47,104,64),('dr','dr',80,64)): inst(*a)
    mel=lambda who,k,ns,v: [n(who,m,B(k,b),d*b1*.97,v) for m,b,d in ns]
    n('harp',[45,52,57,60,64,69],.05,2,70,.05); n('cel',76,.25,.6,72)
    th=[(76,0,1),(81,1,1),(83,2,1),(84,3,2),(81,5,1),(79,6,2),(76,8,1),(74,9,1),(76,10,1),(79,11,1),(76,12,2.4)]
    mel('cel',-13,th,84); mel('box',-13,[(m,b,d) for m,b,d in th if b>=3],60)
    for k,c in zip(range(-13,-8),('Am','F','C','G','Am')):
        n('pz',M[c][0],B(k),.5,86); n('pz',M[c][1:],B(k,1),.4,58); n('pz',M[c][1:],B(k,2),.4,54)
        if k>-12: n('str',M[c][1:],B(k),BAR*1.02,44+4*(k+11))
    n('fl',[84],B(-10),b1*2.5,58); n('fl',[88],B(-9),b1*2,56)
    # трещина
    n('dr',49,10.75,1,45); n('tim',40,10.75,1.5,86); sw('trm',10.7,14.5,60,118); n('trm',[53,56,62,71],10.78,2.0,70); n('trm',[52,56,62,74],12.85,1.75,82)
    for i in range(8): n('pz',[45,52] if i%2==0 else [57],14.65+i*.3056,.2,64+i*3)
    sw('trm',14.6,14.7,118,70); n('trm',[57,60],14.7,2.2,50)
    # капля: челеста
    mel('cel',-5,[(84,.2,1),(88,1,1),(91,2,1),(95,3,2),(91,5,1),(88,6,1),(91,7,1),(96,8,1)],76); mel('harp',-5,[(m,i*.5,1.5) for i,m in enumerate([53,60,64,69,72,76, 55,62,67,71,74,79, 48,55,64,67,72,76])],56)
    n('str',[64,69,72],B(-4),BAR,34); n('str',[60,64,67],B(-3),BAR,40)
    for k,c in((-2,'F'),(-1,'G')):
        for i in range(6): n('pz',M[c][[0,2,3,1,2,3][i]]+(12 if i else 0),B(k,i*.5),.25,72+(k+2)*14+i*2)
        n('str',[m+12 for m in M[c][1:]],B(k),BAR*1.02,60+18*(k+2)); n('vc',M[c][0],B(k),BAR,78)
    mel('harp',-1,[(55+x,i*.25,.8) for i,x in enumerate([0,4,7,12,16,19,24,28,31,36,33,36])],70); 
    for i in range(12): n('tim',43,B(-1,i*.25),.15,30+i*7)
    n('dr',[49],B(0)-.0,3,100); n('tim',36,B(0),2,112)
    big=[(79,0,1),(84,1,1),(86,2,1),(88,3,2),(84,5,1),(81,6,2),(84,8,1),(83,9,1),(84,10,1),(86,11,1)]
    for who,o,v in(('str',0,112),('hn',-12,98),('fl',0,84)): mel(who,0,[(m+o,b,d) for m,b,d in big],v)
    for k,c in enumerate(('C','Am','F','G')):
        q=M[c]; n('str',q[1:]+[q[0]],B(k),BAR*1.03,88-6*k); n('cho',[m+12 for m in q[1:]],B(k),BAR*1.05,92-8*k); n('vc',q[0],B(k),BAR,104); n('tim',{'C':36,'Am':45,'F':41,'G':43}[c],B(k),1,96-14*k)
        for i in range(12): n('harp',(q[1:]+[m+12 for m in q[1:]])[[0,1,2,3,4,5,5,4,3,2,1,0][i]]+12,B(k,i*.25),.6,68)
    # скафандры
    mel('vc',4,[(62,0,2),(65,2,1),(64,3,2),(59,5,1),(57,6,3)],92); mel('cel',4,[(81,0,2),(77,2,1),(80,3,2),(83,5,1),(76,6,1),(81,7,1),(83,8,1)],66)
    for k,c,v in((4,'Dm',62),(5,'E',56),(6,'Am',48)): n('str',M[c],B(k),BAR*1.03,v); n('cho',M[c][1:],B(k),BAR,52); n('pz',M[c][0],B(k),.5,66)
    sw('trm',B(7),43.45,40,120); n('trm',[52,58,64,70],B(7),2.0,72)
    n('tim',[28,40],43.5,2.5,120); n('dr',[49,36],43.5,3,86); n('trm',[40,46,52],43.55,2.6,60); n('hn',[40,46],43.5,1.8,92)
    mel('box',9.2,[(76,0,1),(81,1,1),(83,2,1),(82,3,3)],88)
    WET=.42
if V=='2':   # приключение: ритм, струнные стаккато, барабаны
    s=BAR/16
    for a in(('mar',12,106,46),('pz',45,108,80),('str',48,112,60),('vc',42,104,72),('hn',60,106,44),('bas',38,84,64),('tai',116,112,64),('cho',52,84,64),('trm',44,80,64),('tim',47,100,64),('pno',0,96,58),('dr','dr',92,64)): inst(*a)
    pat=[0,2,3,2,1,2,3,2,0,2,3,2,1,3,2,3]
    def ost(k,c,v,who=('mar',),o=12,a=0,b=16):
        for i in range(a,b):
            for w in who: n(w,M[c][1:][pat[i]%3]+(o if pat[i]<3 else o+12),T(k,i,16),s*.9,v+(14 if i%4==0 else 0)-6*(i%2),.004)
    def bass(k,c,v,pt=(0,3,6,8,11,14)):
        r=M[c][0]; r=r-12 if r>40 else r
        for i in pt: n('bas',r,T(k,i,16),s*1.7,v,.003)
    def drum(k,v,p=(0,6,8,14)):
        for i in p: n('tai',{0:38,8:40}.get(i,45),T(k,i,16),.5,v if i in(0,8) else v-22,.004)
    n('tim',33,.03,2,96); n('dr',49,.03,2,62); ost(-14,'Am',62,a=11); 
    P=('Am','Am','F','G','Am')
    for k,c in zip(range(-13,-8),P):
        ost(k,c,66+4*(k+13),('mar','pz') if k>-12 else ('mar',)); bass(k,c,78)
        if k>-12: drum(k,78+3*(k+11))
    hook=[(69,0,3),(72,3,3),(76,6,4),(74,10,2),(72,12,4),(77,16,6),(76,22,2),(72,24,8),(74,32,3),(71,35,3),(74,38,4),(79,42,6)]
    [n('vc',m-12,T(-12,b,16),d*s*.97,92) for m,b,d in hook]
    n('tai',[36,38],10.75,1,120); n('dr',49,10.75,2,80); sw('trm',10.7,14.4,70,120); n('trm',[57,58,64],10.78,3.7,82); n('bas',28,10.78,1.6,90)
    for i in range(8): n('pno',[33,45],10.9+i*.5094*.9+0,.3,70+3*i) if i in(3,4,6,7) else None
    for i in range(16): n('mar',[69,76][i%2],14.6+i*s,.1,46+3*i,.003)
    # капля: пауза, потом тикает и нарастает
    for i in range(4): n('pno',[81,88,84,91][i],T(-5,i*2+.5,8)+.0,1.2,62)
    sw('str',17.,27.1,46,127)
    for k,c in((-4,'F'),(-3,'C'),(-2,'F'),(-1,'G')):
        ost(k,c,58+10*(k+4),('mar','pz') if k>-3 else ('mar',)); n('str',M[c][1:],T(k),BAR*1.02,86)
        if k>-3: bass(k,c,84,range(0,16,2)); drum(k,84+8*(k+2),(0,3,6,8,11,14) if k==-2 else range(0,16,2))
    for i in range(16): n('dr',38,T(-1,i,16),.1,24+6*i,.002)
    n('dr',[49,36],T(0),3,118); n('tai',[36,40],T(0),1,124); n('tim',33,T(0),2,118)
    HK=[(76,0,6),(81,6,6),(83,12,4),(84,16,10),(83,26,3),(81,29,3),(79,32,6),(84,38,6),(83,44,4),(79,48,8),(74,56,8)]
    for who,o,v in(('str',0,116),('hn',-12,112)): [n(who,m+o,T(0,b,16),d*s*.98,v) for m,b,d in HK]
    for k,c in enumerate(('Am','F','C','G')):
        ost(k,c,92-4*k,('mar','pz')); n('cho',[m+12 for m in M[c][1:]],T(k),BAR*1.04,96); n('str',M[c],T(k),BAR*1.02,92); bass(k,c,100,(0,6,8,14)); drum(k,112-5*k,(0,6,8,11,14)); n('dr',49,T(k),2,84) if k in(0,2) else None
    for k,c,v in((4,'F',66),(5,'E',60),(6,'Am',56)):
        ost(k,c,v); bass(k,c,72,(0,8)); drum(k,70,(0,)); n('str',M[c],T(k),BAR*1.02,56); n('vc',{4:60,5:59,6:57}[k],T(k),BAR,84)
    sw('trm',T(7),43.45,30,125); n('trm',[52,58,64,70],T(7),2.0,84)
    for i in range(8,16): n('tai',38,T(7,i,16),.1,30+9*(i-8),.002)
    n('tai',[36,38,40],43.5,1.5,127); n('tim',28,43.5,2.5,122); n('dr',[49,36],43.5,3,105); n('hn',[40,46,52],43.5,1.7,112); n('bas',28,43.5,2.2,104)
    for i in range(16): n('mar',M['Am'][1:][pat[i]%3]+12,45.9+i*s,s*.9,62-2*i,.004)
    n('pno',[33,45,82],45.9+16*s,1.2,84); WET=.24
if V=='3':   # тихая: рояль, виолончель, орган и хор
    for a in(('pno',0,116,58),('vc',42,112,72),('str',48,92,60),('org',19,76,64),('cho',52,86,64),('va',41,84,46),('tim',47,86,64)): inst(*a)
    e=BAR/8
    def arp(k,c,v,o=12,a=0,b=8):
        q=[M[c][0]+(12 if M[c][0]<45 else 0)]+[m+o for m in M[c][1:]]; n('pno',M[c][0]-(12 if M[c][0]>42 else 0),T(k),BAR,v-4)
        for i in range(a,b): n('pno',q[[0,1,2,3,2,1,3,2][i]],T(k,i,8),e*3,v-10+(8 if i==3 else 0),.012)
    n('pno',[33,45,76],.05,3,66)
    for k,c,v in((-13,'Am',62),(-12,'FM',64),(-11,'C',66),(-10,'G',68),(-9,'Am',64)): arp(k,c,v)
    ln=[(76,0,3),(74,3,1),(72,4,4),(74,8,3),(79,11,1),(76,12,4)]
    [n('vc',m-12,T(-12,b*2,8),d*e*2*.98,88) for m,b,d in ln ]; [n('pno',m+12-12,T(-13,b*2,8),1.6,74) for m,b,d in ln[:1]]
    for k,c in((-12,'FM'),(-11,'C'),(-10,'G')): n('str',M[c][1:],T(k),BAR*1.04,46)
    n('pno',[28,40],10.75,3,92); n('pno',[82,83],10.8,2.5,58); sw('va',10.8,14.4,40,110); n('va',[64,65],10.8,3.7,64); n('vc',40,10.8,3.7,74)
    for i in range(5): n('pno',[57],14.65+i*.45,.4,46+3*i)
    [n('pno',m,T(-5,b,8),2.2,v) for m,b,v in((84,.3,64),(88,2,60),(91,4,64),(95,6,62),(96,8,70),(91,11,58),(88,14,58),(86,16,64),(84,20,60),(79,22,56))]
    sw('str',18,27,40,120); sw('org',22,27,30,120)
    for k,c,v in((-4,'FM',50),(-3,'C',54),(-2,'FM',72),(-1,'G',82)): n('str',M[c][1:],T(k),BAR*1.04,v); (arp(k,c,v+4) if k>=-2 else None)
    for k,c in((-2,'FM'),(-1,'G')): n('org',[M[c][0]]+M[c][1:],T(k),BAR*1.02,70); n('vc',M[c][0]+12,T(k),BAR,90)
    n('tim',36,T(0),2.5,96); n('pno',[24,36,48],T(0),4,108)
    L=[(79,0,3),(84,3,1),(83,4,3),(79,7,1),(81,8,3),(84,11,1),(83,12,2),(86,14,2)]
    [n('str',m,T(0,b*2,8),d*e*2*.98,112) for m,b,d in L]; [n('vc',m-12,T(0,b*2,8),d*e*2*.98,108) for m,b,d in L]
    for k,c in enumerate(('C','Em','F','G')):
        n('org',[M[c][0]-12]+M[c]+[m+12 for m in M[c][1:]],T(k),BAR*1.03,92); n('cho',[m+12 for m in M[c][1:]],T(k),BAR*1.05,96); n('str',M[c],T(k),BAR*1.03,84); arp(k,c,86)
    sw('org',T(4)-.3,T(4)+.5,120,60)
    for k,c,v in((4,'Dm',62),(5,'E',58),(6,'Am',54)): arp(k,c,v); n('str',M[c][1:],T(k),BAR*1.04,50); n('org',M[c][:2],T(k),BAR*1.03,46)
    [n('vc',m,T(4,b*2,8),d*e*2*.98,92) for m,b,d in((65,0,3),(64,3,1),(62,4,2),(59,6,2),(57,8,4))]
    sw('va',T(7),43.4,30,115); n('va',[64,65],T(7),2.,80); n('pno',28,43.5,4,118); n('pno',[34,40],43.5,3,92); n('tim',28,43.5,2.5,108); n('org',[28,34],43.5,2.2,86)
    [n('pno',m,46.0+i*.55,2.2,64) for i,m in enumerate((76,74,72,71))]; WET=.38
mf=mido.MidiFile(ticks_per_beat=1000); tr=mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=1000000,time=0)); p=0
for t,k,c,a,b in sorted(ev,key=lambda e:(e[0],{'pc':0,'cc':1,'off':2,'on':3}[e[1]])):
    q=int(round(t*1000)); d=q-p; p=q
    tr.append(mido.Message('program_change',channel=c,program=a,time=d) if k=='pc' else mido.Message('control_change',channel=c,control=a,value=b,time=d) if k=='cc' else mido.Message('note_on',channel=c,note=a,velocity=b,time=d) if k=='on' else mido.Message('note_off',channel=c,note=a,velocity=0,time=d))
mf.save(f'work/m{V}.mid')
subprocess.run(['fluidsynth','-ni','-q','-R','0','-C','0','-g','0.5','-r',str(SR),'-O','float','-T','wav','-F',f'work/m{V}_dry.wav',SF,f'work/m{V}.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
x,_=sf.read(f'work/m{V}_dry.wav'); x=np.pad(x,((0,max(0,N-len(x))),(0,0)))[:N]
f=lambda x,a,k: sosfilt(butter(2,a,k,fs=SR,output='sos'),x)
m=int(2.8*SR); t=np.arange(m)/SR; ir=np.stack([(f(H.normal(size=m),6000,'low')*np.exp(-t*2.6)+f(H.normal(size=m),1400,'low')*np.exp(-t*1.7)*.6)*np.clip((t-.018)/.02,0,1) for _ in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([f(fftconvolve(x[:,c],ir[:,c])[:N],160,'high') for c in(0,1)],1); y=x+wet*WET*1.3
src=open('src/snd.py').read().split('# --- музыка')[0].replace("put(fx,braam(4.8,28),43.5,.42,0,.7);","").replace('put(fx,whale(3.8,120,205),27.6,.20','put(fx,whale(3.8,120,205),27.6,.09').replace('put(fx,whale(3.,170,290),30.9,.13','put(fx,whale(3.,170,290),30.9,.05').replace('34.3,.16','34.3,.06')
g={}; exec(src,g); fx=g['fx']; rv=g['rv']; w=np.stack([f(fftconvolve(rv[:,c],ir[:,c])[:N],150,'high') for c in(0,1)],1); fx=fx+w*.4
rms=lambda a: np.sqrt((a**2).mean()); y*= .115/rms(y); fx*=.055/rms(fx); z=y+fx; z*=np.clip((D-np.arange(N)/SR)/.8,0,1)[:,None]; pk=np.abs(z).max(); z=np.tanh(z*1.15)/1.15
sf.write(f'work/v{V}_raw.wav',z.astype('f'),SR); db=lambda a: round(20*np.log10(rms(a)+1e-9))
print(V,'peak',round(pk,2),'mus',[db(y[int(a*SR):int((a+2)*SR)]) for a in range(0,48,2)],'fx',[db(fx[int(a*SR):int((a+2)*SR)]) for a in range(0,48,2)])
subprocess.run(['ffmpeg','-y','-v','error','-i',f'work/v{V}_raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000',f'work/mix{V}.wav'],check=True)
