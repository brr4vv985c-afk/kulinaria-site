from world import *; from fk import _M
from PIL import Image,ImageDraw
FPSR=12
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def K(t,*ks,d=.4):
    v=ks[0][1]
    for (tt,vv) in ks[1:]:
        k=ease((t-tt)/d); v=tuple(a+(b-a)*k for a,b in zip(v,vv)) if isinstance(v,tuple) else v+(vv-v)*k
    return v
def bl(t,*ts): return max([0]+[1-abs((t-q)/.13) for q in ts if abs(t-q)<.13])
def crackimg():
    p=B5+'work/crack.png'; R_=random.Random(11); n=1024; m=Image.new('RGB',(n,n)); d=ImageDraw.Draw(m); segs=[]
    def go(x,y,a,L,w,k):
        for _ in range(int(L/16)):
            a+=R_.gauss(0,.22); X,Y=x+16*math.cos(a),y+16*math.sin(a); k+=16/560; segs.append((k,x,y,X,Y,w)); x,y=X,Y
            if R_.random()<.14 and w>1.5: go(x,y,a+R_.choice((-1,1))*R_.uniform(.5,1.1),L*.42,w*.6,k)
            w=max(1.,w*.97)
    cx,cy=(.5+.13/.6)*n,(.5+.075/.6)*n
    for i in range(6): go(cx,cy,i*1.05+R_.gauss(0,.2),R_.choice((210,330,430)),3.6,0)
    for k,x,y,X,Y,w in segs: d.line([(x,y),(X,Y)],fill=(255,int(min(.98,k)*255),0),width=max(2,int(w)))
    m.save(p); return p
def setcrack(D):
    im=bpy.data.images.load(crackimg(),check_existing=True); im.colorspace_settings.name='Non-Color'; D.crki.image=im; D.crki.interpolation='Closest'
def strip(D,glow=False):
    """мёртвый скафандр: стекла нет, внутри сухо и темно"""
    for o in(D.glass,D.surf,D.inl,D.inl2): bpy.data.objects.remove(o)
    im=D.im; setin(im,'Emission Strength',0.); nt=im.node_tree; 
    for l in list(nt.links):
        if l.to_socket.name in('Emission Color',): nt.links.remove(l)
    setin(im,'Base Color',(.012,.016,.018,1)); return D
def camera(lens,fst): 
    c=cam((0,-1,0),(0,0,0),lens,(0,0,0),fst); return c
def aim(c,loc,tgt,focus=None,t=0,sh=.004,roll=0):
    loc=V(loc)+V((math.sin(t*1.9+1)+.5*math.sin(t*4.3),0,math.sin(t*2.3)+.5*math.sin(t*5.1)))*sh; tg=V(tgt); c.location=loc; q=(tg-loc).to_track_quat('-Z','Y'); c.rotation_euler=q.to_euler()
    if roll: c.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
    if focus is not None: c.data.dof.focus_distance=max(.03,(q.to_matrix().inverted()@(V(focus)-loc)).z*-1)
def walk(D,G,t,x0,y0,rz,v=.55,T=1.5,**k):
    """шаги по земле; rz — поворот корпуса, идёт в сторону своего лица"""
    f=V((math.sin(rz),-math.cos(rz),0)); r=V((math.cos(rz),math.sin(rz),0)); p=V((x0,y0,0))+f*v*t; bz=float(G.base(p.x,p.y)); feet=[];rot=[]
    for i,off in enumerate((0,.5)):
        ph=(t/T+off)%1; A=v*.62*T/2
        if ph<.62: y=-A+2*A*ph/.62; z=0; rx=-.12*max(0,1-ph/.08) if ph<.08 else .0; rx+=.35*max(0,(ph-.52)/.10)
        else: q=(ph-.62)/.38; y=A-2*A*ease(q); z=.13*math.sin(pi*q); rx=.35*(1-q)-.12*q
        sg=-1 if i==0 else 1; w=p+f*(-y)+r*sg*.125; gz=float(G.h(w.x,w.y))-bz; feet.append((0,y,z+gz+.012)); rot.append((rx,0))
    s=math.sin(2*pi*t/T); c2=math.cos(4*pi*t/T); D.root.rotation_euler.z=rz; hb=k.pop('hands',None) or ((-.37,-.05+.13*s,.52),(.37,-.05-.13*s,.52)); hd=k.pop('head',(0,0,0)); D.pose(loc=(p.x,p.y,bz),bob=-.015+.018*c2,lean=(.030*s,-.05),yaw=.05*s,feet=feet,footrot=rot,hands=hb,head=(hd[0]+.03*c2,hd[1]-.03*s,hd[2]-.03*s),**k); return p,s
def drop(r,parent=None):
    m,n,I=new('dropm'); setin(m,'Base Color',(.80,.97,1,1)); setin(m,'Transmission Weight',1.); setin(m,'Roughness',.0); setin(m,'IOR',1.33); setin(m,'Emission Color',(.12,.75,.95,1)); setin(m,'Emission Strength',.10); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=24,radius=1); me=bpy.data.meshes.new('dr'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new('dr',me); o.scale=(r,)*3; return link(o,parent,m)
def fill(loc,tgt,e,col,size=1.): return light('AREA',loc,e,col,size,tgt)
SHOTS={}
def shot(n,t0,t1,**meta):
    def f(fn): SHOTS[n]=(t0,t1,fn,meta); return fn
    return f
# sun: направление на солнце для пост-обработки кладётся в meta через возвращаемое S
@shot('s01',0,3.4,haze=.35)
def _():
    S=sky(9,205,.10,.6,seed=1); G=Ground(8); ground(G); scatter(G,90,4,60,.08,1.1,2,lambda x,y:abs(x)<1.5 and -8<y<3,coral_=6,stars=5); ship((9,58,-1.6),(.03,-.22,-.5),1.); D=Diver((0,0,float(G.base(0,0))),rz=0); c=camera(50,3.2); fill((-1.4,-2.2,1.9),(0,0,1.2),18,'#ffdcb0',1.); z0=float(G.base(0,0))
    def P(t):
        u=ease(t/3.3)*.75+t/3.4*.25; D.swim(t,look=(K(t,(0,-.1),(.9,.35),(1.9,-.30),(2.7,.0)),K(t,(0,.0),(1.9,-.10))),yaw=K(t,(0,.55),(1.5,.15),(2.3,-.35),d=.8),blink=bl(t,.75,1.75,2.75),lid=.10,mouth=.25+.25*math.sin(t*5),pos=(K(t,(0,.02),(1.5,-.03),d=1.),0,0)); D.water(.215,t,.03*math.sin(t*2.4)); D.pct(100); D.pose(loc=(0,0,z0),head=(0,0,K(t,(0,.0),(2.0,-.18),d=.9)),feet=((0,-.04,0),(0,.05,0)))
        aim(c,(.12+.35*u,-1.25-2.5*u,1.27+.05*u+z0),(0,0,1.25-.10*u+z0),(0,-.32,1.25+z0),t)
    return P,S
@shot('s02',3.4,6.8,haze=1.)
def _():
    S=sky(6,18,.10,.75,seed=3); G=Ground(3); ground(G); scatter(G,170,3,80,.08,1.5,3,lambda x,y:abs(x)<1.4 and y<14,coral_=12,stars=10); ship((-8,44,-1.6),(.03,.26,.62),1.12); ribs((4.0,15,float(G.base(4.0,15))-.2),-.45,1.25); D=Diver(rz=pi,fish=False); c=camera(26,5.6); fill((-3,-2,3),(0,3,1),45,'#a9c4ff',2.)
    def P(t):
        u=(t-3.4)/3.4; p,s=walk(D,G,t,0.,2.-.55*3.4,pi); D.water(.2,t); aim(c,(1.0-.35*u,-2.4+.5*u,.55+1.15*ease(u)),(-.5,20,4.9+.4*u),(0,5,1),t,.006)
    return P,S
@shot('s03',6.8,8.7,haze=.5)
def _():
    S=sky(8,60,.10,.5,seed=4); G=Ground(12,dune=.6); ground(G,near=3.2); scatter(G,60,2.5,40,.06,.8,8,lambda x,y:abs(x)<1.0,coral_=4); star((-.30,-.35,float(G.h(-.30,-.35))+.004),.15,.4); star((.42,.55,float(G.h(.42,.55))+.004),.12,1.4,'#c98a3a'); D=Diver(fish=False); c=camera(42,2.); fill((-1.2,-1.2,1.),(0,0,.2),9,'#ffe0b8',.8)
    def P(t): p,s=walk(D,G,t-6.8,.05,.62,0,v=.62,T=1.5); D.water(.2,t); u=(t-6.8)/1.9; aim(c,(.42,-1.55-.12*u,.27),(.03,.1,.21),(.02,p.y-.1,.1),t,.003)
    return P,S
@shot('s04',8.7,11.9,haze=.55)
def _():
    S=sky(9,150,.10,.6,seed=5); G=Ground(15); ground(G); scatter(G,140,3,70,.08,1.3,5,lambda x,y:abs(x)<1.5 and y>-9 and y<6,coral_=10,stars=5); ribs((-7,13,float(G.base(-7,13))-.2),.4,1.3); D=Diver(); setcrack(D); c=camera(56,3.2); fill((-1.6,-4.5,2.0),(0,-1,1.2),32,'#ffdcb0',1.2)
    def P(t):
        q=t-8.7; w=min(q,2.05)+.0; p,s=walk(D,G,w,0,1.2,0,v=.55); k=q>2.05; D.crack(.10*ease((q-2.05)/.06)); D.swim(t,look=(K(q,(0,-.35),(1.0,.35),(2.12,-.55),d=.25),K(q,(0,.05),(2.12,-.45),d=.2)),yaw=K(q,(0,-.45),(.95,.40),(2.12,-.10),d=.5),blink=bl(q,.95,2.12),lid=K(q,(0,.12),(2.12,.0),d=.12),mouth=K(q,(0,.2),(2.15,.9),d=.12)+(.12*math.sin(t*5) if not k else 0),sad=K(q,(0,0),(2.2,.6))); D.water(.215,t,.10*s*(1 if not k else math.exp(-(q-2.05)*1.4))); D.pct(100)
        aim(c,(.25-.1*q/3.2,p.y-2.55+.30*ease((q-2.0)/1.0),1.18),(0,p.y,1.14),(0,p.y-.33,1.2),t,.007)
    return P,S
@shot('s05',11.9,14.6,haze=.3)
def _():
    S=sky(9,150,.10,.6,seed=5); G=Ground(15); ground(G); D=Diver((0,0,float(G.base(0,0)))); setcrack(D); z0=float(G.base(0,0)); c=camera(62,2.2); fill((-1.2,-1.8,2.0),(0,0,1.2),13,'#ffe2be',.8); dr=drop(.012,D.head)
    def P(t):
        q=t-11.9; D.crack(K(q,(0,.10),(.35,.34),(1.05,.62),(1.75,.97),d=.16)); D.swim(t,look=(-.42+.0*q,-.42),yaw=-.12,pitch=.10,blink=bl(q,1.45),lid=.0,mouth=K(q,(0,.5),(1.05,1.),(1.9,.4),d=.15),sad=.9,pos=(K(q,(0,-.03),(.35,-.05),(1.75,-.07),d=.15),K(q,(0,-.03),(1.05,.0)),0)); D.water(.215-.010*q,t); D.pct(97); D.pose(loc=(0,0,z0))
        g=max(0,q-.5); z=-.075-.06*min(1,g/.9)**1.5-.12*max(0,min(1,(g-.9)/.7))**2; r=math.hypot(.13,z); dy=-.216-.055*max(0,1-(r/.284)**2)-.013-.045*max(0,min(1,(-z-.17)/.05)); dr.location=(.13,dy,z); e=.004+.009*ease(g/.7); dr.scale=(e,e,e*(1+.35*ease((g-.8)/.5)))
        aim(c,(.36-.03*q,-1.12+.03*q,1.17+z0),(.055,-.2,1.19+z0),(.12,-.26,1.16+z0),t,.0025)
    return P,S
@shot('s06',14.6,16.7,haze=.3)
def _():
    S=sky(9,205,.10,.6,seed=1); G=Ground(8); ground(G); z0=float(G.base(0,0)); D=Diver((0,0,z0)); c=camera(70,3.5); fill((-.9,-1.6,1.5),(0,-.2,.8),6,'#ffe2be',.5); dr=drop(.012,D.body)
    def P(t):
        q=t-14.6; D.swim(t); D.water(.19,t); D.pose(loc=(0,0,z0)); D.pct(K(q,(0,100),(.35,95),(.8,90),(1.25,86),d=.22)+.5*math.sin(t*40)*math.exp(-((q*2.2)%1)*4)); z=.93-.32*max(0,q-.55)**1.8; dr.location=(.045+.004*math.sin(q*6),-.335 if z<.86 else -.30-.04*(z<.9),z); dr.scale=(.0095,.0095,.0135); aim(c,(.10-.04*q,-.98+.06*q,.80+z0),(.0,-.27,.795+z0),(0,-.285,.795+z0),t,.002)
    return P,S
def groundshot(seed,az,el=8): S=sky(el,az,.10,.5,seed=6); G=Ground(seed,dune=.5); return S,G
@shot('s07',16.7,19.9,haze=.35)
def _():
    S,G=groundshot(12,48); ground(G,near=2.2); scatter(G,50,1.6,40,.05,.7,8,lambda x,y:abs(x)<.7 and y<2,coral_=5); star((-.22,.42,float(G.h(-.22,.42))+.003),.13,.4); c=camera(48,1.6); dr=drop(.02); fill((-.7,-.8,.7),(0,0,0),2.5,'#d8ecff',.4); sp=[drop(.003) for _ in range(7)]; z0=float(G.h(0,0))
    def P(t):
        q=t-16.7; fall=.42
        if q<fall: z=.55*(1-(q/fall)**2); x=y=0; sc=(.017,.017,.024)
        else:
            a=q-fall; w=math.exp(-a*3.2)*math.cos(a*17); y=.62*max(0,a-1.15)**1.9*.42; x=.02*math.sin(y*9); z=.019; sc=(.026*(1+.35*w),.026*(1+.35*w),.019*(1-.45*w))
        gz=max(float(G.h(x+i,y+j)) for i in(-.012,0,.012) for j in(-.012,0,.012)); dr.location=(x,y,(gz if q>=fall else z0)+z*.92); dr.scale=sc
        for i,o in enumerate(sp):
            a=q-fall; an=i*.9; v=.32+.05*(i%3); b=max(0,a); o.hide_render=not(0<a<.42); o.location=(v*b*math.cos(an),v*b*math.sin(an),z0+.02+.9*b-2.6*b*b)
        aim(c,(.10,-.60+.45*y,.24+z0),(0,.02+.75*y,.03+z0),(x,y,z0+.02),t,.0012)
    return P,S
@shot('s08',19.9,22.3,haze=.4)
def _():
    S=sky(9,205,.10,.6,seed=1); G=Ground(8); ground(G); scatter(G,90,4,60,.08,1.1,2,lambda x,y:abs(x)<1.5 and -8<y<3,coral_=6); z0=float(G.base(0,0)); D=Diver((0,0,z0)); setcrack(D); D.crack(.97); c=camera(60,2.8); fill((-1.4,-2.2,1.6),(0,0,1.2),16,'#ffdcb0',1.)
    def P(t):
        q=t-19.9; D.swim(t,look=(K(q,(0,.0),(1.35,.2)),K(q,(0,-.55),(1.35,-.35))),yaw=K(q,(0,.1),(1.3,.35)),pitch=.16,blink=bl(q,.62,.90),lid=K(q,(0,.05),(1.35,.12)),mouth=K(q,(0,.6),(1.4,.15)),sad=K(q,(0,.4),(1.35,-.2)),pos=(0,-.02,-.02)); D.water(.150,t,.03*math.sin(t*3)); D.pct(86); D.pose(loc=(0,0,z0),head=(K(q,(0,.20),(1.8,.14)),K(q,(0,0),(1.0,.20),d=.5),K(q,(0,0),(1.5,.12)))); aim(c,(.18,-2.0+.12*q,.93+z0),(0,-.08,1.19+z0),(0,-.33,1.2+z0),t,.004)
    return P,S
@shot('s09',22.3,25.2,haze=.7)
def _():
    S,G=groundshot(21,14,6); G.dune=.8; ground(G,near=4.); scatter(G,120,2.2,60,.05,1.2,9,lambda x,y:abs(x)<.9 and y<9,coral_=8,stars=5); c=camera(32,2.4); ds=[(drop(.02),x,y0,v) for x,y0,v in((0,0,1.),(-.24,-.32,.92),(.20,-.55,1.08),(.38,.25,.96),(-.42,.40,1.02),(-.12,.75,.9))]; D=Diver(rz=pi,fish=False); fill((-.8,-1.,1.),(0,.4,0),5,'#d8ecff',.6)
    def P(t):
        q=t-22.3; Y=.75*q
        for i,(o,x,y0,v) in enumerate(ds):
            y=y0+.75*q*v; xx=x+.05*math.sin(y*3+i*2); r=.017+.003*(i%3); gz=np.mean([float(G.h(xx+a,y+b)) for a in(-.02,0,.02) for b in(-.02,0,.02)]); o.location=(xx,y,gz+r*.9); o.scale=(r*1.05,r*(1.15+.1*math.sin(t*14+i)),r*.88)
        walk(D,G,t,.62,1.75-.0+(.75-.6)*q-.6*22.3,pi,v=.6); D.water(.2,t); b=float(G.base(0,Y)); aim(c,(-.10,-.85+Y,.17+b),(.10,1.2+Y,.30+b),(0,Y,b+.02),t,.004)
    return P,S
ORB=((42,900,335),232)
def orbscene(seed,near=5.,sd=2,coral_=6):
    S=sky(6,-32,.10,.75,seed=sd); G=Ground(seed); ground(G,near=near); e,o=orb(ORB[0],ORB[1],S); w1=whale(e,(-60,-250,10),(.2,.3,1.2),78); w2=whale(e,(60,-243,70),(.1,-.2,1.9),40); w3=whale(e,(20,-250,-60),(.05,.1,1.35),30); return S,G,e,o,(w1,w2,w3)
def orbmove(e,o,ws,t):
    o.rotation_euler=(.02*t,.012*t,.035*t); w1,w2,w3=ws; w1.location=(-95+9*t*.35,-248,2+6*math.sin(t*.5)); w2.location=(75-6*t*.35,-240,62+4*math.sin(t*.6)); w3.location=(5+7*t*.35,-248,-70+3*math.sin(t*.7)); w1.rotation_euler=(.10*math.sin(t*1.1),.3,1.5708+.1); w2.rotation_euler=(.10*math.sin(t*1.3+1),-.2,-1.5708-.1); w3.rotation_euler=(.10*math.sin(t*1.5+2),.1,1.5708)
@shot('s10',25.2,30.6,haze=.9)
def _():
    S,G,e,o,ws=orbscene(5); scatter(G,120,3,60,.08,1.0,5,lambda x,y:abs(x)<1.3,coral_=9); D=Diver(rz=pi,fish=False); c=camera(30,4.5); fill((-3,-2,3),(0,2,1),40,'#9fc4ff',2.); 
    def P(t):
        q=t-25.2; w=min(q,2.6)+.35*ease((q-2.6)/.7) if q>2.6 else q; p,s=walk(D,G,w,-.25,.3,pi,v=.55,head=(K(q,(0,0),(2.5,-.22),d=1.2),0,0)); D.water(.2,t); orbmove(e,o,ws,t); u=ease((q-.5)/3.6); b=float(G.base(0,0)); aim(c,(.05-.1*u,-2.1+.55*u*1.,.42+1.15*u+b),(.2,20,-6.2+13.4*u),(p.x,p.y,1),t,.005)
    return P,S
@shot('s11',30.6,33.7,haze=.35)
def _():
    S=sky(6,212,.10,.7,seed=2); G=Ground(8); ground(G); z0=float(G.base(0,0)); D=Diver((0,0,z0)); setcrack(D); D.crack(.97); c=camera(62,2.4); e,o=orb((-150,-620,300),230,S); fill((-1.1,-2.4,2.2),(0,0,1.2),26,'#a6e4ff',1.4)
    def P(t):
        q=t-30.6; D.swim(t,look=(K(q,(0,.10),(1.5,.02)),.50),yaw=.18,pitch=-.22,blink=bl(q,.7,2.3),lid=.0,mouth=K(q,(0,.7),(1.6,.35),d=.6),smile=K(q,(0,0),(1.4,1.1),d=.7),sad=-.15,amp=1.6,pos=(0,-.01,K(q,(0,0),(1.5,.012),d=.6))); D.water(.105,t,.02*math.sin(t*3)); D.pct(71); D.pose(loc=(0,0,z0),head=(-.16,0,.05)); aim(c,(.22,-1.95+.22*q,1.10+z0),(0,-.1,1.22+z0),(0,-.33,1.22+z0),t,.003)
    return P,S
def crowd(G,spots,col):
    for i,(x,y,rz) in enumerate(spots): i_=bpy.data.objects.new('ci',None); i_.instance_type='COLLECTION'; i_.instance_collection=col[i%len(col)]; i_.location=(x,y,float(G.base(x,y))-.03-.06*(i%4==1)); i_.rotation_euler=(.05*math.sin(i*2.1),.06*math.sin(i*3.7),rz); link(i_)
def suitcol(v):
    before=set(bpy.data.objects); D=strip(Diver(fish=False)); hd=((-.20,0,.1),(-.12,.10,-.12),(-.26,-.06,.0))[v]; D.pose(head=hd,lean=(.02*(v-1),.02),hands=((-.37,-.02,.48),(.36,-.05,.50))); bpy.context.view_layer.update(); D.pct(0); c=bpy.data.collections.new(f'suit{v}')
    for o in set(bpy.data.objects)-before: bpy.context.scene.collection.objects.unlink(o); c.objects.link(o)
    return c
@shot('s12',33.7,37.6,haze=1.)
def _():
    S,G,e,o,ws=orbscene(31,near=6.,sd=4); scatter(G,70,4,60,.08,.9,5,lambda x,y:abs(x)<9 and y<60,coral_=5); R_=random.Random(4); cs=[suitcol(i) for i in range(3)]; sp=[]
    for r in range(13):
        for k in range(-5-r//2,6+r//2):
            x=k*1.75+(r%2)*.85+R_.gauss(0,.20); y=6.2+r*2.5+R_.gauss(0,.25)
            if abs(x)<.45 and r<1: continue
            sp.append((x,y,pi+R_.gauss(0,.10)))
    crowd(G,sp,cs); D=Diver(rz=pi,fish=False); c=camera(30,5.6); fill((-3,-1,3.5),(0,4,1),55,'#9fc4ff',2.)
    def P(t):
        q=t-33.7; p,s=walk(D,G,min(q,2.2),-.05,1.2,pi,v=.5); D.water(.2,t); orbmove(e,o,ws,t); u=ease(q/3.8); b=float(G.base(0,0)); aim(c,(.35-.3*u,-2.6+.5*u,.75+2.1*u+b),(.6,20,4.6-.6*u),(0,4,1),t,.005)
    return P,S
@shot('s13',37.6,40.8,haze=.9)
def _():
    S=sky(6,212,.10,.7,seed=2); G=Ground(8); ground(G,near=6.); cs=[suitcol(i) for i in range(3)]; R_=random.Random(9); sp=[(sg*(.98+k*1.12)+R_.gauss(0,.05),-3.2+r*1.65+sg*.3+R_.gauss(0,.1),R_.gauss(0,.12)) for r in range(9) for k in range(0,3+r//2) for sg in(-1,1)]; crowd(G,sp,cs); D=Diver(rz=.0); setcrack(D); D.crack(.97); c=camera(37,2.6); fill((-1.6,-3.6,2.6),(0,0,1.1),62,'#ffd9b0',1.6)
    def P(t):
        q=t-37.6; p,s=walk(D,G,q,0,1.6,0,v=.60,head=(0,0,K(q,(0,.35),(1.3,-.40),d=.7))); D.swim(t,look=(K(q,(0,.45),(1.2,-.45),d=.3),.08),yaw=K(q,(0,.45),(1.3,-.40),d=.6),lid=.02,mouth=.35,sad=.7,blink=bl(q,1.2,2.6)); D.water(.075,t,.09*s); D.pct(66); aim(c,(.12,p.y-2.9+.12*q,1.12),(0,p.y,1.10),(0,p.y-.33,1.2),t,.006)
    return P,S
@shot('s14',40.8,45.8,haze=.6,dark=1)
def _():
    S=sky(3,205,.05,.7,seed=2,sunk=.45); G=Ground(8); ground(G,near=6.); cs=[suitcol(i) for i in range(3)]; R_=random.Random(9); sp=[(k*1.15+R_.gauss(0,.06),1.5+r*1.75+R_.gauss(0,.1),R_.gauss(0,.12)) for r in range(5) for k in range(-3-r,4+r)]+[(-1.25,.2,.1),(1.3,.3,-.1)]; crowd(G,sp,cs); z0=float(G.base(0,0)); D=Diver((0,0,z0),fish=False); c=camera(52,2.4); fill((-1.4,-2.6,2.4),(0,0,1.2),7,'#7fb0ff',1.4); D.water(-.02,0)
    ey=[]
    for sg in(-1,1): m=mat(f'ge{sg}','#ffd23c',.2,emit=0); ey.append((ball((.052,.02,.034),(sg*.088,-.13,.02),m,D.head,rot=(0,sg*.30,0)),m)); m2=mat('slit','#050302',.3); ey[-1]+=(ball((.008,.012,.034),(sg*.088,-.146,.02),m2,D.head),)
    lm=_M['lens'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; ems=D.im.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; sl=_M['side'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; beam=light('SPOT',(0,-.30,.36),0,'#ffe0a0',.03,(0,-3.,.2),D.head,spot=1.); 
    def P(t):
        q=t-40.8; on=0 if q<1.0 else (1 if q<1.08 else .1 if q<1.25 else .9 if q<1.33 else .25 if q<1.5 else 1.); lm.default_value=.02+7*on; beam.data.energy=60*on; ems.default_value=.02+.26*on; sl.default_value=.5*on; D.inl.data.energy=.05*on; D.inl2.data.energy=.55*on
        op=ease((q-2.7)/.16)*(1-max(0,bl(q,3.55))); 
        for b,m,sl_ in ey: sl_.scale.z=max(.0006,.034*op); sl_.hide_render=b.hide_render=op<.03; m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=5.*op; b.scale.z=max(.0008,.036*op)
        D.water(.10+.0*q,t,.03*math.sin(t*2)); D.pct(100); D.pose(loc=(0,0,z0),head=(K(q,(0,.30),(1.7,.0),d=.9),K(q,(0,.12),(1.7,0),d=.9),K(q,(0,.55),(1.7,-.04),d=1.)),hands=((-.37,-.04,.5),(.37,-.04,.5))); u=ease(q/4.6); aim(c,(.10,-3.5+1.55*u,1.18+z0),(0,0,1.10+.10*u+z0),(0,-.33,1.22+z0),t,.004)
    return P,S
