"""把 glb 里蒙皮网格的 UV 三角形导出成 json（给 flatten_texture.py 做岛屿遮罩用）。
blender -b --python dump_uv.py -- <in.glb> <out.json>"""
import bpy, sys, json
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0])
tris = []
for o in bpy.context.scene.objects:
    if o.type != 'MESH' or not any(m.type == 'ARMATURE' for m in o.modifiers): continue
    me = o.data; uv = me.uv_layers.active.data; me.calc_loop_triangles()
    for t in me.loop_triangles: tris.append([[uv[l].uv[0], uv[l].uv[1]] for l in t.loops])
json.dump(tris, open(a[1], 'w')); print('UVTRIS', len(tris))
