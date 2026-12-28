import bpy,bmesh,math,random,os
from mathutils import Vector as V, Matrix, Euler, noise
from mathutils.bvhtree import BVHTree
S='/tmp/claude-0/s/358537208412/scratchpad/b3/'
pi=math.pi
def lin(c):
    if isinstance(c,str): c=[int(c[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(((x/12.92) if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)
_M={}
def mat(name,col,rough=.6,metal=0,sss=0,sheen=0,bump=None,emit=0,coat=0,var=.0,spec=.5,trans=0,alpha=1):
    """bump=(kind,scale,strength)"""
    if name in _M: return _M[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; I=b.inputs
    c=lin(col); I['Base Color'].default_value=(*c,1); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal
    I['Specular IOR Level'].default_value=spec
    if sss: I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(1,.35,.2); I['Subsurface Scale'].default_value=.03
    if sheen: I['Sheen Weight'].default_value=sheen; I['Sheen Roughness'].default_value=.4
    if coat: I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.15
    if trans: I['Transmission Weight'].default_value=trans
    if alpha<1: I['Alpha'].default_value=alpha
    if emit: I['Emission Color'].default_value=(*c,1); I['Emission Strength'].default_value=emit
    if emit and (name.startswith('bulb') or name=='glint'): m.cycles.emission_sampling='NONE'
    if bump or var:
        tc=nt.nodes.new('ShaderNodeTexCoord')
    if var:
        n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=6; n.inputs['Detail'].default_value=5
        r=nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value=1-var; r.inputs['To Max'].default_value=1+var
        h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Color'].default_value=(*c,1)
        nt.links.new(tc.outputs['Object'],n.inputs['Vector']); nt.links.new(n.outputs[0],r.inputs['Value']); nt.links.new(r.outputs[0],h.inputs['Value']); nt.links.new(h.outputs[0],I['Base Color'])
    if bump:
        k,sc,st=bump; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=st; bp.inputs['Distance'].default_value=.01
        if k=='noise':
            t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc; t.inputs['Detail'].default_value=4; nt.links.new(tc.outputs['Object'],t.inputs['Vector'])
            nt.links.new(t.outputs[0],bp.inputs['Height'])
        elif k=='knit':
            # columns of chunky V-stitches from two diagonal waves
            hs=[]
            for sg in (1,-1):
                mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,sg*.6,0)
                t=nt.nodes.new('ShaderNodeTexWave'); t.bands_direction='Z'; t.inputs['Scale'].default_value=sc; t.inputs['Distortion'].default_value=.6; t.inputs['Detail'].default_value=1
                nt.links.new(tc.outputs['Object'],mp.inputs['Vector']); nt.links.new(mp.outputs[0],t.inputs['Vector']); hs.append(t.outputs[1])
            mx=nt.nodes.new('ShaderNodeMath'); mx.operation='MULTIPLY'; nt.links.new(hs[0],mx.inputs[0]); nt.links.new(hs[1],mx.inputs[1]); nt.links.new(mx.outputs[0],bp.inputs['Height'])
        elif k=='wood':
            mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(sc,sc,sc*.12)
            t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1; t.inputs['Detail'].default_value=6; t.inputs['Distortion'].default_value=1.2
            nt.links.new(tc.outputs['Object'],mp.inputs['Vector']); nt.links.new(mp.outputs[0],t.inputs['Vector']); nt.links.new(t.outputs[0],bp.inputs['Height'])
            rp=nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position=.3; rp.color_ramp.elements[1].position=.7
            rp.color_ramp.elements[0].color=(*[q*.45 for q in c],1); rp.color_ramp.elements[1].color=(*[min(1,q*1.25) for q in c],1); nt.links.new(t.outputs[0],rp.inputs['Fac']); nt.links.new(rp.outputs[0],I['Base Color'])
        nt.links.new(bp.outputs[0],I['Normal'])
    _M[name]=m; return m
def imgmat(name,path,emit=0,rough=.7,reload=False,rep=None):
    if name in _M: return _M[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path); b.inputs['Roughness'].default_value=rough
    if rep:
        tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(*rep,1); nt.links.new(tc.outputs['UV'],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs[0])
    nt.links.new(t.outputs[0],b.inputs['Base Color'])
    if emit: nt.links.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    _M[name]=m; return m
def link(o,parent=None,m=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent=parent
    if m: o.data.materials.append(m)
    return o
def smooth(o,on=True):
    for p in o.data.polygons: p.use_smooth=on
    return o
def empty(name,parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None); o.location=loc; return link(o,parent)
def ball(r,loc,m,parent=None,rot=(0,0,0),seg=32,name='ball'):
    me=bpy.data.meshes.new(name); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2+4,radius=1); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); o.scale=r if hasattr(r,'__len__') else (r,r,r); o.location=loc; o.rotation_euler=rot; return smooth(link(o,parent,m))
def box(size,loc,m,parent=None,rot=(0,0,0),bev=.01,name='box',seg=3):
    me=bpy.data.meshes.new(name); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=size,verts=bm.verts)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,min(size)*.45),segments=seg,affect='EDGES',profile=.5)
    bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); o.location=loc; o.rotation_euler=rot; link(o,parent,m); return smooth(o) if bev else o
def lathe(prof,loc,m,parent=None,seg=48,sx=1,sy=1,rot=(0,0,0),name='lathe',cap=False):
    me=bpy.data.meshes.new(name); vs=[];fs=[]
    for r,z in prof:
        for k in range(seg): a=2*pi*k/seg; vs.append((r*math.cos(a)*sx,r*math.sin(a)*sy,z))
    for i in range(len(prof)-1):
        for k in range(seg): k2=(k+1)%seg; fs.append((i*seg+k,i*seg+k2,(i+1)*seg+k2,(i+1)*seg+k))
    if cap: fs.append(tuple(range(seg))[::-1]); fs.append(tuple((len(prof)-1)*seg+k for k in range(seg)))
    me.from_pydata(vs,[],fs); o=bpy.data.objects.new(name,me); o.location=loc; o.rotation_euler=rot; link(o,parent,m); smooth(o); return o
def cyl(r,h,loc,m,parent=None,rot=(0,0,0),bev=.004,seg=40,name='cyl'):
    b=min(bev,r*.4,h*.4); return lathe([(0.0001,-h/2),(r-b,-h/2),(r,-h/2+b),(r,h/2-b),(r-b,h/2),(0.0001,h/2)],loc,m,parent,seg,rot=rot,name=name)
def tube(pts,r,m,parent=None,name='tube',cyc=False,res=4,sm=True):
    """pts list of (x,y,z) or with radius factor 4th"""
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=res; cu.use_fill_caps=True
    sp=cu.splines.new('NURBS' if sm and len(pts)>2 else 'POLY'); sp.points.add(len(pts)-1); sp.use_cyclic_u=cyc
    if sm and len(pts)>2: sp.order_u=min(4,len(pts)); sp.use_endpoint_u=not cyc; sp.resolution_u=5
    for p,q in zip(sp.points,pts): p.co=(*q[:3],1); p.radius=q[3] if len(q)>3 else 1
    sp.use_smooth=True; o=bpy.data.objects.new(name,cu); return link(o,parent,m)
def settube(o,pts):
    for p,q in zip(o.data.splines[0].points,pts): p.co=(*q[:3],1); p.radius=q[3] if len(q)>3 else 1
def plane(w,h,loc,m,parent=None,rot=(pi/2,0,0),name='plane'):
    me=bpy.data.meshes.new(name); me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)]); uv=me.uv_layers.new()
    for l,c in zip(uv.data,[(0,0),(1,0),(1,1),(0,1)]): l.uv=c
    o=bpy.data.objects.new(name,me); o.location=loc; o.rotation_euler=rot; return link(o,parent,m)
FONT='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
def text(s,size,loc,m,parent=None,rot=(pi/2,0,0),ext=.004,font=FONT):
    cu=bpy.data.curves.new('txt','FONT'); cu.body=s; cu.size=size; cu.extrude=ext; cu.bevel_depth=ext*.3; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.font=bpy.data.fonts.load(font,check_existing=True)
    o=bpy.data.objects.new('txt',cu); o.location=loc; o.rotation_euler=rot; return link(o,parent,m)
def blend(parts,voxel=.012,it=6,name='blend'):
    """union ellipsoids (r3,loc,rot) into one organic mesh; returns mesh data"""
    bm=bmesh.new()
    for r,loc,rot in parts:
        M=Matrix.LocRotScale(V(loc),Euler(rot),V(r)); bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=20,radius=1,matrix=M)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    a=o.modifiers.new('r','REMESH'); a.mode='VOXEL'; a.voxel_size=voxel; a.use_smooth_shade=True
    b=o.modifiers.new('s','SMOOTH'); b.factor=.5; b.iterations=it
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); m2=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    for p in m2.polygons: p.use_smooth=True
    return m2
def light(kind,loc,energy,col=(1,1,1),size=.3,target=None,parent=None,spot=None,name='L'):
    d=bpy.data.lights.new(name,kind); d.energy=energy; d.color=lin(col) if isinstance(col,str) else col
    if kind=='AREA': d.size=size
    else: d.shadow_soft_size=size
    if spot: d.spot_size=spot; d.spot_blend=.6
    o=bpy.data.objects.new(name,d); o.location=loc
    if target is not None: o.rotation_euler=(V(target)-V(loc)).to_track_quat('-Z','Y').to_euler()
    return link(o,parent)
def reset(world=(.02,.025,.05),ws=1.):
    _M.clear(); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background'); bg.inputs[0].default_value=(*world,1); bg.inputs[1].default_value=ws
    sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='FAST'
    c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=4; c.transparent_max_bounces=6; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=3; c.use_adaptive_sampling=True; c.adaptive_threshold=.04
    c.use_light_tree=True; sc.render.use_persistent_data=True; sc.render.film_transparent=True
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; return sc
def cam(loc,target,lens=50,focus=None,fstop=2.8,roll=0):
    sc=bpy.context.scene; d=bpy.data.cameras.new('cam'); d.lens=lens; d.sensor_fit='VERTICAL'; d.sensor_height=36; d.sensor_width=36; o=bpy.data.objects.new('cam',d); link(o); o.location=loc
    o.rotation_euler=(V(target)-V(loc)).to_track_quat('-Z','Y').to_euler(); o.rotation_euler.z+=0; sc.camera=o
    if focus is not None: d.dof.use_dof=True; d.dof.focus_distance=(V(focus)-V(loc)).length; d.dof.aperture_fstop=fstop
    return o
