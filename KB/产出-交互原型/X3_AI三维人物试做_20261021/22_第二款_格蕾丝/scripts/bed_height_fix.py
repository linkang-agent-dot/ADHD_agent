"""躺姿床面对齐：按腿长比放大的胯部位移会让长腿角色躺得比第一款高（格蕾丝平躺最低点 0.672 vs kr 0.450），同一张床会悬空。
把胯部竖直方向整段（const）或渐入（ramp_in：首帧 0 → 末帧 shift，用于 lie_down）/ 渐出（ramp_out：首帧 shift → 末帧 0，用于 get_up）平移，
让平躺最低点 = 第一款的床面 0.45 m，三段首末帧仍然接得上。
blender -b --python bed_height_fix.py -- <in.glb> <out.glb> --shift -0.222 --mode const|ramp_in|ramp_out"""
import bpy, sys, argparse
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('--shift', type=float, required=True); ap.add_argument('--mode', default='const')
a = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a.src)
sc = bpy.context.scene
for o in list(sc.objects):
    if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers) and o.parent is None: bpy.data.objects.remove(o)
T = next(o for o in sc.objects if o.type == 'ARMATURE'); hb = T.pose.bones['mixamorig:Hips']
act = T.animation_data.action; f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
def w(fr):
    t = (fr - f0) / max(1, f1 - f0); s = t * t * (3 - 2 * t)
    return 1.0 if a.mode == 'const' else (s if a.mode == 'ramp_in' else 1 - s)
mats = []
for fr in range(f0, f1 + 1): sc.frame_set(fr); mats.append((fr, (T.matrix_world @ hb.matrix).copy()))
for fr, mw in mats:
    sc.frame_set(fr); mw.translation.z += a.shift * w(fr); hb.matrix = T.matrix_world.inverted() @ mw
    bpy.context.view_layer.update(); hb.keyframe_insert('location', frame=fr)
M = [o for o in sc.objects if o.type == 'MESH']
for fr in (f0, (f0 + f1) // 2, f1):
    sc.frame_set(fr); dg = bpy.context.evaluated_depsgraph_get(); zs = []
    for o in M:
        oe = o.evaluated_get(dg); me = oe.to_mesh(); zs += [(oe.matrix_world @ v.co).z for v in list(me.vertices)[::5]]; oe.to_mesh_clear()
    print(f'BEDFIX f{fr} hips z={(T.matrix_world @ hb.head).z:.3f} mesh z=[{min(zs):.3f},{max(zs):.3f}]')
bpy.ops.export_scene.gltf(filepath=a.dst, export_format='GLB', export_animations=True)
