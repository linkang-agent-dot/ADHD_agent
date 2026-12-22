"""找出裙子「内侧 / 底面」的面（静止姿势下：高度在腰线和裙摆之间、主权重是 Hips/UpLeg、法线朝下或朝里），导出它们的 UV 三角形。
坐下时裙子前片会跟大腿抬起来，Tripo 把裙子内侧烤成白色 ⇒ 俯视像裙底走光，用 paint_uv_region.py 涂成裙子深色。
blender -b --python dump_skirt_underside.py -- <model.glb> <out.json> [--zmin 0.40] [--zmax 0.80]"""
import bpy, sys, json, argparse
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('--zmin', type=float, default=0.40); ap.add_argument('--zmax', type=float, default=0.80)
a = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a.src)
sc = bpy.context.scene
ob = next(o for o in sc.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)); me = ob.data; mw = ob.matrix_world
nm = mw.to_3x3().inverted().transposed()
names = {g.index: g.name for g in ob.vertex_groups}
def dom(v):
    g = max(v.groups, key=lambda g: g.weight, default=None); return names.get(g.group, '') if g else ''
uv = me.uv_layers.active.data; me.calc_loop_triangles(); out = []; n = 0
for p in me.polygons:
    c = mw @ p.center
    if not (a.zmin < c.z < a.zmax): continue
    if not all(dom(me.vertices[i]) in ('mixamorig:Hips', 'mixamorig:LeftUpLeg', 'mixamorig:RightUpLeg') for i in p.vertices): continue
    nw = (nm @ p.normal).normalized(); radial = Vector((c.x, c.y, 0)).normalized() if Vector((c.x, c.y)).length > 1e-4 else Vector((1, 0, 0))
    if nw.z < -0.35 or nw.dot(radial) < -0.3:   # 朝下（裙底）或朝里（裙子内壁）
        n += 1
        for t in me.loop_triangles:
            if t.polygon_index == p.index: out.append([[uv[l].uv[0], uv[l].uv[1]] for l in t.loops])
json.dump(out, open(a.dst, 'w')); print('UNDERSIDE faces', n, 'tris', len(out))
