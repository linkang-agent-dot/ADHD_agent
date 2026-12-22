import bpy, sys, math
a = sys.argv[sys.argv.index('--')+1:]; p = a[0]; bed = float(a[1]); which = a[2]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=p); sc = bpy.context.scene
A = next(o for o in sc.objects if o.type == 'ARMATURE'); M = A.matrix_world
mesh = next(o for o in sc.objects if o.type == 'MESH')
act = A.animation_data.action; fr = int(round(act.frame_range[1] if which == 'last' else act.frame_range[0])); sc.frame_set(fr)
P = lambda n: M @ next(b for b in A.pose.bones if b.name.split(':')[-1] == n).head
hp, nk = P('Hips'), P('Neck'); ax = nk - hp; L = ax.length; ax.normalize(); lt = (P('RightUpLeg') - P('LeftUpLeg')).normalized()
dg = bpy.context.evaluated_depsgraph_get(); oe = mesh.evaluated_get(dg); me = oe.to_mesh(); zb = 9
for v in me.vertices:
    q = oe.matrix_world @ v.co; s = (q - hp).dot(ax)
    if 0.25 * L < s < 0.9 * L and abs((q - hp).dot(lt)) < 0.1: zb = min(zb, q.z)
oe.to_mesh_clear()
ang = lambda u, v: round(math.degrees(u.angle(v)), 1)
k = [ang(P(s + 'Leg') - P(s + 'UpLeg'), P(s + 'Foot') - P(s + 'Leg')) for s in ('Left', 'Right')]
h = [ang(-ax, P(s + 'Leg') - P(s + 'UpLeg')) for s in ('Left', 'Right')]
print('BG', p.replace(chr(92), '/').split('/')[-1], which, 'back_gap %.3f' % (zb - bed), 'knee', k, 'hip', h, 'axis_tilt_deg %.1f' % math.degrees(math.asin(ax.z)))
