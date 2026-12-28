import sys,os,time; from film2 import *
mode=sys.argv[1]; w,spp=int(sys.argv[2]),int(sys.argv[3])
def go(n):
    sc=reset((.02,.03,.05),1.); a,b,f=SH[n]; P=f(); c=sc.cycles; c.samples=spp; c.diffuse_bounces=1; c.glossy_bounces=1; c.max_bounces=3; c.transparent_max_bounces=4; c.adaptive_threshold=.06; c.adaptive_min_samples=4; sc.render.film_transparent=False; sc.render.resolution_x=w; sc.render.resolution_y=w*16//9; sc.render.image_settings.color_mode='RGB'; return sc,P,a,b
if mode=='prev':
    for q in sys.argv[4:]:
        n,*ts=q.split('@'); sc,P,a,b=go(n)
        for t in ts: P(float(t)); T=time.time(); sc.render.filepath=B+f'work/pv_{n}_{float(t):05.2f}.png'; bpy.ops.render.render(write_still=True); print('T',n,t,round(time.time()-T,1),flush=True)
else:
    for n in sys.argv[4:]:
        sc,P,a,b=go(n); os.makedirs(B+'fr/'+n,exist_ok=True); T=time.time(); N=round((b-a)*FPS)
        for i in range(N):
            f=B+f'fr/{n}/{i:03d}.png'
            if os.path.exists(f): continue
            P(a+i/FPS); sc.render.filepath=f; bpy.ops.render.render(write_still=True)
        print('DONE',n,N,round(time.time()-T),flush=True)
