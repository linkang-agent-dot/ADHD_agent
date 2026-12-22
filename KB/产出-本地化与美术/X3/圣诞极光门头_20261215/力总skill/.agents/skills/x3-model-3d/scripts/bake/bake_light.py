# -*- coding: utf-8 -*-
"""
光照烘焙进底色贴图（Blender 5.2 Cycles，无头）：blender -b <K_rig.blend> -P bake_light.py -- <输出目录(绝对路径)> <前缀> [RES=2048] [SAMPLES=64]
做法照 BlackFriday-MarchSkin/blender/bf_ship_finalize.py（已在游戏里用过）：
  * 灯：环境 0.8（偏冷白）+ 主光 1.6（船头偏右上方，暖）+ 补光 0.6（冷）+ 背光 1.1；游戏 shader 是 (SH + Lambert) × 贴图，
    运行时还会再乘一层方向光，所以烘焙里的明暗比收在约 0.4~1.2，背光让背阴面别被「双重压暗」；
  * 烘 DIFFUSE（直接 + 间接 + 颜色）→ 线性转 sRGB → 单张贴图（UV 用重拓扑自带的一套，不重展）。
本模型与黑五船不同的两点：
  * 贴图是 PBR，金饰 / 铁甲金属度高。金属没有漫反射，直接烘 DIFFUSE 会发黑 → 烘漫反射时金属度断开置 0；
    另烘一遍 GLOSSY（直接 + 间接 + 颜色，金属度 / 粗糙度原样）补金属光泽，按金属度贴图（同一套 UV，直接读像素）加权混回：
    lit = diffuse(金属度 0) × (1 − K_METAL_DIM × m) + glossy × (K_GLOSS_BASE + K_GLOSS_METAL × m)
  * 法线贴图接着烘：铆钉、甲片边、鳞纹的明暗直接进底色（游戏 shader 没有法线贴图）。
另存：仅光照图（irradiance，看明暗分布）、仅漫反射版、仅光泽图，便于比对与调参。环境变量可覆盖灯强与混合系数。
"""
import math
import os
import sys
import time

import bpy
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, PREFIX = os.path.abspath(argv[0]), argv[1]
RES = int(argv[2]) if len(argv) > 2 else 2048
SAMPLES = int(argv[3]) if len(argv) > 3 else 64
os.makedirs(OUT, exist_ok=True)
E = lambda k, d: float(os.environ.get(k, d))  # noqa: E731
# 默认 = 2026-12-03 生物船定稿 v2 系数（光泽加强）；v1 为 0.35 / 0.08 / 0.75。可用同名环境变量覆盖，或烘完用 mix_gloss.py 重混
K_METAL_DIM, K_GLOSS_BASE, K_GLOSS_METAL = E("K_METAL_DIM", "0.5"), E("K_GLOSS_BASE", "0.1"), E("K_GLOSS_METAL", "1.4")

sc = bpy.context.scene
ship = bpy.data.objects["Ship"]
arm = bpy.data.objects.get("ShipRig")
if arm:
    arm.data.pose_position = "REST"
for o in bpy.data.objects:
    o.hide_render = o is not ship and o.type == "MESH"
    o.select_set(False)
ship.hide_set(False)
ship.select_set(True)                     # bake 的 poll 要求目标网格是选中的活动物体
bpy.context.view_layer.objects.active = ship
me = ship.data
mat = me.materials[0]
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
met_link = next((l for l in nt.links if l.to_node == bsdf and l.to_socket.name == "Metallic"), None)
met_src = met_link.from_socket if met_link else None


def _metal_image(link):
    """沿连线往上找金属度贴图：tripo FBX 是贴图直连（读 R），Hyper3D 的 GLB 中间隔一个「分离颜色」节点
    （glTF 金属度 / 粗糙度合在一张图里，金属度在 B 通道）——按接出来的通道读。2026-12-04 发条船 / 天鹅实证。"""
    if link is None:
        return None, 0
    node, sock = link.from_node, link.from_socket
    ch = 0
    for _ in range(4):
        if getattr(node, "image", None) is not None:
            return node.image, ch
        if node.type in ("SEPARATE_COLOR", "SEPRGB", "SEPARATE_RGB"):
            ch = {"Red": 0, "R": 0, "Green": 1, "G": 1, "Blue": 2, "B": 2}.get(sock.name, 0)
        up = next((l for l in nt.links if l.to_node == node and l.to_socket.type in ("RGBA", "VALUE")), None)
        if up is None:
            break
        node, sock = up.from_node, up.from_socket
    return None, 0


met_img, met_ch = _metal_image(met_link)
print("METAL source", met_img.name if met_img else None, "channel", met_ch)

sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
try:
    sc.cycles.use_denoising = False
except Exception:
    pass
sc.render.bake.margin = 8
sc.render.bake.use_clear = True

# ---- 灯（世界节点手动建：5.2 新建 World 没有默认节点）
w = bpy.data.worlds.new("BakeWorld")
sc.world = w
w.use_nodes = True
wnt = w.node_tree
for n in list(wnt.nodes):
    wnt.nodes.remove(n)
bg = wnt.nodes.new("ShaderNodeBackground")
wout = wnt.nodes.new("ShaderNodeOutputWorld")
wout.is_active_output = True
wnt.links.new(bg.outputs[0], wout.inputs[0])
bg.inputs[0].default_value = (0.85, 0.88, 0.95, 1)
bg.inputs[1].default_value = E("BK_WORLD", "0.8")
for o in list(bpy.data.objects):
    if o.type == "LIGHT":
        bpy.data.objects.remove(o)


def sun(name, rot, e, col=(1, 1, 1), ang=25):
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy = e
    ld.color = col
    ld.angle = math.radians(ang)
    lo = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(lo)
    lo.rotation_euler = [math.radians(a) for a in rot]


sun("BakeKey", (38, 0, 150), E("BK_KEY", "1.6"), (1.0, 0.94, 0.84))     # 从头部（+Y）偏右上方打下来
sun("BakeFill", (70, 0, -40), E("BK_FILL", "0.6"), (0.80, 0.86, 1.0))
sun("BakeBack", (38, 0, -30), E("BK_BACK", "1.1"), (1.0, 0.95, 0.88))

target = nt.nodes.new("ShaderNodeTexImage")
target.name = "__bake__"


def bake(kind, direct=True, indirect=True, color=True, name="bake"):
    img = bpy.data.images.new(name, RES, RES, alpha=False, float_buffer=True)
    target.image = img
    for x in nt.nodes:
        x.select = False
    target.select = True
    nt.nodes.active = target
    sc.render.bake.use_pass_direct = direct
    sc.render.bake.use_pass_indirect = indirect
    sc.render.bake.use_pass_color = color
    t0 = time.time()
    bpy.ops.object.bake(type=kind)
    print("BAKE %s color=%s %.1fs" % (kind, color, time.time() - t0))
    return np.array(img.pixels[:], dtype=np.float32).reshape(RES, RES, 4)[..., :3]


def set_metal(on):
    if met_link is None:
        return
    for l in list(nt.links):
        if l.to_node == bsdf and l.to_socket.name == "Metallic":
            nt.links.remove(l)
    if on:
        nt.links.new(met_src, bsdf.inputs["Metallic"])
    else:
        bsdf.inputs["Metallic"].default_value = 0.0


def to_srgb(lin):
    lin = np.clip(lin, 0, 1)
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(lin, 1 / 2.4) - 0.055)


def save(arr, name, linear_gray=False):
    h, w = arr.shape[:2]
    out = np.ones((h, w, 4), dtype=np.float32)
    out[..., :3] = arr if linear_gray else to_srgb(arr)
    img = bpy.data.images.new(name, w, h, alpha=False)
    img.pixels[:] = out.ravel()
    p = os.path.join(OUT, name + ".png")
    img.filepath_raw = p
    img.file_format = "PNG"
    img.save()
    print("SAVED", p)
    return p


# 1) 仅光照（漫反射、金属度 0）：看明暗分布
set_metal(False)
irr = bake("DIFFUSE", color=False, name="irr")
mask = irr.max(2) > 0.001
v = irr[..., 0][mask]
print("IRR_PCT p5/25/50/75/95/99 =", [round(float(np.percentile(v, q)), 3) for q in (5, 25, 50, 75, 95, 99)])
save(np.clip(irr / 1.5, 0, 1), PREFIX + "_irradiance", linear_gray=True)

# 2) 漫反射（直接 + 间接 + 颜色，金属度 0）
diff = bake("DIFFUSE", name="diff")
# 3) 光泽（金属度原样）
set_metal(True)
gloss = bake("GLOSSY", name="gloss")

# 金属度图：与底色同一套 UV，按像素读（缩放到 RES）
if met_img is not None:
    mi = met_img.copy()
    mi.scale(RES, RES)
    m = np.array(mi.pixels[:], dtype=np.float32).reshape(RES, RES, mi.channels)[..., met_ch]
else:
    m = np.zeros((RES, RES), np.float32)
m = m[..., None]
lit = diff * (1 - K_METAL_DIM * m) + gloss * (K_GLOSS_BASE + K_GLOSS_METAL * m)
print("MIX K_METAL_DIM=%.2f K_GLOSS_BASE=%.2f K_GLOSS_METAL=%.2f metal>0.5 %.1f%%" % (K_METAL_DIM, K_GLOSS_BASE, K_GLOSS_METAL,
                                                                                    100 * float((m > 0.5).mean())))
save(diff, PREFIX + "_lit_diffuse")
save(gloss, PREFIX + "_gloss")
# 产物名照 05「产物」与下游模板（creature_fx.py / creature_unity_export.py 读 <前缀>_lit_2048.png）：
# <前缀>_lit_<RES>.png 进工程；RES 为 1024 整数倍时另出 _lit_1024.png（天马同规格备用，线性空间按块平均后再转 sRGB）
p = save(lit, "%s_lit_%d" % (PREFIX, RES))
if RES > 1024 and RES % 1024 == 0:
    f = RES // 1024
    save(lit.reshape(1024, f, 1024, f, 3).mean(axis=(1, 3)), PREFIX + "_lit_1024")
print("BAKE_DONE", p)
