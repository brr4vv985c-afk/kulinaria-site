import sys,glob,os,OpenEXR
for s in sys.argv[1:]:
    for f in sorted(glob.glob(f'fr/{s}/*.exr'))[-2:]:
        try:
            with OpenEXR.File(f) as h: h.channels()
        except Exception as e: print('bad',f,e); os.remove(f)
