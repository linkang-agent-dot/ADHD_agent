"""量场景挂点要用的高度：胯高（首/中/末帧）、全网格最低/最高点、臀部（主权重=Hips/UpLeg 的顶点）最低点≈座面、脚底最低点。
blender -b --python measure_heights.py -- <anim.glb> [--frame mid|first|last|N]"""
import bpy, sys, argparse
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('--frame', default='mid')
a = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a.src)
sc = bpy.context.scene
for o in list(sc.objects):
    if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers) and o.parent is None: bpy.data.objects.remove(o)
A = next(o for o in sc.objects if o.type == 'ARMATURE'); M = [o for o in sc.objects if o.type == 'MESH']
P = 'mixamorig:' if 'mixamorig:Hips' in A.data.bones else 'mixamorig'
act = A.animation_data.action; f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
fr = {'mid': (f0 + f1) // 2, 'first': f0, 'last': f1}.get(a.frame) or int(a.frame)
def dom(o, v):
    g = max(v.groups, key=lambda g: g.weight, default=None); return o.vertex_groups[g.group].name if g else ''
out = []
for f in (f0, fr, f1):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); zs = []; butt = []; feet = []
    for o in M:
        oe = o.evaluated_get(dg); me = oe.to_mesh()
        for v, ve in zip(o.data.vertices, me.vertices):
            z = (oe.matrix_world @ ve.co).z; zs.append(z); n = dom(o, v)
            if n in (P + 'Hips', P + 'LeftUpLeg', P + 'RightUpLeg'): butt.append(z)
            if 'Foot' in n or 'Toe' in n: feet.append(z)
        oe.to_mesh_clear()
    hz = (A.matrix_world @ A.pose.bones[P + 'Hips'].head).z
    out.append(f'f{f}: hips={hz:.3f} mesh=[{min(zs):.3f},{max(zs):.3f}] butt_min={min(butt):.3f} feet_min={min(feet):.3f}')
print('HEIGHTS', a.src.split('/')[-1].split('\\')[-1], ' | '.join(out))
