# 逐帧渲染各段动作：blender -b <K_rig.blend> -P render_anim.py -- <输出目录(绝对路径)> [RES=640]
#   <输出目录>/<动作>_<机位>/f_0000.png …；机位 hero = 3/4 前右上方，map = 大地图俯 50°。
#   循环动作渲 0..frames-1（末帧 = 首帧，不重复），非循环动作渲 0..frames。
# 环境变量：
#   ACTS  动作表「名:帧数:是否循环」逗号分隔，缺省 = 船皮的 idle:60:1,walk:40:1,attack:36:0；
#         其它类型按资产类型卡写（名字要和 blend 里的 action 名一致）。
#   FRAME=auto  按模型包围盒取景（尺寸 / 形状和 7 m 船差得多时用），缺省固定机位。
import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(argv[0])
RES = int(argv[1]) if len(argv) > 1 else 640
HDRI = os.environ.get("SHIP3D_HDRI") or os.path.join(bpy.utils.system_resource("DATAFILES"), "studiolights", "world", "studio.exr")  # Blender 自带棚拍 HDRI，随安装位置解析
def auto_frame(cams):
    """FRAME=auto：按 Ship 网格静止包围盒取景——目标点 = 包围盒中心，距离按最大尺寸 / 7 等比放大。
    缺省（不设 FRAME）用上面按 7 m 船调好的固定机位，船皮的出图与历史审阅页一致。"""
    if os.environ.get("FRAME") != "auto":
        return cams
    ob = bpy.data.objects["Ship"]
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    k = max(hi - lo) / 7.0
    c = (lo + hi) / 2
    print("FRAME auto center=(%.2f,%.2f,%.2f) k=%.3f" % (c.x, c.y, c.z, k))
    return {n: (az, p, d * k, c.copy()) for n, (az, p, d, _) in cams.items()}


sc = bpy.context.scene
arm = bpy.data.objects["ShipRig"]
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        pass
sc.render.resolution_x = sc.render.resolution_y = RES
sc.render.fps = 30
sc.view_settings.view_transform = "Standard"
sc.render.image_settings.file_format = "PNG"
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
wn, wl = w.node_tree.nodes, w.node_tree.links
for n_ in list(wn):
    wn.remove(n_)
bg = wn.new("ShaderNodeBackground")
wo = wn.new("ShaderNodeOutputWorld")
env = wn.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(HDRI)
bg.inputs[1].default_value = 1.3
lp = wn.new("ShaderNodeLightPath")
bgc = wn.new("ShaderNodeBackground")
bgc.inputs[0].default_value = (0.03, 0.045, 0.07, 1)
mx = wn.new("ShaderNodeMixShader")
wl.new(env.outputs[0], bg.inputs[0])
wl.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
wl.new(bg.outputs[0], mx.inputs[1])
wl.new(bgc.outputs[0], mx.inputs[2])
wl.new(mx.outputs[0], wo.inputs[0])
for i, (rx, rz, e) in enumerate(((45, 140, 3.2), (60, -40, 1.5))):
    sd = bpy.data.lights.new("sun%d" % i, "SUN")
    sd.energy = e
    so = bpy.data.objects.new("sun%d" % i, sd)
    so.rotation_euler = (math.radians(rx), 0, math.radians(rz))
    sc.collection.objects.link(so)
cd = bpy.data.cameras.new("cam")
cd.lens = 50
cam = bpy.data.objects.new("cam", cd)
sc.collection.objects.link(cam)
sc.camera = cam
# az 定义：az=0 相机在 -Y（看船尾），az=90 在 +X，az=180 正对头（+Y）
CAMS = {"hero": (135, 20, 13.0, Vector((0, 0.3, 1.9))), "map": (160, 50, 13.5, Vector((0, 0.2, 1.6)))}
CAMS = auto_frame(CAMS)
ACTS = [(n, int(f), l == "1") for n, f, l in (t.split(":") for t in
        os.environ.get("ACTS", "idle:60:1,walk:40:1,attack:36:0").split(","))]
for name, frames, loop in ACTS:
    arm.animation_data.action = bpy.data.actions[name]
    sc.frame_start, sc.frame_end = 0, (frames - 1 if loop else frames)
    for view, (az, pitch, dist, tgt) in CAMS.items():
        a, p = math.radians(az), math.radians(pitch)
        cam.location = tgt + Vector((math.cos(p) * math.sin(a), -math.cos(p) * math.cos(a), math.sin(p))) * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        d = os.path.join(OUT, "%s_%s" % (name, view))
        os.makedirs(d, exist_ok=True)
        sc.render.filepath = d + "/f_"
        bpy.ops.render.render(animation=True)
        print("ANIM_RENDERED", name, view, sc.frame_end + 1)
