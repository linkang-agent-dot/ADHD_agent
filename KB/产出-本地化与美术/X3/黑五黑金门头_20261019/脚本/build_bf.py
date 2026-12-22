"""黑五黑金门头：骨架(现役门头 FBX) + AI 重画贴图 + 删岛 + Blender 搭道具 → 渲染（+ 可选导出 FBX）。
用法: blender -b --python build_bf.py -- <config.json>
config: {
  "skeleton": 源 FBX 目录, "door_tex": 门贴图, "wall_tex": 墙柱贴图, "props_tex": 道具材质表(2x2),
  "out": 输出 png, "fbx": 可选导出路径, "yaw": 28, "res": 1024,
  "delete": [{"obj": 物体名包含, "cx": [lo,hi], "cy": [lo,hi], "cz": [lo,hi], "min_size": 0}],   # 按岛中心/尺寸删
  "props": [{"type": "gift_box|bag|coins|diamond|stanchion_rope|carpet|bow", "loc": [x,y,z], "size": [...], "rot": 0}]
}
道具材质表 2x2：左上=黑底金纹包装纸 WRAP，右上=金属 GOLD，左下=黑丝绒金细纹 BAG，右下=金色缎带 RIBBON。
"""
import bpy, bmesh, sys, os, json, math
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(__file__))
from render_door import setup_and_render

cfg = json.load(open(sys.argv[sys.argv.index('--') + 1], encoding='utf-8'))
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in sorted(os.listdir(cfg['skeleton'])):
    if f.lower().endswith('.fbx'):
        bpy.ops.import_scene.fbx(filepath=os.path.join(cfg['skeleton'], f))
skeleton = [o for o in bpy.context.scene.objects if o.type == 'MESH']


# ---------- 1) 按岛删 ----------
def islands(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); seen = set()
    for f0 in bm.faces:
        if f0.index in seen: continue
        st, grp = [f0], []; seen.add(f0.index)
        while st:
            f = st.pop(); grp.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen: seen.add(g.index); st.append(g)
        vs = [o.matrix_world @ v.co for f in grp for v in f.verts]
        lo = Vector([min(p[i] for p in vs) for i in range(3)]); hi = Vector([max(p[i] for p in vs) for i in range(3)])
        yield bm, grp, (lo + hi) / 2, hi - lo
for rule in cfg.get('delete', []):
    for o in skeleton:
        if rule['obj'] not in o.name: continue
        kill, bm_ref = [], None
        for bm, grp, c, sz in islands(o):
            bm_ref = bm
            ok = all(rule.get(k) is None or rule[k][0] <= c[i] <= rule[k][1] for i, k in enumerate(('cx', 'cy', 'cz')))
            if ok and max(sz) >= rule.get('min_size', 0): kill += grp
        if bm_ref and kill:
            bmesh.ops.delete(bm_ref, geom=list(set(kill)), context='FACES'); bm_ref.to_mesh(o.data)
            print('DEL', o.name, len(kill), 'faces by', rule)

# ---------- 2) 道具 ----------
QUAD = {'WRAP': (0, .5, .5, 1), 'GOLD': (.5, .5, 1, 1), 'BAG': (0, 0, .5, .5), 'RIBBON': (.5, 0, 1, .5)}
pm = bpy.data.materials.new('BF_Props'); pm.use_nodes = True
nt = pm.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(cfg['props_tex'])
nt.links.new(t.outputs['Color'], b.inputs['Base Color']); nt.links.new(t.outputs['Color'], b.inputs['Emission Color'])
b.inputs['Emission Strength'].default_value = float(os.environ.get('DOOR_EMIS', 1.0)); b.inputs['Roughness'].default_value = 0.45
gem = bpy.data.materials.new('BF_Gem'); gem.use_nodes = True; g = gem.node_tree.nodes['Principled BSDF']
g.inputs['Base Color'].default_value = (0.82, 0.9, 1.0, 1); g.inputs['Roughness'].default_value = 0.05  # 白钻：黑金底上才跳得出来
g.inputs['Emission Color'].default_value = (0.85, 0.92, 1.0, 1); g.inputs['Emission Strength'].default_value = 0.45
made = []

def uv_into(o, rect, inset=0.03):
    """盒投影，把每个面铺进材质表的某一格（留边防串色）。"""
    r = (rect[0] + inset, rect[1] + inset, rect[2] - inset, rect[3] - inset)
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.verify()
    vs = [v.co for v in bm.verts]
    lo = Vector([min(p[i] for p in vs) for i in range(3)]); ext = Vector([max(p[i] for p in vs) for i in range(3)]) - lo
    for f in bm.faces:
        ax = max(range(3), key=lambda i: abs(f.normal[i])); a, c = [i for i in range(3) if i != ax]
        if ax != 2: a, c = a, 2
        for l in f.loops:
            s = (l.vert.co[a] - lo[a]) / max(ext[a], 1e-6); u = (l.vert.co[c] - lo[c]) / max(ext[c], 1e-6)
            l[uv].uv = (r[0] + s * (r[2] - r[0]), r[1] + u * (r[3] - r[1]))
    bm.to_mesh(me); bm.free()

def finish(o, quad=None, bevel=0.0, smooth=True, mat=None):
    if bevel:
        md = o.modifiers.new('bv', 'BEVEL'); md.width = bevel; md.segments = 1
        bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='bv')
    o.data.materials.append(mat or pm)
    if quad: uv_into(o, QUAD[quad])
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    o.name = 'BF_' + o.name; made.append(o); return o

def cube(loc, size, quad, bevel=0.03):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2); bpy.ops.object.transform_apply(scale=True)
    return finish(o, quad, bevel)

def bow(loc, r=0.22, quad='RIBBON'):
    for ang in (30, 150):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=r * 0.28, major_segments=14, minor_segments=6, location=(0, 0, 0)); o = bpy.context.object
        o.scale = (1, 0.5, 0.8); bpy.ops.object.transform_apply(scale=True)
        o.rotation_euler = Euler((math.radians(90), 0, math.radians(ang)))
        o.location = Vector(loc) + Vector((math.cos(math.radians(ang)) * r * 0.9, math.sin(math.radians(ang)) * r * 0.9, r * 0.35))
        bpy.ops.object.transform_apply(location=True, rotation=True); finish(o, quad)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r * 0.35, segments=10, ring_count=6, location=Vector(loc) + Vector((0, 0, r * 0.3))); finish(bpy.context.object, 'GOLD')

def gift_box(loc, size, rot=0):
    w, d, h = size; x, y, z = loc
    grp0 = len(made)
    cube((x, y, z + h / 2), (w, d, h), 'WRAP', 0.03)
    cube((x, y, z + h - 0.04), (w + 0.06, d + 0.06, 0.12), 'WRAP', 0.02)
    cube((x, y, z + h / 2 + 0.01), (w * 0.16, d + 0.08, h + 0.08), 'RIBBON', 0.01)
    cube((x, y, z + h / 2 + 0.01), (w + 0.08, d * 0.16, h + 0.08), 'RIBBON', 0.01)
    bow((x, y, z + h + 0.02), r=min(w, d) * 0.28)
    rotate(made[grp0:], loc, rot)

def bag(loc, size, rot=0):
    w, d, h = size; x, y, z = loc
    grp0 = len(made)
    cube((x, y, z + h / 2), (w, d, h), 'BAG', 0.015)
    cube((x, y, z + h - 0.03), (w + 0.01, d + 0.01, 0.06), 'GOLD', 0.005)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=w * 0.22, minor_radius=0.018, major_segments=12, minor_segments=4, location=(x, y + sx * d * 0.3, z + h)); o = bpy.context.object
        o.rotation_euler = Euler((math.radians(90), 0, 0)); finish(o, 'GOLD')
    rotate(made[grp0:], loc, rot)

def coins(loc, n=6, r=0.16):
    x, y, z = loc
    for i in range(n):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=0.045, vertices=14,
                                            location=(x + 0.012 * math.sin(i * 2.1), y + 0.012 * math.cos(i * 1.7), z + 0.0225 + i * 0.046))
        finish(bpy.context.object, 'GOLD', 0.008)

def diamond(loc, r=0.25):
    x, y, z = loc
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=r, radius2=0, depth=r * 1.2, location=(x, y, z + r * 0.6), rotation=(math.pi, 0, 0))
    finish(bpy.context.object, None, smooth=False, mat=gem)
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=r, radius2=r * 0.6, depth=r * 0.4, location=(x, y, z + r * 1.4))
    finish(bpy.context.object, None, smooth=False, mat=gem)
    bpy.ops.mesh.primitive_torus_add(major_radius=r * 1.0, minor_radius=r * 0.06, location=(x, y, z + r * 1.2))
    finish(bpy.context.object, 'GOLD')

def stanchion_rope(loc, size, rot=0):
    """两根金柱 + 黑丝绒绳。size=[间距, 高]"""
    span, h = size; x, y, z = loc; grp0 = len(made); pts = []
    for sx in (-span / 2, span / 2):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.18, depth=0.05, vertices=12, location=(x + sx, y, z + 0.025)); finish(bpy.context.object, 'GOLD', 0.01)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=h, vertices=8, location=(x + sx, y, z + h / 2)); finish(bpy.context.object, 'GOLD')
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, segments=8, ring_count=5, location=(x + sx, y, z + h)); finish(bpy.context.object, 'GOLD')
        pts.append(Vector((x + sx, y, z + h * 0.85)))
    cu = bpy.data.curves.new('rope', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.04; cu.bevel_resolution = 1; cu.resolution_u = 6
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
    mid = (pts[0] + pts[1]) / 2 - Vector((0, 0, h * 0.3))
    for bp, p in zip(sp.bezier_points, (pts[0], mid, pts[1])):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new('rope', cu); bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.convert(target='MESH')
    o = bpy.context.object; finish(o, 'BAG')
    rotate(made[grp0:], loc, rot)

def carpet(loc, size):
    """黑丝绒地毯：中间黑底金菱格（WRAP），两侧 + 两端金色包边（GOLD），边比毯面略高一点。"""
    w, d = size; x, y, z = loc; t = 0.07
    cube((x, y, z + 0.02), (w - 2 * t, d - 2 * t, 0.04), 'WRAP', 0.008)
    for sx in (-1, 1):
        cube((x + sx * (w / 2 - t / 2), y, z + 0.03), (t, d, 0.06), 'GOLD', 0.01)
    for sy in (-1, 1):
        cube((x, y + sy * (d / 2 - t / 2), z + 0.03), (w, t, 0.06), 'GOLD', 0.01)

def rotate(objs, pivot, deg):
    if not deg: return
    for o in objs:
        o.location = Vector(pivot) + Euler((0, 0, math.radians(deg))) @ (o.location - Vector(pivot))
        o.rotation_euler.z += math.radians(deg)

for p in cfg.get('props', []):
    t = p['type']; loc = p['loc']; size = p.get('size'); rot = p.get('rot', 0)
    if t == 'gift_box': gift_box(loc, size, rot)
    elif t == 'bag': bag(loc, size, rot)
    elif t == 'coins': coins(loc, p.get('n', 6), p.get('r', 0.16))
    elif t == 'diamond': diamond(loc, p.get('r', 0.25))
    elif t == 'stanchion_rope': stanchion_rope(loc, size, rot)
    elif t == 'carpet': carpet(loc, size)
    elif t == 'bow': bow(loc, p.get('r', 0.3))
print('PROPS', len(made))

if cfg.get('fbx') and not os.environ.get('BF_SKIP_RENDER'):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.fbx(filepath=cfg['fbx'], use_selection=True)
if not os.environ.get('BF_SKIP_RENDER'):
    setup_and_render(cfg['door_tex'], cfg['wall_tex'], cfg['out'], cfg.get('yaw', 28), cfg.get('res', 1024), keep_names=('BF_',))
if cfg.get('blend') and not os.environ.get('BF_SKIP_RENDER'):  # 另存 .blend，给人在 Blender 里转着看
    for a in bpy.data.screens:
        for ar in a.areas:
            if ar.type == 'VIEW_3D':
                for sp in ar.spaces:
                    if sp.type == 'VIEW_3D': sp.shading.type = 'MATERIAL'
    bpy.ops.wm.save_as_mainfile(filepath=cfg['blend'])
