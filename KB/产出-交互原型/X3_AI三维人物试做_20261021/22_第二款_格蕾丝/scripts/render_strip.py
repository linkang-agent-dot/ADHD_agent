"""联系表用的条带渲染：一个 glb（带或不带动作）按 N 个均匀帧（或转台 N 个角度）出透明底 PNG，正交相机、整段动作共用一个取景框，
躺姿/坐姿也能拍全（按全段包围盒取景，不按站姿）。
blender -b --python render_strip.py -- <in.glb> <out_dir> <prefix> [--n 6] [--turn 0|1] [--yaw 30] [--pitch 12] [--res 384]"""
import bpy, sys, math, os, argparse
from mathutils import Vector, Matrix
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('prefix')
ap.add_argument('--n', type=int, default=6); ap.add_argument('--turn', type=int, default=0)
ap.add_argument('--yaw', type=float, default=30); ap.add_argument('--pitch', type=float, default=12); ap.add_argument('--res', type=int, default=384)
a = ap.parse_args(argv)
os.makedirs(a.out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=a.src)
for o in list(sc.objects):
    if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers) and o.parent is None: bpy.data.objects.remove(o)
A = next(o for o in sc.objects if o.type == 'ARMATURE')
M = [o for o in sc.objects if o.type == 'MESH']
P = 'mixamorig:' if 'mixamorig:Hips' in A.data.bones else ('mixamorig' if 'mixamorigHips' in A.data.bones else '')
act = A.animation_data.action if A.animation_data else None
f0, f1 = (int(act.frame_range[0]), int(act.frame_range[1])) if act else (0, 0)
if a.turn or not act: frames = [f0] * a.n
else: frames = [round(f0 + (f1 - f0) * i / (a.n - 1)) for i in range(a.n)] if a.n > 1 else [f0]
# facing from rest hip line
l = A.matrix_world @ A.data.bones[P + 'LeftUpLeg'].head_local; r = A.matrix_world @ A.data.bones[P + 'RightUpLeg'].head_local
fwd = Vector((0, 0, 1)).cross(r - l); fwd.z = 0; fwd.normalize()
dg = bpy.context.evaluated_depsgraph_get()
def bbox_at(fr):
    sc.frame_set(fr); dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for o in M:
        oe = o.evaluated_get(dg); me = oe.to_mesh()
        pts += [oe.matrix_world @ v.co for v in list(me.vertices)[::7]]; oe.to_mesh_clear()
    return pts
# camera
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'
def cam_dir(yaw):
    q = Matrix.Rotation(math.radians(yaw), 3, 'Z')
    d = q @ fwd; d = (d * math.cos(math.radians(a.pitch)) + Vector((0, 0, math.sin(math.radians(a.pitch))))).normalized()
    return d
dirs = [cam_dir(a.yaw + (360.0 * i / a.n if a.turn else 0)) for i in range(a.n)]
allpts = []
for fr in sorted(set(frames)): allpts += bbox_at(fr)
lo = Vector((min(p.x for p in allpts), min(p.y for p in allpts), min(p.z for p in allpts)))
hi = Vector((max(p.x for p in allpts), max(p.y for p in allpts), max(p.z for p in allpts)))
ctr = (lo + hi) / 2; size = max((hi - lo).length * 0.82, 0.5)
cam.data.ortho_scale = size; cam.data.clip_end = 50
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.render.resolution_x = sc.render.resolution_y = a.res
sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 2.2
for i, fr in enumerate(frames):
    d = dirs[i]
    cam.location = ctr + d * 10
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sd = (d + Vector((0, 0, 0.8))).normalized(); sun.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler()
    sc.frame_set(fr); sc.render.filepath = os.path.join(a.out, f'{a.prefix}_{i:02d}.png')
    bpy.ops.render.render(write_still=True)
print('STRIP DONE', a.prefix, frames, 'range', f0, f1)
