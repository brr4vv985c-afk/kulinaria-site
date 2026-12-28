import sys; sys.argv=['x','none']; exec(open('src/shoot.py').read().split("if mode=='prev'")[0])
sc,P,S,*_=setup('s05',360,12); P(13.4); sc.render.filepath=B+'work/zz.png'
def go(l): T=time.time(); bpy.ops.render.render(write_still=True); print('T',l,round(time.time()-T,1),flush=True)
go('first'); go('again'); sc.cycles.samples=1; go('1spp'); sc.cycles.samples=12
nt=sc.world.node_tree; l=[k for k in nt.links if k.to_node.type=='BACKGROUND'][0]; fs=l.from_socket; nt.links.remove(l); go('noworldtex'); nt.links.new(fs,nt.nodes['Background'].inputs[0])
sc.cycles.adaptive_threshold=.15; sc.cycles.adaptive_min_samples=5; go('adapt .15'); sc.cycles.adaptive_threshold=.05
sc.cycles.max_bounces=3; sc.cycles.diffuse_bounces=1; sc.cycles.glossy_bounces=1; go('bounce3')
