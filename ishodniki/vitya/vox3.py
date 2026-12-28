import sys; sys.argv=['x','no']; exec(open('src/voxb.py').read())
SID=7
L=[('a1', 1.08, 'Витя устал платить за квартиру и находит в лесу огромную ёлку.'), ('a2', 1.05, 'Теперь он живёт здесь.'), ('a3', 1.08, 'Но внутри только снег, поэтому Витя стелет пол'), ('a4', 1.08, 'и строит кровать на втором этаже.'), ('a5', 1.05, 'Ночью у него замерзает борода.'), ('a6', 1.08, 'Тогда Витя ставит печку с трубой до самой верхушки.'), ('a7', 1.08, 'Теперь тепло, но темно, и он вешает гирлянду.'), ('a8', 1.08, 'От работы хочется есть, поэтому появляется кухня,'), ('a9', 1.05, 'окно и коврик.'), ('a10', 1.05, 'На запах супа приходит кот. И остаётся.'), ('a11', 1.05, 'Теперь это настоящий дом.'), ('a12', 1.02, 'Но ночью сверху кто-то стучит.'), ('a13', 1.05, 'Оказывается, этажом выше живёт сова, и ей слишком громко.'), ('a14', 1.08, 'Тогда Витя надевает коту мягкие тапочки'), ('a15', 1.08, 'и обклеивает потолок подушками.'), ('a16', 1.05, 'Но сова спускается и говорит, что теперь слишком тихо.'), ('a17', 1.05, 'Витя наливает ей суп. Сова довольна.'), ('a18', 1.0, 'И утром приводит всю семью.'), ('a19', 1.05, 'Поэтому Витя ищет новый дом.'), ('a20', 1.0, 'Кажется, нашёл.')]
T=tts(4);R=asr();V={}
for i,sp,t in L:
    best=None; ref=[w for w in ''.join(c if c.isalpha() or c==' ' else ' ' for c in t.lower().replace('ё','е')).split()]
    for k in range(5):
        x,sr=say(T,t,SID,sp,20); x=np.array(x,'f'); h=hear(R,x,sr).text.replace('ё','е').split(); sc=sum(w in h for w in ref)/len(ref)-.05*abs(len(h)-len(ref))
        if best is None or sc>best[0]: best=(sc,x,h)
        if sc>=1: break
    sc,x,h=best; H=sr//100; e=np.sqrt(np.convolve(x**2,np.ones(H*2)/(H*2),'same')[::H]); a=np.where(e>e.max()*.006)[0]; x=x[max(0,(a[0]-7)*H):(a[-1]+24)*H].copy(); x[-6*H:]*=np.linspace(1,0,6*H); sf.write(O+i+'_raw.wav',x,sr)
    subprocess.run(['ffmpeg','-y','-v','error','-i',O+i+'_raw.wav','-af','highpass=f=70,equalizer=f=180:t=q:w=1:g=1.5,equalizer=f=3500:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=140,loudnorm=I=-17:TP=-2,aresample=48000','-ac','1',O+i+'.wav'],check=True)
    x,sr=sf.read(O+i+'.wav',dtype='float32'); r=hear(R,x,sr); V[i]=dict(text=t,dur=round(len(x)/sr,2),ch=list(r.tokens),ts=[round(q,3) for q in r.timestamps]); print(i,round(sc,2),V[i]['dur'],r.text,flush=True)
json.dump(V,open(O+'vis.json','w'),ensure_ascii=False)
