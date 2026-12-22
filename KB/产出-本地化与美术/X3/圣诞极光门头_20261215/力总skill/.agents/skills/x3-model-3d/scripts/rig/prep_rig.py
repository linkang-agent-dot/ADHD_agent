# 绑骨前准备：导入重拓扑 FBX / GLB → 摆正（正面朝 +Y、上 +Z）→ 按 len 缩放、底贴 z=0 → 存 blend → 渲正交三视图（侧 / 顶 / 前）
#   blender -b -P prep_rig.py -- <RM_auto_1.fbx | RM_h3d12k.glb> <输出目录(绝对路径)> [flip] [wide] [len=<米>] [fit=y|max]
# flip：导入后正面在 -Y 时传（混元 → tripo 重拓扑的 AN / AH 头都在 -Y，转 180°）。
# len：缩放目标长度，缺省 7.0（Blender 工作尺度：下游 render_anim / render_check / bake_preview 的固定机位按 7 m 调好；
#      游戏里的真实大小在 Unity 侧用缩放对齐参照 prefab，船皮是 ShipDef.Scale 1.1）。
# fit：哪个尺寸缩放到 len。y（缺省）= 前后长度，并断言最长轴是 Y（船、怪物这类前后长的）；
#      max = 三轴最大值，不做长轴断言（塔、建筑这类高过长的；朝向仍要摆成正面 +Y）。
# wide：fit=y 时，宽超过长（鳍 / 翼两侧张开）时传，只要求 Y 长过高度 Z；长度仍按 Y 缩放到 len。
# 正交相机 ortho_scale = 最大尺寸 × 8/7（len=7、最大尺寸 7 时就是原来的 8.0）、分辨率 RES：每米 RES/ORTHO 像素，
#   画面中心 = 相机所在坐标，写进 ortho_meta.json 供 grid_overlay.py 画刻度。
# 网格物体固定改名 Ship、骨架约定名 ShipRig（历史命名，非船资产也照用：下游脚本都按这两个名字找）。
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT = argv[0], os.path.abspath(argv[1])
OPTS = argv[2:]
FLIP = "flip" in OPTS
WIDE = "wide" in OPTS
KV = dict(o.split("=", 1) for o in OPTS if "=" in o)
LEN = float(KV.get("len", 7.0))
FIT = KV.get("fit", "y")
assert FIT in ("y", "max"), "fit 只能是 y 或 max"
assert set(KV) <= {"len", "fit"} and set(o for o in OPTS if "=" not in o) <= {"flip", "wide"}, "未知参数: %s" % OPTS
os.makedirs(OUT, exist_ok=True)
RES = 1600

bpy.ops.wm.read_factory_settings(use_empty=True)
if SRC.lower().endswith(".fbx"):
    bpy.ops.import_scene.fbx(filepath=SRC)
else:  # 03 的备选档 h3d12k（Hyper3D Low Poly）只出 GLB
    bpy.ops.import_scene.gltf(filepath=SRC)
sc = bpy.context.scene
meshes = [o for o in sc.objects if o.type == "MESH"]
assert len(meshes) == 1, "expect 1 mesh, got %d" % len(meshes)
ship = meshes[0]
ship.name = "Ship"
for o in list(sc.objects):
    if o is not ship:
        bpy.data.objects.remove(o, do_unlink=True)
me = ship.data
me.transform(ship.matrix_world)
ship.parent = None
ship.matrix_world = Matrix.Identity(4)
co = np.array([v.co[:] for v in me.vertices])
ext = co.max(0) - co.min(0)
print("PREP raw extents xyz=%.3f,%.3f,%.3f" % tuple(ext))
# wide：宽本来就超过长（企鹅鳍桨两侧张开，宽 1.90 > 长 1.82）时显式声明，只要求 Y 长过高度。
# fit=y 不传 wide 时仍按「最长轴 = 长度」断言，防止把横放的模型当成长度缩放。
if FIT == "max":
    S = LEN / ext.max()
else:
    if WIDE:
        assert ext[1] >= ext[2], "wide 模式下 Y 仍应长过高度 Z，检查朝向"
    else:
        assert ext[1] >= ext[0] and ext[1] >= ext[2], "长轴不在 Y：宽过长传 wide；高过长（塔、建筑）传 fit=max"
    S = LEN / ext[1]
R = Matrix.Rotation(math.pi if FLIP else 0.0, 4, "Z")
me.transform(R @ Matrix.Scale(S, 4))
co = np.array([v.co[:] for v in me.vertices])
c = (co.max(0) + co.min(0)) / 2
me.transform(Matrix.Translation((-c[0], -c[1], -co[:, 2].min())))
me.update()
co = np.array([v.co[:] for v in me.vertices])
lo, hi = co.min(0), co.max(0)
print("PREP bbox x[%.2f,%.2f] y[%.2f,%.2f] z[%.2f,%.2f] verts=%d faces=%d" % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2],
                                                                            len(me.vertices), len(me.polygons)))
ORTHO = round(float((hi - lo).max()) * 8.0 / 7.0, 3)   # 船皮 fit=y、len=7 时最大尺寸就是 7 → 仍是原来的 8.0
print("PREP len=%.2f fit=%s scale=%.4f ortho=%.3f" % (LEN, FIT, S, ORTHO))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "prep.blend"))

# ---- 渲染：正交三视图，白底，平光（看形体与分界）
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        pass
sc.render.resolution_x = sc.render.resolution_y = RES
sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.85, 0.85, 0.85, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
for i, (rx, rz, e) in enumerate(((50, 30, 3.0), (60, 210, 1.5))):
    sd = bpy.data.lights.new("sun%d" % i, "SUN")
    sd.energy = e
    so = bpy.data.objects.new("sun%d" % i, sd)
    so.rotation_euler = (math.radians(rx), 0, math.radians(rz))
    sc.collection.objects.link(so)
cd = bpy.data.cameras.new("cam")
cd.type = "ORTHO"
cd.ortho_scale = ORTHO
cam = bpy.data.objects.new("cam", cd)
sc.collection.objects.link(cam)
sc.camera = cam
mid = Vector((0, 0, (hi[2] + lo[2]) / 2))
views = {
    # name: (相机位置, 朝向, 画面横轴=世界哪一轴(带符号), 竖轴)
    "side": (mid + Vector((20, 0, 0)), (math.radians(90), 0, math.radians(90)), ("y", 1), ("z", 1)),    # 从 +X 看：右 = +Y（相机右向量 R_z90·R_x90·X = +Y）
    "top": (mid + Vector((0, 0, 20)), (0, 0, 0), ("x", 1), ("y", 1)),                                  # 从 +Z 看：右 = +X，上 = +Y
    "front": (mid + Vector((0, 20, 0)), (math.radians(90), 0, math.radians(180)), ("x", -1), ("z", 1)),  # 从 +Y 看：右 = -X
}
meta = {"ortho": ORTHO, "res": RES, "mid": list(mid), "views": {}}
for name, (loc, rot, hax, vax) in views.items():
    cam.location = loc
    cam.rotation_euler = rot
    sc.render.filepath = os.path.join(OUT, "ortho_%s.png" % name)
    bpy.ops.render.render(write_still=True)
    meta["views"][name] = {"h": hax, "v": vax}
    print("RENDERED", sc.render.filepath)
json.dump(meta, open(os.path.join(OUT, "ortho_meta.json"), "w"), indent=1)
