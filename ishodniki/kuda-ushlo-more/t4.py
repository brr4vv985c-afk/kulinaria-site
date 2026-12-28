import sys; sys.argv=['x','none']; exec(open('src/shoot.py').read().split("if mode=='prev'")[0])
sc,P,S,*_=setup('s05',360,12); P(13.4); sc.render.filepath=B+'work/zz4.png'; T0=[0]; last=['']
def st(*a):
    s=str(a[0]) if a else ''; s=s.split('|')[-1].strip()[:70]
    if s!=last[0]: last[0]=s; print('T',round(time.time()-T0[0],2),s,flush=True)
bpy.app.handlers.render_stats.append(st); T0[0]=time.time(); bpy.ops.render.render(write_still=True); print('T end',round(time.time()-T0[0],2))
