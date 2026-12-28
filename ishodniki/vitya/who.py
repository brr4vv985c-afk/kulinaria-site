import sys; sys.path.insert(0,'/tmp/claude-0/s/358537208412/scratchpad/b3/src')
import char as CH; from char import *; from kit import _M
B='/tmp/claude-0/s/358537208412/scratchpad/b6/'
def ep(name,parent=None,loc=(0,0,0)): return empty(name,parent,loc)
class Vit(Ch):
    def __init__(s,loc=(0,0,0),rz=0):
        SKIN['tim']='#eeb48f'; mat('hair_tim','#c4561b',.55,sheen=.4,bump=('noise',60,.5)); mat('iris_tim','#3f7fb8',.25,coat=1); mat('lip_tim','#b9654f',.4,sss=.2)
        s.k='tim'; s.root=empty('vit',None,loc); s.root.rotation_euler.z=rz; s.mv=[]; R=random.Random(7)
        s.sk=mat('skin_tim',SKIN['tim'],.5,sss=.35,bump=('noise',90,.12),spec=.4)
        s.spine=empty('spine',s.root,(0,0,.74)); s.neck=empty('neck',s.spine,(0,0,.47)); s.head=empty('head',s.neck,(0,-.01,.27)); s.head.scale=(1.24,)*3
        s.body(); s.build_head(R); s.beard(); s.build_arms(); s.mitts(); s.legs(); s.pose({})
    def body(s):
        m=mat('puff','#2f6fd6',.42,sheen=.35,bump=('noise',26,.35),coat=.15); s.slv=m; s.cuff=mat('puffc','#b5402c',.85,sheen=.5,bump=('knit',20,.8)); sp=s.spine
        P=[(.0001,-.13),(.17,-.13),(.20,-.115)]
        for i in range(5):
            z=-.10+i*.108; r=[.222,.236,.24,.232,.205][i]
            for j in range(9): a=pi*j/8; P.append((r-.034+.036*math.sin(a),z+.108*j/8))
        P+=[(.15,.46),(.10,.475),(.07,.48)]; lathe(P,(0,0,0),m,sp,56,sy=.80)
        lathe([(.10,.43),(.135,.44),(.15,.475),(.145,.52),(.12,.54),(.095,.52)],(0,0,0),m,sp,40,sy=.95)
        tube([(0,-.196,.42),(0,-.212,.2),(0,-.205,-.1)],.008,mat('zip','#5a3a10',.4,metal=.6),sp)
        sc=mat('scarfv','#b5402c',.9,sheen=.6,bump=('knit',18,.9)); tube([(.128*math.cos(a),.118*math.sin(a),.515+.012*math.sin(a*2)) for a in [2*pi*i/12 for i in range(12)]],.043,sc,sp,cyc=True)
        for sg in(-1,1): box((.10,.02,.085),(sg*.115,-.178,.03),m,sp,rot=(0,0,sg*.45),bev=.012)
        # рюкзак
        s.bag=empty('bag',sp); g=mat('bag','#2f6f73',.8,bump=('noise',90,.4)); d=mat('bagd','#7a4a24',.6)
        box((.34,.19,.46),(0,.29,.20),g,s.bag,bev=.06); box((.24,.08,.18),(0,.41,.08),g,s.bag,bev=.035); cyl(.075,.44,(0,.29,.50),mat('mat','#c8552f',.8,sheen=.4),s.bag,rot=(0,pi/2,0),bev=.02)
        for x in(-.1,.1): tube([(x,.40,.42),(x,.40,.2),(x,.40,-.02)],.012,d,s.bag)
        for sg in(-1,1): tube([(sg*.12,.20,.42),(sg*.14,.05,.475),(sg*.135,-.13,.40),(sg*.135,-.20,.25),(sg*.15,-.16,.1),(sg*.19,.0,.0),(sg*.14,.2,.0)],.017,d,s.bag)
    def hair(s,R,m):
        k=mat('beanie','#c9302a',.9,sheen=.6,bump=('knit',15,.9)); H=s.head
        ball((.170,.168,.16),(0,.02,.05),m,H)
        lathe([(.187,.105),(.196,.12),(.197,.165),(.188,.185),(.178,.215),(.155,.255),(.115,.288),(.06,.306),(.0001,.31)],(0,.012,0),k,H,48,sy=1.0)
        lathe([(.183,.092),(.203,.096),(.210,.118),(.209,.155),(.201,.172),(.185,.17)],(0,.012,0),mat('beanie2','#e8dccb',.9,sheen=.6,bump=('knit',22,.9)),H,48)
        pm=mat('pom','#f4ece0',.95,sheen=.8); 
        for i in range(70):
            a,b=R.uniform(0,2*pi),R.uniform(-1,1); c=math.sqrt(1-b*b); d=V((c*math.cos(a),c*math.sin(a),b)); tube([tuple(V((0,.012,.345))+d*.012),tuple(V((0,.012,.345))+d*.052)],.011,pm,H,res=1,sm=False)
        for sg in(-1,1):
            for i in range(9): s.lock(sg*R.uniform(1.25,2.7),R.uniform(-.1,.25),.08,.014,lambda d:(0,.1,-1),m,R,.008)
        for i in range(7): s.lock(-.7+i*.22,.52,.07,.014,lambda d,i=i:(.5 if i%2 else -.2,-.2,-.6),m,R,.018)
    def beard(s):
        m=s.hm; H=s.head; R=random.Random(3)
        for j in range(5):
            z0=-.142-.013*j; pts=[]
            for i in range(13): 
                x=-.158+.316*i/12; q=abs(x/.158); z=z0+q**2.4*(.13+.012*j); p=V(s.surf(x*(1-.05*j),max(z,-.17),.006+.006*j)); p.z=z; p.y-=.012*(1-q)*(1+.4*j); pts.append((*p,.75+.5*(1-q)))
            tube(pts,.0165,m,H)
        for i in range(46):
            x=R.uniform(-.135,.135); q=abs(x/.158); z=-.14+q**2.4*.13-R.uniform(0,.03); p=V(s.surf(x,max(z,-.165),.014)); L=.05*(1-q*.5); tube([(p.x,p.y,p.z,.9),(p.x*1.02,p.y-.012,p.z-L*.5,1),(p.x*.9+R.uniform(-.01,.01),p.y+.004,p.z-L,.2)],.0125,m,H,res=2)
        for sg in(-1,1):
            for j in range(2): tube([(sg*.004,-.194+.004*j,-.063-.006*j,.7),(sg*.035,-.192+.006*j,-.068-.008*j,1.15),(sg*.066,-.168+.006*j,-.084-.008*j,1.),(sg*.088,-.142,-.098-.01*j,.35)],.0125,m,H)
    def mitts(s): pass
    def legs(s):
        t=mat('trv','#4a4038',.9,bump=('noise',120,.35)); b=mat('boot','#6b3d20',.55,bump=('noise',60,.3)); f=mat('fur','#efe4d2',.95,sheen=.8); so=mat('sole','#2a1c14',.8); s.lg=[]
        for sg in(-1,1):
            l=tube([(0,0,0)]*5,.088,t,s.root,'leg'); e=empty('boot',s.root); o=bpy.data.objects.new('bt',blend([((.078,.085,.105),(0,.02,.13),(0,0,0)),((.076,.135,.062),(0,-.055,.068),(0,0,0))],.012,5)); link(o,e,b); ball((.083,.15,.03),(0,-.045,.022),so,e); lathe([(.07,.0),(.098,.012),(.104,.035),(.095,.058),(.07,.066)],(0,.02,.185),f,e,28); s.lg.append((l,e,sg)); s.mv.append(l)
    def pose(s,p):
        super().pose(p); hz=s.spine.location.z; 
        for (l,e,sg),k in zip(getattr(s,'lg',[]),'RL'):
            fx,fy,fz,fp=p.get('F'+k,(sg*.1,0,0,0)); hip=V((sg*.09,0,hz-.02)); an=V((fx,fy+.02,fz+.20)); d=an-hip; L=.29; D=min(d.length,.578); d=d.normalized(); h=math.sqrt(max(0,L*L-(D/2)**2)); kn=hip+d*D/2; po=V((sg*.12,-1,.15)); po=(po-d*po.dot(d)).normalized(); kn+=po*h; an=hip+d*D
            settube(l,[(*hip,1.05),(*hip.lerp(kn,.5),1.),(*kn,.93),(*kn.lerp(an,.5),.88),(*an,.8)]); e.location=an-V((0,.02,.20)); e.rotation_euler=(fp,0,sg*.12)
        bpy.context.view_layer.update()
    def swing(s,a): return None
class Cat:
    def __init__(s,loc,rz=0,sc=1.):
        s.root=empty('cat',None,loc); s.root.rotation_euler.z=rz; s.root.scale=(sc,)*3; s.sc=sc; g=mat('catg','#6f747c',.9,sheen=.8,bump=('noise',130,.5),var=.18); w=mat('catw','#f3eee6',.9,sheen=.8,bump=('noise',130,.4)); r=s.root
        link(bpy.data.objects.new('cb',blend([((.115,.13,.14),(0,.05,.13),(0,0,0)),((.09,.09,.14),(0,-.02,.21),(0,0,0)),((.055,.08,.07),(-.085,.02,.07),(0,0,0)),((.055,.08,.07),(.085,.02,.07),(0,0,0))],.01,5)),r,g)
        ball((.062,.03,.085),(0,-.093,.20),w,r)
        for sg in(-1,1): tube([(sg*.04,-.07,.22),(sg*.042,-.095,.12),(sg*.042,-.10,.03)],.027,g,r); ball((.031,.04,.024),(sg*.043,-.118,.022),w,r)
        s.h=empty('ch',r,(0,-.045,.375)); H=s.h; link(bpy.data.objects.new('chd',blend([((.10,.09,.085),(0,0,0),(0,0,0)),((.05,.04,.035),(0,-.07,-.025),(0,0,0)),((.03,.015,.045),(-.062,.0,.085),(0,-.35,0)),((.03,.015,.045),(.062,.0,.085),(0,.35,0))],.007,4)),H,g)
        ball((.036,.018,.026),(0,-.098,-.03),w,H); ball((.011,.008,.008),(0,-.118,-.014),mat('cnose','#d77a7a',.4),H,seg=14); s.ey=[]
        for sg in(-1,1):
            e=empty('ce',H,(sg*.040,-.078,.016)); ball((.024,.013,.024),(0,0,0),mat('ceye','#e8c23a',.15,coat=1),e,seg=20); ball((.009,.006,.019),(0,-.010,0),mat('pupil','#050505',.1,coat=1),e,seg=14); s.ey.append(e)
            for k in(-1,0,1): tube([(sg*.03,-.108,-.03),(sg*.11,-.10,-.03+k*.018)],.0013,w,H,sm=False,res=1)
        s.tail=tube([(0,0,0)]*6,.026,g,r); s.pose(0)
    def pose(s,t,bl=0,yaw=0,pit=0):
        a=.5*math.sin(t*2.2); settube(s.tail,[(.06,.13,.05),(.17,.12,.04),(.24,.02,.05),(.25+.02*a,-.07,.08+.02*a),(.22+.05*a,-.12,.13+.03*a),(.19+.07*a,-.13,.19,.6)]); s.h.rotation_euler=(pit,0,yaw)
        for e in s.ey: e.scale.z=1-.92*bl
