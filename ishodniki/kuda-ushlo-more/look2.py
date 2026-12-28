import sys,time; from world import *
w=sys.argv[1]; sc=reset(); sc.render.film_transparent=False
if w=='face':
    S=sky(12,215,.10,.5); g=plane(60,60,(0,0,0),worn('gnd',['#8d7150','#b3966c','#c9b088'],(.8,.95),0,2,bump=(.8,9)),rot=(0,0,0)); d=Diver(); d.swim(1.3,look=(.1,.05),yaw=.55); d.water(.20,1.); d.pct(83); d.pose(); cam((.25,-1.9,1.30),(0,-.1,1.22),62,(0,-.25,1.24),4)
if w=='ship':
    S=sky(7,28,.10,.6); G=Ground(3); ground(G); scatter(G,140,3,70,.08,1.3,3,lambda x,y:abs(x)<1.3 and y<12,coral_=9,stars=8); ship((-7,46,-1.6),(.03,.30,.62),1.); d=Diver((0,3.,float(G.h(0,3.))),rz=pi,fish=False); d.pose(feet=((0,-.22,0),(0,.2,.02))); cam((.5,-3.4,.75),(-.2,20,4.6),30,(0,3,1),4)
if w=='orb':
    S=sky(6,-32,.10,.7,seed=2); G=Ground(5); ground(G); scatter(G,120,3,60,.08,1.0,5,lambda x,y:abs(x)<1.2,coral_=6); e,o=orb((70,900,330),235,S); whale(e,(-60,-245,10),(.2,.3,1.2),75); whale(e,(50,-238,70),(.1,-.2,1.9),40); d=Diver((-.3,2.5,float(G.h(-.3,2.5))),rz=pi+.1,fish=False); d.pose(); cam((-.1,-2.6,1.0),(.6,20,5.2),32,(-.3,2.5,1),4)
sc.render.resolution_x,sc.render.resolution_y=342,608; sc.cycles.samples=16; t=time.time(); sc.render.filepath=B5+f'work/lk_{w}.png'; bpy.ops.render.render(write_still=True); print('sec',round(time.time()-t,1))
