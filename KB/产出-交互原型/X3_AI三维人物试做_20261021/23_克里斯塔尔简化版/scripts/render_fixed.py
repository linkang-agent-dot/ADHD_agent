"""固定机位渲染（联系表 / 小尺寸对比图用）：正交相机、固定 ortho_scale、固定取景中心（静止脚底中心 + 固定高度），
不按包围盒自动取景 ⇒ 所有格子人物大小一致（用户嫌按包围盒取景忽大忽小）。
--aa 0 = 不抗锯齿（真机无 MSAA）。--norm_h 把模型统一缩放到该身高。--tex 覆盖底色贴图（给现役角色 FBX 用）。
blender -b --python render_fixed.py -- <in.glb|fbx> <out_dir(绝对路径)> <prefix> [--frames 0,10|--n 6] [--turn 0|1] [--yaw 30]
   [--pitch 12] [--res 384] [--resx 0] [--ortho 2.6] [--cz 0.85] [--aa 1] [--norm_h 0] [--tex ''] [--face 0] [--no_normal 1]"""
import bpy, sys, math, os, argparse
from mathutils import Vector, Matrix
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('prefix')
ap.add_argument('--n', type=int, default=6); ap.add_argument('--frames', default=''); ap.add_argument('--turn', type=int, default=0)
ap.add_argument('--yaw', type=float, default=30); ap.add_argument('--pitch', type=float, default=12); ap.add_argument('--res', type=int, default=384)
ap.add_argument('--resx', type=int, default=0)
ap.add_argument('--ortho', type=float, default=2.6); ap.add_argument('--cz', type=float, default=0.85); ap.add_argument('--aa', type=int, default=1)
ap.add_argument('--norm_h', type=float, default=0); ap.add_argument('--tex', default=''); ap.add_argument('--face', type=float, default=0)
ap.add_argument('--no_normal', type=int, default=1); ap.add_argument('--world_ctr', type=int, default=1)  # 1=取景中心固定在世界 (0,0,cz)，所有动作同一机位
a = ap.parse_args(argv)
os.makedirs(a.out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
if a.src.lower().endswith('.fbx'): bpy.ops.import_scene.fbx(filepath=a.src)
else: bpy.ops.import_scene.gltf(filepath=a.src)
for o in list(sc.objects):  # Tripo glb 带的 2m Icosphere
    if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers) and o.parent is None and o.name.lower().startswith('ico'):
        bpy.data.objects.remove(o)
A = next((o for o in sc.objects if o.type == 'ARMATURE'), None)
M = [o for o in sc.objects if o.type == 'MESH']
if a.norm_h:
    zs = [(o.matrix_world @ v.co).z for o in M for v in o.data.vertices]; k = a.norm_h / (max(zs) - min(zs))
    piv = bpy.data.objects.new('piv', None); sc.collection.objects.link(piv)
    for r in [o for o in sc.objects if o.parent is None and o is not piv]: r.parent = piv
    piv.scale = (k, k, k); bpy.context.view_layer.update()
if a.tex:
    img = bpy.data.images.load(a.tex); mat = bpy.data.materials.new('t'); mat.use_nodes = True; nt = mat.node_tree
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; nt.links.new(t.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    for o in M: o.data.materials.clear(); o.data.materials.append(mat)
for m in bpy.data.materials:
    if not m.use_nodes: continue
    nt = m.node_tree; bs = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not bs: continue
    for inp in ('Metallic', 'Roughness', 'Normal'):
        if inp == 'Normal' and not a.no_normal: continue
        for lk in list(bs.inputs[inp].links): nt.links.remove(lk)
    bs.inputs['Metallic'].default_value = 0; bs.inputs['Roughness'].default_value = 1
    if 'Specular IOR Level' in bs.inputs: bs.inputs['Specular IOR Level'].default_value = 0.2
act = A.animation_data.action if A and A.animation_data else None
f0, f1 = (int(act.frame_range[0]), int(act.frame_range[1])) if act else (0, 0)
if a.frames: frames = [int(x) for x in a.frames.split(',')]
elif a.turn or not act: frames = [f0] * a.n
else: frames = [round(f0 + (f1 - f0) * i / (a.n - 1)) for i in range(a.n)] if a.n > 1 else [f0]
sc.frame_set(f0); bpy.context.view_layer.update()
fwd = Vector((0, -1, 0))
if A:
    names = [b.name for b in A.data.bones]
    ln = next((n for n in names if n.endswith('LeftUpLeg') or n.lower().endswith('l thigh')), None)
    rn = next((n for n in names if n.endswith('RightUpLeg') or n.lower().endswith('r thigh')), None)
    if ln and rn:
        l = A.matrix_world @ A.data.bones[ln].head_local; r = A.matrix_world @ A.data.bones[rn].head_local
        f = Vector((0, 0, 1)).cross(r - l); f.z = 0
        if f.length > 1e-6: fwd = f.normalized()
fwd = Matrix.Rotation(math.radians(a.face), 3, 'Z') @ fwd
dg = bpy.context.evaluated_depsgraph_get(); xs, ys, zs = [], [], []
for o in M:
    oe = o.evaluated_get(dg); me = oe.to_mesh(); pts = [oe.matrix_world @ v.co for v in me.vertices]; oe.to_mesh_clear()
    xs += [p.x for p in pts]; ys += [p.y for p in pts]; zs += [p.z for p in pts]
ctr = Vector((0, 0, a.cz)) if a.world_ctr else Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs) + a.cz))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = a.ortho; cam.data.clip_end = 50
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.render.resolution_x = a.resx or a.res; sc.render.resolution_y = a.res
if not a.aa:
    sc.render.filter_size = 0.0; sc.eevee.taa_render_samples = 1
sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.75
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 2.0
for i, fr in enumerate(frames):
    yaw = a.yaw + (360.0 * i / a.n if a.turn else 0)
    d = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ fwd
    d = (d * math.cos(math.radians(a.pitch)) + Vector((0, 0, math.sin(math.radians(a.pitch))))).normalized()
    cam.location = ctr + d * 10; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sd = (Matrix.Rotation(math.radians(a.yaw - 35), 3, 'Z') @ fwd + Vector((0, 0, 1.2))).normalized()
    sun.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler()
    sc.frame_set(fr); sc.render.filepath = os.path.join(a.out, f'{a.prefix}_{i:02d}.png')
    bpy.ops.render.render(write_still=True)
print('FIXED DONE', a.prefix, frames, 'range', f0, f1, 'ortho', a.ortho, 'fwd', tuple(round(x, 2) for x in fwd))
