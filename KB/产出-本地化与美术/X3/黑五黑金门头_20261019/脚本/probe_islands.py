"""列某个物体的松散岛：面数、中心、尺寸。用法: blender -b --python probe_islands.py -- <fbx目录> <物体名包含> [最小z]"""
import bpy, bmesh, sys, os
from mathutils import Vector
a = sys.argv[sys.argv.index('--')+1:]; d, key = a[0], a[1]; zmin = float(a[2]) if len(a) > 2 else -99
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in sorted(os.listdir(d)):
    if f.lower().endswith('.fbx'): bpy.ops.import_scene.fbx(filepath=os.path.join(d, f))
for o in bpy.context.scene.objects:
    if o.type != 'MESH' or key not in o.name: continue
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); seen = set(); out = []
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
        c = (lo + hi) / 2
        if c.z >= zmin: out.append((len(grp), [round(x, 2) for x in c], [round(x, 2) for x in hi - lo]))
    out.sort(key=lambda x: -x[0]); print('OBJ', o.name, len(out))
    for r in out[:45]: print('  ', r)
