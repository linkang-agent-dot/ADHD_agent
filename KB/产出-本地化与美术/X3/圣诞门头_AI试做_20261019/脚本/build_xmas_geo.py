"""圣诞门头几何改造：删掉大南瓜(含雕刻脸)+碗沿，原位搭礼物盒(盒身+十字丝带+蝴蝶结)，导出 FBX 并渲染。
用法: blender -b --python build_xmas_geo.py -- <源fbx目录> <门贴图> <墙柱贴图> <输出目录> [yaw=28]
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Euler
a = sys.argv[sys.argv.index('--') + 1:]
fbxdir, tex_door, tex_wall, outdir = a[:4]; yaw = float(a[4]) if len(a) > 4 else 28
sys.path.insert(0, os.path.dirname(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in sorted(os.listdir(fbxdir)):
    if f.lower().endswith('.fbx'): bpy.ops.import_scene.fbx(filepath=os.path.join(fbxdir, f))

# 1) 删南瓜主体：Pumpkin 网格里 world 中心在 x≈0、z 2.2~3.7、宽>1.2 的岛（大南瓜 + 碗沿 + 碗内底）
pk = bpy.data.objects['Furniture_Door_Skin13_Pumpkin']
bm = bmesh.new(); bm.from_mesh(pk.data); bm.faces.ensure_lookup_table()
seen, kill = set(), []
for f0 in bm.faces:
    if f0.index in seen: continue
    st, grp = [f0], []; seen.add(f0.index)
    while st:
        f = st.pop(); grp.append(f)
        for e in f.edges:
            for g in e.link_faces:
                if g.index not in seen: seen.add(g.index); st.append(g)
    vs = [pk.matrix_world @ v.co for f in grp for v in f.verts]
    lo = Vector([min(p[i] for p in vs) for i in range(3)]); hi = Vector([max(p[i] for p in vs) for i in range(3)])
    c, sz = (lo + hi) / 2, hi - lo
    if abs(c.x) < 0.2 and abs(c.y) < 0.2 and 2.2 < c.z < 3.75 and sz.x > 1.2:
        kill += grp; print('KILL island', len(grp), [round(x, 2) for x in c], [round(x, 2) for x in sz])
bmesh.ops.delete(bm, geom=list(set(kill)), context='FACES'); bm.to_mesh(pk.data); bm.free()

# 2) 礼物盒（新材质；正式进游戏时再烘焙进图集）
def mat(name, col, emis=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 0.55
    b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emis
    return m
red, gold = mat('Xmas_Wrap', (0.55, 0.02, 0.03)), mat('Xmas_Ribbon', (0.95, 0.62, 0.12))
def add(o, m, bevel=0.06):
    o.data.materials.append(m)
    if bevel:
        md = o.modifiers.new('bv', 'BEVEL'); md.width = bevel; md.segments = 3
    bpy.ops.object.shade_smooth()
    return o
Z0, Z1, HW = 2.2, 3.6, 1.05                       # 盒底/盒顶/半宽，盖住原南瓜体积
bpy.ops.mesh.primitive_cube_add(location=(0, 0, (Z0 + Z1) / 2)); box = bpy.context.object
box.scale = (HW, HW, (Z1 - Z0) / 2); bpy.ops.object.transform_apply(scale=True); add(box, red, 0.08)
bpy.ops.mesh.primitive_cube_add(location=(0, 0, Z1 - 0.06)); lid = bpy.context.object
lid.scale = (HW + 0.08, HW + 0.08, 0.14); bpy.ops.object.transform_apply(scale=True); add(lid, red, 0.06)
for sx, sy in ((0.16, HW + 0.1), (HW + 0.1, 0.16)):        # 十字丝带
    bpy.ops.mesh.primitive_cube_add(location=(0, 0, (Z0 + Z1) / 2 + 0.02)); r = bpy.context.object
    r.scale = (sx, sy, (Z1 - Z0) / 2 + 0.1); bpy.ops.object.transform_apply(scale=True); add(r, gold, 0.03); r.name = 'Xmas_Ribbon'
for ang in (35, -35, 145, -145):                            # 蝴蝶结 4 个环，放在盒盖一角，避开顶上糖果堆
    bpy.ops.mesh.primitive_torus_add(major_radius=0.32, minor_radius=0.08, location=(0, 0, 0)); t = bpy.context.object
    t.scale = (1, 0.45, 1); t.rotation_euler = Euler((math.radians(90), 0, math.radians(ang)))
    t.location = Vector((math.cos(math.radians(ang)) * 0.3, math.sin(math.radians(ang)) * 0.3, Z1 + 0.2)) + Vector((0.55, -0.55, 0))
    add(t, gold, 0); t.name = 'Xmas_Bow'
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(0.55, -0.55, Z1 + 0.18)); k = bpy.context.object; add(k, gold, 0); k.name = 'Xmas_BowKnot'

# 2b) 盒身/盒盖 UV 落进门贴图里删南瓜后空出来的手绘区（侧面=红金花纹板，顶/盖=雪花带）——和正式做法一致：仍是一张图集
PANEL = (0.02, 1 - 996 / 1024, 0.37, 1 - 816 / 1024)   # u0,v0,u1,v1
BAND = (0.0, 1 - 788 / 1024, 0.43, 1 - 684 / 1024)
def atlas_uv(o, side_rect, top_rect):
    me = o.data; bm = bmesh.new(); bm.from_mesh(me)
    uv = bm.loops.layers.uv.verify()
    vs = [v.co for v in bm.verts]
    lo = Vector([min(p[i] for p in vs) for i in range(3)]); hi = Vector([max(p[i] for p in vs) for i in range(3)]); ext = hi - lo
    for f in bm.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        a, b = [i for i in range(3) if i != ax]
        if ax != 2: a, b = (a, 2)          # 侧面：水平轴 + 竖直轴
        r = top_rect if ax == 2 else side_rect
        for l in f.loops:
            s = (l.vert.co[a] - lo[a]) / max(ext[a], 1e-6); t = (l.vert.co[b] - lo[b]) / max(ext[b], 1e-6)
            l[uv].uv = (r[0] + s * (r[2] - r[0]), r[1] + t * (r[3] - r[1]))
    bm.to_mesh(me); bm.free()
for o in (box, lid):
    for md in list(o.modifiers): bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=md.name)
    o.data.materials.clear()
atlas_uv(box, PANEL, BAND); atlas_uv(lid, BAND, BAND)
box.name = 'Furniture_Door_Xmas_GiftBox'; lid.name = 'Furniture_Door_Xmas_GiftLid'

# 3) 贴图材质 + 导出 FBX（三件套原名 + 新增礼物盒节点）
from render_door import setup_and_render
os.makedirs(outdir, exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.fbx(filepath=os.path.join(outdir, 'Furniture_Door_Xmas_pilot.fbx'), use_selection=True, apply_scale_options='FBX_SCALE_UNITS')
setup_and_render(tex_door, tex_wall, os.path.join(outdir, 'render_y%d.png' % yaw), yaw, 1024, keep_names=('Xmas_',))
