"""3D 模型减面 + 贴图缩尺寸 → glb（Blender 无头）：python 调 blender -b --python ai3d_decimate.py -- <in> <out.glb> <目标三角面> [贴图px]。☠ Rodin 减面后的 glb 被 Tripo 自动绑骨拒绝(rig_type=biped)。"""
# usage: blender -b --python decimate.py -- <in> <out.glb> <target_tris> [tex_px]
import bpy, sys
a = sys.argv[sys.argv.index('--')+1:]
src, dst, target = a[0], a[1], int(a[2]); tex = int(a[3]) if len(a) > 3 else 0
bpy.ops.wm.read_factory_settings(use_empty=True)
if src.lower().endswith('.fbx'): bpy.ops.import_scene.fbx(filepath=src)
else: bpy.ops.import_scene.gltf(filepath=src)
ms = [o for o in bpy.context.scene.objects if o.type == 'MESH']
tot = sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in ms)
for o in ms:
    if tot > target:
        m = o.modifiers.new('Dec', 'DECIMATE'); m.ratio = target / tot
        bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='Dec')
if tex:
    for im in bpy.data.images:
        if im.size[0] > tex: im.scale(tex, tex)
new = sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in ms)
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', export_image_format='JPEG' if tex else 'AUTO')
print('DECIMATED', tot, '->', new, dst)
