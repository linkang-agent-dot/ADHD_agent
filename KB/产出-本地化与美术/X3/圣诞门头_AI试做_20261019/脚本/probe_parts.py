"""列出门头各 mesh 的松散部件：三角面数、世界包围盒中心/尺寸、UV 包围盒（判断它在贴图哪块）。"""
import bpy, sys, os, bmesh
from mathutils import Vector
d = sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in sorted(os.listdir(d)):
    if f.lower().endswith('.fbx'): bpy.ops.import_scene.fbx(filepath=os.path.join(d, f))
for o in bpy.context.scene.objects:
    if o.type != 'MESH' or 'Column' in o.name or 'Wall' in o.name: continue
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    uv = bm.loops.layers.uv.active; seen = set(); parts = []
    for f0 in bm.faces:
        if f0.index in seen: continue
        stack = [f0]; grp = []; seen.add(f0.index)
        while stack:
            f = stack.pop(); grp.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen: seen.add(g.index); stack.append(g)
        vs = [o.matrix_world @ v.co for f in grp for v in f.verts]
        us = [l[uv].uv for f in grp for l in f.loops]
        lo = Vector([min(p[i] for p in vs) for i in range(3)]); hi = Vector([max(p[i] for p in vs) for i in range(3)])
        parts.append((len(grp), [round(x, 2) for x in (lo + hi) / 2], [round(x, 2) for x in hi - lo],
                      [round(min(u.x for u in us), 2), round(min(u.y for u in us), 2), round(max(u.x for u in us), 2), round(max(u.y for u in us), 2)]))
    parts.sort(key=lambda p: -p[0])
    print("OBJ", o.name, "mat", [s.material.name for s in o.material_slots if s.material], "parts", len(parts))
    for p in parts[:40]: print("  ", p)
