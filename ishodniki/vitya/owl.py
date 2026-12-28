from room import *; from out import *
class Owl:
    def __init__(s,loc=(0,0,0),rz=0,sc=1.,mask=True,c=0):
        P=[('#8a5f3c','#d9b78a'),('#6f6a66','#cfc6ba'),('#a8713a','#f0d9ae')][c]; b=mat('owb%d'%c,P[0],.9,sheen=.7,bump=('noise',70,.6),var=.2); w=mat('oww%d'%c,P[1],.9,sheen=.6,bump=('noise',90,.4)); dk=mat('owd','#4a3020',.8); bk=mat('beak','#e8a02c',.4,coat=.4)
        s.root=empty('owl',None,loc); s.root.rotation_euler.z=rz; s.root.scale=(sc,)*3; r=s.root; s.bd=empty('ob',r)
        k='owl_body'; me=bpy.data.meshes.get('OB%d'%c)
        if not me: me=blend([((.105,.095,.135),(0,0,.145),(0,0,0)),((.09,.085,.07),(0,0,.23),(0,0,0)),((.05,.04,.03),(0,.09,.06),(.5,0,0))],.010,5); me.name='OB%d'%c; me.materials.append(b)
        link(bpy.data.objects.new('ob',me),s.bd); ball((.078,.03,.105),(0,-.073,.135),w,s.bd)
        for j,z in enumerate((.19,.155,.12,.085)):
            for i in range(-1-(j%2==0)*0,2): x=(i+(.5 if j%2 else 0))*.042; (abs(x)<.062) and tube([(x-.011,-.104+abs(x)*.12,z+.007),(x,-.106+abs(x)*.12,z-.004),(x+.011,-.104+abs(x)*.12,z+.007)],.0032,b,s.bd,res=1,sm=False)
        s.wg=[]
        for sg in(-1,1): e=empty('wg',s.bd,(sg*.098,.0,.205)); ball((.028,.062,.095),(sg*.010,.005,-.075),b,e); s.wg.append((e,sg))
        for sg in(-1,1): [tube([(sg*.04,-.05,.022),(sg*.04+dx*.6,-.085,.016),(sg*.04+dx,-.105,.004)],.009,bk,r,res=2) for dx in(-.018,0,.018)]
        s.h=empty('oh',s.bd,(0,0,.275)); H=s.h; m2=bpy.data.meshes.get('OH%d'%c)
        if not m2: m2=blend([((.112,.095,.088),(0,0,.03),(0,0,0)),((.022,.02,.055),(-.078,.0,.105),(0,-.45,0)),((.022,.02,.055),(.078,.0,.105),(0,.45,0))],.008,4); m2.name='OH%d'%c; m2.materials.append(b)
        link(bpy.data.objects.new('oh',m2),H); s.ld=[]
        for sg in(-1,1):
            ball((.052,.018,.052),(sg*.045,-.083,.032),w,H); ball((.034,.016,.034),(sg*.045,-.094,.032),mat('oye','#ffc21f',.12,coat=1),H,seg=24); ball((.017,.008,.017),(sg*.045,-.108,.032),mat('pupil','#050505'),H,seg=16); ball(.0042,(sg*.045-.006,-.116,.040),mat('glint','#ffffff'),H,seg=8)
            e=empty('ol',H,(sg*.045,-.085,.068)); q=ball((.041,.030,.034),(0,-.004,.0),b,e,seg=20); s.ld.append((e,sg))
        ball((.012,.022,.018),(0,-.108,.006),bk,H,(.5,0,0),16)
        if mask: 
            pk=mat('pinkm','#e86a9a',.7,sheen=.6); s.mk=empty('mk',H,(0,-.05,.098)); s.mk.rotation_euler=(-.55,0,0); [ball((.036,.012,.022),(sg*.033,-.022,.0),pk,s.mk) for sg in(-1,1)]; tube([(.10*math.sin(a),.048-.085*math.cos(a),.0) for a in [2*pi*i/16 for i in range(16)]],.006,pk,s.mk,cyc=True)
        s.pose()
    def pose(s,yaw=0,pit=0,roll=0,lid=.3,ang=.3,wing=0,sq=0):
        s.h.rotation_euler=(pit,roll,yaw); s.bd.scale=(1+sq*.5,1+sq*.5,1-sq)
        for e,sg in s.ld: e.location.z=.088-.036*lid; e.rotation_euler=(0,sg*ang,0)
        for e,sg in s.wg: e.rotation_euler=(0,-sg*wing,0)
