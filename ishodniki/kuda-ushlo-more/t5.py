import sys; w=sys.argv[1]; sys.argv=['x','none']; exec(open('src/shoot.py').read().split("if mode=='prev'")[0])
sc,P,S,*_=setup('s05',360,1 if w=='1spp' else 12); P(13.4); sc.render.filepath=B+f'work/z_{w}.png'; O=bpy.data.objects
if w=='nopersist': sc.render.use_persistent_data=False
if w=='noglass':
    for o in O:
        if any(m and m.name.startswith(('glass','wsurf','dg')) for m in getattr(o.data,'materials',[]) or []): o.hide_render=True
if w=='nofish':
    for o in O:
        if any(m and m.name.startswith(('fish','fin','iris','lip')) for m in getattr(o.data,'materials',[]) or []): o.hide_render=True
if w=='noinner':
    for o in O:
        if any(m and m.name.startswith('inner') for m in getattr(o.data,'materials',[]) or []): o.hide_render=True
if w=='clay': bpy.context.view_layer.material_override=mat('clay','#888888')
T=time.time(); bpy.ops.render.render(write_still=True); print('T',w,round(time.time()-T,1),flush=True)
