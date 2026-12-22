"""ai3d_retarget_mixamo.py 把胯部位移按「源动作首帧 = 站立」算（hips = 目标静止胯高 + (源胯(t) - 源胯(首帧)) × 腿长比）。
坐下循环 / 睡觉 / 站起 / 躺下 / 起身这些首帧不是站姿的片段会整段悬空或陷地 ⇒ 本脚本按「源首帧胯高 - 源站立胯高」× 腿长比整段平移（只动竖直方向，
水平位置和第一款 kr 的 Unity 包保持同一规律），让 sit_down→sit→stand_up、lie_down→sleep→get_up 首末帧胯高对齐。
blender -b --python hips_height_fix.py -- <目标动作.glb> <源动作.glb> <out.glb> --src_stand_z 0.740"""
import bpy, sys, argparse
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser(); ap.add_argument('tgt'); ap.add_argument('src'); ap.add_argument('out')
ap.add_argument('--src_stand_z', type=float, default=0.740)
a = ap.parse_args(argv)
def load(p):
    before = set(bpy.context.scene.objects); bpy.ops.import_scene.gltf(filepath=p)
    new = [o for o in bpy.context.scene.objects if o not in before]
    return next(o for o in new if o.type == 'ARMATURE'), new
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
S, snew = load(a.src)
sact = S.animation_data.action; sf0 = int(sact.frame_range[0])
sc.frame_set(sf0)
sh = S.pose.bones['mixamorig:Hips']; s0z = (S.matrix_world @ sh.head).z
sleg = (S.data.bones['mixamorig:LeftUpLeg'].head_local - S.data.bones['mixamorig:LeftFoot'].head_local).length * S.matrix_world.to_scale().z
for o in snew: bpy.data.objects.remove(o)
for x in list(bpy.data.actions): bpy.data.actions.remove(x)
T, tnew = load(a.tgt)
for o in list(sc.objects):
    if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers) and o.parent is None: bpy.data.objects.remove(o)
tleg = (T.data.bones['mixamorig:LeftUpLeg'].head_local - T.data.bones['mixamorig:LeftFoot'].head_local).length * T.matrix_world.to_scale().z
R = tleg / sleg; dz = (s0z - a.src_stand_z) * R
act = T.animation_data.action; f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
hb = T.pose.bones['mixamorig:Hips']
mats = []
for fr in range(f0, f1 + 1):
    sc.frame_set(fr); mats.append((fr, (T.matrix_world @ hb.matrix).copy()))
for fr, mw in mats:
    sc.frame_set(fr); mw.translation.z += dz; hb.matrix = T.matrix_world.inverted() @ mw
    bpy.context.view_layer.update(); hb.keyframe_insert('location', frame=fr)
sc.frame_set(f0); z0 = (T.matrix_world @ hb.head).z; sc.frame_set(f1); z1 = (T.matrix_world @ hb.head).z
print(f'HIPSFIX src_f0_z={s0z:.3f} ratio={R:.4f} dz={dz:+.3f} -> hips z {z0:.3f} .. {z1:.3f}')
bpy.ops.export_scene.gltf(filepath=a.out, export_format='GLB', export_animations=True)
