import sys; from out import *; from room import *; FPS=12
SH={}
def shot(n,a,b):
    def d(f): SH[n]=(a,b,f); return f
    return d
def e_(t,a,d): u=max(0,min(1,(t-a)/d)); return u*u*(3-2*u)
def lerp(a,b,u): return a+(b-a)*u
class Cam:
    def __init__(s): s.o=cam((0,-9,2),(0,0,2),50)
    def __call__(s,loc,tg,lens,focus=None,f=2.8):
        o=s.o; o.location=loc; o.rotation_euler=(V(tg)-V(loc)).to_track_quat('-Z','Y').to_euler(); o.data.lens=lens; o.data.dof.use_dof=focus is not None
        if focus is not None: o.data.dof.focus_distance=(V(focus)-V(loc)).length; o.data.dof.aperture_fstop=f
def hammer(v):
    e=empty('ham',v.hand[0][0],(0,-.03,-.10)); cyl(.013,.34,(0,-.09,0),wood('stick','#c99a62',14),e,rot=(pi/2,0,0)); box((.05,.05,.13),(0,-.25,0),iron(),e,bev=.012); return e
def walk(v,ph,z,y0=0,amp=.17):
    s,c=math.sin(ph),math.cos(ph); f=lambda s,c:(0,-amp*s,.07*max(0,c),-.35*max(0,c)*(s<0)); a=f(s,c); b=f(-s,-c); return dict(FR=(-.1,a[1],a[2],a[3]),FL=(.1,b[1],b[2],b[3]),breath=-.012+.014*abs(c),lean=(.05,0,.05*s))
def W(v,x,y,z): return Matrix.LocRotScale(v.root.location,v.root.rotation_euler,None)@V((x,y,z))
def bl(t,*ts): return 1. if any(0<=t-q<.13 for q in ts) else 0
def outside(night,home):
    o=Out(); o.mode(night,home); v=Vit(); c=Cam(); return o,v,c
@shot('s1',0,3.3)
def _():
    o,v,c=outside(0,0)
    def P(t):
        u=min(t/2.1,1); y=-11.2+2.5*u; v.root.location=(-.75+.25*u,y,.07); v.root.rotation_euler.z=pi-.12
        p=walk(v,t*8.2,0) if t<2.1 else dict(FL=(.1,-.04,0,0)); p.update(pitch=-.38*e_(t,1.9,.6),yaw=.05); 
        if t>2.5: k=e_(t,2.5,.4); p['R']=W(v,-.20-.02*k,-.12,.75+.55*k); p['L']=W(v,.20+.02*k,-.12,.75+.55*k)
        v.pose(p); k=e_(t,.4,2.6); c((-.45,-16.2+.5*k,1.15-.35*k),(-.15,0,3.6+2.3*k),29)
    return P
@shot('s2',3.3,5.3)
def _():
    o,v,c=outside(0,0)
    def P(t):
        v.root.location=(-.05,-9.4,.07); k=e_(t,3.35,.45); v.root.rotation_euler.z=lerp(2.2,.12,k); g=e_(t,4.35,.3)
        p=dict(yaw=.05*math.sin(t*3),pitch=-.05-.05*g,brow=.3+.7*g,mouth=(.15+.45*g,.8,1.),blink=bl(t,3.5,4.2),FL=(.1,-.05,0,0),lean=(0,.03*math.sin(t*5),0))
        if g>0: p['R']=W(v,-.30,-.26,.95+.32*g); p['hR']=(0,-1,.1); p['gR']=1
        v.pose(p); c((.15,-12.5+.12*(t-3.3),1.40),(0,-9.4,1.32),50,(0,-9.5,1.4),4)
    return P
MAIN=((0,-9.5,2.25),(0,0,2.02),70)
def inside(t0,bag=False):
    bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value=.35; r=Room(); v=Vit(); c=Cam(); 
    if not bag:
        for o in v.bag.children: o.hide_render=True
    return r,v,c
def mainc(c,t,a,b,z=.05): u=(t-a)/(b-a); k=1+z*u; c((.12*math.sin(t*.35),-9.5,2.25),(0,0,2.02),70*k)
@shot('s3',5.3,8.5)
def _():
    r,v,c=inside(0,True)
    def P(t):
        r.at(t); u=e_(t,5.35,1.1); v.root.location=(lerp(1.75,.35,u),-.62,.06); v.root.rotation_euler.z=lerp(-1.25,-.15,e_(t,6.2,.4)); p=walk(v,t*8.5,0,amp=.15) if t<6.35 else {}
        p.update(yaw=(-.65*e_(t,6.6,.3)+1.25*e_(t,7.3,.35)-.5*e_(t,8.0,.3)),pitch=-.22*e_(t,6.6,.4),brow=.5*e_(t,6.7,.3)-.9*e_(t,7.7,.3),browt=.5*e_(t,7.7,.3),mouth=(.12,.55,-.1-.5*e_(t,7.7,.3)),blink=bl(t,6.9,7.8))
        v.pose(p); mainc(c,t,5.3,8.5,.06)
    return P
def ham(v,t,p,on=True):
    k=max(0,math.sin(t*2*pi*2)); p['R']=W(v,-.27,-.30,.78+.42*k); p['gR']=1; p['pitch']=.18-.1*k; p['lean']=(.08-.05*k,0,.08); p['mouth']=(.1,.6,.7); p['brow']=.2; return p
@shot('s4',8.5,11.0)
def _():
    r,v,c=inside(0); h=hammer(v)
    def P(t):
        r.at(t); z=.06+.065*e_(t,9.5,.2); v.root.location=(.62,-.70,z); v.root.rotation_euler.z=.45; p=ham(v,t,{}); 
        if t>10.35: k=e_(t,10.35,.25); p=dict(yaw=-.25,brow=.6,mouth=(.3,.8,1),R=W(v,-.30,-.22,.75+.1*k),gR=1,L=W(v,.27,-.05,.80))
        v.pose(p); mainc(c,t,8.5,11,.05)
    return P
@shot('s5',11.0,14.6)
def _():
    r,v,c=inside(0); h=hammer(v)
    def P(t):
        r.at(t); v.root.location=(.72,-.72,.125); v.root.rotation_euler.z=.35; p=ham(v,t,{})
        p['pitch']=-.12+.05*math.sin(t*12); p['yaw']=-.35
        if t>13.3:
            h.scale=(1e-4,)*3; k=e_(t,13.3,.3); a=.05*math.sin(t*14); p=dict(yaw=-.2,pitch=-.1,brow=.8,mouth=(.55,.9,1),R=W(v,-.34-a,-.12,.8+.72*k),L=W(v,.34+a,-.12,.8+.72*k),breath=.03*abs(math.sin(t*7)),blink=bl(t,13.9))
        v.pose(p); mainc(c,t,11,14.6,.05)
    return P
def cape(r,v):
    vs=[];fs=[];U=[];n=48; pr=[(.12,.50),(.19,.46),(.27,.38),(.33,.22),(.38,.02),(.47,-.10),(.60,-.17),(.66,-.20)]
    for j,(q,z) in enumerate(pr):
        for i in range(n+1): a=2*pi*i/n; f=1+.05*math.sin(a*7+j*.5)*j/5; vs.append((q*f*math.sin(a),-q*f*(.78+(.075*j if math.cos(a)>0 else 0)*math.cos(a))*math.cos(a)-.02*(j>1),z)); U.append((i/n*2.2,j/7*1.1))
    for j in range(7):
        for i in range(n): b=j*(n+1)+i; fs.append((b,b+1,b+n+2,b+n+1))
    me=bpy.data.meshes.new('cape'); me.from_pydata(vs,[],fs); uv=me.uv_layers.new(); [setattr(l,'uv',U[me.loops[k].vertex_index]) for k,l in enumerate(uv.data)]; o=link(bpy.data.objects.new('cape',me),v.spine,r.plm); smooth(o); g=o.modifiers.new('t','SOLIDIFY'); g.thickness=.03; return o
def inbed(r,v,x=-.05): v.root.location=(x,.60,1.80); v.root.rotation_euler.z=0; r.blk.scale=(1e-4,)*3
@shot('s6',14.6,18.8)
def _():
    r,v,c=inside(0); cape(r,v); fr=mat('frost','#f2f8ff',.4,sss=.2); R=random.Random(5)
    for i in range(26): x=R.uniform(-.12,.12); q=abs(x/.158); p=V(v.surf(x,-.15+q**2.4*.13,.03)); ball(R.uniform(.007,.014),(p.x,p.y-.012,p.z-R.uniform(0,.04)),fr,v.head,seg=8)
    for x in(-.05,-.015,.03,.06): tube([(x,-.20,-.09),(x,-.205,-.12-.02*R.random(),.2)],.007,fr,v.head,res=2)
    def P(t):
        r.at(t); r.amb.data.energy*=1.9; r.rim.data.energy*=2.6; inbed(r,v); sh=.022*math.sin(t*2*pi*5.9)*(1 if t>15.3 else .3); v.root.location.x+=sh*.35
        p=dict(FR=(-.1,-.42,.40,0),FL=(.1,-.42,.40,0),R=W(v,-.12,.0,.92),L=W(v,.12,.0,.92),yaw=sh*1.5+.35*e_(t,17.0,.3)-.35*e_(t,17.9,.3),roll=sh*1.2,pitch=.05,brow=.2,browt=-1.,eye=(.25*e_(t,17.0,.2)-.5*e_(t,17.8,.2),0),mouth=(.18+.14*(int(t*12)%2),.9,-.6),blink=bl(t,15.0,16.4,18.2))
        v.pose(p); k=(t-14.6)/4.2; c((.25-.15*k,-4.4+.35*k,3.05),(-.05,.5,2.93),58)
    return P
@shot('s7',18.8,22.0)
def _():
    r,v,c=inside(0)
    def P(t):
        r.at(t); v.root.location=(.38,-.62,.125); w=e_(t,20.45,.3); v.root.rotation_euler.z=-.55*(1-.2*w)-.1; a=.02*math.sin(t*15)
        j=e_(t,19.15,.1)-e_(t,19.3,.25); p=dict(breath=.05*j,yaw=-.35,brow=.3+.4*w,mouth=(.12+.3*w,.7,.2+.8*w),blink=bl(t,19.35,21.3)); 
        if t<20.35: sh=.02*math.sin(t*38); p.update(R=W(v,.10,-.20,.98+sh),L=W(v,-.10,-.20,1.02-sh),yaw=-.35+sh,browt=-.6)
        else: p.update(R=W(v,-.12,-.40,1.02+a),L=W(v,.12,-.40,1.02-a),hR=(0,0,-1),hL=(0,0,-1))
        v.pose(p); mainc(c,t,18.8,22,.05)
    return P
@shot('s8',22.0,25.0)
def _():
    r,v,c=inside(0)
    def P(t):
        r.at(t); v.root.location=(.38,-.62,.125); g=e_(t,23.3,.4); v.root.rotation_euler.z=-.1; p=dict(yaw=.6*math.sin((t-22.)*3.2)*(1-g),pitch=-.05-.28*g,wide=1.,brow=.6,browt=-.4*(1-g),mouth=(.12+.45*g,.6+.3*g,-.2+1.2*g),blink=bl(t,22.6,24.4))
        k=e_(t,23.0,.35); a=.03*math.sin(t*9); p.update(R=W(v,-.34,-.16,.78+.70*k+a),L=W(v,.34,-.16,.78+.70*k-a)) if k>0 else p.update(R=W(v,-.22,-.42,.95),L=W(v,.22,-.42,.95)); v.pose(p); mainc(c,t,22,25,.05)
    return P
@shot('s9',25.0,27.1)
def _():
    r,v,c=inside(0)
    def P(t):
        r.at(t); v.root.location=(.05,-.62,.125); v.root.rotation_euler.z=.2; a=.02*math.sin(t*10); j=.03*abs(math.sin(t*8)); v.pose(dict(yaw=.55,pitch=-.02,brow=.7,mouth=(.4,.8,1),R=W(v,-.10,-.22,.86+a),L=W(v,.10,-.22,.86+a),breath=j,blink=bl(t,25.7))); mainc(c,t,25,27.1,.04)
    return P
@shot('s9b',27.1,28.2)
def _():
    r,v,c=inside(0); b2=empty('bw',None,(0,0,0)); lathe([(.0001,0),(.05,0),(.09,.03),(.105,.07),(.098,.07),(.08,.035),(.0001,.02)],(0,0,0),mat('bowl','#f0e8d8'),b2,32); cyl(.09,.01,(0,0,.053),mat('soup','#d9862c'),b2)
    def P(t):
        r.at(t); r.bowl.scale=(1e-4,)*3; v.root.location=(.25,-.35,.125); v.root.rotation_euler.z=.05; q=e_(t,27.15,.3)-e_(t,27.72,.22); z=1.02+.265*q; y=-.40+.055*q; b2.location=W(v,0,y,z); b2.rotation_euler=(.55*q,0,.05); ch=t>27.85
        v.pose(dict(pitch=.05-.16*q,eye=(0,-.12*(1-q)),brow=.4+.6*ch,mouth=((.35 if q>.4 else .1+.35*ch),.5+.4*ch,1.),blink=1. if .5<q or 27.98<t<28.12 else 0,R=W(v,-.13,y+.02,z-.0),hR=(1,-.1,.2),L=W(v,.13,y+.02,z-.0),hL=(-1,-.1,.2))); c((.35,-4.6,1.65),(.25,-.35,1.50),68,(.25,-.6,1.5),3.5)
    return P
@shot('s10',28.2,30.6)
def _():
    r,v,c=inside(0)
    def P(t):
        r.at(t); v.root.location=(.55,-.80,.125); v.root.rotation_euler.z=.15; k=e_(t,29.35,.3); j=.09*math.sin(pi*max(0,min(1,(t-29.35)/.35))); 
        p=dict(yaw=-.15+.2*k,pitch=-.30*(1-k)+.28*k,brow=.6,mouth=(.4,.9,1),breath=j,FR=(-.1,0,j,0),FL=(.1,0,j,0),blink=bl(t,28.9,30.2)); p.update(R=W(v,-.05,-.18,1.03),L=W(v,.05,-.20,1.03)) if t>29.7 else p.update(L=W(v,.24,-.26,1.35)) ; v.pose(p); mainc(c,t,28.2,30.6,.05)
    return P
@shot('s11',30.6,32.6)
def _():
    r,v,c=inside(0)
    def P(t):
        r.at(t); v.root.location=(.42,-.35,.125); v.root.rotation_euler.z=-.55; k=e_(t,31.05,.2); q=e_(t,31.6,.4)
        v.pose(dict(breath=-.27,lean=(.25,0,0),FR=(-.13,-.10,0,0),FL=(.13,.12,.0,.2),yaw=-.55,pitch=.22,wide=k*(1-q),brow=.9*k,mouth=(.15+.6*k*(1-q)+.25*q,.7,.2+.8*q),R=W(v,-.16-.12*q,-.38-.10*q,.62+.05*q),L=W(v,.16,-.25,.55),blink=bl(t,30.8,32.1))); u=(t-30.6)/2; c((.0,-4.6+.25*u,1.02),(.12,-.3,.74),58,(-.3,-.35,.5),5)
        if q>0: r.cat.pose(t,.9*q if t>31.9 else 0,.35*q,-.1*q)
    return P
@shot('s12',32.6,34.8)
def _():
    r,v,c=inside(0); mg=empty('mg',v.hand[0][0],(0,-.05,-.10)); lathe([(.0001,-.05),(.05,-.05),(.055,-.03),(.055,.05),(.048,.05),(.045,-.03),(.0001,-.035)],(0,0,0),mat('mugr','#c8322c',.3,coat=.6),mg,24,rot=(pi/2,0,0))
    def P(t):
        r.at(t); v.root.location=(.42,-.60,.125); v.root.rotation_euler.z=-.05; k=e_(t,33.6,.5); v.pose(dict(yaw=-.1+.1*math.sin(t*1.6),brow=.6,mouth=(.3,.95,1),R=W(v,-.16,-.30,1.02+.20*k),gR=1,L=W(v,.25,-.10,.80),lean=(0,.03*math.sin(t*2.4),0),blink=bl(t,33.1,34.2))); u=(t-32.6)/2.2; c((0,-9.5,2.25),(0,0,2.02),70*(1.12-.12*e_(u,0,1)))
    return P
@shot('s12b',34.8,37.0)
def _():
    o,v,c=outside(1,1); v.root.location=(0,0,-40); v.pose({})
    def P(t): o.smoke(t); u=e_(t,34.8,2.2); c((.8-.8*u,-17.5-4.5*u,1.5+.3*u),(0,0,5.6+.9*u),40)
    return P
@shot('s13',37.0,41.0)
def _():
    r,v,c=inside(0); cape(r,v); D=[ball(.012+.010*random.random(),(0,0,0),r.sn,seg=8) for _ in range(46)]; R=random.Random(8); Q=[(R.uniform(-1.,1.),R.uniform(-.2,.8),R.choice((39.7,40.05,40.4))+R.uniform(0,.2)) for _ in D]
    def P(t):
        r.at(t); r.g0.scale=r.g2.scale=(1e-4,)*3; inbed(r,v,.12); r.catI.location=(-.62,.42,2.47); r.catI.scale=(1,1,1); q=e_(t,39.75,.16); sl=1-e_(t,38.9,.25); kn=sum(math.exp(-(t-a)*16)*math.sin((t-a)*70) for a in(39.7,40.05,40.4) if t>=a)
        v.pose(dict(FR=(-.1,-.42,.40,0),FL=(.1,-.42,.40,0),R=W(v,-.12,.0,.92),L=W(v,.12,.0,.92),pitch=.16*sl-.42*q,roll=.10*sl,yaw=-.05*q,blink=max(sl,bl(t,39.3)),wide=q,brow=1.*q,mouth=(.10*sl+.55*q,.45,.2*sl-.3*q),eye=(0,.35*q),breath=.012*math.sin(t*3)*sl)); r.cat.pose(t,1. if sl>.5 else 0,.2,-.45*q)
        for o,(x,y,a) in zip(D,Q): u=t-a; o.location=(x+.03*math.sin(u*5+x*9),y-.3,4.35-1.9*u*u-.5*u if u>0 else 40)
        k=(t-37)/4; c((.05,-6.2,3.25+.03*kn),(.0,.4,3.12+.03*kn),66+5*k)
    return P
@shot('s14',41.0,43.2)
def _():
    r,v,c=inside(0); cape(r,v)
    def P(t):
        r.at(t); r.g0.scale=r.g2.scale=(1e-4,)*3; inbed(r,v,.12); v.root.location.z-=1.5; v.pose(dict(pitch=-.4)); u=e_(t,41.,1.1); c((.10,-3.6+.7*u,3.28),(.02,1.0,3.44),62+10*u)
    return P
