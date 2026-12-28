import sys,json,subprocess; sys.path.insert(0,'/tmp/claude-0/s/358537208412/scratchpad/d3/src')
from tts import *; import numpy as np,soundfile as sf
O=S+'b6/work/'
def f0(x,sr):
    r=[]
    for a in range(0,len(x)-2048,1024):
        s=x[a:a+2048]*np.hanning(2048)
        if (s**2).mean()<1e-4: continue
        c=np.correlate(s,s,'full')[2047:]; lo,hi=int(sr/320),int(sr/65); k=lo+c[lo:hi].argmax()
        if c[k]>.45*c[0]: r.append(sr/k)
    return (round(float(np.median(r))),round(float(np.std(r)))) if r else None
if sys.argv[1]=='test':
    T=tts(4);R=asr()
    for sid in range(10):
        x,sr=say(T,'Это Витя. Он нашёл самую большую ёлку в лесу. И решил в ней жить.',sid,1.0,12); x=np.array(x,'f'); print(sid,f0(x,sr),round(len(x)/sr,2),hear(R,x,sr).text,flush=True)
