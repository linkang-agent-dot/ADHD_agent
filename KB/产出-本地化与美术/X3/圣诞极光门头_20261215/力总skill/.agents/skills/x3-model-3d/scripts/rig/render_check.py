# 绑骨检查图：blender -b <K_rig.blend> -P render_check.py -- <输出目录(绝对路径)> weights|poses
#   weights：按骨骼上色（各骨权重加权混色，body 灰；非 body 骨权重越大越亮），静止姿态，侧 / 3/4 前 / 顶 / 3/4 后 四张
#   poses：贴图材质，渲动作极值帧（attack 张口 / 前冲 / 甩头、walk 两端、idle），3/4 前 + 侧
# 环境变量：
#   PICKS  poses 要渲的「动作:帧」逗号分隔，缺省 = 船皮的 idle:0,walk:10,walk:30,attack:11,attack:15,attack:20
#   FRAME=auto  按模型包围盒取景（尺寸 / 形状和 7 m 船差得多时用），缺省固定机位
# weights 配色：PAL 里登记过的骨名用固定色，其余骨名按名字哈希取色（同名骨每次同色）。
import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, MODE = os.path.abspath(argv[0]), argv[1]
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
arm = bpy.data.objects["ShipRig"]
me = ship.data
PAL = {"body": (0.32, 0.32, 0.32), "jaw": (1.0, 0.25, 0.1), "head": (1.0, 0.25, 0.1),
       "lure_0": (0.1, 0.5, 1.0), "lure_1": (0.2, 0.9, 1.0), "lure_2": (1.0, 0.9, 0.1),
       "fin_L": (0.1, 1.0, 0.3), "fin_R": (0.6, 1.0, 0.1), "flipper_L": (0.1, 1.0, 0.3), "flipper_R": (0.6, 1.0, 0.1),
       "tail_0": (0.8, 0.2, 1.0), "tail_1": (1.0, 0.4, 0.8), "tail_2": (1.0, 0.0, 0.5), "sail": (1.0, 0.6, 0.0)}

for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        pass
sc.render.resolution_x = sc.render.resolution_y = 800
sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
wn, wl = w.node_tree.nodes, w.node_tree.links
if "Background" not in wn or "World Output" not in wn:   # 打开的是已有 blend 时新建 world 不一定带默认节点
    for n_ in list(wn):
        wn.remove(n_)
    _bg = wn.new("ShaderNodeBackground")
    _bg.name = "Background"
    _wo = wn.new("ShaderNodeOutputWorld")
    _wo.name = "World Output"
    wl.new(_bg.outputs[0], _wo.inputs[0])
if MODE == "weights":
    wn["Background"].inputs[0].default_value = (0.05, 0.06, 0.08, 1)
else:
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
_F = auto_frame({"all": (0, 0, 12.5, Vector((0, 0, 1.9)))})["all"]
TGT, DIST = _F[3], _F[2]


def pal(n):
    if n in PAL:
        return PAL[n]
    import colorsys
    import zlib
    return colorsys.hsv_to_rgb((zlib.crc32(n.encode()) % 360) / 360.0, 0.85, 1.0)


def shot(path, az, pitch, dist=None, tgt=TGT):
    dist = DIST if dist is None else dist
    a, p = math.radians(az), math.radians(pitch)
    cam.location = tgt + Vector((math.cos(p) * math.sin(a), -math.cos(p) * math.cos(a), math.sin(p))) * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("RENDERED", path)


# 机位：头 +Y。az 定义同 render_preview：az=0 相机在 -Y（看船尾），az=180 在 +Y（正对头），az=90 在 +X 侧
VIEWS = [("side", 90, 6), ("q34", 135, 24), ("top", 160, 70), ("rear", 315, 22)]
if MODE == "weights":
    gname = {g.index: g.name for g in ship.vertex_groups}
    attr = me.color_attributes.new("dbg", "FLOAT_COLOR", "POINT")
    for v in me.vertices:
        mixc, tw = Vector((0, 0, 0)), 0.0
        for g in v.groups:
            n = gname[g.group]
            c = Vector(pal(n))
            if n != "body":
                c = c * (0.35 + 0.65 * g.weight)
            mixc += c * g.weight
            tw += g.weight
        c = mixc / tw if tw > 0 else Vector((1, 0, 1))
        attr.data[v.index].color = (c.x, c.y, c.z, 1)
    mat = bpy.data.materials.new("dbg")
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    o_ = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    ca = nt.nodes.new("ShaderNodeVertexColor")
    ca.layer_name = "dbg"
    nt.links.new(ca.outputs[0], em.inputs[0])
    nt.links.new(em.outputs[0], o_.inputs[0])
    me.materials.clear()
    me.materials.append(mat)
    arm.data.pose_position = "REST"
    for name, az, p in VIEWS:
        shot(os.path.join(OUT, "w_%s.png" % name), az, p)
else:
    acts = bpy.data.actions
    PICKS = [(a_, int(f_)) for a_, f_ in (t.split(":") for t in os.environ.get(
        "PICKS", "idle:0,walk:10,walk:30,attack:11,attack:15,attack:20").split(","))]
    for an, f in PICKS:
        arm.animation_data.action = acts[an]
        sc.frame_set(f)
        for name, az, p in (("q34", 135, 22), ("side", 90, 6)):
            shot(os.path.join(OUT, "p_%s_%02d_%s.png" % (an, f, name)), az, p)
