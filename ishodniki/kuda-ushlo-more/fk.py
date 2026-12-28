import sys; sys.path.insert(0,'/tmp/claude-0/s/358537208412/scratchpad/b3/src')
import numpy as np
from kit import *; from kit import _M
B5='/tmp/claude-0/s/358537208412/scratchpad/b5/'
class NT:
    def __init__(s,m): s.t=m.node_tree
    def __call__(s,ty,ins={},out=0,**props):
        n=s.t.nodes.new('ShaderNode'+ty)
        for k,v in props.items(): setattr(n,k,v)
        for k,v in ins.items():
            i=n.inputs[k]
            if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,i)
            else: i.default_value=v
        s.last=n; return n.outputs[out]
    def math(s,op,a,b=0.,c=None):
        d={0:a,1:b}
        if c is not None: d[2]=c
        return s('Math',d,operation=op)
    def ramp(s,f,stops):
        n=s.t.nodes.new('ShaderNodeValToRGB'); s.t.links.new(f,n.inputs[0]); e=n.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for q,(p,c) in zip(e,stops): q.position=p; q.color=(*lin(c),1) if isinstance(c,str) else ((c,c,c,1) if not isinstance(c,tuple) else (*c,1))
        return n.outputs[0]
    def mix(s,f,a,b,blend='MIX'):
        n=s.t.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=blend
        for i,v in ((0,f),(6,a),(7,b)):
            if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,n.inputs[i])
            elif i==0: n.inputs[0].default_value=v
            else: n.inputs[i].default_value=(*lin(v),1) if isinstance(v,str) else (*v,1)
        return n.outputs[2]
def new(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; return m,NT(m),m.node_tree.nodes['Principled BSDF'].inputs
def setin(m,k,v):
    i=m.node_tree.nodes['Principled BSDF'].inputs[k]
    if isinstance(v,bpy.types.NodeSocket): m.node_tree.links.new(v,i)
    else: i.default_value=v
def worn(name,cols,rough=(.25,.6),metal=1,sc=6,edge=None,dirt=None,bump=(.15,40),fold=None,sheen=0,edgep=(.52,.6)):
    if name in _M: return _M[name]
    m,n,I=new(name); co=n('TexCoord',out=3); a=n('TexNoise',{'Vector':co,'Scale':sc,'Detail':5,'Roughness':.62}); b=n('TexNoise',{'Vector':co,'Scale':sc*4.3,'Detail':4,'Roughness':.7})
    f=n.math('ADD',n.math('MULTIPLY',a,.65),n.math('MULTIPLY',b,.35)); c=n.ramp(f,[(.36+.28*i/(max(1,len(cols)-1)),q) for i,q in enumerate(cols)]); pt=n('NewGeometry',out=7); mt=metal
    if dirt: c=n.mix(n.ramp(n.math('ADD',pt,n.math('MULTIPLY',n.math('SUBTRACT',b,.5),.10)),[(.42,1.),(.5,0.)]),c,dirt)
    if edge: c=n.mix(n.ramp(n.math('ADD',pt,n.math('MULTIPLY',n.math('SUBTRACT',a,.5),.14)),[(edgep[0],0.),(edgep[1],1.)]),c,edge)
    r=n('MapRange',{'Value':b,'From Min':.3,'From Max':.7,'To Min':rough[0],'To Max':rough[1]}); setin(m,'Base Color',c); setin(m,'Roughness',r); setin(m,'Metallic',mt)
    if sheen: setin(m,'Sheen Weight',sheen); setin(m,'Sheen Roughness',.5)
    h=n('TexNoise',{'Vector':co,'Scale':bump[1],'Detail':3,'Roughness':.6}); nr=n('Bump',{'Height':h,'Strength':bump[0],'Distance':.01})
    if fold: 
        g=n('TexNoise',{'Vector':n('Mapping',{'Vector':co,'Scale':fold[2]}),'Scale':fold[0],'Detail':3,'Distortion':1.2}); g=n.math('ABSOLUTE',n.math('SUBTRACT',g,.5)); nr=n('Bump',{'Height':g,'Strength':fold[1],'Distance':.05,'Normal':nr})
    setin(m,'Normal',nr); _M[name]=m; return m
def meshobj(name,vs,fs,m,parent=None,sm=True):
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); o=bpy.data.objects.new(name,me); link(o,parent,m)
    if sm: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def grid(nu,nv): return [(i*nv+j,i*nv+j+1,(i+1)*nv+j+1,(i+1)*nv+j) for i in range(nu-1) for j in range(nv-1)]
def emp(name,parent=None,loc=(0,0,0)):
    e=bpy.data.objects.new(name,None); e.location=loc; return link(e,parent)
def brass(): return worn('brass',['#7a5320','#b98838','#d9a94e'],(.18,.48),1,7,edge='#ffd98a',dirt='#1d2a22',bump=(.12,60))
def copper(): return worn('copper',['#3c7f70','#7d4a2c','#b5683a','#c97b48'],(.24,.55),1,3.2,edge='#f0ab78',dirt='#1f4a42',bump=(.22,26))
def canvas(): return worn('canvas',['#6d5a3c','#957b52','#a98d60'],(.8,.95),0,5,edge='#cdb48a',dirt='#33281a',bump=(.5,210),fold=(3.2,.85,(1,1,2.2)),sheen=.3)
def rubber(): return worn('rubber',['#5a2a18','#84401f','#9c5228'],(.45,.7),0,6,dirt='#23110b',bump=(.25,90),fold=(5,.5,(1,1,2)))
def lead(): return worn('lead',['#3a3b3d','#55575a','#6f6d68'],(.38,.7),.8,8,edge='#b9b7b0',dirt='#1b1a18',bump=(.35,34))
def leather(): return worn('leather',['#2b170d','#4a2a17','#5d381f'],(.4,.65),0,9,edge='#8d6236',bump=(.4,120))
def bolts(n,R,r,parent,m,z=0,axis='z',sy=1,off=0,half=False):
    for i in range(n):
        a=2*pi*(i+off)/n; p=(R*math.cos(a),R*math.sin(a)*sy,z) if axis=='z' else (R*math.cos(a),z,R*math.sin(a)); o=ball((r,r,r*.75) if axis=='z' else (r,r*.75,r),p,m,parent)
HR=.36
class Diver:
    def __init__(s,loc=(0,0,0),rz=0,fish=True,seed=0,dead=False):
        s.root=emp('div',None,loc); s.root.rotation_euler.z=rz; s.body=emp('body',s.root); s.head=emp('head',s.body,(0,-.0,1.24)); s.lv=[]; H=s.head
        a0=math.asin(.80); prof=[]
        for i in range(41): a=a0+(pi-a0)*i/40; prof.append((max(.0001,HR*math.sin(a)),HR*math.cos(a)))
        inn=[(max(.0001,r*.955),y*.955) for r,y in prof[::-1]]
        o=lathe(prof,(0,0,0),copper(),H,72,rot=(pi/2,0,0)); s.shell=o
        s.inner=lathe(inn,(0,0,0),s.innermat(),H,64,rot=(pi/2,0,0)); fy=-HR*math.cos(a0)
        R=.80*HR
        ring=[(R-.028,.012),(R-.030,-.030),(R-.018,-.046),(R+.016,-.050),(R+.034,-.036),(R+.040,.0),(R+.030,.022),(R-.028,.012)]
        lathe([(r,y) for r,y in ring],(0,fy,0),brass(),H,72,rot=(-pi/2,0,0)); bolts(12,R+.010,.0135,H,brass(),fy-.050,'y',off=.5)
        for sg in(-1,1):
            q=emp('sp',H,(sg*HR*1.0,0.02,.02)); q.rotation_euler=(0,sg*pi/2,0); lathe([(.085,-.03),(.085,.022),(.095,.034),(.118,.034),(.128,.02),(.128,-.03)],(0,0,0),brass(),q,40); bolts(8,.107,.0085,q,brass(),.034); lathe([(.0001,.022),(.04,.020),(.086,.010)],(0,0,0),s.sidemat(),q,32)
            tube([(-.07,-.03,.045),(-.03,-.03,.075),(.03,-.03,.075),(.07,-.03,.045)],.007,brass(),q)
        t=emp('top',H,(0,.02,HR*.985)); lathe([(.10,-.03),(.10,.012),(.075,.022),(.05,.024),(.05,.05),(.038,.062),(.0001,.064)],(0,0,0),brass(),t,40); bolts(6,.083,.008,t,brass(),.02)
        # лампа
        l=emp('lamp',H,(.0,-.20,HR*.93)); l.rotation_euler=(pi/2-.05,0,0); lathe([(.0001,-.07),(.04,-.065),(.055,-.02),(.062,.03),(.07,.036),(.07,.05),(.056,.05),(.05,.03),(.0001,.0)],(0,0,0),brass(),l,40); s.lens=lathe([(.0001,.046),(.03,.043),(.056,.034)],(0,0,0),mat('lens','#ffdf9e',.2,emit=1.5),l,32)
        # стекло и вода
        gl=[]; 
        for i in range(17): a=a0*i/16; gl.append((max(.0001,R*.985*math.sin(a)/math.sin(a0)),-.055*(1-math.sin(a)/math.sin(a0))**0*(math.cos(a)-math.cos(a0))/(1-math.cos(a0))))
        s.glass=lathe([(r,-y) for r,y in gl],(0,fy-.012,0),s.glassmat(),H,72,rot=(pi/2,0,0))
        s.surf=None; s.ws()
        # воротник и нагрудник
        col=emp('col',s.body,(0,0,.905)); lathe([(.225,-.02),(.235,.0),(.235,.045),(.255,.05),(.262,.062),(.262,.088),(.245,.10),(.20,.10)],(0,0,0),brass(),col,64); bolts(12,.249,.012,col,brass(),.098)
        cp=lathe([(.20,.02),(.24,.012),(.285,-.03),(.31,-.085),(.316,-.135),(.325,-.142),(.330,-.155),(.322,-.168),(.29,-.17)],(0,0,0),copper(),col,64,sy=.80); bolts(14,.318,.0125,col,brass(),-.150,sy=.80)
        # тело
        me=blend([((.225,.185,.20),(0,0,.80),(0,0,0)),((.235,.20,.22),(0,.005,.66),(0,0,0)),((.12,.13,.13),(-.10,0,.53),(0,0,0)),((.12,.13,.13),(.10,0,.53),(0,0,0))],.014,5); tor=bpy.data.objects.new('torso',me); link(tor,s.body,canvas())
        dm=tor.modifiers.new('d','DISPLACE'); tx=bpy.data.textures.new('w','CLOUDS'); tx.noise_scale=.11; tx.noise_basis='VORONOI_F2_F1'; dm.texture=tx; dm.strength=.045; dm.mid_level=.5
        lathe([(.232,-.028),(.242,-.024),(.244,.024),(.234,.028)],(0,.005,.60),leather(),s.body,64,sy=.86); box((.075,.02,.066),(0,-.205,.60),brass(),s.body,bev=.006)
        for sg in(-1,1): box((.085,.05,.10),(sg*.155,-.155,.585),lead(),s.body,rot=(0,0,sg*.62),bev=.012)
        # датчик воды
        g=emp('gauge',s.body,(0,-.268,.795)); g.rotation_euler=(-.10,0,0); s.gauge=g; lathe([(.052,.0),(.056,-.006),(.070,-.012),(.075,-.004),(.075,.02),(.06,.03)],(0,0,0),brass(),g,48,rot=(-pi/2,0,0)) if 0 else None
        lathe([(.0001,-.02),(.072,-.02),(.076,-.012),(.076,.012),(.070,.020),(.060,.020),(.058,.010)],(0,0,0),brass(),g,56,rot=(pi/2,0,0)); s.dial(g)
        tube([(.05,.02,-.05),(.13,.03,-.10),(.2,.10,-.07),(.21,.2,.02)],.012,leather(),g)
        # баллон
        for sg in(-1,1):
            lathe([(.0001,-.23),(.05,-.225),(.082,-.19),(.086,-.12),(.086,.12),(.080,.17),(.05,.205),(.022,.215),(.022,.25),(.0001,.25)],(sg*.095,.29,.74),copper(),s.body,48)
            for z in(-.10,.09): lathe([(.087,-.014),(.091,-.012),(.091,.012),(.087,.014)],(sg*.095,.29,.74+z),brass(),s.body,48)
        tube([(.095,.29,.98),(.095,.31,1.10),(.13,.36,1.20),(.12,.38,1.27),(.07,.335,1.33)],.021,rubber(),s.body); tube([(-.095,.29,.98),(-.095,.31,1.08),(-.13,.36,1.15),(-.13,.385,1.21),(-.08,.34,1.26)],.021,rubber(),s.body)
        s.leg=[]; s.arm=[]
        for sg in(-1,1):
            s.leg.append((tube([(0,0,0)]*17,.098,canvas(),s.root,'leg',res=6),s.boot(),sg)); s.arm.append((tube([(0,0,0)]*17,.074,canvas(),s.root,'arm',res=6),s.glove(sg),sg))
        s.fish=None
        if fish: s.mkfish()
        s.inl=light('POINT',(0,-.20,.17),2.3,'#fff3e2',.10,parent=H); s.inl2=light('POINT',(.0,-.02,-.24),.7,'#36c6d8',.06,parent=H)
        s.level=.24; s.slosh=(0,0); s.ph=0; s.crack(0)
    def innermat(s):
        m,n,I=new('inner'); co=n('TexCoord',out=3); s.im=m; im_=bpy.data.images.load(B5+'work/caus.png',check_existing=True); im_.colorspace_settings.name='Non-Color'; xz=n('SeparateXYZ',{0:co}); q=n.last; uv=n('CombineXYZ',{0:q.outputs[0],1:q.outputs[1]}); T_=[]
        for sc_,an in((1.35,.3),(1.75,1.9)): T_.append(n('TexImage',{'Vector':n('Mapping',{'Vector':uv,'Scale':(sc_,sc_,1),'Rotation':(0,0,an)})})); n.last.image=im_
        mps=[k for k in m.node_tree.nodes if k.type=='MAPPING']; s.iw,s.iw2=mps
        c=n.math('ADD',n.math('MULTIPLY',n.math('MULTIPLY',T_[0],T_[1]),3.0),n.math('MULTIPLY',n.math('ADD',T_[0],T_[1]),.16)); col=n.mix(1.,(.02,.20,.25),(.01,.10,.13)); setin(m,'Base Color',(*lin('#0b2a35'),1)); setin(m,'Roughness',.5); setin(m,'Emission Color',n.mix(n.math('MINIMUM',c,1.),(.002,.040,.060),(.10,.60,.66))); setin(m,'Emission Strength',.8); return m
    def sidemat(s):
        if 'side' in _M: return _M['side']
        m,n,I=new('side'); setin(m,'Base Color',(.01,.05,.06,1)); setin(m,'Roughness',.06); setin(m,'Emission Color',(.10,.65,.75,1)); setin(m,'Emission Strength',.7); _M['side']=m; return m
    def glassmat(s):
        m,n,I=new('glass'); s.gm=m; t=m.node_tree; co=n('TexCoord',out=3); x=n('SeparateXYZ',{0:co}); sp=n.last
        s.glv=n('Value'); s.glvn=n.last; s.gsl=n('Value'); s.gsln=n.last; s.gph=n('Value'); s.gphn=n.last; s.gcr=n('Value'); s.gcrn=n.last
        # координаты: стекло повёрнуто на 90° вокруг X, локальный y = вверх с минусом
        X=sp.outputs[0]; Z=n.math('MULTIPLY',sp.outputs[1],1.)
        wv=n.math('MULTIPLY',n.math('SINE',n.math('ADD',n.math('MULTIPLY',X,26.),s.gph)),.0035); L=n.math('ADD',n.math('ADD',s.glv,n.math('MULTIPLY',X,s.gsl)),wv); d=n.math('SUBTRACT',L,Z)  # >0 под водой
        under=n.math('GREATER_THAN',d,0.); line=n.math('LESS_THAN',n.math('ABSOLUTE',d),.0045)
        fr=n('Fresnel',{'IOR':1.45}); gl=n('BsdfGlossy',{'Roughness':.03,'Color':(1,1,1,1)}); tw=n('BsdfTransparent',{'Color':(.86,.98,1.,1)}); ta=n('BsdfTransparent',{'Color':(.95,.97,.97,1)})
        # капли на сухом стекле
        dv=n('TexVoronoi',{'Vector':co,'Scale':62.}); dr=n.math('LESS_THAN',dv,.20); drm=n.math('MULTIPLY',n.math('MULTIPLY',dr,n.math('SUBTRACT',1.,under)),.35)
        mx=n('MixShader',{0:under,1:ta,2:tw}); df=n('BsdfDiffuse',{'Color':(.75,.9,.95,1)}); mx=n('MixShader',{0:n.math('MULTIPLY',line,.65),1:mx,2:df}); mx=n('MixShader',{0:drm,1:mx,2:gl})
        # трещина: расстояние до ломаных из атрибута-изображения
        s.crk=n('TexImage',{'Vector':n('CombineXYZ',{0:n.math('ADD',n.math('MULTIPLY',X,1/.60),.5),1:n.math('ADD',n.math('MULTIPLY',Z,1/.60),.5)})},extension='CLIP'); s.crki=n.last; cs=n('SeparateColor',{0:s.crk}); csn=n.last
        on=n.math('MULTIPLY',csn.outputs[0],n.math('LESS_THAN',csn.outputs[1],s.gcr)); em=n('BsdfDiffuse',{'Color':(.95,1,1,1)}); mx=n('MixShader',{0:n.math('MULTIPLY',on,.62),1:mx,2:em})
        f=n.math('MULTIPLY',fr,.62); f=n.math('MINIMUM',f,.7); mx=n('MixShader',{0:f,1:mx,2:gl}); lp=n('LightPath',out=1); mx=n('MixShader',{0:lp,1:mx,2:ta}); t.links.new(mx,t.nodes['Material Output'].inputs[0]); m.use_transparent_shadow=True if hasattr(m,'use_transparent_shadow') else None; return m
    def crack(s,k): s.gcrn.outputs[0].default_value=k
    def ws(s):
        m,n,I=new('wsurf'); t=m.node_tree; fr=n('Fresnel',{'IOR':1.33}); g=n('BsdfGlossy',{'Roughness':.05}); tr=n('BsdfTransparent',{'Color':(.55,.95,1,1)}); em=n('Emission',{'Color':(.3,.9,1,1),'Strength':.25}); a=n('AddShader',{0:tr,1:em}); t.links.new(n('MixShader',{0:n.math('MULTIPLY',fr,.8),1:a,2:g}),t.nodes['Material Output'].inputs[0]); s.nr,s.na=12,48
        vs=[(0,0,0)]*(s.nr*s.na); fs=[(i*s.na+j,i*s.na+(j+1)%s.na,(i+1)*s.na+(j+1)%s.na,(i+1)*s.na+j) for i in range(s.nr-1) for j in range(s.na)]; s.surf=meshobj('ws',vs,fs,m,s.head)
    def dial(s,g):
        import os
        from PIL import Image,ImageDraw,ImageFont
        p=B5+'work/dial.png'
        if not os.path.exists(p):
            q=Image.new('RGB',(1024,1024),'#e9dfc4'); d=ImageDraw.Draw(q); c=512
            for k in range(0,101,2):
                a=math.radians(225-270*k/100); L=.80 if k%10 else .74; col='#b3261b' if k<=20 else '#231a12'; d.line([(c+c*.90*math.cos(a),c-c*.90*math.sin(a)),(c+c*L*math.cos(a),c-c*L*math.sin(a))],fill=col,width=7 if k%10 else 14)
            f=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',96)
            for k in range(0,101,20): a=math.radians(225-270*k/100); d.text((c+c*.58*math.cos(a),c-c*.58*math.sin(a)),str(k),font=f,fill='#b3261b' if k<=20 else '#231a12',anchor='mm')
            d.arc([c-c*.92,c-c*.92,c+c*.92,c+c*.92],81,135,fill='#b3261b',width=22)
            # капля
            d.ellipse([c-60,720,c+60,840],fill='#2b7f95'); d.polygon([(c-54,758),(c,640),(c+54,758)],fill='#2b7f95'); q.save(p)
        o=meshobj('dialf',[(.0605*math.cos(2*pi*i/48),-.008,.0605*math.sin(2*pi*i/48)) for i in range(48)],[tuple(range(48))],imgmat('dial',p,rough=.55),g,False); uv=o.data.uv_layers.new(); [setattr(uv.data[i],'uv',(.5+.5*math.cos(2*pi*i/48),.5+.5*math.sin(2*pi*i/48))) for i in range(48)]; bpy.context.view_layer.update(); s.needle=emp('nd',g,(0,-.0125,0)); box((.0045,.0025,.050),(0,0,.019),mat('ndl','#8e1a12',.4),s.needle,bev=.0008); ball(.0065,(0,-.001,0),brass(),s.needle)
        m,n,I=new('dg'); t=m.node_tree; t.links.new(n('MixShader',{0:n.math('MULTIPLY',n('Fresnel',{'IOR':1.4}),.9),1:n('BsdfTransparent'),2:n('BsdfGlossy',{'Roughness':.02})}),t.nodes['Material Output'].inputs[0]); lathe([(.0001,.020),(.03,.018),(.060,.012)],(0,0,0),m,g,40,rot=(pi/2,0,0))
    def boot(s):
        e=emp('boot',s.root)
        if 'bootme' not in _M: _M['bootme']=blend([((.085,.105,.075),(0,.01,.10),(0,0,0)),((.082,.13,.055),(0,-.07,.062),(0,0,0)),((.078,.07,.058),(0,-.135,.062),(0,0,0)),((.078,.078,.10),(0,.03,.18),(0,0,0))],.011,5)
        o=bpy.data.objects.new('bm',_M['bootme']); link(o,e,leather() if not _M['bootme'].materials else None); blendcap=None
        if 'solem' not in _M: _M['solem']=1
        vs=[];N=40
        for z,k in((0,.98),(.004,1.02),(.03,1.02),(.036,.98)):
            for i in range(N): a=2*pi*i/N; vs.append((.098*k*math.cos(a)*(1-.10*math.sin(a)),-.045-.175*k*math.sin(a),z))
        fs=[(r*N+i,r*N+(i+1)%N,(r+1)*N+(i+1)%N,(r+1)*N+i) for r in range(3) for i in range(N)]+[tuple(range(N))[::-1],tuple(range(3*N,4*N))]; meshobj('sole',vs,fs,lead(),e,False)
        c=ball((.088,.085,.070),(0,-.140,.050),brass(),e); lathe([(.083,-.016),(.092,-.013),(.092,.013),(.083,.016)],(0,.03,.21),leather(),e,40); lathe([(.094,-.012),(.101,-.010),(.101,.010),(.094,.012)],(0,-.02,.115),leather(),e,40,sy=1.1); box((.03,.012,.03),(.0,-.134,.118),brass(),e,bev=.004); return e
    def glove(s,sg):
        e=emp('gl',s.root)
        if 'glme' not in _M:
            P=[((.050,.036,.056),(0,0,-.045),(0,0,0))]
            for x,l in((-.032,.040),(0,.046),(.032,.040)): P+=[((.0185,.020,l*.7),(x,-.006,-.105),(.18,0,x*3)),((.0175,.019,l*.6),(x*1.05,-.022,-.142),(.55,0,x*3))]
            P+=[((.019,.020,.036),(-.050,-.012,-.062),(.2,.75,0)),((.0175,.018,.026),(-.069,-.022,-.092),(.3,.3,0))]
            _M['glme']=blend(P,.0065,5)
        o=bpy.data.objects.new('gm',_M['glme']); link(o,e,rubber() if not _M['glme'].materials else None); o.scale.x=-sg*1.15; o.scale.y=1.15; o.scale.z=1.15; lathe([(.058,-.028),(.067,-.022),(.067,.018),(.058,.024)],(0,0,.0),brass(),e,40); return e
    # ---- рыбка
    def mkfish(s):
        f=s.fish=emp('fish',s.head,(0,-.10,-.02)); f.scale=(1.42,)*3
        m,n,I=new('fishskin'); co=n('TexCoord',out=3); x=n('SeparateXYZ',{0:co}); sp=n.last
        c=n.ramp(n.math('ADD',n.math('ADD',n.math('MULTIPLY',sp.outputs[2],3.6),.5),n.math('MULTIPLY',n.math('SUBTRACT',n('TexNoise',{'Vector':co,'Scale':14.,'Detail':3}),.5),.25)),[(.08,'#ffe9c8'),(.26,'#ffae4a'),(.48,'#ff5c00'),(.85,'#d92c00')]); setin(m,'Base Color',c); setin(m,'Roughness',.24); setin(m,'Subsurface Weight',.10); setin(m,'Subsurface Radius',(1,.4,.15)); setin(m,'Subsurface Scale',.03); setin(m,'Coat Weight',.3); setin(m,'Coat Roughness',.12)
        mp=n('Mapping',{'Vector':co,'Scale':(1,1.,1.)}); vo=n('TexVoronoi',{'Vector':mp,'Scale':46.,'Randomness':.35}); ms=n('MapRange',{'Value':sp.outputs[1],'From Min':-.02,'From Max':.05,'To Min':0.,'To Max':.55}); setin(m,'Normal',n('Bump',{'Height':vo,'Strength':ms,'Distance':.006})); s.fm=m
        # тело смотрит в -Y
        me=blend([((.088,.105,.094),(0,-.010,0),(0,0,0)),((.079,.075,.080),(0,-.062,.004),(0,0,0)),((.060,.085,.068),(0,.080,.004),(0,0,0)),((.030,.055,.040),(0,.140,.008),(0,0,0)),((.044,.034,.030),(0,-.118,-.018),(0,0,0))],.007,8); link(bpy.data.objects.new('fb',me),f,m)
        w=mat('fw','#fbfdff',.08,coat=1); 
        im,k,_=new('iris'); co2=k('TexCoord',out=3); xx=k('SeparateXYZ',{0:co2}); q=k.last; rr=k.math('SQRT',k.math('ADD',k.math('POWER',q.outputs[0],2.),k.math('POWER',q.outputs[2],2.))); ir=k.ramp(k.math('MULTIPLY',rr,1.42),[(.0,'#020203'),(.50,'#020203'),(.55,'#5a2a08'),(.78,'#e09a2a'),(.92,'#7a3c0c'),(.97,'#1a0c06'),(1.,'#fbfdff')]); im.node_tree.nodes.active; setin(im,'Base Color',ir); setin(im,'Roughness',.05); setin(im,'Coat Weight',1.); im.node_tree.links.new(ir,im.node_tree.nodes['Principled BSDF'].inputs['Emission Color']); setin(im,'Emission Strength',.12)
        s.eyes=[]; s.lids=[]; g=mat('glint','#ffffff',.3,emit=9)
        for sg in(-1,1):
            e=emp('eye',f,(sg*.058,-.088,.036)); ey=ball(.046,(0,0,0),im,e,seg=40) if 0 else ball(.046,(0,0,0),im,e)
            s.eyes.append((e,sg)); gl=ball(.0068,(sg*.058-.014,-.088-.0415,.036+.018),g,f); g2=ball(.0032,(sg*.058+.013,-.088-.0425,.036-.013),g,f)
            up=[]; 
            lid=meshobj('lid',*s.cap(.0490,1.0),m,f); lid.location=(sg*.058,-.088,.036); lo=meshobj('lid2',*s.cap(.0486,1.0),m,f); lo.location=lid.location; s.lids.append((lid,lo,sg,(gl,g2)))
        lp=mat('lip','#f2602a',.25,coat=.6,sss=.2); s.mouth=meshobj('mouth',[(0,0,0)]*(28*10),[(i*10+j,i*10+(j+1)%10,((i+1)%28)*10+(j+1)%10,((i+1)%28)*10+j) for i in range(28) for j in range(10)],lp,f); s.mhole=ball((1,1,1),(0,-.138,-.020),mat('mh','#3a0a0c',.5),f)
        fn,k,_=new('fin'); co=k('TexCoord',out=2); xx=k('SeparateXYZ',{0:co}); u=k.last; ray=k.math('ABSOLUTE',k.math('SINE',k.math('MULTIPLY',u.outputs[1],46.))); c=k.mix(u.outputs[0],'#ff6a10','#ffb87a'); c=k.mix(k.math('MULTIPLY',ray,.35),c,'#fff0dc'); tr=k('BsdfTranslucent',{'Color':c}); d=k('BsdfPrincipled',{'Base Color':c,'Roughness':.3,'Coat Weight':.4}); a=k('MixShader',{0:.5,1:d,2:tr}); al=k.math('ADD',k.math('MULTIPLY',u.outputs[0],.42),k.math('MULTIPLY',ray,-.10)); a=k('MixShader',{0:k.math('MAXIMUM',al,0.),1:a,2:k('BsdfTransparent')}); fn.node_tree.links.new(a,fn.node_tree.nodes['Material Output'].inputs[0])
        s.fins=[]
        for nm in('tailU','tailD','dors','pecL','pecR','anal'):
            nu,nv=14,22; o=meshobj(nm,[(0,0,0)]*(nu*nv),grid(nu,nv),fn,f); uv=o.data.uv_layers.new(); 
            for l in o.data.loops: i,j=divmod(l.vertex_index,nv); uv.data[l.index].uv=(i/(nu-1),j/(nv-1))
            s.fins.append((nm,o,nu,nv))
    def cap(s,r,_):
        vs=[]; nu,nv=14,30
        for i in range(nu):
            for j in range(nv): a=(pi/2)*i/(nu-1); b=2*pi*j/(nv-1); vs.append((r*math.sin(a)*math.cos(b),r*math.sin(a)*math.sin(b),r*math.cos(a)))
        return vs,grid(nu,nv)
    def swim(s,t,look=(0,0),blink=0,lid=.12,sad=0,mouth=.25,yaw=0,pitch=0,roll=0,pos=(0,0,0),amp=1.,smile=.0):
        f=s.fish; f.location=(pos[0]+.006*math.sin(t*1.7),-.075+pos[1]+.004*math.sin(t*1.1+1),-.02+pos[2]+.007*math.sin(t*2.1)); f.rotation_euler=(pitch+.03*math.sin(t*1.9),roll+.03*math.sin(t*1.3),yaw+.04*math.sin(t*3.1)*amp)
        for e,sg in s.eyes: e.rotation_euler=(look[1]*.8,0,look[0]*.8+sg*.16)
        for u,l,sg,gs in s.lids:
            c=max(0,min(1,lid+(1-lid)*blink)); u.rotation_euler=(-.95+2.05*c*.80+.0,sg*(.42*sad),0); l.rotation_euler=(pi+.72-.52*max(blink,lid*.5),0,0)
            for q in gs: q.hide_render=blink>.5
        w=.0225+.008*smile; h=.0045+.020*mouth; pts=[]
        for i in range(28):
            a=2*pi*i/28; cx=w*math.cos(a); cz=h*math.sin(a)+smile*.017*(abs(math.cos(a))**2); 
            for j in range(10): b=2*pi*j/10; rr=.0062; pts+=[cx+rr*math.cos(b)*math.cos(a),-.150+rr*math.sin(b)+.25*abs(cx),-.022+cz+rr*math.cos(b)*math.sin(a)]
        s.mouth.data.vertices.foreach_set('co',pts); s.mouth.data.update(); s.mhole.scale=(w*.95,.006,max(.002,h*.95)); s.mhole.location=(0,-.146,-.022)
        for nm,o,nu,nv in s.fins:
            P=[]
            for i in range(nu):
                u=i/(nu-1)
                for j in range(nv):
                    v=j/(nv-1)
                    if nm[:4]=='tail':
                        sg=1 if nm=='tailU' else -1; an=sg*(.06+1.08*v); L=.185*(.62+.55*math.sin(pi*min(1,v*.9+.12)))*(1+.04*math.sin(v*30)); y=.170+L*u*math.cos(an*.9); z=.008+L*u*math.sin(an*.9)*1.05-.035*u*u*v; x=amp*(.040*u*math.sin(t*5.2-u*2.8+v*1.2)+.014*u*u*math.sin(t*7.9-v*5)); x+=.012*u*math.sin(v*9)
                        y-=.05*u*u
                    elif nm=='dors': y=-.02+.125*v+.055*u; z=.082+.075*u*math.sin(pi*(v*.80+.16))-.05*(v-.35)**2*6*.2; x=amp*.016*u*math.sin(t*4.4+v*4)
                    elif nm=='anal': y=.075+.06*v+.05*u; z=-.055-.055*u*math.sin(pi*(v*.8+.15)); x=amp*.012*u*math.sin(t*4.7+v*3)
                    else:
                        sg=1 if nm=='pecL' else -1; fl=math.sin(t*6.0+(0 if sg>0 else .5))*.38*amp; an=-.95+1.25*v; L=.105*(.62+.45*math.sin(pi*v)); q=L*u; x=sg*(.076+q*math.cos(.55+fl*.6)); y=-.022+q*math.sin(an+.75)*.9; z=-.030-q*math.sin(.42+fl)*.75+.010*u*math.sin(v*14)
                    P+=[x,y,z]
            o.data.vertices.foreach_set('co',P); o.data.update()
    def water(s,level,t,sx=0.):
        """level — высота в шлеме, м от центра"""
        s.glvn.outputs[0].default_value=level; s.gsln.outputs[0].default_value=sx; s.gphn.outputs[0].default_value=t*5; s.iw.inputs['Location'].default_value=(t*.045,t*.030,0); s.iw2.inputs['Location'].default_value=(-t*.050,t*.022,0)
        r0=.335; P=[]
        for i in range(s.nr):
            for j in range(s.na):
                a=2*pi*j/s.na; z=level; r=math.sqrt(max(.0004,r0*r0-z*z))*i/(s.nr-1); x=r*math.cos(a); y=r*math.sin(a); fy=-HR*.6-.03
                if y<fy: x*=1; y=fy
                P+=[x,y,level+x*sx+.0035*math.sin(26*x+t*5)+.003*math.sin(21*y-t*4.3)]
        s.surf.data.vertices.foreach_set('co',P); s.surf.data.update()
    def pct(s,k): s.needle.rotation_euler=(0,math.radians(-135+270*k/100),0)
    def limb(s,o,a,b,bend,r0,r1,L,folds,ph=0):
        a,b=V(a),V(b); d=b-a; D=max(.05,min(L*.999,d.length)); h=math.sqrt(max(0,(L/2)**2-(D/2)**2)); dn=d.normalized(); bv=V(bend); bv=(bv-dn*bv.dot(dn)).normalized(); k=a+d*.5+bv*h; pts=[]
        for i in range(17):
            u=i/16; p=a.lerp(k,u*2) if u<.5 else k.lerp(b,u*2-1); q=(1-u)**2*a+2*u*(1-u)*(a+d*.5+bv*h*1.9)+u*u*b; p=p.lerp(q,.55); w=1+folds*(math.sin(u*31+ph)*.55+math.sin(u*17+ph*2)*.45)*(.5+.5*math.exp(-((u-.5)/.22)**2)+.5*math.exp(-((u-1)/.16)**2)); pts.append((*p,(r0+(r1-r0)*u)*w))
        settube(o,pts)
    def pose(s,loc=None,bob=0,lean=(0,0),yaw=0,head=(0,0,0),feet=((0,0,0),(0,0,0)),footrot=((0,0),(0,0)),hands=None):
        if loc is not None: s.root.location=loc
        s.body.location=(lean[0]*.5,0,bob); s.body.rotation_euler=(lean[1],lean[0]*.6,yaw); s.head.rotation_euler=head; M=Matrix.Translation(s.body.location)@s.body.rotation_euler.to_matrix().to_4x4()
        hands=hands or ((-.36,-.05,.50),(.36,-.05,.50))
        for i,(o,bt,sg) in enumerate(s.leg):
            f=V((sg*.125,0,0))+V(feet[i]); bt.location=f; bt.rotation_euler=(footrot[i][0],0,sg*.10+footrot[i][1]); up=bt.rotation_euler.to_matrix()@V((0,.03,.20)); s.limb(o,M@V((sg*.115,.0,.56)),f+up,(0,-1,0),1.10,.86,.54,.13,sg)
        for i,(o,gl,sg) in enumerate(s.arm):
            h=V(hands[i]); sh=M@V((sg*.255,.0,.815)); s.limb(o,sh,h,(sg*.6,.7,-.1),1.12,.80,.56,.14,sg+2); d=(h-(sh+h)*.5-V((sg*.10,.08,0))*.5); gl.location=h; gl.rotation_euler=(-d).to_track_quat('Z','Y').to_euler(); gl.rotation_euler.z+=0
def sky(sun_el=9,sun_az=0,strength=.12,clouds=.5,seed=0,dust=2.,sunk=1.,csc=1.,bake=True):
    sc=bpy.context.scene; w=sc.world; nt=w.node_tree; n=NT(w); bg=nt.nodes['Background']; t=nt.nodes.new('ShaderNodeTexSky'); t.sky_type='MULTIPLE_SCATTERING'; t.sun_elevation=math.radians(sun_el); t.sun_rotation=math.radians(sun_az); t.sun_disc=False
    for k,v in(('aerosol_density',dust),('dust_density',dust),('air_density',1.2),('ozone_density',1.6)):
        if hasattr(t,k): setattr(t,k,v)
    c=t.outputs[0]
    if clouds:
        g=n('TexCoord',out=0); x=n('SeparateXYZ',{0:g}); q=n.last; z=n.math('MAXIMUM',q.outputs[2],.015); den=n.math('ADD',z,.12); p=n('CombineXYZ',{0:n.math('DIVIDE',q.outputs[0],den),1:n.math('DIVIDE',q.outputs[1],den),2:seed*3.7}); f=n('TexNoise',{'Vector':n('Mapping',{'Vector':p,'Scale':(csc*.55,csc*1.25,1.)}),'Scale':1.6,'Detail':9,'Roughness':.60,'Distortion':.5}); dn=n('MapRange',{'Value':f,'From Min':.62-.22*clouds,'From Max':.86-.12*clouds}); dn=n.math('MULTIPLY',dn,n('MapRange',{'Value':q.outputs[2],'From Min':.0,'From Max':.10}))
        S=V((math.sin(math.radians(sun_az))*math.cos(math.radians(sun_el)),math.cos(math.radians(sun_az))*math.cos(math.radians(sun_el)),math.sin(math.radians(sun_el)))); dt=n('VectorMath',{0:g,1:S},out=1,operation='DOT_PRODUCT'); lit=n.math('POWER',n.math('MAXIMUM',dt,0.),6.); cc=n.mix(lit,(3.2,2.4,2.9),(26.,14.5,7.)); c=n.mix(n.math('MULTIPLY',dn,.82),c,cc)
    nt.links.new(c,bg.inputs[0]); bg.inputs[1].default_value=1.
    import os,hashlib
    f=B5+'work/sky_'+hashlib.md5(repr((sun_el,sun_az,clouds,seed,dust,csc)).encode()).hexdigest()[:8]+'.exr'
    if not os.path.exists(f):
        cd=bpy.data.cameras.new('pan'); cd.type='PANO'; cd.panorama_type='EQUIRECTANGULAR'; co_=bpy.data.objects.new('pan',cd); link(co_); co_.rotation_euler=(pi/2,0,-pi/2); sc.camera=co_; r=sc.render; old=(r.resolution_x,r.resolution_y,sc.cycles.samples); r.resolution_x,r.resolution_y=4096,2048; sc.cycles.samples=4; sc.cycles.use_denoising=False; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'; tr=r.film_transparent; r.film_transparent=False; g_=f[:-4]+f'_{os.getpid()}.exr'; r.filepath=g_; bpy.ops.render.render(write_still=True); os.replace(g_,f); r.film_transparent=tr; sc.cycles.use_denoising=True; r.image_settings.file_format='PNG'; r.resolution_x,r.resolution_y,sc.cycles.samples=old; bpy.data.objects.remove(co_)
    if bake: en=nt.nodes.new('ShaderNodeTexEnvironment'); en.image=bpy.data.images.load(f); nt.links.new(en.outputs[0],bg.inputs[0])
    bg.inputs[1].default_value=strength; w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=1024
    S=V((math.sin(math.radians(sun_az))*math.cos(math.radians(sun_el)),math.cos(math.radians(sun_az))*math.cos(math.radians(sun_el)),math.sin(math.radians(sun_el))))
    d=bpy.data.lights.new('sun','SUN'); d.energy=5.5*sunk; d.angle=math.radians(.9); d.color=lin('#ffb870'); o=bpy.data.objects.new('sun',d); o.rotation_euler=S.to_track_quat('Z','Y').to_euler(); link(o); return S
