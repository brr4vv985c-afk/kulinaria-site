import sys; nms=sys.argv[1:]; sys.argv=['x','none']; exec(open('src/shoot.py').read().split("if mode=='prev'")[0])
for nm in nms:
    sc,P,S,t0,t1,_=setup(nm,144,5)
    for i in range(6): q=t0+(t1-t0)*(i+.15)/6; P(q); sc.render.filepath=B+f'work/pv_{nm}_{i}.png'; bpy.ops.render.render(write_still=True)
