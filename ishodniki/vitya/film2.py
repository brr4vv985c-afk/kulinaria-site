from film import *; from owl import *; import film
SH.clear()
def slip(cat):
    m=mat('slp','#e86a9a',.95,sheen=.9,bump=('noise',80,.5)); w=mat('fur','#efe4d2',.95,sheen=.8); L=[]
    for x,y in((-.043,-.125),(.043,-.125),(-.10,-.035),(.10,-.035)):
        e=empty('sl',cat.root,(x,y,0)); ball((.042,.060,.030),(0,-.008,.024),m,e); ball((.020,.018,.018),(0,-.058,.044),w,e,seg=16); lathe([(.028,0),(.036,.004),(.036,.016),(.028,.02)],(0,.012,.040),w,e,20); L.append(e)
    return L
def pop(e,t,t0,d=.35): u=max(0,min(1,(t-t0)/d)); k=1e-4 if t<t0 else max(.02,1+2.2*(u-1)**3+1.2*(u-1)**2) if u<1 else 1; e.scale=(k,)*3
TT=38.
def st(r,t): r.at(TT+(t%3)*.99); r.g0.scale=r.g2.scale=(1e-4,)*3
def opendoor(r): r.din.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.6; r.dl.rotation_euler=(0,0,-1.95); r.dlt.data.energy=11; r.sg.scale=(1e-4,)*3
@shot('n1',0,2.6)
def _():
    r,v,c=inside(0); v.root.location=(0,0,-40); v.pose({}); o=Owl((.0,.93,3.27),0,.92)
    def P(t):
        st(r,t); opendoor(r); k=e_(t,.0,.3); o.root.location=(.0,1.10-.24*k,3.275); a=max(0,math.sin(t*17))*(.9<t<2.2); o.pose(yaw=.35*math.sin(t*2.6)*(t>1.2),pit=.10+.10*a,lid=.75,ang=.42,wing=.35*(t>.9)+.35*a); u=t/2.6; c((.12,-2.1+.35*u,3.42),(.01,1.0,3.44),74)
    return P
@shot('n2',0,2.1)
def _():
    r,v,c=inside(0); L=slip(r.cat)
    def P(t):
        st(r,t); [pop(e,t,.30+.30*i) for i,e in enumerate(L)]; r.cat.pose(t,1. if 1.72<t<1.85 else 0,.05+.12*math.sin(t*2),.42*(e_(t,.25,.2)-e_(t,1.45,.25)))
        v.root.location=(.42,-.30,.125); v.root.rotation_euler.z=-.75; j=.03*math.sin(t*20)*(t<1.5); v.pose(dict(breath=-.34,lean=(.42,0,0),FR=(-.13,-.10,0,0),FL=(.13,.12,0,.2),yaw=-.35,pitch=.25,brow=.5,mouth=(.2+.3*(t>1.5),.8,1),R=(-.12+j,-.50,.36),L=(-.12-j,-.30,.36))); c((-.10,-4.3+.3*t/2,.95),(.02,-.3,.68),60,(-.33,-.45,.35),6)
    return P
@shot('n3',0,2.1)
def _():
    r,v,c=inside(0); R=random.Random(12); pl=[]; cs=['#f2e9dc','#e86a5a','#6fa8c8','#f0c25a','#9bc48a']; me=blend([((.20,.055,.15),(0,0,0),(0,0,0))]+[((.075,.03,.06),(sx*.13,0,sz*.09),(0,-sx*sz*.6,0)) for sx in(-1,1) for sz in(-1,1)]+[((.17,.045,.125),(sx*.03,0,0),(0,0,0)) for sx in(-1,1)],.012,3)
    for i in range(20):
        a,b=i%5,i//5; e=empty('pl',None,(-1.0+.47*a+R.uniform(-.04,.04)+(.12 if b%2 else 0),.86-.10*b,3.02+.40*b+R.uniform(-.03,.03))); e.rotation_euler=(-.35,R.uniform(-.35,.35),R.uniform(-.2,.2)); m=mat('cus%d'%((a*2+b)%5),cs[(a*2+b)%5],.9,sheen=.6,bump=('noise',80,.3)); link(bpy.data.objects.new('p',me),e); q=e.children[0]; q.data=q.data.copy(); q.data.materials.append(m); pl.append(e)
    T=sorted(range(20),key=lambda i:R.random())
    def P(t):
        st(r,t); r.star.scale=(1e-4,)*3; [pop(pl[q],t,.18+.075*i,.25) for i,q in enumerate(T)]; v.root.location=(.05,.42,2.30); k=int(t*6)%2; v.root.rotation_euler.z=.15*math.sin(t*6); v.pose(dict(pitch=-.35,brow=.6,mouth=(.3,.8,1),R=W(v,-.42,-.1,1.05+.42*k),L=W(v,.42,-.1,1.47-.42*k),FR=(-.1,0,.05*k,0),FL=(.1,0,.05*(1-k),0),breath=.02*k)); c((.0,-7.2+.4*t/2,3.1),(0,.3,3.12),70)
    return P
@shot('n4',0,3.0)
def _():
    r,v,c=inside(0); o=Owl((0,0,0),0,1.9)
    def P(t):
        st(r,t); r.blk.scale=(1,1,1); v.root.location=(.36,.42,1.72); v.root.rotation_euler.z=-.25; k=e_(t,.15,.4); o.root.location=(-.52,.35,2.44+1.5*(1-k)); w=1.3*(1-k)*abs(math.sin(t*22)); a=max(0,math.sin(t*15))*(.9<t<2.3); sq=.12*math.sin(pi*max(0,min(1,(t-.52)/.25)))
        o.root.rotation_euler.z=.55; o.pose(yaw=.25*(t>.7),pit=.08*a-.08,lid=.75,ang=.30,wing=w+.55*(t>.9)*(t<2.3)+.25*a,sq=sq)
        s_=e_(t,.55,.15); v.pose(dict(FR=(-.1,-.42,.40,0),FL=(.1,-.42,.40,0),yaw=-.75,pitch=.05,wide=s_*(1-e_(t,1.6,.3)),brow=.9*s_,browt=-.7*e_(t,1.7,.3),mouth=(.12+.45*s_*(t<1.3)+.12*(t>2.2),.5,-.1-.5*e_(t,1.7,.3)),blink=bl(t,1.5,2.4),R=W(v,-.24-.10*e_(t,2.2,.2),-.32,.86+.12*e_(t,2.2,.2)),L=W(v,.24+.10*e_(t,2.2,.2),-.32,.86+.12*e_(t,2.2,.2)))); c((-.05,-4.4+.3*t/3,3.12),(-.05,.4,3.0),62)
    return P
@shot('n5',0,2.4)
def _():
    r,v,c=inside(0); o=Owl((-.18,-.08,.72),.45,1.75); s=empty('stool'); cyl(.19,.05,(0,0,.70),wood('tab','#b57a45',8),s); [cyl(.022,.70,(.12*math.cos(a),.12*math.sin(a),.34),wood('tab','#b57a45'),s) for a in(.8,2.9,5.)]; s.location=(-.18,-.08,0); b2=empty('bw'); lathe([(.0001,0),(.05,0),(.09,.03),(.105,.07),(.098,.07),(.08,.035),(.0001,.02)],(0,0,0),mat('bowl','#f0e8d8'),b2,32); cyl(.09,.01,(0,0,.053),mat('soup','#d9862c'),b2); b2.scale=(1.25,)*3
    def P(t):
        st(r,t); r.bowl.scale=(1e-4,)*3; r.catI.scale=(1e-4,)*3; v.root.location=(.45,-.22,.125); v.root.rotation_euler.z=-.55; k=e_(t,.1,.4); q=e_(t,1.1,.3); b2.location=V((.36,-.52,1.12)).lerp(V((.10,-.42,.92)),k); sw_=.5+.5*math.sin(t*9)
        o.root.rotation_euler.z=.75-.55*q; o.pose(yaw=.2*(1-q),pit=.55*(1-q)*(.4+.6*sw_)*(t>.5)-.1*q,lid=.45+.7*q,ang=.30-.55*q,wing=.2+.25*q*sw_,roll=.12*q*math.sin(t*5)); v.pose(dict(yaw=-.45,pitch=.10,brow=.6,mouth=(.2+.3*q,.9,1),blink=bl(t,1.6),R=tuple(b2.location+V((-.02,.02,.02))) if t<1. else W(v,-.2,-.3,.95),L=tuple(b2.location+V((.14,.06,.02))) if t<1. else W(v,.22,-.15,.9),lean=(.10,0,0))); c((.12,-4.5+.25*t/2,1.52),(.10,-.2,1.28),62,(0,-.3,1.3),5)
    return P
@shot('n6',0,2.9)
def _():
    r,v,c=inside(0); slip(r.cat); R=random.Random(21); O=[]
    pos=[(-.9,.45,2.36,1.5),(-.45,.42,2.36,1.3),(.02,.45,2.36,1.6),(.48,.42,2.36,1.25),(.88,.45,2.28,1.5),(-.86,.40,.84,1.2),(.62,.42,.81,1.25),(1.02,.42,.81,1.05),(-1.05,-.45,.12,1.5),(-.62,-.62,.12,1.15),(.92,-.70,.12,1.45),(1.20,-.30,.12,1.1),(-.98,-.10,3.36,1.15),(-.5,-.15,3.20,1.0),(.45,-.15,3.2,1.05),(.95,-.12,3.36,1.2),(-.75,-.35,4.0,1.),(.7,-.35,3.95,1.0),(.50,.88,1.66,.9),(1.05,.88,1.66,.85),(-.02,.93,3.27,.92)]
    for i,(x,y,z,s) in enumerate(pos): O.append((Owl((x,y,z),-x*.25,s,mask=i in(2,20),c=i%3),R.uniform(0,.9),R.uniform(0,6),z))
    def P(t):
        st(r,t); r.g0.scale=r.g2.scale=(1,1,1); opendoor(r); r.catI.location=(-.27,-.34,.13)
        for o,d,p,z in O:
            k=e_(t,.1+d,.22); o.root.location.z=z+.5*(1-k); s=o.root.get('s') or o.root.scale.x; o.root['s']=s; o.root.scale=(max(1e-4,s*(k>0)),)*3; x,y=o.root.location.x,o.root.location.y; foc=e_(t,1.5,.2); o.pose(yaw=.5*math.sin(p+t*2)*(1-foc)+(-.6*(x-.35)*.7)*foc,lid=.25+.6*(math.sin(p+t*3)>.93),ang=.1,wing=.9*(1-k),sq=.10*math.sin(pi*max(0,min(1,(t-.32-d)/.2))))
        v.root.location=(.36,-.62,.125); f=e_(t,1.55,.2); v.pose(dict(yaw=.75*math.sin(t*4.2)*(1-f),wide=1,brow=.9,browt=-.5*f,mouth=(.45*(1-f)+.12*f,.6,-.2-.5*f),blink=bl(t,2.1,2.5,2.65),R=W(v,-.22,-.16,.80),L=W(v,.22,-.16,.80))); u=t/3.4; k=1+.10*e_(t,1.4,1.6); c((0,-9.5,2.25),(0,0,2.02),70*k)
    return P
@shot('n7',0,4.0)
def _():
    o,v,c=outside(0,0); o.fir.location=(5.5,14,0); ct=Cat((-1.35,-9.2,.07),.3,1.3); slip(ct); rd=mat('bred','#c4281f',.35,coat=.5,var=.08); gl=mat('bgl','#ffd89a',.2,emit=.55); b=empty('booth',None,(1.15,-7.2,.02)); b.rotation_euler.z=-.28; sn=o.sn
    box((1.06,1.06,.16),(0,0,.08),rd,b,bev=.02); [box((.11,.11,2.3),(sx*.45,sy*.45,1.3),rd,b,bev=.015) for sx in(-1,1) for sy in(-1,1)]; box((1.10,1.10,.26),(0,0,2.52),rd,b,bev=.03); box((.92,.92,.12),(0,0,2.70),rd,b,bev=.05); link(bpy.data.objects.new('sn',blend([((.52,.52,.10),(0,0,2.78),(0,0,0)),((.36,.36,.13),(.05,0,2.82),(0,0,0))],.02,5)),b,sn); box((.78,.02,.15),(0,-.555,2.52),mat('bwh','#fff3d8',.4,emit=.7),b,bev=.004); text('ТЕЛЕФОН',.125,(0,-.568,2.52),mat('bink','#2a1712',.6),b,ext=.002)
    for z in(.55,.95,1.35,1.75,2.15): [box(q,p,rd,b,bev=.004) for q,p in(((.80,.03,.035),(0,-.46,z)),((.03,.80,.035),(-.46,0,z)),((.03,.80,.035),(.46,0,z)))]
    [box(q,p,rd,b,bev=.004) for q,p in(((.035,.03,2.1),(-.14,-.46,1.3)),((.035,.03,2.1),(.14,-.46,1.3)))]; box((.80,.01,2.05),(0,.42,1.3),gl,b); light('POINT',(0,-.1,2.1),26,'#ffc070',.1,parent=b)
    def P(t):
        x=-2.2+1.55*min(1,t/1.7); v.root.location=(x,-8.6,.06); f=e_(t,1.7,.3); v.root.rotation_euler.z=lerp(pi/2+.15,1.95,f)-1.15*e_(t,3.1,.3); p=walk(v,t*8.2,0,amp=.16) if t<1.7 else dict(FL=(.1,-.04,0,0)); g=e_(t,3.2,.25); p.update(yaw=-.25*f*(1-g),pitch=-.18*f*(1-g),wide=f*(1-g),brow=.3+.6*f,mouth=(.12+.45*f*(1-g)+.4*g,.8,.3+.7*g),blink=bl(t,1.2,2.6)); v.pose(p); ct.root.location=(x+.62,-9.35,.06+.04*abs(math.sin(t*9))*(t<1.75)); ct.root.rotation_euler.z=1.1-.3*f; ct.pose(t,0,0,0); c((.1,-15.2+.5*e_(t,1.6,2.),1.55),(.05,-7.6,1.38),47)
    return P
