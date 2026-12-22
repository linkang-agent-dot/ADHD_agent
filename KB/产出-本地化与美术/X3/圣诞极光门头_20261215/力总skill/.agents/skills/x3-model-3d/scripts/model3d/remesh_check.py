# 重拓扑结果检查：blender -b -P remesh_check.py -- <glb/fbx> <输出目录(绝对路径)> [nowire]
# 打印：游戏三角面（三角化后）、原始面（四边 / 三角 / 多边）、顶点、松散顶点、合并重合点后的非流形边（边界边 / 3 面以上共边）、
#       连通块数、网格数、包围盒、贴图（环境变量 MERGE 调合并距离，默认包围盒对角线 × 1e-5；NORENDER=1 只统计不渲染；
#       RES 调分辨率，默认 640；ONLY=q34_front,q34_wire 只渲指定几张）；
# 渲染：3/4 前（az315 俯 24°）、3/4 后（az135）、大地图俯 50°（az345），以及 az315 线框叠加（nowire 时跳过）。
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
src, out = argv[0], os.path.abspath(argv[1])
wire = "nowire" not in argv[2:]
os.makedirs(out, exist_ok=True)
HDRI = os.environ.get("SHIP3D_HDRI") or os.path.join(bpy.utils.system_resource("DATAFILES"), "studiolights", "world", "studio.exr")  # Blender 自带棚拍 HDRI，随安装位置解析

bpy.ops.wm.read_factory_settings(use_empty=True)
if src.lower().endswith(".fbx"):
    bpy.ops.import_scene.fbx(filepath=src)
else:
    bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]

tris = quads = ngons = ftri = verts = loose = nonman = border = multi = islands = 0
MERGE = float(os.environ.get("MERGE", "1e-5"))  # 合并距离（相对包围盒对角线）


def size_hint(me):
    xs = [v.co for v in me.vertices]
    a = Vector((min(c.x for c in xs), min(c.y for c in xs), min(c.z for c in xs)))
    b = Vector((max(c.x for c in xs), max(c.y for c in xs), max(c.z for c in xs)))
    return (b - a).length


def island_count(bm):
    seen, groups = set(), []
    for f in bm.faces:
        if f.index in seen:
            continue
        stack, g = [f], 0
        seen.add(f.index)
        while stack:
            cur = stack.pop()
            g += 1
            for e in cur.edges:
                for nf in e.link_faces:
                    if nf.index not in seen:
                        seen.add(nf.index)
                        stack.append(nf)
        groups.append(g)
    return groups
pts = []
for o in meshes:
    me = o.data
    verts += len(me.vertices)
    for p in me.polygons:
        n = len(p.vertices)
        if n == 3:
            ftri += 1
        elif n == 4:
            quads += 1
        else:
            ngons += 1
        tris += n - 2
    bm = bmesh.new()
    bm.from_mesh(me)
    loose += sum(1 for v in bm.verts if not v.link_edges)
    # glTF / FBX 导入会按 UV 缝拆顶点，缝线都会算成边界边；先合并重合顶点再数，才是真的破洞 / 非流形
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=MERGE * size_hint(me))
    bm.faces.index_update()  # 合并会重建涉及焊接顶点的面，新面编号无效；island_count 按 f.index 去重，不刷新会把连通块数算错
    nonman += sum(1 for e in bm.edges if not e.is_manifold)
    border += sum(1 for e in bm.edges if len(e.link_faces) == 1)
    multi += sum(1 for e in bm.edges if len(e.link_faces) > 2)
    islands += len(island_count(bm))
    bm.free()
    pts += [o.matrix_world @ v.co for v in me.vertices]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
size, center = hi - lo, (hi + lo) / 2
radius = size.length / 2
imgs = ",".join("%s:%dx%d" % (i.name, i.size[0], i.size[1]) for i in bpy.data.images if i.size[0] > 0)
print("CHECK game_tris=%d faces=%d quads=%d tris=%d ngons=%d verts=%d loose_verts=%d nonmanifold_edges=%d border_edges=%d multi_face_edges=%d islands=%d meshes=%d "
      "size_xyz=%.3f,%.3f,%.3f images=%s" % (tris, quads + ftri + ngons, quads, ftri, ngons, verts, loose, nonman, border, multi, islands, len(meshes),
                                             size.x, size.y, size.z, imgs))

if os.environ.get("NORENDER"):
    sys.exit(0)
scene = bpy.context.scene
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        scene.render.engine = eng
        break
    except TypeError:
        pass
scene.render.resolution_x = scene.render.resolution_y = int(os.environ.get("RES", "640"))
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
dist = radius / math.tan(cd.angle / 2) * 1.0


def shot(name, az, pitch, k=1.0):
    a, p = math.radians(az), math.radians(pitch)
    cam.location = center + Vector((math.cos(p) * math.sin(a), -math.cos(p) * math.cos(a), math.sin(p))) * dist * k
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(out, name + ".png")
    bpy.ops.render.render(write_still=True)


ONLY = os.environ.get("ONLY", "")  # 只渲某几张，逗号分隔，如 ONLY=q34_front
for nm, az, pt in (("q34_front", 315, 24), ("q34_back", 135, 24), ("map", 345, 50)):
    if not ONLY or nm in ONLY.split(","):
        shot(nm, az, pt)

if wire and (not ONLY or "q34_wire" in ONLY.split(",")):
    mat = bpy.data.materials.new("wire")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.1, 1.0, 0.4, 1)
    bsdf.inputs["Emission Color"].default_value = (0.1, 1.0, 0.4, 1)
    bsdf.inputs["Emission Strength"].default_value = 2.0
    for o in meshes:
        o.data.materials.append(mat)
        mod = o.modifiers.new("wf", "WIREFRAME")
        mod.thickness = radius * 0.0012
        mod.use_replace = False
        mod.material_offset = len(o.data.materials) - 1
    shot("q34_wire", 315, 24)
print("CHECK_DONE", out)
