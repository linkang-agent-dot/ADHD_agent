"""Tripo 低面模型的 UV 是几百个碎岛，缩到 512 后渗色、五官糊 ⇒ 重新展 UV（Smart UV，岛更少更大）+ 头部岛放大（脸/眼睛要更多像素）
→ 用 Cycles 把原贴图按旧 UV 烘到新 UV → 只留新 UV 另存 glb（骨骼、权重、动作不变）。底色贴图另存 png，给 flatten_texture.py 再平涂减色。
blender -b --python rebake_uv.py -- <in.glb> <out.glb> <out_color.png> <out_uv.json> [--size 2048] [--head_scale 2.0] [--angle 66]"""
import bpy, sys, math, json, argparse, bmesh
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('png'); ap.add_argument('uvjson')
ap.add_argument('--size', type=int, default=2048); ap.add_argument('--head_scale', type=float, default=2.0); ap.add_argument('--angle', type=float, default=66); ap.add_argument('--src_tex', default='')  # 先用 pad_texture.py 外扩过的原贴图，防烘到旧岛外黑底
a = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a.src)
sc = bpy.context.scene
for o in list(sc.objects):
    if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers) and o.parent is None: bpy.data.objects.remove(o)
ob = next(o for o in sc.objects if o.type == 'MESH'); me = ob.data
old = me.uv_layers.active; old.name = 'UV_old'
new = me.uv_layers.new(name='UVMap'); me.uv_layers.active = new
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.remove_doubles(threshold=1e-5)  # glTF 导入沿旧 UV 缝拆开了顶点，不合并的话新 UV 也只能是碎岛
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(a.angle), island_margin=0.0, area_weight=0.0, scale_to_bounds=False)
bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
# 头部（Head 权重 > 0.5 的面）岛放大
bpy.ops.object.mode_set(mode='OBJECT')
gi = ob.vertex_groups['mixamorig:Head'].index if 'mixamorig:Head' in ob.vertex_groups else None
head_faces = set()
if gi is not None:
    hv = {v.index for v in me.vertices if any(g.group == gi and g.weight > 0.5 for g in v.groups)}
    head_faces = {p.index for p in me.polygons if all(i in hv for i in p.vertices)}
bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv['UVMap']; bm.faces.ensure_lookup_table()
# 脸（头部朝前的面：五官 + 眼镜）改成从正面平面投影的一整块，五官不被切碎
from mathutils import Vector
arm = next(o for o in sc.objects if o.type == 'ARMATURE')
l = arm.matrix_world @ arm.data.bones['mixamorig:LeftUpLeg'].head_local; r = arm.matrix_world @ arm.data.bones['mixamorig:RightUpLeg'].head_local
fwd = Vector((0, 0, 1)).cross(r - l); fwd.z = 0; fwd.normalize(); side = Vector((0, 0, 1)).cross(fwd)
mw = ob.matrix_world; nm = mw.to_3x3().inverted().transposed()
def uvarea(f):
    u = [l[uvl].uv for l in f.loops]; return abs(sum(u[i].x * u[(i + 1) % len(u)].y - u[(i + 1) % len(u)].x * u[i].y for i in range(len(u)))) / 2
dens = sum(uvarea(f) for f in bm.faces) / max(1e-9, sum(f.calc_area() for f in bm.faces)); s = math.sqrt(dens)
face_front = [f for f in bm.faces if f.index in head_faces and (nm @ f.normal).normalized().dot(fwd) > 0.35]
for f in face_front:
    for lp in f.loops:
        p = mw @ lp.vert.co; lp[uvl].uv = (5.0 + p.dot(side) * s, p.z * s)  # 放远处，pack 时自成一岛
print('FACE front faces', len(face_front)); face_ids = {f.index for f in face_front}
# 按 UV 连通找岛，岛内多数面是头部 ⇒ 绕岛中心放大
from collections import defaultdict
parent = {}
def find(x):
    while parent.setdefault(x, x) != x: parent[x] = parent[parent[x]]; x = parent[x]
    return x
key = lambda l: (round(l[uvl].uv.x, 6), round(l[uvl].uv.y, 6), l.vert.index)
for f in bm.faces:
    ks = [key(l) for l in f.loops]
    for k in ks[1:]: parent[find(k)] = find(ks[0])
isl = defaultdict(list)
for f in bm.faces: isl[find(key(f.loops[0]))].append(f)
nh = 0
for fs in isl.values():
    if sum(f.index in head_faces for f in fs) * 2 < len(fs): continue
    ls = [l for f in fs for l in f.loops]; cx = sum(l[uvl].uv.x for l in ls) / len(ls); cy = sum(l[uvl].uv.y for l in ls) / len(ls)
    for l in ls: l[uvl].uv.x = cx + (l[uvl].uv.x - cx) * a.head_scale; l[uvl].uv.y = cy + (l[uvl].uv.y - cy) * a.head_scale
    nh += 1
bm.to_mesh(me); bm.free()
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True, scale=True, margin=4.0 / a.size * 2)
bpy.ops.object.mode_set(mode='OBJECT')
print('ISLANDS', len(isl), 'head islands scaled', nh)
# 烘焙：emission(旧贴图@旧UV) → 新图@新UV
mat = me.materials[0]; nt = mat.node_tree
bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
base = bs.inputs['Base Color'].links[0].from_node
if a.src_tex: base.image = bpy.data.images.load(a.src_tex)
uvn = nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'UV_old'; nt.links.new(uvn.outputs['UV'], base.inputs['Vector'])
em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(base.outputs['Color'], em.inputs['Color'])
out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); keep = out.inputs['Surface'].links[0].from_socket
nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
img = bpy.data.images.new('kr2_bake', a.size, a.size, alpha=False)
tgt = nt.nodes.new('ShaderNodeTexImage'); tgt.image = img; nt.nodes.active = tgt
sc.render.engine = 'CYCLES'; sc.cycles.samples = 4; sc.cycles.device = 'CPU'
sc.render.bake.margin = 8
for o in sc.objects: o.select_set(False)
ob.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.object.bake(type='EMIT')
img.filepath_raw = a.png; img.file_format = 'PNG'; img.save()
# 材质换成：新贴图 → Base Color（去掉法线/金属粗糙度），只留新 UV
nt.links.new(keep, out.inputs['Surface'])
for n in list(nt.nodes):
    if n.type in ('TEX_IMAGE', 'NORMAL_MAP', 'SEPARATE_COLOR', 'UVMAP', 'EMISSION') and n is not tgt: nt.nodes.remove(n)
nt.links.new(tgt.outputs['Color'], bs.inputs['Base Color'])
bs.inputs['Metallic'].default_value = 0; bs.inputs['Roughness'].default_value = 0.9
me.uv_layers.remove(me.uv_layers['UV_old'])
tris = []
uv = me.uv_layers.active.data; me.calc_loop_triangles()
for t in me.loop_triangles: tris.append([[uv[l].uv[0], uv[l].uv[1]] for l in t.loops])
ftris = [[[uv[l].uv[0], uv[l].uv[1]] for l in t.loops] for t in me.loop_triangles if t.polygon_index in face_ids]
json.dump({'tris': tris, 'face_tris': ftris}, open(a.uvjson, 'w')); print('FACE TRIS', len(ftris))
bpy.ops.export_scene.gltf(filepath=a.dst, export_format='GLB')
print('REBAKE DONE', a.dst, a.png)
