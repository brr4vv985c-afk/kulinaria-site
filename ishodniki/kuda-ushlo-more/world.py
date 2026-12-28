from fk import *; from fk import _M
rng=np.random.default_rng(7)
def vnoise(x,y,seed=0):
    r=np.random.default_rng(seed).random((256,256)); xi=np.floor(x).astype(int); yi=np.floor(y).astype(int); fx=x-xi; fy=y-yi; fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy); g=lambda a,b:r[a%256,b%256]
    return (g(xi,yi)*(1-fx)+g(xi+1,yi)*fx)*(1-fy)+(g(xi,yi+1)*(1-fx)+g(xi+1,yi+1)*fx)*fy
def fbm(x,y,o=5,seed=0): return sum(.5**i*(vnoise(x*2**i+i*17.3,y*2**i+i*9.1,seed+i)-.5) for i in range(o))
def cracks(x,y,seed=0):
    """плитки потрескавшегося ила: расстояние до границы, высота плитки"""
    r=np.random.default_rng(seed+50); J=r.random((128,128,3)); xi=np.floor(x).astype(int); yi=np.floor(y).astype(int); f1=np.full(x.shape,9.); f2=f1.copy(); h=np.zeros(x.shape); px=np.zeros(x.shape); py=px.copy()
    for a in(-1,0,1):
        for b in(-1,0,1):
            q=J[(xi+a)%128,(yi+b)%128]; cx=xi+a+.12+.76*q[...,0]; cy=yi+b+.12+.76*q[...,1]; d=np.hypot(x-cx,y-cy); m=d<f1; f2=np.where(m,f1,np.minimum(f2,d)); h=np.where(m,q[...,2],h); f1=np.where(m,d,f1)
    return f2-f1,h,f1
class Ground:
    def __init__(s,seed=1,cr=1.,dune=1.,flat=2.5): s.seed,s.cr,s.dune,s.flat=seed,cr,dune,flat
    def base(s,x,y):
        x=np.asarray(x,float); y=np.asarray(y,float); r=np.hypot(x,y); k=np.clip((r-s.flat)/9,0,1); return s.dune*k*(1.5*fbm(x*.055+3,y*.085,3,s.seed)+.5*fbm(x*.21,y*.16,3,s.seed+9))+.05*fbm(x*.5,y*.5,3,s.seed+4)
    def h(s,x,y,fine=True):
        x=np.asarray(x,float); y=np.asarray(y,float); b=s.base(x,y)
        if not fine: return b
        wx=x+.22*fbm(x*1.6,y*1.6,3,s.seed+20); wy=y+.22*fbm(x*1.6+9,y*1.6,3,s.seed+21); e,hh,f1=cracks(wx*2.3,wy*2.3,s.seed); mask=np.clip(.75+1.6*fbm(x*.33,y*.33,3,s.seed+30),0,1)*s.cr
        t=np.clip(e/.16,0,1); t=t*t*(3-2*t); return b+mask*(.055*t+.020*hh*t+.022*t*np.clip(f1-.15,0,.6)-.050)+.010*fbm(x*7,y*7,4,s.seed+31)
def gmat(wet=None):
    m,n,I=new('ground'); geo=n('NewGeometry',out=0); at=n('Attribute',{},2,attribute_name='crk'); a=n('TexNoise',{'Vector':geo,'Scale':.55,'Detail':6,'Roughness':.62}); b=n('TexNoise',{'Vector':geo,'Scale':9.,'Detail':5,'Roughness':.7}); g=n('TexNoise',{'Vector':geo,'Scale':150.,'Detail':3,'Roughness':.8})
    f=n.math('ADD',n.math('MULTIPLY',a,.6),n.math('MULTIPLY',b,.4)); c=n.ramp(f,[(.34,'#6b543f'),(.46,'#94795a'),(.56,'#b89d78'),(.66,'#e2d4bb')]); c=n.mix(n.ramp(at,[(.0,1.),(.32,.0)]),c,'#1c130d'); c=n.mix(n.math('MULTIPLY',n.ramp(g,[(.55,0.),(.75,1.)]),.35),c,'#efe5d2')
    setin(m,'Base Color',c); setin(m,'Roughness',.92); setin(m,'Specular IOR Level',.25); h=n.math('ADD',n.math('MULTIPLY',b,.8),n.math('MULTIPLY',g,.25)); setin(m,'Normal',n('Bump',{'Height':h,'Strength':.55,'Distance':.035})); return m
def ground(G,cx=0,cy=0,near=5.,N=620,far=1400.,holes=None):
    """сетка, плотная у (cx,cy) и редеющая к горизонту"""
    u=np.linspace(-1,1,N); k=np.sign(u)*(np.abs(u)*near*1.0+(far-near)*np.abs(u)**9); X,Y=np.meshgrid(k,k,indexing='ij'); X=X+cx; Y=Y+cy; st=np.maximum(np.gradient(X,axis=0),np.gradient(Y,axis=1)); fz=G.h(X,Y); bz=G.base(X,Y); w=np.clip(1.6-st/.10,0,1); Z=bz+(fz-bz)*w
    x=X+.22*fbm(X*1.6,Y*1.6,3,G.seed+20); y=Y+.22*fbm(X*1.6+9,Y*1.6,3,G.seed+21); e,_,_=cracks(x*2.3,y*2.3,G.seed); mask=np.clip(.75+1.6*fbm(X*.33,Y*.33,3,G.seed+30),0,1)*G.cr; e=1-(1-np.clip(e/.30,0,1))*mask*np.clip(1.3-st/.5,0,1)
    me=bpy.data.meshes.new('ground'); n=N*N; me.vertices.add(n); me.vertices.foreach_set('co',np.stack([X,Y,Z],-1).ravel().astype('f')); i=np.arange(n).reshape(N,N); f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel().astype('i')); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype='i')); me.polygons.foreach_set('use_smooth',np.ones(len(f),bool)); me.update(calc_edges=True)
    a=me.attributes.new('crk','FLOAT','POINT'); a.data.foreach_set('value',e.ravel().astype('f')); o=bpy.data.objects.new('ground',me); return link(o,None,gmat())
def rockmesh(seed,rough=.35):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1); R_=random.Random(seed); of=V((R_.uniform(0,50),)*3)
    for v in bm.verts:
        p=v.co.copy(); v.co=p*(1+rough*noise.fractal(p*1.1+of,1.,2.,4)); v.co+=p*.10*abs(noise.noise(p*3+of)); v.co.z*=.62
    me=bpy.data.meshes.new('rock'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return me
def rockm(): return worn('rock',['#3b3028','#5d4c3d','#8a755c'],(.8,.95),0,2.5,edge='#cdbb9c',dirt='#1d1510',bump=(.9,8),edgep=(.55,.68))
def star(loc,r,rz,col='#b8452a'):
    m=worn('star'+col,[col,'#d9764a'],(.6,.8),0,20,bump=(1.,70)); P=[((r*.30,r*.30,r*.20),(0,0,r*.12),(0,0,0))]
    for k in range(5):
        a=2*pi*k/5
        for q in range(5): u=.25+.16*q; P.append(((r*.20,r*(.20-.030*q),r*(.16-.024*q)),(r*u*math.cos(a),r*u*math.sin(a),r*.09),(0,0,a)))
    key=f'star{r:.2f}'; me=_M.get(key) or blend(P,r*.05,4); _M[key]=me; o=bpy.data.objects.new('star',me); o.location=loc; o.rotation_euler=(0,0,rz); link(o,None,m if not me.materials else None); return o
def coral(loc,h,seed,col='#d8cbb8'):
    R_=random.Random(seed); m=worn('coral'+col,[col,'#efe6d6'],(.8,.95),0,12,bump=(1.,60)); e=emp('coral',None,loc)
    def br(p,d,l,r,k):
        q=p+d*l; mid=p.lerp(q,.5)+V((R_.gauss(0,.08),R_.gauss(0,.08),0))*l; tube([(*p,1),(*mid,.9),(*q,.75)],r,m,e,res=3)
        if k>0:
            for _ in range(R_.choice((2,3))): br(q,(d+V((R_.gauss(0,.55),R_.gauss(0,.55),R_.uniform(-.1,.35)))).normalized(),l*R_.uniform(.6,.85),r*.72,k-1)
    for _ in range(3): br(V((R_.gauss(0,.03),R_.gauss(0,.03),0)),V((R_.gauss(0,.35),R_.gauss(0,.35),1)).normalized(),h*.32,h*.05,3)
    return e
def scatter(G,n,rmin,rmax,smin,smax,seed=0,avoid=None,cx=0,cy=0,coral_=0,stars=0):
    R_=random.Random(seed); ms=[rockmesh(seed+i) for i in range(5)]; m=rockm()
    for q in ms: q.materials.append(m)
    k=0
    while k<n:
        a=R_.uniform(0,2*pi); r=rmin+(rmax-rmin)*R_.random()**1.3; x,y=cx+r*math.cos(a),cy+r*math.sin(a)
        if avoid and avoid(x,y): continue
        s=smin+(smax-smin)*R_.random()**3*(.4+.6*r/rmax); o=bpy.data.objects.new('r',R_.choice(ms)); o.location=(x,y,float(G.base(x,y))+s*.05); o.scale=(s*R_.uniform(.7,1.3),s*R_.uniform(.7,1.3),s*R_.uniform(.6,1.1)); o.rotation_euler=(R_.gauss(0,.2),R_.gauss(0,.2),R_.uniform(0,6.28)); link(o); k+=1
    for i in range(coral_):
        while 1:
            a=R_.uniform(0,2*pi); r=R_.uniform(rmin,rmax*.4); x,y=cx+r*math.cos(a),cy+r*math.sin(a)
            if not(avoid and avoid(x,y)): break
        coral((x,y,float(G.base(x,y))-.03),R_.uniform(.35,.95),seed*10+i,R_.choice(('#d8cbb8','#c98f7d','#b9a08c')))
    for i in range(stars):
        while 1:
            a=R_.uniform(0,2*pi); r=R_.uniform(rmin*.5,rmax*.2); x,y=cx+r*math.cos(a),cy+r*math.sin(a)
            if not(avoid and avoid(x,y)): break
        star((x,y,float(G.h(x,y))+.005),R_.choice((.10,.14,.18)),R_.uniform(0,6))
def ribs(loc,rz,s=1.,n=11):
    e=emp('ribs',None,loc); e.rotation_euler=(0,.05,rz); e.scale=(s,)*3; m=worn('bone',['#a8987c','#cfc2a6','#ece3cd'],(.65,.9),0,3,edge='#fff8e8',dirt='#4a3a28',bump=(.6,14))
    for i in range(n):
        u=i/(n-1); H=2.6*(.45+.55*math.sin(pi*(u*.8+.15))); W=1.35*(.5+.5*math.sin(pi*(u*.8+.15)))
        ball((.17,.13,.17),(0,i*.62,.12),m,e)
        for sg in(-1,1): tube([(sg*.08,i*.62,.12,1.),(sg*W*.85,i*.62+.05,H*.22,1.05),(sg*W*1.15,i*.62+.14,H*.58,.9),(sg*W*.80,i*.62+.24,H*.90,.7),(sg*W*.30,i*.62+.32,H*1.02,.35)],.085,m,e,res=5)
    return e
def rust(): return worn('rust',['#2a1610','#5a2c18','#8a4a24','#6d5a4c','#2f3a44'],(.6,.92),.25,.35,edge='#c98a55',dirt='#120a07',bump=(.9,3.5))
def ship(loc,rot,s=1.):
    """сухогруз: корпус по шпангоутам, надстройка, труба, мачты, грузовые стрелы"""
    e=emp('ship',None,loc); e.rotation_euler=rot; e.scale=(s,)*3; m=rust(); nu,nv=72,26; L=60.; vs=[]
    for i in range(nu):
        u=i/(nu-1); y=(u-.5)*L; bow=max(0,(u-.72)/.28); st=max(0,(.14-u)/.14); W=4.6*(1-bow**2.1)*(1-.45*st**2); D=7.6+2.6*bow**2+1.0*st
        for j in range(nv):
            v=j/(nv-1); a=v*pi; c=math.cos(a); sn=math.sin(a); k=2.0/(4.6-3.0*bow-1.6*st); x=W*(abs(c)**k)*(1 if c>0 else -1); z=D-D*(abs(sn)**k)*(1-.65*st**1.5); yy=y+(z/D)*bow*4.2-st*(1-z/D)*2.; x+=.05*noise.noise(V((x*.5,yy*.6,z*.6)))
            vs.append((x,yy,z))
    h=meshobj('hull',vs,grid(nu,nv)+[tuple(range(nv)),tuple(range((nu-1)*nv,nu*nv))],m,e); so=h.modifiers.new('s','SOLIDIFY'); so.thickness=.12
    dk=[]; 
    for i in range(nu):
        a,b=vs[i*nv],vs[i*nv+nv-1]; dk+=[(a[0],a[1],a[2]-1.0),(b[0],b[1],b[2]-1.0)]
    meshobj('deck',dk,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(nu-1)],m,e,False)
    # листы обшивки: сварные пояса
    for z in(2.2,3.8,5.4,6.9):
        for sg in(0,1):
            pts=[]
            for i in range(4,nu-3,2):
                row=vs[i*nv:(i+1)*nv]; half=row[:nv//2] if sg==0 else row[nv//2:][::-1]
                q=min(half,key=lambda p:abs(p[2]-z)); 
                for p0,p1 in zip(half,half[1:]):
                    if (p0[2]-z)*(p1[2]-z)<=0 and abs(p0[2]-p1[2])>1e-5: f=(z-p0[2])/(p1[2]-p0[2]); q=tuple(p0[c]+(p1[c]-p0[c])*f for c in range(3)); break
                pts.append((q[0]*1.012,q[1],q[2]))
            tube(pts,.055,m,e,res=1)
    hm=mat('hole','#050404',.9)
    for i in range(14):
        y=-20+i*2.9
        for sg in(-1,1): cyl(.24,.5,(sg*4.45*(1 if abs(y)<14 else .97),y,6.1),hm,e,rot=(0,pi/2,0),seg=16); lathe([(.24,-.06),(.32,-.06),(.32,.06),(.24,.06)],(sg*4.66*(1 if abs(y)<14 else .97),y,6.1),m,e,16,rot=(0,pi/2,0))
    p2=worn('paint2',['#6a5e52','#a39a8a','#c4bcaa','#7a4a2c'],(.6,.9),.1,.5,edge='#8a4a24',dirt='#2a1610',bump=(.7,4))
    for (w,l,hh),(y,z) in(((7.4,11,2.7),(-17,7.9)),((6.6,8.6,2.5),(-17.4,10.5)),((6.9,5.4,2.4),(-16.2,12.9)),((3.2,3.,1.2),(-16.6,14.7))):
        box((w,l,hh),(0,y,z),p2,e,bev=.06)
        for k in range(int(w//1.25)): box((.62,.1,.72),(-w/2+.85+k*1.25,y+l/2+.02,z+.25),hm,e,bev=.02)
        for k in range(int(l//1.5)):
            for sg in(-1,1): box((.1,.62,.72),(sg*(w/2+.02),y-l/2+.9+k*1.5,z+.25),hm,e,bev=.02)
        box((w+.7,l+.7,.10),(0,y,z+hh/2+.02),m,e,bev=.02)
    o=cyl(1.35,5.2,(0,-20.6,14.0),m,e,rot=(-.14,0,0),bev=.05); lathe([(1.37,-.5),(1.42,-.5),(1.42,.5),(1.37,.5)],(0,-20.9,15.2),worn('red',['#7a1f14','#a83a20'],(.6,.9),0,1,edge='#5a2c18'),e,40,rot=(-.14,0,0))
    for y,hh in((-4,13),(13,11.5)):
        tube([(0,y,6.5,1.2),(0,y,6.5+hh,.6)],.24,m,e,sm=False); tube([(-2.4,y,6.5+hh*.72),(2.4,y,6.5+hh*.72)],.12,m,e,sm=False)
        for sg in(-1,1): tube([(sg*.3,y+.2,8.2),(sg*1.8,y+7.5,6.5+hh*.62)],.13,m,e,sm=False); tube([(0,y,6.5+hh),(sg*1.8,y+7.5,6.5+hh*.62)],.035,m,e,sm=False); tube([(0,y,6.5+hh),(sg*4.2,y-5,7.)],.035,m,e,sm=False)
    for y in(2.6,20.): box((4.6,6.4,1.1),(0,y,7.2),m,e,bev=.08)
    for sg in(-1,1):
        pts=[(vs[i*nv+(0 if sg>0 else nv-1)][0],vs[i*nv][1],vs[i*nv][2]+.95) for i in range(2,nu-2,2)]; tube(pts,.035,m,e,res=1); tube([(a,b,c-.45) for a,b,c in pts],.025,m,e,res=1)
        for a,b,c in pts: tube([(a,b,c),(a,b,c-1.)],.03,m,e,res=1,sm=False)
    for sg in(-1,1):
        q=emp('anc',e,(sg*2.9,25.2,5.2)); q.rotation_euler=(0,sg*.3,sg*-.4); tube([(0,0,1.),(0,0,-1.1)],.14,m,q,sm=False); tube([(-.9,0,-.5),(-.5,0,-1.1),(0,0,-1.25),(.5,0,-1.1),(.9,0,-.5)],.13,m,q)
    return e
def orb(loc,R,S):
    """океан, висящий в небе"""
    e=emp('orb',None,loc); m,n,I=new('orb'); t=m.node_tree; co=n('TexCoord',out=3); lw=n('LayerWeight',{'Blend':.35},1); nz=n('NewGeometry',out=1); dt=n('VectorMath',{0:nz,1:S},out=1,operation='DOT_PRODUCT')
    a=n('TexNoise',{'Vector':co,'Scale':3.2,'Detail':10,'Roughness':.62,'Distortion':1.4}); n_a=a; b=n('TexNoise',{'Vector':co,'Scale':22.,'Detail':8,'Roughness':.65,'Distortion':.8}); s_=n('TexVoronoi',{'Vector':n('VectorMath',{0:co,1:n('TexNoise',{'Vector':co,'Scale':2.},1)},operation='ADD'),'Scale':9.},feature='SMOOTH_F1')
    lit=n('MapRange',{'Value':dt,'From Min':-.75,'From Max':.95}); c=n.ramp(lit,[(0.,(.003,.018,.045)),(.35,(.006,.055,.11)),(.65,(.02,.18,.24)),(.88,(.12,.48,.48)),(1.,(.75,.85,.68))]); c=n.mix(n.math('MULTIPLY',n.ramp(a,[(.40,0.),(.72,1.)]),.55),c,(.05,.36,.42),'ADD'); f2=n.ramp(b,[(.60,0.),(.72,1.)]); c=n.mix(n.math('MULTIPLY',n.math('MULTIPLY',f2,n.ramp(a,[(.48,0.),(.62,1.)])),.55),c,(.75,.95,.95))
    rim=n.math('POWER',lw,3.0); c=n.mix(n.math('MULTIPLY',rim,n.math('ADD',.25,n.math('MULTIPLY',lit,.75))),c,(1.5,1.25,.95),'ADD'); em=n('Emission',{'Color':c,'Strength':1.15}); gl=n('BsdfGlossy',{'Roughness':.22,'Color':(.8,.9,1,1),'Normal':n('Bump',{'Height':n.math('ADD',b,a),'Strength':.5,'Distance':R*.03})}); mx=n('MixShader',{0:.16,1:em,2:gl}); t.links.new(mx,t.nodes['Material Output'].inputs[0])
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=6,radius=R)
    for v in bm.verts: p=v.co.normalized(); v.co=p*R*(1+.018*noise.fractal(p*2.2,1.,2.,4)+.004*noise.noise(p*14))
    me=bpy.data.meshes.new('orb'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new('orbm',me); link(o,e,m); o.visible_shadow=False; o.visible_diffuse=False
    return e,o
def whale(parent,loc,rot,s,col=(.004,.02,.035),em=1.):
    m,n,I=new('whale'); t=m.node_tree; t.links.new(n('Emission',{'Color':(*col,1),'Strength':em}),t.nodes['Material Output'].inputs[0]); P=[]
    for i in range(12): u=i/11; r=.17*math.sin(pi*min(1,(u*.86+.12)))**.75*(1-.55*u**2.2); P.append(((max(.022,r),.10,max(.02,r*.92)),(0,u*1.1,.03*math.sin(u*3)),(0,0,0)))
    for sg in(-1,1): P+=[((.05,.040,.016),(sg*.15,.30,-.08),(0,.5*sg,sg*-.5)),((.13,.045,.012),(sg*.22,.36,-.11),(0,.4*sg,sg*-.65)),((.10,.050,.012),(sg*.085,1.17,.03),(0,0,sg*.55)),((.07,.035,.010),(sg*.16,1.24,.03),(0,0,sg*.75))]
    me=blend(P,.016,5); o=bpy.data.objects.new('wh',me); o.location=loc; o.rotation_euler=rot; o.scale=(s,)*3; link(o,parent,m); o.visible_shadow=False; return o
