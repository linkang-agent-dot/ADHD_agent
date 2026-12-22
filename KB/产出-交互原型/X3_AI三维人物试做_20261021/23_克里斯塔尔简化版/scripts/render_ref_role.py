"""现役角色（OutsourcingRes/*_skin.fbx + 贴图，只读）渲正面/3/4 侧图，当 gpt 首帧风格参考；顺便量头身比。
blender -b --python render_ref_role.py -- <skin.fbx> <texture.png> <out_prefix(绝对路径)> [--res 768] [--aa 1]
--aa 0 = 不做抗锯齿（filter_size 0，模拟真机无 MSAA）。"""
import bpy, sys, math, argparse
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser(); ap.add_argument('fbx'); ap.add_argument('tex'); ap.add_argument('out')
ap.add_argument('--res', type=int, default=768); ap.add_argument('--aa', type=int, default=1); ap.add_argument('--yaw', type=float, default=0)  # 模型朝向修正（Milkmaid 朝 +X 用 90）
a = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.fbx(filepath=a.fbx)
M = [o for o in sc.objects if o.type == 'MESH']
img = bpy.data.images.load(a.tex)
mat = bpy.data.materials.new('ref'); mat.use_nodes = True; nt = mat.node_tree
bs = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = img
nt.links.new(t.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 1.0
for k in ('Specular IOR Level', 'Specular'):
    if k in bs.inputs: bs.inputs[k].default_value = 0.0
for o in M:
    o.data.materials.clear(); o.data.materials.append(mat)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); pts = []
tris = 0
for o in M:
    oe = o.evaluated_get(dg); me = oe.to_mesh(); pts += [oe.matrix_world @ v.co for v in me.vertices]
    me.calc_loop_triangles(); tris += len(me.loop_triangles); oe.to_mesh_clear()
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
H = hi.z - lo.z
# head height: from neck/head bone to top
arm = next((o for o in sc.objects if o.type == 'ARMATURE'), None); hz = None
if arm:
    for b in arm.data.bones:
        n = b.name.lower()
        if n.endswith('neck') or n.endswith(' neck') or n == 'neck' or 'neck' in n and 'twist' not in n:
            hz = (arm.matrix_world @ b.tail_local).z if 'head' not in n else hz
    hb = next((b for b in arm.data.bones if b.name.lower().endswith('head')), None)
    if hb: hz = (arm.matrix_world @ hb.head_local).z
print(f'REF tris={tris} height={H:.3f} headbone_z={hz} heads_tall={(H / (hi.z - hz + (hi.z-hz)*0.0)) if hz else None}')
ctr = (lo + hi) / 2
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = H * 1.12
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.render.resolution_x = sc.render.resolution_y = a.res
if not a.aa: sc.render.filter_size = 0.0
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 1.6
sc.view_settings.view_transform = 'Standard'
# find facing: try both -Y and +Y, choose by which side the face (front) is: use toe direction via bbox of feet is hard -> render both
for tag, d in (('front', Vector((0, -1, 0))), ('back', Vector((0, 1, 0))), ('q34', Vector((-0.6, -0.8, 0)))):
    from mathutils import Matrix
    d = Matrix.Rotation(math.radians(a.yaw), 3, 'Z') @ d
    d = (d + Vector((0, 0, 0.05))).normalized()
    cam.location = ctr + d * 10; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sd = (d + Vector((0.3, 0, 0.9))).normalized(); sun.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{a.out}_{tag}.png'; bpy.ops.render.render(write_still=True)
print('REF DONE', a.out)
