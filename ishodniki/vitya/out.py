from fir import *; from kit import _M
H=13.
class Out:
    def __init__(s):
        R=random.Random(9); br=[bmesh_branch('ob%d'%i,20+i,1.,dens=.8) for i in range(3)]; sn=mat('snowo','#e6edf8',.75,sss=.1,bump=('noise',3,.35)); s.sn=sn
        sb=[snowblob(i) for i in range(3)]; [m.materials.append(sn) for m in sb]
        g=empty('fir'); s.fir=g; bk=mat('trunk','#5b3b26',.95,bump=('wood',7,1.)); lathe([(.75,-.2),(.55,.3),(.42,1.5),(.25,7),(.03,H)],(0,0,0),bk,g,24)
        s.tips=[]; lay=30
        for j in range(lay):
            f=j/(lay-1); z=1.15+(H-1.5)*f; r=3.9*(1-f)**.92+.28; n=max(6,int(30*(1-f)**.8)+5)
            for i in range(n):
                a=2*pi*(i+R.random()*.7)/n+j*.7; q=r*R.uniform(.84,1.08); 
                for k,(rr,sc) in enumerate(((.40,.62),(.0,.66))):
                    if k==1 and q<1.2: continue
                    p=(math.cos(a)*q*(1-sc if k==0 else .06),math.sin(a)*q*(1-sc if k==0 else .06),z+.10*q-(.33*q if k==0 else 0)*.55); inst(R.choice(br),p,(R.uniform(-.25,.25),.30+R.uniform(-.08,.12),a),(q*sc*1.05,q*sc*1.15,q*sc),g)
                tip=V((math.cos(a)*q,math.sin(a)*q,z-.16*q)); 
                if math.sin(a)<.35:
                    s.tips.append((a,tip,j)); 
                    if R.random()<.62: inst(R.choice(sb),(math.cos(a)*q*.42,math.sin(a)*q*.42,z+.05*q-.10*q),(0,.30,a),(q*.58,q*.62,q*.5+.25),g)
        # гирлянда спиралью
        s.b=[]; cs=['#ff2414','#ffae14','#22c044','#1f7dff','#ff3fb0']; k=0
        for i in range(330):
            u=i/329; a=u*2*pi*8.5; z=1.0+(H-2.0)*u; r=(3.9*(1-(z+.6-1.15)/(H-1.5))**.92+.28)*.99
            if math.sin(a)>.35: continue
            c=cs[i%5]; s.b.append(ball(.062,(math.cos(a)*r,math.sin(a)*r,z-.05*r),mat('bulb'+c,c,.3,emit=2.),g,seg=10))
        me=[]; vs=[(0,-.12,0),(0,.12,0)]+[((.55 if k%2==0 else .23)*math.sin(pi*k/5),0,(.55 if k%2==0 else .23)*math.cos(pi*k/5)) for k in range(10)]; fs=[(0,2+k,2+(k+1)%10) for k in range(10)]+[(1,2+(k+1)%10,2+k) for k in range(10)]; m=bpy.data.meshes.new('st'); m.from_pydata(vs,[],fs); s.star=link(bpy.data.objects.new('st',m),g,mat('starx','#ffc14a',.4,emit=1.9)); s.star.location=(0,0,H+.35)
        # вход и окно
        s.door=empty('door',None,(.55,-4.05,.06)); w=wood('dw','#a8582c',6); lathe([(.0001,0),(.62,0),(.66,-.02),(.66,-.09),(.0001,-.09)],(0,0,.72),w,s.door,40,rot=(-pi/2,0,0) if 0 else (pi/2,0,0)); lathe([(.62,.02),(.78,.02),(.80,-.05),(.78,-.16),(.62,-.16)],(0,0,.72),stone(),s.door,40,rot=(pi/2,0,0)); s.wn=cyl(.24,.03,(0,-.10,.90),mat('wwarm','#ffb347',.4,emit=2.4),s.door,rot=(pi/2,0,0)); [box(q,(0,-.125,.90),w,s.door) for q in((.5,.03,.03),(.03,.03,.5))]; ball(.035,(.40,-.13,.62),mat('brs','#c08a3a',.3,metal=1),s.door)
        s.win2=empty('w2',None,(-.55,-3.55,3.35)); lathe([(.30,-.05),(.42,-.05),(.43,.03),(.41,.06),(.30,.06)],(0,0,0),w,s.win2,32,rot=(pi/2,0,0)); cyl(.31,.02,(0,0,0),mat('wwarm','#ffb347'),s.win2,rot=(pi/2,0,0)); [box(q,(0,-.03,0),w,s.win2) for q in((.6,.03,.03),(.03,.03,.6))]
        s.pipe=empty('pp',None,(-1.05,-1.5,6.6)); cyl(.11,1.5,(0,0,.3),iron(),s.pipe); lathe([(.0001,.30),(.24,.18),(.24,.16),(.0001,.2)],(0,0,1.0),iron(),s.pipe,24)
        # земля
        n=90; vs=[]; 
        for j in range(n+1):
            for i in range(n+1): x=-26+52*i/n; y=-14+52*j/n; d=math.hypot(x,y); vs.append((x,y,.35*noise.noise(V((x*.22,y*.22,0)))*min(1,max(0,(d-1.5)/4))+.07*noise.noise(V((x*.9,y*.9,3)))+.55*max(0,1-d/3.2)**1.5*.4+(.02*(d-12)**1.35 if d>12 else 0)))
        fs=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]; me=bpy.data.meshes.new('gr'); me.from_pydata(vs,[],fs); smooth(link(bpy.data.objects.new('gr',me),None,sn))
        # лес
        fm=[]
        for q in range(3):
            bm=[]; vs=[];fs=[]; 
            for l in range(9):
                f=l/8; r=1.5*(1-f)+.12; z0=.7+5.0*f; b=len(vs); n=26
                for i in range(n): a=2*pi*i/n; rr=r*(1.12 if i%2 else .80)*R.uniform(.9,1.1); vs.append((rr*math.cos(a),rr*math.sin(a),z0-(.12 if i%2 else 0)))
                vs.append((0,0,z0+1.25)); fs+=[(b+i,b+(i+1)%n,b+n) for i in range(n)]
            me=bpy.data.meshes.new('ft'); me.from_pydata(vs,[],fs); fm.append(me); me.materials.append(s.fmat())
        for i in range(120):
            a=R.uniform(-.55,pi+.55); d=R.uniform(10,25); x,y=d*math.cos(a)*.9,d*math.sin(a); 
            if y<-1 and abs(x)<5: continue
            inst(R.choice(fm),(x,y,-.1+(.02*(math.hypot(x,y)-12)**1.35 if math.hypot(x,y)>12 else 0)),(0,0,R.uniform(0,6)),R.uniform(.7,1.35))
        s.sm=[]
        sm=mat('smoke','#e9edf6',1.); 
        me=[snowblob(40+i) for i in range(3)]; [m.materials.append(sm) for m in me]; s.sm=[inst(me[i%3],(0,0,0),(i,i*2,i*3),1) for i in range(14)]
        nt=bpy.context.scene.world.node_tree; bg=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sx.inputs[0]); s.rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(sx.outputs[2],s.rp.inputs[0]); nt.links.new(s.rp.outputs[0],bg.inputs[0]); s.bg=bg; e=s.rp.color_ramp.elements; e[0].position=0; e[1].position=.55; e.new(.18)
        s.sun=light('SUN',(0,0,20),3,'#ffe2b8',.03,parent=None); s.sun.rotation_euler=(math.radians(62),0,math.radians(-52)); s.ld=light('POINT',(.55,-4.9,1.1),0,'#ffa94d',.2); s.lt=[light('POINT',(math.cos(a)*r,math.sin(a)*r,z),0,c,.5) for a,r,z,c in((-1.2,4.2,2.2,'#ffb45a'),(-2.1,3.9,3.6,'#ff7a5a'),(-.9,3.1,6.,'#ffc870'),(-1.9,2.4,8.6,'#8fd0ff'))]
    def fmat(s):
        if 'ftm' in _M: return _M['ftm']
        m=bpy.data.materials.new('ftm'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.9; g=nt.nodes.new('ShaderNodeNewGeometry'); x=nt.nodes.new('ShaderNodeSeparateXYZ'); tc=nt.nodes.new('ShaderNodeTexCoord'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=3; nt.links.new(tc.outputs['Object'],n.inputs[0]); nt.links.new(g.outputs['Normal'],x.inputs[0]); a=nt.nodes.new('ShaderNodeMath'); a.operation='MULTIPLY'; nt.links.new(x.outputs[2],a.inputs[0]); nt.links.new(n.outputs[0],a.inputs[1]); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.30; r.color_ramp.elements[0].color=(*lin('#1d4a3a'),1); r.color_ramp.elements[1].position=.42; r.color_ramp.elements[1].color=(*lin('#dfe8f5'),1); nt.links.new(a.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color']); _M['ftm']=m; return m
    def mode(s,night,home):
        C=('#101a3c','#1a2a5c','#0a1130') if night else ('#ffd9ae','#b9d3ee','#6fa3da')
        E=sorted(s.rp.color_ramp.elements,key=lambda e:e.position)
        for e,c in zip(E,C): e.color=(*lin(c),1)
        s.bg.inputs[1].default_value=.55 if night else .75; s.sun.data.energy=.35 if night else 3.4; s.sun.data.color=lin('#9db8ff' if night else '#ffdcae')
        for o in s.b+[s.star]: o.hide_render=not home
        for e in(s.door,s.win2,s.pipe): 
            for o in e.children: o.hide_render=not home
        for o in s.sm: o.hide_render=not home
        s.ld.data.energy=70 if home and night else 0
        for l in s.lt: l.data.energy=170 if home and night else 0
    def smoke(s,t):
        for i,o in enumerate(s.sm):
            u=((t*.14+i/14)%1); o.location=(-1.05-.9*u**1.3+.1*math.sin(i*2+t),-1.5,7.9+2.9*u); r=.10+.42*u; q=r*3.1*(1 if u<.8 else (1-u)/.2); o.scale=(q,q,q*2.2)
