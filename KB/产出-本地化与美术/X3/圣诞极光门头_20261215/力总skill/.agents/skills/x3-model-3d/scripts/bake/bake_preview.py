# 烘焙贴图上模型对比：blender -b <K_rig.blend> -P bake_preview.py -- <烘焙贴图 png> <输出目录(绝对路径)> [tag]
# 三种看法 × 两机位（3/4 前、大地图俯 50°）：
#   pbr   原 PBR 材质 + 棚拍 HDRI（烘焙前的样子）
#   unlit 烘焙贴图当自发光（贴图本身长什么样）
#   game  近似游戏船只 shader：(环境 + Lambert) × 贴图（漫反射材质、灰色环境 0.55 + 一盏俯射主光），看「运行时再乘一层光」后会不会压太暗
# 环境变量 FRAME=auto：按模型包围盒取景（尺寸 / 形状和 7 m 船差得多时用），缺省固定机位。
import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
TEX, OUT = os.path.abspath(argv[0]), os.path.abspath(argv[1])
TAG = argv[2] if len(argv) > 2 else "baked"
os.makedirs(OUT, exist_ok=True)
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
ship = bpy.data.objects["Ship"]
arm = bpy.data.objects.get("ShipRig")       # 静态资产（只做了 prep_rig）没有骨架
if arm:
    arm.data.pose_position = "REST"
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        pass
sc.render.resolution_x = sc.render.resolution_y = 700
sc.view_settings.view_transform = "Standard"
orig_mat = ship.data.materials[0]
img = bpy.data.images.load(TEX)
uvname = ship.data.uv_layers[0].name


def make_mat(kind):
    m = bpy.data.materials.new("prev_" + kind)
    m.use_nodes = True
    nt = m.node_tree
    for x in list(nt.nodes):
        nt.nodes.remove(x)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = img
    uvn = nt.nodes.new("ShaderNodeUVMap")
    uvn.uv_map = uvname
    nt.links.new(uvn.outputs[0], tx.inputs[0])
    if kind == "unlit":
        em = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(tx.outputs[0], em.inputs[0])
        nt.links.new(em.outputs[0], out.inputs[0])
    else:
        df = nt.nodes.new("ShaderNodeBsdfDiffuse")
        nt.links.new(tx.outputs[0], df.inputs[0])
        nt.links.new(df.outputs[0], out.inputs[0])
    return m


def world(kind):
    w = bpy.data.worlds.new("w_" + kind)
    w.use_nodes = True
    wn, wl = w.node_tree.nodes, w.node_tree.links
    for x in list(wn):
        wn.remove(x)
    bg = wn.new("ShaderNodeBackground")
    wo = wn.new("ShaderNodeOutputWorld")
    if kind == "pbr":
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
    elif kind == "game":
        lp = wn.new("ShaderNodeLightPath")
        amb = wn.new("ShaderNodeBackground")
        amb.inputs[0].default_value = (0.55, 0.57, 0.62, 1)
        amb.inputs[1].default_value = 1.0
        bgc = wn.new("ShaderNodeBackground")
        bgc.inputs[0].default_value = (0.03, 0.045, 0.07, 1)
        mx = wn.new("ShaderNodeMixShader")
        wl.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
        wl.new(amb.outputs[0], mx.inputs[1])
        wl.new(bgc.outputs[0], mx.inputs[2])
        wl.new(mx.outputs[0], wo.inputs[0])
    else:
        bg.inputs[0].default_value = (0.03, 0.045, 0.07, 1)
        wl.new(bg.outputs[0], wo.inputs[0])
    return w


for o in list(bpy.data.objects):
    if o.type == "LIGHT":
        bpy.data.objects.remove(o)
key = bpy.data.objects.new("key", bpy.data.lights.new("key", "SUN"))
sc.collection.objects.link(key)
key.rotation_euler = (math.radians(50), 0, math.radians(150))
cd = bpy.data.cameras.new("cam")
cd.lens = 50
cam = bpy.data.objects.new("cam", cd)
sc.collection.objects.link(cam)
sc.camera = cam
CAMS = auto_frame({"hero": (135, 20, 12.0, Vector((0, 0.3, 1.9))), "map": (160, 50, 13.0, Vector((0, 0.2, 1.6)))})
for kind in ("pbr", "unlit", "game"):
    ship.data.materials[0] = orig_mat if kind == "pbr" else make_mat(kind)
    sc.world = world(kind)
    key.data.energy = {"pbr": 0.0, "unlit": 0.0, "game": 2.2}[kind]
    key.hide_render = kind != "game"
    for view, (az, pitch, dist, tgt) in CAMS.items():
        a, p = math.radians(az), math.radians(pitch)
        cam.location = tgt + Vector((math.cos(p) * math.sin(a), -math.cos(p) * math.cos(a), math.sin(p))) * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(OUT, "%s_%s_%s.png" % (TAG, kind, view))
        bpy.ops.render.render(write_still=True)
print("PREVIEW_DONE", OUT)
