"""固定机位渲染 + 家具盒子（看穿模用）。相机不按包围盒取景：正交、中心/缩放/角度全由参数给定。
盒子用角色坐标（根=原点，x右 z前，取静止姿势朝向）：--box cx,cz,w,d,h,yawdeg（w 沿 x、d 沿 z，yaw 绕竖直轴，顶面高 h）
blender -b --python rbox.py -- <in.glb|fbx> <out_dir绝对路径> <prefix> [--frames a,b,..|--n 6] [--yaw 35] [--pitch 30] [--ortho 3.2]
   [--ctr x,y,z(角色坐标)] [--res 360] [--box ...]*"""
import bpy, sys, math, os, argparse
from mathutils import Vector, Matrix
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('prefix')
ap.add_argument('--n', type=int, default=6); ap.add_argument('--frames', default='')
ap.add_argument('--yaw', type=float, default=35); ap.add_argument('--pitch', type=float, default=30)
ap.add_argument('--ortho', type=float, default=3.2); ap.add_argument('--ctr', default='0,0.7,0'); ap.add_argument('--res', type=int, default=360)
ap.add_argument('--box', action='append', default=[])
a = ap.parse_args(argv); os.makedirs(a.out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
(bpy.ops.import_scene.fbx(filepath=a.src) if a.src.lower().endswith('.fbx') else bpy.ops.import_scene.gltf(filepath=a.src))
for o in list(sc.objects):
    if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers) and o.parent is None: bpy.data.objects.remove(o)
A = next(o for o in sc.objects if o.type == 'ARMATURE'); M = A.matrix_world
db = {b.name.split(':')[-1]: b for b in A.data.bones}
l = M @ db['LeftUpLeg'].head_local; r = M @ db['RightUpLeg'].head_local
U = Vector((0, 0, 1)); F = U.cross(r - l); F.z = 0; F.normalize(); R = F.cross(U).normalized()
O = M.translation.copy()
def W(x, y, z): return O + R * x + U * y + F * z
for m in bpy.data.materials:
    if not m.use_nodes: continue
    bs = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not bs: continue
    for inp in ('Metallic', 'Roughness', 'Normal'):
        for lk in list(bs.inputs[inp].links): m.node_tree.links.remove(lk)
    bs.inputs['Metallic'].default_value = 0; bs.inputs['Roughness'].default_value = 1
# 地面网格 + 根标记
bm = bpy.data.materials.new('box'); bm.use_nodes = True; bm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.55, 0.75, 0.95, 1)
gm = bpy.data.materials.new('gnd'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.82, 0.82, 0.8, 1)
km = bpy.data.materials.new('mark'); km.use_nodes = True; km.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.9, 0.2, 0.2, 1)
bpy.ops.mesh.primitive_plane_add(size=6, location=W(0, -0.001, 0)); g = bpy.context.active_object; g.data.materials.append(gm)
bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=0.004, location=W(0, 0.002, 0)); bpy.context.active_object.data.materials.append(km)
bpy.ops.mesh.primitive_cone_add(radius1=0.03, depth=0.12, location=W(0, 0.004, 0.08)); c = bpy.context.active_object
c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(F); c.data.materials.append(km)
yaw0 = math.atan2(F.y, F.x)
for s in a.box:
    cx, cz, w, d, h, yd = [float(t) for t in s.split(',')]
    bpy.ops.mesh.primitive_cube_add(size=1, location=W(cx, h / 2, cz)); b = bpy.context.active_object
    b.scale = (d, w, h)  # local x = 前向(F)，local y = 左(-R)
    b.rotation_euler = (0, 0, yaw0 + math.radians(yd)); b.data.materials.append(bm)
act = A.animation_data.action; f0, f1 = int(round(act.frame_range[0])), int(round(act.frame_range[1]))
frames = [int(x) for x in a.frames.split(',')] if a.frames else [round(f0 + (f1 - f0) * i / (a.n - 1)) for i in range(a.n)]
cx, cy, cz = [float(t) for t in a.ctr.split(',')]; ctr = W(cx, cy, cz)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = a.ortho; cam.data.clip_end = 60
d = Matrix.Rotation(math.radians(a.yaw), 3, 'Z') @ F
d = (d * math.cos(math.radians(a.pitch)) + U * math.sin(math.radians(a.pitch))).normalized()
cam.location = ctr + d * 20; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.render.resolution_x = sc.render.resolution_y = a.res
sc.render.image_settings.file_format = 'PNG'; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.8
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 2.2
sd = (Matrix.Rotation(math.radians(a.yaw - 35), 3, 'Z') @ F + U * 1.3).normalized(); sun.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler()
for i, fr in enumerate(frames):
    sc.frame_set(fr); sc.render.filepath = os.path.join(a.out, f'{a.prefix}_{i:02d}.png'); bpy.ops.render.render(write_still=True)
print('RBOX DONE', a.prefix, frames)
