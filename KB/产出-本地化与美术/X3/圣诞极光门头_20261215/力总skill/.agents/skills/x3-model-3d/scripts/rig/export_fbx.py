# 导出带骨架 + 各段动作 + 特效挂点的 FBX：blender -b <K_rig.blend> -P export_fbx.py -- <输出目录(绝对路径)> <前缀>
# 没有 ShipRig 的静态资产（只做了 prep_rig 摆正）照样能导：只导网格与 FX_* 挂点、不烘动作。
# 参数与 BlackFriday-MarchSkin/blender/bf_ship_finalize.py 一致（已在 Unity 验证过）：apply_unit_scale + FBX_SCALE_ALL、forward −Z / up Y、
# 不加叶骨、烘焙全部动作。工作坐标头朝 +Y → Unity 里头朝 −Z，prefab 里转 180°（同黑金至尊号 / 一品红战帆号）。
# 贴图从 blend 里解包成文件放在 FBX 旁边（RELATIVE 路径）。导出后另起空场景重新导入自检：网格 / 三角面 / 骨骼 / 动作 / 挂点。
import os
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, PREFIX = os.path.abspath(argv[0]), argv[1]
os.makedirs(OUT, exist_ok=True)
ship = bpy.data.objects["Ship"]
arm = bpy.data.objects.get("ShipRig")
fx = [o for o in bpy.data.objects if o.name.startswith("FX_")]
print("RIG", "ShipRig" if arm else "无骨架（静态资产，只导网格与挂点）")

# 贴图落文件
for img in bpy.data.images:
    if img.size[0] == 0 or img.name.startswith("Render") or img.name.startswith("Viewer"):
        continue
    base = img.name.replace("Mesh_0_", "").rsplit(".", 1)[0]
    ext = ".png" if (img.file_format or "").upper() == "PNG" else ".jpg"
    dst = os.path.join(OUT, "%s_%s%s" % (PREFIX, base, ext))
    try:
        img.save(filepath=dst)
    except TypeError:
        img.filepath_raw = dst
        img.save()
    img.filepath = dst
    if img.packed_file:
        img.unpack(method="REMOVE")
        img.filepath = dst
    print("TEX", dst, img.size[:])

ship.name = PREFIX
ship.data.name = PREFIX
for i, m in enumerate(ship.data.materials):
    if m:
        m.name = PREFIX + ("_Mat" if i == 0 else "_Mat%d" % i)
if arm and arm.animation_data and bpy.data.actions:
    # 导出前停在静止姿态所在的动作首帧：有 idle 用 idle（船皮），否则用第一段动作
    arm.animation_data.action = bpy.data.actions.get("idle") or bpy.data.actions[0]
bpy.context.scene.frame_set(0)
for o in bpy.context.view_layer.objects:
    o.select_set(False)
for o in ([arm] if arm else []) + [ship] + fx:
    o.select_set(True)
bpy.context.view_layer.objects.active = arm or ship
fbx = os.path.join(OUT, PREFIX + ".fbx")
bpy.ops.export_scene.fbx(
    filepath=fbx, use_selection=True, object_types={"ARMATURE", "MESH", "EMPTY"},
    apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
    mesh_smooth_type="FACE", use_mesh_modifiers=False, add_leaf_bones=False,
    primary_bone_axis="Y", secondary_bone_axis="X",
    bake_anim=bool(arm), bake_anim_use_all_bones=True, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=True,
    bake_anim_force_startend_keying=True, bake_anim_step=1.0, bake_anim_simplify_factor=0.0,
    path_mode="RELATIVE", embed_textures=False, use_custom_props=False)
print("FBX", fbx, os.path.getsize(fbx))

# ---- 自检：空场景重新导入
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx)
ms = [o for o in bpy.context.scene.objects if o.type == "MESH"]
ar = [o for o in bpy.context.scene.objects if o.type == "ARMATURE"]
em = sorted(o.name for o in bpy.context.scene.objects if o.type == "EMPTY")
tris = sum(len(p.vertices) - 2 for o in ms for p in o.data.polygons)
quads = sum(1 for o in ms for p in o.data.polygons if len(p.vertices) == 4)
acts = sorted("%s[%d-%d]" % (a.name, a.frame_range[0], a.frame_range[1]) for a in bpy.data.actions)
bones = [b.name for b in ar[0].data.bones] if ar else []
vg = sorted(g.name for g in ms[0].vertex_groups) if ms else []
imgs = sorted("%s:%dx%d" % (i.name, i.size[0], i.size[1]) for i in bpy.data.images if i.size[0])
print("REIMPORT meshes=%d tris=%d quads=%d armatures=%d bones=%d %s" % (len(ms), tris, quads, len(ar), len(bones), bones))
print("REIMPORT vgroups=%s" % vg)
print("REIMPORT actions=%s" % acts)
print("REIMPORT empties=%s" % em)
print("REIMPORT images=%s" % imgs)
