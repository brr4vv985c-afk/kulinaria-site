import sys; nms=sys.argv[1:]; sys.argv=['x','none']; exec(open('src/shoot.py').read().split("if mode=='prev'")[0])
for nm in nms:
    sc,P,S,t0,t1,meta=setup(nm,720,10); C=[]; os.makedirs(B+f'fr/{nm}',exist_ok=True)
    for i in range(round((t1-t0)*12)+1): P(t0+i/12); bpy.context.view_layer.update(); c=sc.camera; C.append(dict(m=[list(r) for r in c.matrix_world],lens=c.data.lens))
    json.dump(dict(cam=C,sun=list(S),t0=t0,t1=t1,meta=meta),open(B+f'fr/{nm}/meta.json','w')); print(nm,flush=True)
