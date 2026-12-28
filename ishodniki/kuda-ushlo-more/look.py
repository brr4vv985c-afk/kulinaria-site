import sys,time; from fk import *
w=sys.argv[1]; sc=reset(); sc.render.film_transparent=False; S=sky(12,215,.10,.5)
g=plane(60,60,(0,0,0),worn('gnd',['#8d7150','#b3966c','#c9b088'],(.8,.95),0,2,bump=(.8,9)),rot=(0,0,0))
d=Diver(rz=.0); d.swim(1.3,look=(.1,.05),yaw=.28); d.water(.20,1.); d.pct(83); d.pose(feet=((0,-.06,0),(0,.05,0)))
sc.render.resolution_x,sc.render.resolution_y=450,800; sc.cycles.samples=24
if w=='full': cam((.9,-4.2,1.2),(0,0,.86),58,(0,-.3,1.2),2.8)
elif w=='face': cam((.25,-1.7,1.30),(0,-.1,1.22),62,(0,-.25,1.24),4)
else: cam((-2.6,3.4,1.5),(0,0,.86),58,(0,.3,1.),2.8)
t=time.time(); sc.render.filepath=B5+f'work/lk_{w}.png'; bpy.ops.render.render(write_still=True); print('sec',round(time.time()-t,1))
