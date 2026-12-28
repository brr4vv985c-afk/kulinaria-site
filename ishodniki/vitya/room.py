from fir import *; from kit import _M
T0=dict(floor=8.875,loft=11.125,bed=12.375,stove=19.0,gar=23.25,kit=25.25,win=28.5,rug=29.375,cat=31.0)
def setem(m,v):
    q=m.node_tree.nodes.get('Principled BSDF')
    if q: q.inputs['Emission Strength'].default_value=v
class Room:
    def __init__(s):
        s.I=[]; s.fx=[]; R=random.Random(4); s.br=[bmesh_branch('br%d'%i,i,1.,dens=1.) for i in range(4)]
        dk=mat('dark','#08140c',1.); g=empty('walls')
        # задняя тёмная оболочка
        vs=[];fs=[];n=28;q=10
        for j in range(q+1):
            z=-.1+5.2*j/q; r=1.95*(1-max(0,z-1.2)/6.2)
            for i in range(n+1): a=-.35+(pi+.7)*i/n; vs.append((r*math.cos(a),.05+r*.95*math.sin(a),z))
        for j in range(q):
            for i in range(n): b=j*(n+1)+i; fs.append((b,b+1,b+n+2,b+n+1))
        me=bpy.data.meshes.new('sh'); me.from_pydata(vs,[],fs); link(bpy.data.objects.new('sh',me),g,dk)
        # ветви стен: корень у оболочки, свисают вниз и внутрь
        for i in range(210):
            z=R.uniform(.15,4.6); a=R.uniform(-.25,pi+.25); r=1.80*(1-max(0,z-1.2)/6.2); 
            p=(r*math.cos(a),.05+r*.95*math.sin(a),z); t=a+pi/2*R.choice((-1,1))+R.uniform(-.5,.5)*1.
            inst(R.choice(s.br),p,(R.uniform(-.5,.5),R.uniform(.35,1.15),t),R.uniform(.55,.85),g)
        # рама спереди
        for sg in(-1,1):
            for i in range(26):
                z=.25+4.6*i/25+R.uniform(-.1,.1); x=sg*(1.62-.10*max(0,z-2.2)); inst(R.choice(s.br),(x,-1.0+R.uniform(-.3,.3),z),(R.uniform(-.4,.4),R.uniform(.55,1.0),(pi if sg>0 else 0)+R.uniform(-.5,.5)),R.uniform(.5,.72),g)
        for i in range(24): x=-1.4+2.8*i/23; inst(R.choice(s.br),(x,-.9+R.uniform(-.3,.4),4.75-.12*abs(x)),(R.uniform(-.5,.5),R.uniform(.9,1.5),R.uniform(0,6.3)),R.uniform(.5,.8),g)
        # ствол
        bk=mat('trunk','#5b3b26',.95,bump=('wood',7,1.)); lathe([(.50,-.05),(.36,.10),(.30,.4),(.27,1.5),(.23,3.),(.16,5.2)],(0,1.28,0),bk,None,28)
        for z,a in((.9,.6),(1.6,2.5),(2.9,.4),(3.5,2.8)): tube([(0,1.28,z),(.35*math.cos(a),1.28-.1,z+.06),(.62*math.cos(a),1.25,z+.02,.4)],.05,bk)
        # снег: пол и передний край
        sn=mat('snow','#e4ecf7',.75,sss=.15,bump=('noise',18,.35)); s.sn=sn
        s.snow=empty('snow'); link(bpy.data.objects.new('s0',blend([((1.9,1.5,.10),(0,.1,-.02),(0,0,0))]+[((R.uniform(.25,.5),R.uniform(.2,.4),R.uniform(.08,.17)),(R.uniform(-1.3,1.3),R.uniform(-.7,.9),.03),(0,0,0)) for _ in range(12)],.03,6)),s.snow,sn)
        link(bpy.data.objects.new('s1',blend([((2.6,.5,.12),(0,-1.55,-.09),(0,0,0))]+[((R.uniform(.2,.5),.25,R.uniform(.06,.13)),(R.uniform(-1.6,1.6),-1.45+R.uniform(-.15,.1),-.03),(0,0,0)) for _ in range(9)],.03,6)),None,sn)
        plane(9,9,(0,0,-.14),dk,rot=(0,0,0))
        s.floor(); s.loft(); s.stove(); s.garl(); s.kitchen(); s.extra(); s.door(); s.lights()
    def it(s,k,dt,loc=(0,0,0),how='pop',**k2):
        e=empty('it',None,loc); s.I.append(Item(e,T0[k]+dt,how,**k2)); return e
    def floor(s):
        for i in range(10):
            x=-1.36+.302*i; e=s.it('floor',.125*i,(x,.05,0),'drop',d=.5,h=.7); box((.292,2.15,.07),(0,0,.09),wood('w%d'%(i%3),['#a9713f','#96602f','#b98050'][i%3],7),e,bev=.012); [ball(.011,(dx,y,.127),iron(),e,seg=8) for dx in(-.08,.08) for y in(-.95,0,.9)]
    def loft(s):
        p=wood('post','#7d4c28',8)
        for i,(x,y) in enumerate(((-1.26,.22),(1.26,.22))): e=s.it('loft',.12*i,(x,y,0),'drop',h=1.); cyl(.055,1.94,(0,0,1.06),p,e)
        e=s.it('loft',.28,(0,.22,1.98),'drop',h=.8); cyl(.052,2.66,(0,0,0),p,e,rot=(0,pi/2,0))
        for i in range(7): e=s.it('loft',.4+.08*i,(0,.24+.15*i,2.06),'drop',d=.4,h=.6); box((2.62,.142,.05),(0,0,0),wood('w%d'%(i%3),['#a9713f','#96602f','#b98050'][i%3],7),e,bev=.01)
        e=s.it('loft',1.0,(-.16,-.05,0),'pop'); e.rotation_euler=(-.13,0,0)
        for sg in(-1,1): cyl(.026,2.38,(sg*.17,0,1.25),p,e)
        for i in range(7): cyl(.019,.36,(0,0,.38+.29*i),p,e,rot=(0,pi/2,0),seg=16)
        # кровать
        q=wood('bedw','#8a4f28',8); e=s.it('bed',0,(-.05,.72,2.09),'drop'); box((1.96,.74,.09),(0,0,.16),q,e,bev=.02); [box((.08,.08,.26),(sx*.93,sy*.32,.12),q,e,bev=.015) for sx in(-1,1) for sy in(-1,1)]
        e=s.it('bed',.25,(-1.03,.72,2.09),'drop'); box((.06,.78,.62),(0,0,.36),q,e,bev=.05); e=s.it('bed',.35,(.93,.72,2.09),'drop'); box((.06,.78,.40),(0,0,.26),q,e,bev=.04)
        e=s.it('bed',.55,(-.05,.72,2.30),'drop',h=.6); box((1.84,.70,.15),(0,0,.07),mat('matt','#efe6d6',.9,sheen=.4,bump=('noise',90,.3)),e,bev=.06,seg=5)
        e=s.it('bed',.8,(-.78,.72,2.47),'drop',h=.5); link(bpy.data.objects.new('pl',blend([((.17,.29,.085),(0,0,.04),(0,-.15,0)),((.12,.24,.10),(0,0,.05),(0,-.15,0))],.015,8)),e,mat('pillow','#f7f3ec',.9,sheen=.5))
        e=s.it('bed',1.05,(.22,.70,2.43),'drop',h=.5); s.blk=e; s.plaid(e)
    def plaid(s,e):
        m=bpy.data.materials.new('plaid'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.95; b.inputs['Sheen Weight'].default_value=.6; tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['UV'],sx.inputs[0]); o=[]
        for k,f in((0,9.),(1,7.)):
            a=nt.nodes.new('ShaderNodeMath'); a.operation='MULTIPLY'; a.inputs[1].default_value=f; nt.links.new(sx.outputs[k],a.inputs[0]); c=nt.nodes.new('ShaderNodeMath'); c.operation='FRACT'; nt.links.new(a.outputs[0],c.inputs[0]); d=nt.nodes.new('ShaderNodeMath'); d.operation='GREATER_THAN'; d.inputs[1].default_value=.55; nt.links.new(c.outputs[0],d.inputs[0]); o.append(d.outputs[0])
        a=nt.nodes.new('ShaderNodeMath'); a.operation='ADD'; nt.links.new(o[0],a.inputs[0]); nt.links.new(o[1],a.inputs[1]); a2=nt.nodes.new('ShaderNodeMath'); a2.operation='MULTIPLY'; a2.inputs[1].default_value=.5; nt.links.new(a.outputs[0],a2.inputs[0]); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; E=r.color_ramp.elements; E[0].color=(*lin('#c8322c'),1); E[1].position=.75; E[1].color=(*lin('#4a1416'),1); x=E.new(.3); x.color=(*lin('#8e2222'),1); nt.links.new(a2.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color'])
        vs=[];fs=[];U=[];n=30;q=24; R=random.Random(2)
        for j in range(q+1):
            for i in range(n+1):
                u,v=i/n,j/q; x=-.72+1.42*u; w=-.46+.92*v; y=max(-.375,min(.36,w)); z=.07+.012*math.sin(x*13+w*6)+.010*math.sin(x*23-w*17)
                if w<-.36: z-=(-.36-w)*2.6; y=-.385-.02*math.sin(x*18)
                vs.append((x,y,z)); U.append((u,v))
        for j in range(q):
            for i in range(n): b_=j*(n+1)+i; fs.append((b_,b_+1,b_+n+2,b_+n+1))
        me=bpy.data.meshes.new('bl'); me.from_pydata(vs,[],fs); uv=me.uv_layers.new(); [setattr(l,'uv',U[me.loops[k].vertex_index]) for k,l in enumerate(uv.data)]; ob=link(bpy.data.objects.new('bl',me),e,m); smooth(ob); g=ob.modifiers.new('t','SOLIDIFY'); g.thickness=.03; s.plm=m
    def stove(s):
        ir=iron(); e=s.it('stove',0,(-.86,.42,.125),'drop',h=1.4,d=.5); box((.62,.62,.05),(0,0,.0),stone(),e,bev=.015)
        lathe([(.0001,.12),(.20,.12),(.235,.16),(.25,.30),(.245,.52),(.215,.64),(.23,.66),(.23,.69),(.12,.72),(.0001,.72)],(0,0,0),ir,e,40)
        for a in(.8,2.35,3.95,5.5): cyl(.022,.13,(.17*math.cos(a),.17*math.sin(a),.07),ir,e)
        lathe([(.095,-.012),(.13,-.012),(.135,.01),(.12,.02),(.095,.02)],(0,-.238,.36),mat('brs','#c08a3a',.3,metal=1),e,32,rot=(pi/2,0,0)); s.fm=mat('fire','#ff7a1e',.6,emit=9); s.fire=cyl(.098,.012,(0,-.232,.36),s.fm,e,rot=(pi/2,0,0)); [cyl(.007,.19,(dx,-.25,.36),ir,e,seg=8) for dx in(-.045,0,.045)]
        for i in range(6): e2=s.it('stove',.45+.13*i,(-.86,.42+(.0),.84+.72*i),'drop',h=.7,d=.36); cyl(.062,.70,(0,.0,.33),ir,e2,seg=24); lathe([(.063,0),(.074,.005),(.074,.05),(.063,.055)],(0,0,0),ir,e2,24)
        e=s.it('stove',1.35,(-1.24,.05,.125),'drop'); w=wood('log','#8b5a33',12); en=mat('loge','#d9a871',.8); R=random.Random(1)
        for i,(x,z) in enumerate(((-.0,.06),(.11,.06),(-.11,.06),(.055,.155),(-.055,.155),(0,.25))): cyl(.053,.36,(x,0,z),w,e,rot=(pi/2,0,0),seg=16); cyl(.045,.366,(x,0,z),en,e,rot=(pi/2,0,0),seg=16)
    def garl(s):
        s.bul=[]; cs=['#ff2414','#ffae14','#22c044','#1f7dff','#ff3fb0']; w=mat('wire','#143220',.7)
        L=[((-1.35,.0,3.05),(1.35,.0,3.15),.42),((-1.42,-.15,1.82),(1.42,-.15,1.86),.20),((-1.15,-.25,3.85),(1.15,-.2,3.75),.35)]; n0=0
        for a,b,sag in L:
            P=[]; N=13
            for i in range(N): u=i/(N-1); p=V(a).lerp(V(b),u); p.z-=sag*4*u*(1-u); P.append(tuple(p))
            e=s.it('gar',-.55+.1*n0/13,(0,0,0),'pop',d=.2); s.g0=e if n0==0 else s.g0; s.g2=e; tube(P,.007,w,e,res=1)
            for i in range(N):
                c=cs[(i+n0)%5]; mo=mat('bulboff'+c,c,.25,coat=.6); on=mat('bulb'+c,c,.3,emit=1.7); p=(P[i][0],P[i][1],P[i][2]-.045); o=ball((.028,.028,.04),p,mo,e,seg=14); s.bul.append((o,mo,on,n0+i,V(p),c))
            n0+=N
    def kitchen(s):
        w=wood('tab','#b57a45',8); e=s.it('kit',0,(.82,.48,.125),'drop'); box((.86,.52,.05),(0,0,.66),w,e,bev=.02); [box((.055,.055,.64),(sx*.36,sy*.19,.32),w,e,bev=.01) for sx in(-1,1) for sy in(-1,1)]
        e=s.it('kit',.35,(.80,1.02,1.32),'pop'); box((.92,.22,.04),(0,0,0),w,e,bev=.01); box((.92,.22,.04),(0,0,.32),w,e,bev=.01)
        J=[('#c8322c',.055,.12),('#e8a53a',.05,.15),('#6fa04a',.055,.11),('#7a3f8c',.048,.13),('#d9803a',.055,.12)]
        for i,(c,r,h) in enumerate(J): e2=s.it('kit',.6+.1*i,(.45+.175*i,1.0,1.345),'drop',h=.4); cyl(r,h,(0,0,h/2),mat('jar%d'%i,c,.15,coat=1),e2,bev=.012,seg=24); cyl(r*.95,.025,(0,0,h+.012),mat('lid','#e9dcc0',.6),e2,seg=24)
        for i,c in enumerate(('#e9e2d4','#4f8fa8','#e9e2d4','#c9553a')): e2=s.it('kit',.8+.1*i,(.47+.21*i,1.0,1.665),'drop',h=.3); lathe([(.0001,0),(.05,0),(.055,.02),(.055,.10),(.048,.10),(.045,.02),(.0001,.015)],(0,0,0),mat('mug'+c,c,.3,coat=.5),e2,24); tube([(.05,0,.08),(.085,0,.07),(.08,0,.03),(.05,0,.025)],.009,mat('mug'+c,c),e2)
        r=mat('enam','#c43a2e',.25,coat=.8); e=s.it('kit',.9,(.62,.46,.81),'drop',h=.5); lathe([(.0001,0),(.10,0),(.125,.03),(.12,.10),(.085,.15),(.05,.165),(.0001,.17)],(0,0,0),r,e,32); ball(.017,(0,0,.18),iron(),e); tube([(.11,0,.06),(.17,0,.10),(.19,0,.15,.7)],.017,r,e); tube([(-.08,0,.14),(-.05,0,.25),(.05,0,.25),(.08,0,.14)],.009,iron(),e)
        s.bowl=s.it('kit',1.1,(.92,.36,.81),'drop',h=.5); lathe([(.0001,0),(.05,0),(.09,.03),(.105,.07),(.098,.07),(.08,.035),(.0001,.02)],(0,0,0),mat('bowl','#f0e8d8',.3,coat=.6),s.bowl,32); cyl(.09,.01,(0,0,.053),mat('soup','#d9862c',.3,coat=.5),s.bowl)
        e=s.it('kit',1.2,(1.13,.42,.81),'drop',h=.5); link(bpy.data.objects.new('bread',blend([((.09,.06,.05),(0,0,.045),(0,0,.4))],.01,4)),e,mat('bread','#b8742e',.8,bump=('noise',60,.5)))
    def extra(s):
        w=wood('winw','#8a5530',8); e=s.it('win',0,(.62,1.05,3.02),'pop',d=.5); lathe([(.29,-.05),(.37,-.05),(.385,0),(.37,.05),(.29,.05)],(0,0,0),w,e,40,rot=(pi/2,0,0)); box((.60,.04,.03),(0,0,0),w,e); box((.03,.04,.60),(0,0,0),w,e); s.wm=mat('night','#1e3f86',.4,emit=1.1); cyl(.31,.01,(0,.05,0),s.wm,e,rot=(pi/2,0,0)); ball((.075,.01,.075),(.10,.035,.11),mat('moon','#fff2c4',.5,emit=5),e); R=random.Random(6); [ball((.008,.006,.008),(R.uniform(-.2,.2),.035,R.uniform(-.2,.2)),mat('moon','#fff2c4'),e,seg=8) for _ in range(9)]
        e=s.it('win',.35,(.62,.98,2.62),'drop',h=.3); [ball((.05,.045,.028),(-.3+.2*i,0,.0),s.sn,e) for i in range(4)] if 0 else None
        e=s.it('rug',0,(.12,-.42,.128),'pop',d=.45)
        for i,(r,c) in enumerate(((.56,'#c8463a'),(.47,'#f0dfc0'),(.38,'#2f7a72'),(.28,'#f0dfc0'),(.18,'#c8463a'))): cyl(r,.016+.004*i,(0,0,.008+.002*i),mat('rug'+c,c,.95,sheen=.7,bump=('knit',10,.8)),e,bev=.006,seg=56,rot=(0,0,0))
        # полка с книгами, носки над печкой, ёлочные шары
        for i,(x,c) in enumerate(((-1.16,'#c9302a'),(-.93,'#2f7a4a'),(-.70,'#c9302a'))):
            e=s.it('rug',.35+.12*i,(x,.19,1.90),'pop'); m=mat('sock'+c,c,.9,sheen=.6,bump=('knit',18,.8)); tube([(0,0,-.05),(0,0,-.16),(0,-.0,-.25),(.03,-.01,-.29),(.10,-.02,-.30)],.043,m,e); cyl(.052,.055,(0,0,-.04),mat('fur','#efe4d2',.95),e)
        for i,(x,z,c) in enumerate(((-1.12,3.62,'#d8342c'),(1.10,3.45,'#e8b43a'),(-.55,4.02,'#3a78c8'),(.52,3.98,'#d8342c'),(1.36,2.55,'#e8b43a'),(-1.38,2.62,'#3a78c8'))):
            e=s.it('rug',.7+.1*i,(x,-.45,z),'pop'); ball(.095,(0,0,-.13),mat('orn'+c,c,.12,metal=.6,coat=1),e); cyl(.022,.03,(0,0,-.03),mat('brs','#c08a3a',.3,metal=1),e,seg=14); tube([(0,0,0),(0,0,.16)],.003,mat('wire','#143220'),e,sm=False)
        s.star=s.it('gar',1.35,(0,-.30,4.05),'pop'); vs=[(0,-.05,0),(0,.05,0)]+[((.21 if k%2==0 else .09)*math.sin(pi*k/5),0,(.21 if k%2==0 else .09)*math.cos(pi*k/5)) for k in range(10)]; fs=[(0,2+k,2+(k+1)%10) for k in range(10)]+[(1,2+(k+1)%10,2+k) for k in range(10)]; me=bpy.data.meshes.new('st'); me.from_pydata(vs,[],fs); link(bpy.data.objects.new('st',me),s.star,mat('star','#ffc14a',.4,emit=1.9))
        s.catI=s.it('cat',0,(-.36,-.30,.13),'pop',d=.35); s.cat=Cat((0,0,0),.25,1.25); s.cat.root.parent=s.catI.e if hasattr(s.catI,'e') else s.catI
    def door(s):
        w=wood('dw2','#9a5a2e',12); g=empty('tr',None,(0,1.045,3.42)); s.dg=g; lathe([(.15,-.03),(.19,-.03),(.195,.02),(.15,.03)],(0,0,0),wood('dfr','#6d4022',12),g,32,rot=(pi/2,0,0)); s.din=cyl(.15,.004,(0,.015,0),mat('din','#ffc266',.5,emit=.0001),g,rot=(pi/2,0,0)); s.dl=empty('dl',g,(-.15,-.02,0)); cyl(.148,.03,(.15,0,0),w,s.dl,rot=(pi/2,0,0),bev=.008); ball(.014,(.26,-.025,0),mat('brs','#c08a3a',.3,metal=1),s.dl,seg=12); s.dlt=light('POINT',(0,.75,3.42),0,'#ffbe6a',.05)
        s.sg=empty('sg',g,(.02,.10,-.02)); cyl(.010,.40,(0,-.15,-.06),wood('stick','#c99a62',14),s.sg,rot=(1.25,0,0)); q=box((.40,.02,.20),(0,-.36,.02),mat('paper','#fff6e2',.8),s.sg,bev=.006); text('ТИШЕ!',.115,(0,-.374,.02),mat('ink','#c22a22',.7),s.sg,ext=.002)
    def extra2(s,t):
        E=lambda a,d:(lambda u:u*u*(3-2*u))(max(0,min(1,(t-a)/d))); lit=E(41.15,.2); op=E(41.45,.3)
        setem(s.din.data.materials[0],5*lit); s.dl.rotation_euler=(0,0,-1.9*op); s.dlt.data.energy=16*op; k=E(41.8,.25); s.sg.scale=(max(k,1e-4),)*3; s.sg.location=(.02,.25-.30*k,-.02); s.sg.rotation_euler=(0,.10*math.sin(t*16)*(t>42.05),0)
    def lights(s):
        L=light; s.day=L('AREA',(3.6,-2.6,3.4),0,'#dbe8ff',1.1,(-.1,.2,.6)); s.amb=L('AREA',(-.6,-6.,4.6),0,'#7fa4e8',3.6,(0,0,1.7)); s.rim=L('AREA',(0,-1.1,5.2),0,'#86a8ea',1.4,(0,.3,1.5))
        s.lf=L('POINT',(-.80,-.12,.52),0,'#ff7a2a',.10); s.lf2=L('POINT',(-.35,-.55,1.05),0,'#ff9a4a',.35); s.ls=L('POINT',(0,-.55,3.62),0,'#ffc070',.15); s.lu=L('POINT',(.45,-.25,1.68),0,'#ffb566',.12); s.lw=L('AREA',(-1.2,-5.2,2.6),0,'#ffbe80',2.6,(0,0,1.8))
        s.lg=[(L('POINT',(x,-.40,z),0,c,.08),k) for x,z,c,k in((-.9,2.75,'#ff6a50',3),(.0,2.55,'#ffc860',6),(.9,2.8,'#66b0ff',10),(-.6,1.55,'#7ade8a',17),(.6,1.6,'#ff8ad4',22),(.0,3.4,'#ff8a50',32))]
    def at(s,t):
        E=lambda a,d: max(0,min(1,(t-a)/d)); ez=lambda a,d:(lambda u:u*u*(3-2*u))(E(a,d))
        for i in s.I: i.at(t)
        k=ez(8.3,.6); s.snow.location.z=-.42*k; s.snow.location.x=0
        day=1-ez(14.0,.6); fire=ez(T0['stove']+1.35,.35); dk=ez(22.0,.5); g=lambda q: 1. if t>=T0['gar']+q*.034 else 0.; ga=sum(g(q) for q in range(39))/39; st=ez(T0['gar']+1.4,.25); kn=ez(T0['kit'],.5)
        fl=1+.16*math.sin(t*17)+.10*math.sin(t*29+1); nt=1-day
        s.day.data.energy=(170+480*ez(5.6,.7))*day; s.amb.data.energy=(340+300*ez(8.3,.8))*day+ (190 if t<22 else 190-120*dk*(1-ga))*nt; s.rim.data.energy=130*day+60*nt
        setem(s.fm,2.6*fire*fl); s.lf.data.energy=34*fire*fl; s.lf2.data.energy=46*fire*(1+.4*(fl-1)); s.lw.data.energy=(70*fire*(1-.45*dk*(1-ga))+225*st+45*kn); s.ls.data.energy=42*st; s.lu.data.energy=24*kn
        for o,a,b,q,_,_c in s.bul: o.material_slots[0].link='OBJECT'; o.material_slots[0].material=b if g(q) else a
        for l,q in s.lg: l.data.energy=9*g(q)
        s.extra2(t); s.cat.pose(t,1. if (t*.31)%1<.035 else 0,.25*math.sin(t*.9),.05*math.sin(t*1.7))
