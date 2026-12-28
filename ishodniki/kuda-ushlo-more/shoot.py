import sys,os,time,json; from film import *
B=B5; mode=sys.argv[1]
def setup(nm,w,spp):
    t0,t1,fn,meta=SHOTS[nm]; sc=reset(); sc.render.film_transparent=False; P,S=fn(); sc.render.resolution_x=w; sc.render.resolution_y=w*16//9; sc.cycles.samples=spp; c=sc.cycles; c.max_bounces=5; c.transparent_max_bounces=12; c.transmission_bounces=4; c.glossy_bounces=2; c.diffuse_bounces=1; c.volume_bounces=0; c.adaptive_threshold=.05
    return sc,P,S,t0,t1,meta
def exr(sc):
    vl=sc.view_layers[0]; vl.use_pass_z=True; r=sc.render.image_settings
    try: r.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    r.file_format='OPEN_EXR_MULTILAYER'; r.color_depth='16'; r.exr_codec='ZIP'
if mode=='prev':
    for a in sys.argv[4:]:
        nm,*ts=a.split('@'); sc,P,S,t0,t1,_=setup(nm,int(sys.argv[2]),int(sys.argv[3]))
        for q in ts: P(float(q)); T=time.time(); sc.render.filepath=B+f'work/pv_{nm}_{float(q):05.1f}.png'; bpy.ops.render.render(write_still=True); print(nm,q,round(time.time()-T,1),flush=True)
else:
    w,spp=int(sys.argv[2]),int(sys.argv[3])
    for nm in sys.argv[4:]:
        sc,P,S,t0,t1,meta=setup(nm,w,spp); exr(sc); os.makedirs(B+f'fr/{nm}',exist_ok=True); n=round((t1-t0)*FPSR); T=time.time(); C=[]
        for i in range(n+1):
            t=t0+i/FPSR; P(t); c=sc.camera; bpy.context.view_layer.update(); C.append(dict(m=[list(r) for r in c.matrix_world],lens=c.data.lens)); f=B+f'fr/{nm}/{i:03d}.exr'
            if len(sys.argv)<0 or not os.path.exists(f): sc.render.filepath=f; bpy.ops.render.render(write_still=True); 
        json.dump(dict(cam=C,sun=list(S),t0=t0,t1=t1,meta=meta),open(B+f'fr/{nm}/meta.json','w')); print(nm,'frames',n+1,'sec',round(time.time()-T),flush=True)
