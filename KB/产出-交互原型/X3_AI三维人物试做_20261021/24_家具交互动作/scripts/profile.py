import bpy, sys, math
a = sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0]); sc = bpy.context.scene
A = next(o for o in sc.objects if o.type == 'ARMATURE'); M = A.matrix_world
mesh = next(o for o in sc.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers))
sc.frame_set(int(a[1]) if len(a) > 1 else 0)
P = lambda n: M @ next(b for b in A.pose.bones if b.name.split(':')[-1] == n).head
hip, neck = P('Hips'), P('Neck'); ax = neck - hip; ax.z = 0; ax.normalize()
dg = bpy.context.evaluated_depsgraph_get(); oe = mesh.evaluated_get(dg); me = oe.to_mesh()
bins = {}
for v in me.vertices:
    p = oe.matrix_world @ v.co; s = round((p - hip).dot(ax), 1); bins[s] = min(bins.get(s, 9), p.z)
print('PROF', a[0].split('/')[-1], ' '.join(f'{k:+.1f}:{bins[k]:.3f}' for k in sorted(bins)))
print('BONES', {n: round(P(n).z, 3) for n in ('Hips','Spine2','Neck','Head','LeftLeg','LeftFoot','RightFoot','LeftHand')})
