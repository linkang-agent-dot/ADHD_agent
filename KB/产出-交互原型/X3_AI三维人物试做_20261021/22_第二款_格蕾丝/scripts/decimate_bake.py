"""带骨骼模型「减面 + 重烘贴图」→ glb（保留骨骼权重、动作）。
AI(Tripo) 贴图切成几百个碎块，直接 Decimate 会把 UV 边界挤歪（脸/衣服花掉）⇒ 做法：
复制一份 → 按距离焊接（glTF 在 UV 缝处拆开的点合回去）→ Decimate 到目标面数 → Smart UV 重新展大块 UV
→ Cycles 从原高面模型烘焙底色到新贴图 → 删掉高面，导出。骨骼在静止姿势下烘。
blender -b --python decimate_bake.py -- <in.glb> <out.glb> <目标三角面> [贴图px=1024] [out_png]"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]
src, dst, target = a[0], a[1], int(a[2]); px = int(a[3]) if len(a) > 3 else 1024
png = a[4] if len(a) > 4 else os.path.splitext(dst)[0] + '_Color.png'
bpy.ops.wm.read_factory_settings(use_empty=True)
(bpy.ops.import_scene.fbx(filepath=src) if src.lower().endswith('.fbx') else bpy.ops.import_scene.gltf(filepath=src))
sc = bpy.context.scene
A = next(o for o in sc.objects if o.type == 'ARMATURE'); A.data.pose_position = 'REST'
for o in list(sc.objects):
    if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers): bpy.data.objects.remove(o)
hi = next(o for o in sc.objects if o.type == 'MESH')
tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
n0 = tri(hi)
bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); bpy.context.view_layer.objects.active = hi
bpy.ops.object.duplicate(); lo = bpy.context.active_object; lo.name = hi.name + '_low'
lo.data = lo.data.copy()
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.remove_doubles(threshold=0.0005); bpy.ops.object.mode_set(mode='OBJECT')
m = lo.modifiers.new('Dec', 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.ratio = min(1.0, target / tri(lo)); m.use_collapse_triangulate = True
bpy.ops.object.modifier_move_to_index(modifier='Dec', index=0); bpy.ops.object.modifier_apply(modifier='Dec')
while lo.data.uv_layers: lo.data.uv_layers.remove(lo.data.uv_layers[0])
lo.data.uv_layers.new(name='UVMap')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')
img = bpy.data.images.new(os.path.splitext(os.path.basename(png))[0], px, px); img.generated_color = (1, 1, 1, 1)
mat = bpy.data.materials.new('baked'); mat.use_nodes = True
nt = mat.node_tree; bsdf = nt.nodes['Principled BSDF']; tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = img
nt.links.new(tn.outputs['Color'], bsdf.inputs['Base Color']); bsdf.inputs['Roughness'].default_value = 0.9
nt.nodes.active = tn
lo.data.materials.clear(); lo.data.materials.append(mat)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 4; sc.cycles.device = 'CPU'
bk = sc.render.bake; bk.use_selected_to_active = True; bk.cage_extrusion = 0.02; bk.max_ray_distance = 0.08; bk.margin = 8
bk.use_pass_direct = False; bk.use_pass_indirect = False; bk.use_pass_color = True
bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo
bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'})
img.filepath_raw = png; img.file_format = 'PNG'; img.save()
bpy.data.objects.remove(hi)
A.data.pose_position = 'POSE'
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB')
print('BAKED', n0, '->', tri(lo), dst, png)
