import bpy, sys, os
from mathutils import Vector
d=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in sorted(os.listdir(d)):
    if f.lower().endswith('.fbx') and 'Door' in f: bpy.ops.import_scene.fbx(filepath=os.path.join(d,f))
dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
def hit(x,z):
    r=sc.ray_cast(dg,Vector((x,5,z)),Vector((0,-1,0))); return r[0]
for x in (0,0.3,0.5,0.6,0.7,0.8,1.0):
    col=''.join('#' if hit(x,z/10) else '.' for z in range(1,46))
    print(f'x={x:4} {col}')
