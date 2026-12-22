# -*- coding: utf-8 -*-
"""永冬雪橇王座：Tripo glb → 对齐黑五黑金古王座规格 → 导出 Unity 用 FBX + TGA 贴图 → 现役王座 vs 新家具 多角度对照渲染。
blender -b --python process_3d.py -- --glb <tripo.glb> --ref_fbx <GoldenThrone.fbx> --ref_tex <P2_GoldenThrone_Diffuse_LOW.tga>
        --out <目录> [--face 0] [--max_tris 2600] [--height 1.0]
规格（实测 GoldenThrone.fbx）：网格 AncientThrone2026 2178 三角面 / 包围盒 0.66×0.61×1.00（导入后 m）/ 单张 1024² 漫反射 TGA /
无骨骼无动画；prefab 里模型节点再 ×1.5；占格 3×3；shader X3/Tavern/AddLight_Shadow_GPUinstance。
"""
import bpy, sys, os, math, argparse
from mathutils import Vector

a = argparse.ArgumentParser()
a.add_argument("--glb", required=True); a.add_argument("--ref_fbx", required=True); a.add_argument("--ref_tex", required=True)
a.add_argument("--out", required=True); a.add_argument("--face", type=float, default=0.0)
a.add_argument("--max_tris", type=int, default=2600); a.add_argument("--height", type=float, default=1.0)
A = a.parse_args(sys.argv[sys.argv.index("--") + 1:])
os.makedirs(A.out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)

def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx

# ---- 新模型 ----
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=A.glb)
new = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
for o in list(new):  # Tripo 附带 2m 的 Icosphere 等辅助体
    if "ico" in o.name.lower():
        bpy.data.objects.remove(o); new.remove(o)
bpy.ops.object.select_all(action="DESELECT")
for o in new: o.select_set(True)
bpy.context.view_layer.objects.active = new[0]
if len(new) > 1: bpy.ops.object.join()
m = bpy.context.view_layer.objects.active
bpy.ops.object.select_all(action="DESELECT"); m.select_set(True); bpy.context.view_layer.objects.active = m
bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")  # 去空父节点，保留世界变换
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
m.rotation_mode = "XYZ"; m.rotation_euler = (0, 0, math.radians(A.face))  # glTF 导入默认四元数，不切模式欧拉角不生效
bpy.ops.object.transform_apply(rotation=True)
mn, mx = bbox([m]); s = A.height / (mx.z - mn.z)
m.scale = (s, s, s); bpy.ops.object.transform_apply(scale=True)
mn, mx = bbox([m]); m.location = (-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z); bpy.ops.object.transform_apply(location=True)
t0 = tris(m)
if t0 > A.max_tris:
    d = m.modifiers.new("dec", "DECIMATE"); d.ratio = A.max_tris / t0; bpy.ops.object.modifier_apply(modifier="dec")
m.name = "FrostSleighThrone"; m.data.name = "FrostSleighThrone"
# 贴图：取 glb 内嵌底色图 → 1024 TGA
img = None
for mat in m.data.materials:
    if mat and mat.use_nodes:
        for n in mat.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image: img = n.image; break
    if img: break
tex_path = os.path.join(A.out, "Xmas_SleighThrone_Diffuse.tga")
if img:
    img.scale(1024, 1024); img.filepath_raw = tex_path; img.file_format = "TARGA"; img.save()
mn, mx = bbox([m])
info = {"tris_raw": t0, "tris": tris(m), "verts": len(m.data.vertices), "dims": [round(v, 3) for v in (mx - mn)], "materials": len(m.data.materials)}
print("NEWMODEL", info)
# 导出 FBX（Unity 轴向，单网格，不带贴图）
bpy.ops.object.select_all(action="DESELECT"); m.select_set(True)
bpy.ops.export_scene.fbx(filepath=os.path.join(A.out, "FrostSleighThrone.fbx"), use_selection=True, object_types={"MESH"},
                         apply_unit_scale=True, axis_forward="-Z", axis_up="Y", path_mode="STRIP", embed_textures=False, bake_anim=False)
with open(os.path.join(A.out, "model_info.txt"), "w", encoding="utf-8") as f: f.write(repr(info))

# ---- 现役王座（对照用）----
before = set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=A.ref_fbx)
ref = [o for o in bpy.data.objects if o not in before and o.type == "MESH" and "Shadow" not in o.name]
for o in [o for o in bpy.data.objects if o not in before and o.type == "MESH" and "Shadow" in o.name]: o.hide_render = True
rimg = bpy.data.images.load(A.ref_tex)  # 传 PIL 转好的 RGB PNG（现役 TGA Blender 读不了且 alpha 全 0）
for o in ref:
    mat = bpy.data.materials.new("refmat"); mat.use_nodes = True
    t = mat.node_tree.nodes.new("ShaderNodeTexImage"); t.image = rimg
    mat.node_tree.links.new(t.outputs["Color"], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    o.data.materials.clear(); o.data.materials.append(mat)
rmn, rmx = bbox(ref)
off = Vector((-(rmn.x + rmx.x) / 2, -(rmn.y + rmx.y) / 2, -rmn.z))
for o in ref: o.location += off
for o in ref: o.location.x -= 0.0
print("BBOX", [tuple(round(x,3) for x in v) for v in bbox([m])], m.location[:])
# ---- 渲染 ----
sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 700, 800; sc.render.film_transparent = True
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[1].default_value = 2.2
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 4.0; sun.rotation_euler = (math.radians(45), 0, math.radians(120)); sc.collection.objects.link(sun)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = 1.7
center = Vector((0, 0, 0.5))
# 现役王座正面朝 +X（渲染实测），新模型已转到同朝向；a=0 即正面
for name, yaw, pitch in [("front34", 35, 20), ("front", 0, 8), ("side", 90, 8), ("back34", 150, 20), ("home", 40, 42)]:
    r = 6.0; y = math.radians(yaw); p = math.radians(pitch)
    cam.location = center + Vector((r * math.cos(y) * math.cos(p), r * math.sin(y) * math.cos(p), r * math.sin(p)))
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    for tag, show in [("ref", ref), ("new", [m])]:
        for o in ref + [m]: o.hide_render = o not in show
        sc.render.filepath = os.path.join(A.out, f"cmp_{name}_{tag}.png"); bpy.ops.render.render(write_still=True)
print("DONE")
