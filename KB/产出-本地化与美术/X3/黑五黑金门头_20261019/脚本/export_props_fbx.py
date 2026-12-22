"""把 build_bf.py 搭的道具（BF_*）合成一个网格、一个材质，导出给 Unity 的 FBX。
用法: blender -b --python export_props_fbx.py -- <config.json> <out.fbx> <网格/材质名>
坐标系：和骨架 FBX 经 Blender 导入后的同一空间，导出用 Blender 默认轴向（-Z 前 / Y 上），Unity 里与原门头对齐。
"""
import bpy, sys, os, runpy
a = sys.argv[sys.argv.index('--') + 1:]; cfg, out, name = a
sys.argv = [sys.argv[0], '--', cfg]
os.environ['BF_SKIP_RENDER'] = '1'
runpy.run_path(os.path.join(os.path.dirname(__file__), 'build_bf.py'), run_name='__main__')
props = [o for o in bpy.context.scene.objects if o.name.startswith('BF_') and o.type == 'MESH']
for o in list(bpy.context.scene.objects):
    if o not in props: bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for o in props: o.select_set(True)
bpy.context.view_layer.objects.active = props[0]
bpy.ops.object.join()
o = bpy.context.object; o.name = o.data.name = name
mats = {m.name for m in o.data.materials}
assert len(mats) == 1, mats  # 只允许一张道具材质表
o.data.materials[0].name = name
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.export_scene.fbx(filepath=out, use_selection=True, object_types={'MESH'}, mesh_smooth_type='FACE',
                         apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y', use_mesh_modifiers=True)
tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
print('EXPORTED', out, 'tris', tris, 'dims', [round(x, 2) for x in o.dimensions])
