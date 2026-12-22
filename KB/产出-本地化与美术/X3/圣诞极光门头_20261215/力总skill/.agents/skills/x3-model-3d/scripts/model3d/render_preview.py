# 混元模型预览：blender -b -P render_preview.py -- <glb> <输出目录(绝对路径)> [az1,az2,...] [pitch] [res]（复制自 December-NoReplace-Raffle/ship_concept/3d_BL/render_bl.py）
# HDRI studio + 主光、Standard 色彩；默认 8 个方位（俯 26°）+ 大地图俯 50° 两张；打印面数与包围盒
import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
src, out = argv[0], os.path.abspath(argv[1])
azs = [float(a) for a in argv[2].split(",")] if len(argv) > 2 and argv[2] else [0, 45, 90, 135, 180, 225, 270, 315]
pitch = float(argv[3]) if len(argv) > 3 else 26.0
res = int(argv[4]) if len(argv) > 4 else 512
os.makedirs(out, exist_ok=True)
HDRI = os.environ.get("SHIP3D_HDRI") or os.path.join(bpy.utils.system_resource("DATAFILES"), "studiolights", "world", "studio.exr")  # Blender 自带棚拍 HDRI，随安装位置解析

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
dg = bpy.context.evaluated_depsgraph_get()
pts, tris = [], 0
for o in meshes:
    me = o.evaluated_get(dg).to_mesh()
    me.calc_loop_triangles()
    tris += len(me.loop_triangles)
    pts += [o.matrix_world @ v.co for v in me.vertices]
    o.evaluated_get(dg).to_mesh_clear()
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
size, center = hi - lo, (hi + lo) / 2
radius = size.length / 2
print("STATS tris=%d size_xyz=%.3f,%.3f,%.3f images=%s" % (tris, size.x, size.y, size.z,
      ",".join("%s:%dx%d" % (i.name, i.size[0], i.size[1]) for i in bpy.data.images if i.size[0] > 0)))

scene = bpy.context.scene
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        scene.render.engine = eng
        break
    except TypeError:
        pass
scene.render.resolution_x = scene.render.resolution_y = res
try:
    scene.eevee.use_raytracing = True
except Exception:
    pass
w = bpy.data.worlds.new("w")
scene.world = w
w.use_nodes = True
wn, wl = w.node_tree.nodes, w.node_tree.links
env = wn.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(HDRI)
bg = wn["Background"]
bg.inputs[1].default_value = 1.3
lp = wn.new("ShaderNodeLightPath")
bgc = wn.new("ShaderNodeBackground")
bgc.inputs[0].default_value = (0.03, 0.045, 0.07, 1)
mx = wn.new("ShaderNodeMixShader")
wl.new(env.outputs[0], bg.inputs[0])
wl.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
wl.new(bg.outputs[0], mx.inputs[1])
wl.new(bgc.outputs[0], mx.inputs[2])
wl.new(mx.outputs[0], wn["World Output"].inputs[0])
for i, (rx, rz, e) in enumerate(((45, -40, 3.5), (60, 140, 1.8))):
    sd = bpy.data.lights.new("sun%d" % i, "SUN")
    sd.energy = e
    so = bpy.data.objects.new("sun%d" % i, sd)
    so.rotation_euler = (math.radians(rx), 0, math.radians(rz))
    scene.collection.objects.link(so)
scene.view_settings.view_transform = "Standard"

cd = bpy.data.cameras.new("cam")
cd.lens = 60
cam = bpy.data.objects.new("cam", cd)
scene.collection.objects.link(cam)
scene.camera = cam
dist = radius / math.tan(cd.angle / 2) * 1.05
shots = [("az%03d" % a, a, pitch) for a in azs] + [("map_a", azs[0] + 30, 50), ("map_b", azs[0] + 210, 50)]
for name, az, p in shots:
    a, pr = math.radians(az), math.radians(p)
    cam.location = center + Vector((math.cos(pr) * math.sin(a), -math.cos(pr) * math.cos(a), math.sin(pr))) * dist
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(out, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", scene.render.filepath)
