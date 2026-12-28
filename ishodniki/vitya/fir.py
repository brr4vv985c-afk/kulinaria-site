from who import *
def bmesh_branch(name,seed,L=1.,snow=0,dens=1.):
    """ветка вдоль +X, лежит в XY, иголки – тонкие треугольники"""
    R=random.Random(seed); vs=[];fs=[];mi=[]
    def tri(p,d,l,w):
        d=d.normalized(); q=d.cross(V((R.uniform(-1,1),R.uniform(-1,1),R.uniform(-1,1)))).normalized()*w; b=len(vs); vs.extend([tuple(p-q),tuple(p+q),tuple(p+d*l)]); fs.append((b,b+1,b+2)); mi.append(0 if R.random()<.7 else 1)
    def stem(a,b,r):
        d=(b-a).normalized(); u=d.cross(V((0,0,1))).normalized(); w=d.cross(u); k=len(vs)
        for p,q in((a,r),(b,r*.35)): vs.extend([tuple(p+(u*math.cos(t)+w*math.sin(t))*q) for t in(0,2.09,4.19)])
        for i in range(3): j=(i+1)%3; fs.append((k+i,k+j,k+3+j,k+3+i)); mi.append(2)
    def twig(a,d,l,r,n):
        d=d.normalized(); b=a+d*l+V((0,0,-.10*l)); stem(a,b,r)
        for i in range(n):
            f=(i+.5)/n; p=a.lerp(b,f); 
            for _ in range(3):
                t=R.uniform(0,2*pi); u=d.cross(V((0,0,1))).normalized(); w=u.cross(d); o=u*math.cos(t)*1.25+w*math.sin(t)*.75+d*.75; tri(p,o,.085*R.uniform(.8,1.15)*(1-.35*f),.0052)
        for _ in range(5): tri(b,d+V((R.uniform(-.5,.5),R.uniform(-.5,.5),R.uniform(-.4,.4))),.07,.005)
    twig(V((0,0,0)),V((1,0,0)),L,.016,int(34*dens))
    for i in range(int(11*dens)):
        f=.10+.82*i/(11*dens-1)
        for sg in(-1,1): twig(V((f*L,0,-.10*f*L)),V((.75,sg*R.uniform(.75,1.),R.uniform(-.12,.10))),L*(.50*(1-f)+.10)*R.uniform(.85,1.1),.007,max(5,int(24*dens*(1-f)*.8+6)))
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); me.polygons.foreach_set('material_index',mi)
    for m in(mat('ndl','#1f5a34',.55,spec=.35),mat('ndl2','#3a8147',.55,spec=.35),mat('bark','#4a2f1d',.9)): me.materials.append(m)
    return me
def inst(me,loc,rot,sc,parent=None):
    o=bpy.data.objects.new('b',me); o.location=loc; o.rotation_euler=rot; o.scale=(sc,)*3 if not hasattr(sc,'__len__') else sc; return link(o,parent)
def snowblob(seed):
    R=random.Random(seed); return blend([((R.uniform(.12,.2),R.uniform(.09,.16),.045),(.35+.17*i,R.uniform(-.13,.13),-.02-.05*i),(0,.1,R.uniform(0,3))) for i in range(4)],.02,6,'sn')
class Item:
    """предмет, который появляется в t0"""
    def __init__(s,e,t0,how='pop',d=.42,h=.9): s.e=e; s.t0=t0; s.how=how; s.d=d; s.h=h; s.z=e.location.z; s.r=e.rotation_euler.copy()
    def at(s,t):
        u=(t-s.t0)/s.d; e=s.e
        if u<0: e.scale=(1e-4,)*3; e.location.z=s.z-50; return
        u=min(1,u)
        if s.how=='pop': k=1+2.2*(u-1)**3+1.2*(u-1)**2 if u<1 else 1; e.scale=(max(.02,k),)*3; e.location.z=s.z
        else:
            k=min(1,u/.55); e.location.z=s.z+s.h*(1-k*k); q=max(0,(u-.55)/.45); b=.16*math.sin(q*pi)*(1-q) if u>.55 else 0; e.scale=(1+b*.6,1+b*.6,1-b); e.rotation_euler=s.r
def stone(): return mat('stone','#8a8078',.9,bump=('noise',30,.6),var=.25)
def iron(): return mat('iron','#2c2a2c',.45,metal=.7,bump=('noise',60,.25))
def wood(n='wood',c='#a86c3a',s=9): return mat(n,c,.6,bump=('wood',s,.35))
def lamp_mat(n,c,e): return mat(n,c,.3,emit=e)
