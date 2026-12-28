import sys; w=sys.argv[1]; sys.argv=['x','none']; exec(open('src/shoot.py').read().split("if mode=='prev'")[0])
if w.endswith('n'): import film; f0=film.sky; film.sky=lambda *a,**k:f0(*a,**k,bake=False); w=w[:-1]; tag='nobake'
else: tag='bake'
sc,P,S,t0,t1,_=setup(w,360,12); P((t0+t1)/2); T=time.time(); sc.render.filepath=B+f'work/z6_{w}_{tag}.png'; bpy.ops.render.render(write_still=True); print('T',w,tag,round(time.time()-T,1),flush=True)
