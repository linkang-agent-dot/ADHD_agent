# 查长边 / 细长三角：blender -b -P edge_probe.py -- <glb>（线框图里出现长斜线时，用它判断是真长边还是线框修改器在退化点上的假象）
import sys
import bpy
from mathutils import Vector
src = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
o = [x for x in bpy.context.scene.objects if x.type == "MESH"][0]
me = o.data
vs = [o.matrix_world @ v.co for v in me.vertices]
lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
diag = (hi - lo).length
el = sorted(((vs[e.vertices[0]] - vs[e.vertices[1]]).length / diag for e in me.edges), reverse=True)
sliver = 0
for p in me.polygons:
    a, b, c = (vs[i] for i in p.vertices[:3])
    lmax = max((a - b).length, (b - c).length, (c - a).length)
    if lmax / diag > 0.05 and p.area / (lmax * lmax) < 0.01:
        sliver += 1
print("PROBE top_edges(rel diag)=%s slivers(long>5%%diag & area/len^2<0.01)=%d" % ([round(x, 3) for x in el[:5]], sliver))
