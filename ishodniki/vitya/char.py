from kit import *
SKIN={'tim':'#e9b48c','zina':'#efbd98','miron':'#dfa57c','old':'#e3ae8a'}
def capsule_pts(a,b): return [a,((a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2),b]
class Ch:
    """puppet facing -Y. root at floor; hips .78, shoulders 1.13, head centre 1.45"""
    def __init__(s,kind,loc=(0,0,0),rz=0,legs=True,seed=1):
        s.k=kind; s.root=empty(kind,None,loc); s.root.rotation_euler.z=rz; s.mv=[]; R=random.Random(seed+len(kind))
        s.sk=mat('skin_'+kind,SKIN[kind],.5,sss=.35,bump=('noise',90,.12),spec=.4)
        s.spine=empty('spine',s.root,(0,0,.74)); s.neck=empty('neck',s.spine,(0,.0,.47)); s.head=empty('head',s.neck,(0,-.01,.25))
        s.build_body(legs); s.build_head(R); s.build_arms(); s.pose({})
    # ---------- body
    def build_body(s,legs):
        k=s.k; sp=s.spine
        if k=='tim':
            m=mat('knit_tim','#d98a1f',.85,sheen=.5,bump=('knit',14,.9)); s.slv=m; d=mat('knit_tim2','#a85f12',.85,sheen=.5,bump=('knit',20,.9)); s.cuff=d
            lathe([(.0,-.03),(.15,-.03),(.185,0),(.195,.08),(.205,.2),(.215,.3),(.205,.38),(.15,.44),(.085,.47),(.07,.48)],(0,0,0),m,sp,sy=.72)
            lathe([(.188,-.05),(.198,-.03),(.198,.01),(.19,.025)],(0,0,0),d,sp,sy=.73)
            lathe([(.095,.455),(.112,.47),(.108,.505),(.088,.515),(.075,.5)],(0,0,0),d,sp,sy=.9)
            # pattern: снежинки-ромбы на груди
            w=mat('knit_w','#f3e6cf',.9,sheen=.4,bump=('knit',16,.6))
            for i in range(-3,4):
                a=i*.27; y=-.72*.213*math.cos(a); x=.213*math.sin(a); box((.034,.012,.034),(x,y-.002,.27),w,sp,(0,pi/4,a*.8),.005); 
                a+=.135
                if i<3: box((.016,.01,.016),(.21*math.sin(a),-.72*.21*math.cos(a)-.002,.225),w,sp,(0,pi/4,a*.8),.003)
            leg=mat('jeans','#2c3a5a',.9,bump=('noise',120,.3)); sh=mat('shoe','#3a2419',.5)
        elif k=='zina':
            m=mat('dress','#3f8f78',.8,sheen=.4,bump=('noise',160,.25)); s.slv=m; s.cuff=mat('cuffz','#f4ead8',.8,bump=('knit',20,.5))
            lathe([(.0,-.5),(.27,-.5),(.265,-.47),(.22,-.2),(.165,-.0),(.15,.06),(.17,.17),(.185,.28),(.178,.37),(.13,.44),(.07,.475)],(0,0,0),m,sp,sy=.78)
            ap=mat('apron','#d4452f',.8,bump=('noise',140,.3)); dot=mat('dot','#fff3dd',.8)
            # фартук: дуга перед телом
            def shell(z0,z1,a0,rs,mm,off=.008):
                vs=[];fs=[];n=14;q=10
                for j in range(q+1):
                    z=z0+(z1-z0)*j/q; r=rs(z)
                    for i in range(n+1): a=-a0+2*a0*i/n; vs.append(((r+off)*math.sin(a),-.78*(r+off)*math.cos(a)-.002,z))
                for j in range(q):
                    for i in range(n): b=j*(n+1)+i; fs.append((b,b+1,b+n+2,b+n+1))
                me=bpy.data.meshes.new('ap'); me.from_pydata(vs,[],fs); o=bpy.data.objects.new('ap',me); link(o,sp,mm); smooth(o); g=o.modifiers.new('t','SOLIDIFY'); g.thickness=.008; return o
            P=[(-.5,.27),(-.2,.22),(0,.165),(.06,.15),(.17,.17),(.28,.185),(.37,.178)]
            def rs(z):
                for (a,b),(c,d_) in zip(P,P[1:]):
                    if a<=z<=c: return b+(d_-b)*(z-a)/(c-a)
                return .17
            shell(-.44,.05,1.05,rs,ap); shell(.05,.31,.62,rs,ap)
            lathe([(.158,.035),(.164,.045),(.164,.075),(.156,.085)],(0,0,0),ap,sp,sy=.8)
            for z in (-.38,-.29,-.2,-.11,.12,.2,.27):
                for i in range(-4,5):
                    a=i*.2+(.1 if int(z*100)%2 else 0)
                    if abs(a)>(.9 if z<.05 else .5): continue
                    r=rs(z)+.013; ball((.009,.004,.009),(r*math.sin(a),-.78*r*math.cos(a)-.007,z),dot,sp,(0,0,a),12)
            lathe([(.085,.45),(.105,.455),(.115,.475),(.09,.49),(.07,.485)],(0,0,0),s.cuff,sp,sy=.9)
            # бусы
            red=mat('bead','#b01e2a',.25,coat=.6)
            for i in range(13): a=-1.2+2.4*i/12; ball(.0125,(.112*math.sin(a),-.122*math.cos(a)-.012,.445-.045*math.cos(a)),red,sp,seg=14)
            leg=mat('stock','#c79a78',.7); sh=mat('shoez','#5b2320',.4,coat=.3)
        else:
            c='#46586e' if k=='miron' else '#6b4a35'
            m=mat('coat_'+k,c,.9,sheen=.6,bump=('noise',200,.4) if k=='miron' else ('knit',13,.9)); s.slv=m; s.cuff=mat('cuff_'+k,'#35445a' if k=='miron' else '#4d3323',.9,sheen=.5,bump=('knit',20,.8))
            z0=-.36 if k=='miron' else -.1
            lathe([(.0,z0),(.225,z0),(.225,z0+.02),(.205,0),(.21,.12),(.222,.27),(.212,.37),(.155,.44),(.08,.475)],(0,0,0),m,sp,sy=.74)
            if k=='miron':
                sc=mat('scarf','#b8322c',.9,sheen=.6,bump=('knit',18,.9)); tube([(.1*math.cos(a),.09*math.sin(a),.475+.012*math.sin(a*2)) for a in [2*pi*i/12 for i in range(12)]],.036,sc,sp,cyc=True); tube([(.03,-.12,.46),(.05,-.165,.36),(.055,-.175,.24),(.055,-.17,.16)],.03,sc,sp)
                lp=mat('lapel','#35445a',.9,sheen=.5)
                for z in (.27,.12,-.03,-.18): ball((.017,.008,.017),(-.03,-.168-(.004 if z<.1 else 0),z),mat('btn','#c99b3a',.3,metal=.9),sp,seg=16)
                tube([(-.005,-.166,.34),(-.005,-.168,.1),(-.005,-.158,-.05),(-.005,-.172,-.34)],.004,lp,sp)
            else:
                sh_=mat('shirt','#e9dfcb',.8,bump=('noise',200,.2)); lathe([(.075,.43),(.1,.45),(.105,.49),(.082,.51),(.07,.5)],(0,0,0),sh_,sp,sy=.92)
                me=bpy.data.meshes.new('v'); me.from_pydata([(-.085,-.085,.475),(.085,-.085,.475),(.045,-.158,.36),(0,-.172,.25),(-.045,-.158,.36),(0,-.15,.43)],[],[(0,5,4),(1,2,5),(5,2,3,4)]); smooth(link(bpy.data.objects.new('v',me),sp,sh_))
                ti=mat('tie','#7d1f2b',.8,sheen=.5,bump=('knit',26,.6)); ball((.02,.016,.018),(0,-.135,.462),ti,sp); tube([(0,-.142,.45,.7),(0,-.165,.38,1),(0,-.178,.3,1.25),(0,-.18,.24,1.3)],.017,ti,sp)
                cf=s.cuff
                for sg in (-1,1): tube([(sg*.085,-.06,.475),(sg*.06,-.135,.41),(sg*.018,-.168,.3),(sg*.012,-.165,.1),(sg*.012,-.158,-.08)],.013,cf,sp)
                for z in (.24,.13,.02): ball((.013,.007,.013),(.012,-.176,z),mat('btn2','#2b1a10',.35),sp,seg=16)
            leg=mat('trouser','#33343c',.9,bump=('noise',150,.3)); sh=mat('shoe2','#1d1512',.35,coat=.3)
        if legs:
            for sg in (-1,1):
                tube([(sg*.085,0,.78),(sg*.09,-.005,.45),(sg*.09,0,.08)],.075 if k!='zina' else .045,leg,s.root); ball((.062,.125,.05),(sg*.092,-.045,.045),sh,s.root); 
    # ---------- head
    def build_head(s,R):
        k=s.k; H=s.head; big=k in('miron','old')
        nose={'tim':[((.03,.042,.032),(0,-.185,-.02),(0,0,0)),((.018,.03,.05),(0,-.17,.02),(.25,0,0))],'zina':[((.024,.032,.025),(0,-.18,-.022),(0,0,0)),((.014,.02,.04),(0,-.168,.012),(.25,0,0))]}.get(k,[((.043,.055,.044),(0,-.195,-.022),(0,0,0)),((.024,.036,.065),(0,-.175,.025),(.3,0,0))])
        P=[((.165,.168,.18),(0,0,.045),(0,0,0)),((.148,.15,.13),(0,-.018,-.075),(0,0,0)),((.06,.05,.045),(0,-.128,-.158),(0,0,0))]+nose
        ch={'tim':.052,'zina':.06,'miron':.055,'old':.062}[k]
        for sg in (-1,1):
            P+=[((ch*1.05,.058,.058),(sg*.076,-.088,-.05),(0,0,0)),((.022,.04,.052),(sg*.172,.005,-.0),(0,0,sg*.35)),((.05,.028,.02),(sg*.066,-.146,.078),(0,0,sg*-.25))]
        P.append(((.062,.062,.13),(0,.02,-.2),(0,0,0)))
        me=blend(P,.0085,13,'head_'+k); me.materials.clear(); me.materials.append(s.sk); o=bpy.data.objects.new('hd',me); link(o,H); s.hd=o; s.mv.append(o)
        s.bvh=BVHTree.FromPolygons([v.co.copy() for v in me.vertices],[tuple(p.vertices) for p in me.polygons])
        # румянец
        # глаза
        wh=mat('eyew','#f7f2ea',.18,coat=.8,sss=.1); ir=mat('iris_'+k,{'tim':'#4a7a3c','zina':'#3f7fb0'}.get(k,'#6a4a2a'),.25,coat=1); pu=mat('pupil','#050505',.1,coat=1); gl=mat('glint','#ffffff',.1,emit=2.5)
        s.eyes=[];s.lids=[];s.brows=[]; er=.041 if k!='zina' else .044; s.er=er
        ls=mat('lash','#1c100c',.6)
        for sg in (-1,1):
            e=empty('eye',H,(sg*.066,-.128,.026)); ball(er,(0,0,0),wh,e); 
            ball((er*.53,er*.18,er*.53),(0,-er*.88,0),ir,e,seg=24); ball((er*.28,er*.1,er*.28),(0,-er*1.03,0),pu,e,seg=20); s.eyes.append(e)
            s.gls=getattr(s,'gls',[])+[ball(er*.085,(sg*.066-.013,-.128-er*1.1,.026+.014),gl,H,seg=10)]
            for up in (1,0):
                ld=empty('lid',H,(sg*.066,-.128,.026)); vs=[];fs=[];n=20;q=8;r=er*1.09
                for j in range(q+1):
                    el=(j/q)*pi/2
                    for i in range(n+1):
                        az=-pi/2+pi*i/n; vs.append((r*math.sin(az)*math.cos(el),-r*math.cos(az)*math.cos(el),r*math.sin(el)*(1 if up else -1)))
                for j in range(q):
                    for i in range(n): b=j*(n+1)+i; f=(b,b+1,b+n+2,b+n+1); fs.append(f if up else f[::-1])
                m2=bpy.data.meshes.new('lid'); m2.from_pydata(vs,[],fs); lo=bpy.data.objects.new('lid',m2); link(lo,ld,s.sk); smooth(lo); g=lo.modifiers.new('t','SOLIDIFY'); g.thickness=.003; g.offset=1
                if up: tube([(r*1.02*math.sin(a),-r*1.02*math.cos(a),0,(.6 if abs(a)>1.3 else 1)) for a in [-1.45+2.9*i/8 for i in range(9)]],.0042 if k=='zina' else .0026,ls if k!='old' else s.sk,ld)
                if up and k=='zina':
                    for a in (.75,1.0,1.25): 
                        a*=sg; tube([(r*math.sin(a),-r*math.cos(a),0),(r*1.32*math.sin(a),-r*1.3*math.cos(a),.013,.3)],.0028,ls,ld)
                s.lids.append((ld,up)); s.mv.append(lo)
        hc={'tim':'#3a2114','zina':'#7a3f1c','miron':'#33241c','old':'#d9d6d0'}[k]; hm=mat('hair_'+k,hc,.5,sheen=.3,bump=('noise',60,.4),spec=.6); s.hm=hm
        for sg in (-1,1):
            b=empty('brow',H,(sg*.068,-.166,.1)); th=.009 if k=='tim' else .006 if k=='zina' else .014
            tube([(-sg*.036,-.006,-.004,.75),(-sg*.012,-.012,.006,1.1),(sg*.016,-.003,.009,1),(sg*.04,.02,-.004,.45)],th,hm,b); s.brows.append((b,sg))
        s.hair(R,hm)
        # рот
        s.min=mat('mouthin','#3a0d10',.5); s.lip=mat('lip_'+k,{'zina':'#c23a3a','tim':'#c47a62'}.get(k,'#b87862'),.4,sss=.2,coat=.15); s.tee=mat('teeth','#f6efe2',.25,coat=.5); s.ton=mat('tongue','#c2525a',.4,sss=.2)
        s.mo=bpy.data.objects.new('mouth',bpy.data.meshes.new('mouth')); link(s.mo,H); 
        for q in (s.min,s.tee,s.ton): s.mo.data.materials.append(q)
        s.lp=tube([(0,0,0)]*20,.0068 if k!='zina' else .0085,s.lip,H,cyc=True); s.mv.append(s.mo); s.mz=-.098 if not big else -.105
        if big:
            mu=s.hm
            for sg in (-1,1): 
                for j in range(3): tube([(sg*.004,-.196+.004*j,-.066-.006*j,.7),(sg*.035,-.192+.006*j,-.07-.008*j,1.25),(sg*.07,-.166+.006*j,-.084-.008*j,1.05),(sg*.1,-.13+.004*j,-.098-.01*j+(.012 if k=='miron' else -.004),.3)],.0135,mu,H)
        if k=='old':
            g=mat('glasses','#4a3218',.3,metal=.3,coat=.4)
            for sg in (-1,1): 
                tube([(sg*.068+.052*math.cos(a),-.193+.006*abs(math.cos(a)),.024+.046*math.sin(a)) for a in [2*pi*i/20 for i in range(20)]],.0042,g,H,cyc=True); tube([(sg*.12,-.186,.03),(sg*.165,-.1,.03),(sg*.178,.0,.03)],.0038,g,H)
            tube([(-.017,-.196,.03),(0,-.205,.038),(.017,-.196,.03)],.0042,g,H)
            wr=mat('wr','#c98f6c',.6,sss=.3)
            for z,w in ((.125,.06),(.145,.05)):
                tube([s.surf(x,z,.0005) for x in (-w,-w/2,0,w/2,w)],.0022,wr,H)
    def surf(s,x,z,off=0):
        h=s.bvh.ray_cast(V((x,-.6,z)),V((0,1,0)))
        if h[0] is None: return (x,-.1,z)
        p=h[0]+h[1]*off; return (p.x,p.y,p.z)
    def lock(s,az,el,L,w,comb,m,R,lift=.0,n=5,base=.172):
        """прядь: корень на черепе (az вокруг z, 0=лоб), ведётся вдоль поверхности в направлении comb"""
        pts=[]; d=V((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el))); c=V((0,.004,.045)); q=V((1.0,1.0,1.06))
        for i in range(n):
            f=i/(n-1); r=base+lift*math.sin(f*pi*.8)+.006; p=V((d.x*q.x,d.y*q.y,d.z*q.z))*r+c; pts.append((*p,[.75,1.15,1.1,.8,.12][i] if n==5 else 1-f*.8))
            t=V(comb(d)); t=t-d*t.dot(d); 
            if t.length>1e-4: d=(d+t.normalized()*(L/(n-1)/base)).normalized()
        return tube(pts,w,m,s.head,'lock',res=3)
    def hair(s,R,m):
        k=s.k
        if k=='tim':
            ball((.176,.174,.17),(0,.018,.068),m,s.head)
            for i in range(120):
                el=R.uniform(.25,1.5); az=R.uniform(-pi,pi)
                if abs(az)<1.15 and el<.62: el=R.uniform(.62,1.1)
                if abs(az)>1.15 and R.random()<.35: el=R.uniform(-.25,.3); 
                if 1.15<abs(az)<1.9 and el<.12: el=.2
                j=R.uniform(-.5,.5)
                s.lock(az,el,R.uniform(.07,.12),R.uniform(.012,.018),(lambda d,j=j:(j+.55,-.5+j*.4,-.35)) if abs(az)<1.5 else (lambda d,j=j:(j*.5,.2,-1)),m,R,R.uniform(.012,.032))
            for a in (-.5,-.25,0,.25,.5,.7): s.lock(a,.82,.1,.017,lambda d,a=a:(.7,-.6,-.12),m,R,.04)
        elif k=='zina':
            ball((.177,.176,.176),(0,.016,.062),m,s.head)
            for i in range(26): s.lock(-1.3+2.6*i/25,.70+.03*(i%3),.17,.0145,lambda d:(d.x*.6,1,.75),m,R,.012)
            for i in range(130):
                az=R.uniform(-pi,pi); el=R.uniform(-.1,1.45)
                if abs(az)<1.2 and el<.78: el=R.uniform(.78,1.2)
                if abs(az)<1.75 and el<.35: el=.38
                s.lock(az,el,R.uniform(.1,.16),R.uniform(.011,.016),lambda d:(0.0,1,.35),m,R,.007)
            for i in range(9):  # чёлка набок
                s.lock(-.55+i*.1,.95-.02*i,.13,.015,lambda d:(-1 if d.x<.02 else 1,-.15,-.35),m,R,.018)
            for t in range(4):  # пучок
                pr=.062-.013*t; tube([(pr*math.cos(a),.155+.02*t,.17+pr*math.sin(a)) for a in [2*pi*i/10+t for i in range(10)]],.026,m,s.head,cyc=True)
            for sg in (-1,1): tube([(sg*.158,-.075,.08),(sg*.178,-.07,.02),(sg*.172,-.072,-.05),(sg*.18,-.08,-.09,.3)],.009,m,s.head); ball(.011,(sg*.182,-.012,-.062),mat('ear','#e8c35a',.2,metal=1),s.head,seg=14)
        elif k=='miron':
            for i in range(60):
                az=R.choice((-1,1))*R.uniform(1.3,pi); s.lock(az,R.uniform(-.2,.3),R.uniform(.05,.09),.013,lambda d:(0,.4,-1),m,R,.004)
            c=mat('cap','#5a4a3a',.95,sheen=.6,bump=('noise',170,.6)); ball((.2,.215,.075),(0,.005,.165),c,s.head,(.12,0,0)); lathe([(.178,.1),(.186,.105),(.186,.145),(.176,.15)],(0,.008,0),c,s.head,sy=1.02); ball((.13,.085,.014),(0,-.19,.112),c,s.head,(.18,0,0)); ball(.013,(0,.0,.243),c,s.head,seg=14)
        else:
            ball((.172,.168,.15),(0,.04,.055),m,s.head)
            for i in range(120):
                az=R.choice((-1,1))*R.uniform(.95,pi); el=R.uniform(-.25,1.0)
                if abs(az)<1.5: el=R.uniform(.25,.8)
                s.lock(az,el,R.uniform(.07,.12),R.uniform(.011,.016),lambda d:(0,.8,-.6),m,R,R.uniform(.004,.016))
            for i in range(22): s.lock(-.8+i*.075,R.uniform(.88,1.05),.15,.012,lambda d:(.45,1,.3),m,R,.012)
    # ---------- arms
    def build_arms(s):
        s.arm=[];s.hand=[]; r=.054 if s.k!='zina' else .046
        for sg in (-1,1):
            a=tube([(0,0,0)]*7,r,s.slv,None,'arm'); cu=tube([(0,0,0)]*3,r*.93,s.cuff,None,'cuff',sm=False); s.arm.append(a); 
            h=empty('hand',None); pz=(.036,.017,.042)
            hs={}
            for nm in ('open','grip'):
                P=[(pz,(0,0,-.03),(0,0,0)),((.021,.019,.035),(0,0,.01),(0,0,0))]
                for i in range(4):
                    x=-.026+i*.0173; L=[.036,.042,.04,.031][i]; cl=.25 if nm=='open' else 1.0
                    P.append(((.0092,.0095,L*.55),(x,-.006-.01*cl,-.075-L*.25+.01*cl),(cl*.45,0,(i-1.5)*.02)))
                    P.append(((.0086,.0088,L*.5),(x,-.014-.03*cl,-.098-L*.3+.042*cl),(cl*1.6,0,0)))
                P.append(((.0115,.012,.034),(-sg*.04,-.016-(.014 if nm=='grip' else 0),-.03),(-.5,sg*-.5,0)))
                P=[(tuple(q*1.28 for q in a),tuple(q*1.28 for q in b),c) for a,b,c in P]; me=blend(P,.006,3,'hand'); me.materials.clear(); me.materials.append(s.sk); o=bpy.data.objects.new('hand_'+nm,me); link(o,h); hs[nm]=o
            s.hand.append((h,hs,sg)); a['cuff']=cu.name; s.mv+=[a,cu,hs['open'],hs['grip']]
    def pose(s,p):
        """lean(x fwd,y side,z twist) yaw pitch roll eye(x,z) blink brow browr mouth(o,w,sm) L/R target world + hrot; gL/gR grip"""
        lean=p.get('lean',(0,0,0)); s.spine.rotation_euler=(lean[0],lean[1],lean[2]); s.spine.location.z=.74+p.get('breath',0)
        s.neck.rotation_euler=(-lean[0]*.4+p.get('pitch',0)*.35,p.get('roll',0)*.4,p.get('yaw',0)*.35); s.head.rotation_euler=(p.get('pitch',0)*.65,p.get('roll',0)*.6,p.get('yaw',0)*.65)
        ex,ez=p.get('eye',(0,0)); 
        for e in s.eyes: e.rotation_euler=(-ez,0,ex)
        bl=p.get('blink',0); wd=p.get('wide',0); sq=p.get('squint',0)
        for g in s.gls: g.hide_render=bl>=.55
        base=.52+.3*wd-.18*sq+ez*.5
        for ld,up in s.lids:
            if up: ld.rotation_euler=(-base*(1-bl)+.12*bl+(0),0,0)
            else: ld.rotation_euler=((.62-.3*sq-ez*.3)*(1-bl)+.02*bl,0,0)
        br=p.get('brow',0); bt=p.get('browt',0)
        for b,sg in s.brows: b.location.z=.1+br*.022+(0.0 if s.k!='old' else .012); b.location.y=-.166+max(0,br)*.006; b.rotation_euler=(0,sg*bt*.35,0)
        s.mouth(*p.get('mouth',(0,.5,.2)))
        bpy.context.view_layer.update()
        for i,(h,hs,sg) in enumerate(s.hand):
            key='RL'[i]  # sg=-1 => правая рука персонажа (слева в кадре)
            g=p.get('g'+key,0); hs['open'].hide_render=bool(g); hs['grip'].hide_render=not g
            sh=s.spine.matrix_world@V((sg*(.175 if s.k!='zina' else .15),0,.385)); t=p.get(key)
            if t is None: t=s.spine.matrix_world@V((sg*.27,-.06,-.03))
            else: t=V(t)
            l1,l2=.235,.225; d=t-sh; L=min(d.length,l1+l2-.004); d=d.normalized(); t=sh+d*L; a=(l1*l1-l2*l2+L*L)/(2*L); hh=math.sqrt(max(0,l1*l1-a*a))
            pole=s.spine.matrix_world.to_3x3()@V((sg*.75,.45,-.75)); pole=(pole-d*pole.dot(d)).normalized(); el=sh+d*a+pole*hh
            inn=s.spine.matrix_world@V((sg*.09,0,.36))
            w=t; u=(w-el).normalized(); w0=w-u*.012
            settube(s.arm[i],[(*inn,1.0),(*sh.lerp(el,.12),1.18),(*sh.lerp(el,.62),1.02),(*el,1.02),(*el.lerp(w,.3),.96),(*el.lerp(w,.75),.84),(*w0,.78)])
            cu=bpy.data.objects[s.arm[i]['cuff']]; settube(cu,[(*(w-u*.035),.82),(*(w-u*.01),.9),(*(w+u*.012),.8)])
            hr=p.get('h'+key)
            z=-u; fw=s.spine.matrix_world.to_3x3()@V((0,-1,0)) if hr is None else V(hr)   # куда смотрит ладонь
            y=-(fw-z*fw.dot(z)); y=y.normalized() if y.length>1e-3 else V((0,1,0)); x=y.cross(z).normalized()
            h.matrix_world=Matrix(((x.x,y.x,z.x,w.x+u.x*.03),(x.y,y.y,z.y,w.y+u.y*.03),(x.z,y.z,z.z,w.z+u.z*.03),(0,0,0,1)))
        bpy.context.view_layer.update()
    def mouth(s,o,w,sm):
        W=.03+.034*w; hu=.0015+.013*o; hd=.0015+.034*o; z0=s.mz; N=20; out=[]
        for i in range(N):
            a=2*pi*i/N; c,q=math.cos(a),math.sin(a); x=W*c; z=z0+(hu*q if q>0 else hd*q)*(abs(math.sin(a))**.0)+sm*.016*(c*c)-sm*.004; out.append((x,z))
        settube(s.lp,[(*s.surf(x,z,.001),(1.0 if abs(x)<W*.8 else .7)) for x,z in out])
        vs=[];fs=[];mi=[]
        def fan(P,off,m):
            cx=sum(p[0] for p in P)/len(P); cz=sum(p[1] for p in P)/len(P); b=len(vs); vs.append(s.surf(cx,cz,off))
            for r in (.5,1):
                for x,z in P: vs.append(s.surf(cx+(x-cx)*r,cz+(z-cz)*r,off))
            n=len(P)
            for i in range(n): j=(i+1)%n; fs.append((b,b+1+i,b+1+j)); fs.append((b+1+i,b+1+n+i,b+1+n+j,b+1+j)); mi.extend((m,m))
        fan(out,.0012,0)
        if o>.18:
            top=[p for p in out if p[1]>=z0+sm*.004-.0001]; tt=[(x*.86,z-.001) for x,z in out[1:N//2]]; low=[(x,z-min(.0105,(hu+hd)*.45)*math.sin(2*pi*(i+1)/N)**.6) for i,(x,z) in enumerate(tt)][::-1]; fan(tt+low,.0022,1)
        if o>.4: fan([(W*.55*math.cos(2*pi*i/12),z0-hd*.68+hd*.26*math.sin(2*pi*i/12)) for i in range(12)],.0022,2)
        me=s.mo.data; me.clear_geometry(); me.from_pydata(vs,[],fs); me.polygons.foreach_set('material_index',mi); me.polygons.foreach_set('use_smooth',[True]*len(fs)); me.update()
