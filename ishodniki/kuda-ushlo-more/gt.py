import sys; sys.path.insert(0,'src'); import grade as g, time, cv2, numpy as np
T=time.time(); o=[]
for s,u in (('s01',.0),('s01',3.0),('s01',3.5),('s10',4.),('s10',4.5)):
    a,_=g.SH[s]; g.at.__defaults__; k=round((a+u/12)*24); o.append(cv2.resize(g.frame(k),(540,960),interpolation=cv2.INTER_AREA)); print(s,u,round(time.time()-T,1))
g.Image.fromarray(np.hstack(o)).save('work/gt.png')
