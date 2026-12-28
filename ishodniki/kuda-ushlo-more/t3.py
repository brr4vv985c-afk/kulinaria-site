import sys; which=sys.argv[1]; sys.argv=['x','none']; exec(open('src/shoot.py').read().split("if mode=='prev'")[0])
sc,P,S,*_=setup('s05',360,12); P(13.4); sc.render.filepath=B+f'work/zz{which}.png'
def go(l): T=time.time(); bpy.ops.render.render(write_still=True); print('T',which,l,round(time.time()-T,1),flush=True)
go('first')
if which=='a': sc.cycles.use_denoising=False; go('nodenoise'); sc.cycles.use_adaptive_sampling=False; sc.cycles.samples=1; go('1spp nodenoise')
if which=='b':
    for o in bpy.data.objects:
        if o.name.startswith('dr'): o.hide_render=True
    go('no drop')
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.type!='SUN': o.hide_render=True
    go('no lights')
    [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith('ground')]; go('no ground')
