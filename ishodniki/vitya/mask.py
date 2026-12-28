import sys,os,time; from film import *
def go(n):
    sc=reset((0,0,0),0.); a,b,f=SH[n]; P=f(); c=sc.cycles; c.samples=4; c.use_denoising=False; c.max_bounces=0; c.use_adaptive_sampling=False; sc.view_settings.view_transform='Raw'; sc.view_settings.look='None'; sc.render.film_transparent=False; sc.render.resolution_x=540; sc.render.resolution_y=960; sc.render.image_settings.color_mode='BW'
    for w in [sc.world]: w.node_tree.nodes['Background'].inputs[1].default_value=0
    for m in bpy.data.materials:
        nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); k=1. if m.name=='puff' else 0.; e.inputs[0].default_value=(k,k,k,1); nt.links.new(e.outputs[0],o.inputs[0])
    return sc,P,a,b
import room
for n in sys.argv[1:]:
    sc,P,a,b=go(n); os.makedirs(B+'mk/'+n,exist_ok=True); T=time.time(); N=round((b-a)*FPS)
    # эмиссию огня и ламп не трогаем
    for l in [o for o in bpy.data.objects if o.type=='LIGHT']: l.hide_render=True
    for i in range(N):
        f=B+f'mk/{n}/{i:03d}.png'
        if os.path.exists(f): continue
        P(a+i/FPS); 
        if sc.world: sc.world.node_tree.nodes['Background'].inputs[1].default_value=0
        sc.render.filepath=f; bpy.ops.render.render(write_still=True)
    print('DONE',n,N,round(time.time()-T),flush=True)
