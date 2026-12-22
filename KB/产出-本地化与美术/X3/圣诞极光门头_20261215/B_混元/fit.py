import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from scene import *
o=bpy.data.objects['Ship']
if 'export' in sys.argv:
    surface(o,'Door')
    import crown
    crown.refine(o)
    export(o,'Door')
    clear()
    read('Door')
    shot(O/'render_0_0.png',0,0,6.72,1536,1200,2.27)
else:
    from mathutils import Matrix
    import numpy as np
    me=o.data
    xyz=np.array([v.co[:] for v in me.vertices])
    lo,hi=xyz.min(0),xyz.max(0)
    size=hi-lo
    xyz=(xyz-lo)/size
    xyz[:,:2]-=.5
    xyz*=[6.16,2.48,4.53]
    for v,co in zip(me.vertices,xyz):v.co=co
    me.update()
    print('FIT',size,xyz.min(0),xyz.max(0))
    bpy.ops.wm.save_as_mainfile(filepath=str(D/'door.blend'))

