# 单面渲染露缝 / 法线反面检查：blender -b -P cull_check.py -- <fbx/glb> <输出目录(绝对路径)>
# 游戏里船材质是单面（背面剔除）。这里把所有材质开背面剔除、背景用醒目品红，从 6 个机位各渲一张：
# 破洞 / 开口处能直接看穿到品红背景，法线朝内的面会整块消失。
# （没用射线奇偶法估「法线朝内」：重拓扑结果是上百个互相穿插的壳，奇偶判断失真，AH 测出 32% 明显不可信。）
import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
src, out = argv[0], os.path.abspath(argv[1])
os.makedirs(out, exist_ok=True)
HDRI = os.environ.get("SHIP3D_HDRI") or os.path.join(bpy.utils.system_resource("DATAFILES"), "studiolights", "world", "studio.exr")  # Blender 自带棚拍 HDRI，随安装位置解析

bpy.ops.wm.read_factory_settings(use_empty=True)
if src.lower().endswith(".fbx"):
    bpy.ops.import_scene.fbx(filepath=src)
else:
    bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]

pts = []
for o in meshes:
    pts += [o.matrix_world @ v.co for v in o.data.vertices]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
center, radius = (hi + lo) / 2, (hi - lo).length / 2
print("CULLCHECK faces=%d" % sum(len(o.data.polygons) for o in meshes))

for m in bpy.data.materials:
    m.use_backface_culling = True
    try:
        m.use_backface_culling_shadow = True
    except AttributeError:
        pass

scene = bpy.context.scene
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        scene.render.engine = eng
        break
    except TypeError:
        pass
scene.render.resolution_x = scene.render.resolution_y = 900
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
bgc.inputs[0].default_value = (1.0, 0.0, 0.8, 1)  # 品红：看穿到背景一眼可见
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
dist = radius / math.tan(cd.angle / 2) * 1.0
for name, az, pitch in (("front_q34", 315, 24), ("back_q34", 135, 24), ("map", 345, 50), ("top", 0, 89),
                        ("side_r", 270, 8), ("side_l", 90, 8)):
    a, p = math.radians(az), math.radians(pitch)
    cam.location = center + Vector((math.cos(p) * math.sin(a), -math.cos(p) * math.cos(a), math.sin(p))) * dist
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(out, name + ".png")
    bpy.ops.render.render(write_still=True)
print("CULLCHECK_DONE", out)
