import bpy, sys, os
from mathutils import Vector
d = sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in sorted(os.listdir(d)):
    if f.lower().endswith('.fbx'): bpy.ops.import_scene.fbx(filepath=os.path.join(d, f))
for o in bpy.context.scene.objects:
    if o.type != 'MESH': continue
    p = [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = [round(min(v[i] for v in p), 2) for i in range(3)]; hi = [round(max(v[i] for v in p), 2) for i in range(3)]
    print('BB', o.name, len(o.data.polygons), lo, hi)
