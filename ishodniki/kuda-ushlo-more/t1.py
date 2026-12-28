import sys; sys.argv=['x','none']; exec(open('src/shoot.py').read().split("if mode=='prev'")[0])
for nm,ts in(('s05',(13.4,13.4833)),('s10',(28.5,28.5833))):
    sc,P,S,*_=setup(nm,720,12); exr(sc)
    for i,q in enumerate(ts): P(q); T=time.time(); sc.render.filepath=B+f'work/tt_{nm}_{i}.exr'; bpy.ops.render.render(write_still=True); print(nm,round(time.time()-T,1),flush=True)
