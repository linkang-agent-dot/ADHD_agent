"""Mixamo 骨架动作 → 另一个 Mixamo 骨架模型（静止姿势不同也行）的世界空间重定向：躯干按世界旋转差、手臂按骨骼方向对齐。用于把「A-pose 模型上修好的动作」搬到别的输入姿势出的模型。blender -b --python ai3d_retarget_mixamo.py -- <target.glb> <source_anim.glb> <out.glb> [out.fbx]"""
# Retarget GRFal generate_motion (SMPL-H skeleton FBX) onto a Mixamo-rigged model (Tripo P2 glb).
# usage: blender -b --python retarget_smpl.py -- <target.glb> <motion.fbx> <out.glb> [out.fbx]
# torso chain: world-delta (rest poses both upright); limbs: bone-direction alignment (rest A/T pose differences don't matter)
import bpy, sys
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]
tgt_path, mot_path, out_glb = a[0], a[1], a[2]
out_fbx = a[3] if len(a) > 3 and not a[3].startswith('--') else None
HAND_FOLLOW = float(next((x.split('=')[1] for x in a if x.startswith('--hand_follow=')), '1.0'))  # 1 = copy source wrist bend; 0 = hand straight along forearm
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=tgt_path)
T = next(o for o in sc.objects if o.type == 'ARMATURE')
tgt_objs = set(sc.objects)
for o in list(sc.objects):
    if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers) and o.parent is None:
        bpy.data.objects.remove(o)  # stray icosphere
bpy.ops.import_scene.gltf(filepath=mot_path)
S = next(o for o in sc.objects if o.type == 'ARMATURE' and o is not T)
for o in list(sc.objects):
    if o.type == 'MESH' and o.parent == S or (o.type == 'MESH' and o not in tgt_objs):
        bpy.data.objects.remove(o)
act = S.animation_data.action
f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
P = 'mixamorig:'
MAP = [(P + n, n, 'delta') for n in ('Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head')]
for m in ('Left', 'Right'):
    MAP += [(P + m + 'Shoulder', m + 'Shoulder', 'dir'), (P + m + 'Arm', m + 'Arm', 'dir'), (P + m + 'ForeArm', m + 'ForeArm', 'dir'),
            (P + m + 'Hand', m + 'Hand', 'dir'), (P + m + 'UpLeg', m + 'UpLeg', 'delta'), (P + m + 'Leg', m + 'Leg', 'delta'),
            (P + m + 'Foot', m + 'Foot', 'delta'), (P + m + 'ToeBase', m + 'ToeBase', 'delta')]
# order by target hierarchy depth
def depth(b):
    d = 0
    while b.parent: b = b.parent; d += 1
    return d
MAP = [x for x in MAP if x[0] in S.pose.bones and P + x[1] in T.pose.bones]
MAP.sort(key=lambda x: depth(T.data.bones[P + x[1]]))

# source rest (world) and target rest (world)
def rest_world(arm, bname):
    return arm.matrix_world @ arm.data.bones[bname].matrix_local
# facing alignment source->target (yaw only) using hip lines
def hipline(arm, l, r):
    v = (arm.matrix_world @ arm.data.bones[r].head_local) - (arm.matrix_world @ arm.data.bones[l].head_local)
    v.z = 0; return v.normalized()
hs = hipline(S, P + 'LeftUpLeg', P + 'RightUpLeg'); ht = hipline(T, P + 'LeftUpLeg', P + 'RightUpLeg')
ALIGN = hs.rotation_difference(ht).to_matrix().to_4x4()
leg_s = (S.data.bones[P + 'LeftUpLeg'].head_local - S.data.bones[P + 'LeftFoot'].head_local).length * S.matrix_world.to_scale().z
leg_t = (T.data.bones[P + 'LeftUpLeg'].head_local - T.data.bones[P + 'LeftFoot'].head_local).length * T.matrix_world.to_scale().z
RATIO = leg_t / leg_s
print('ALIGN ok, leg ratio', RATIO, 'frames', f0, f1)

sc.frame_set(f0)
S_rest = {s: rest_world(S, s) for s, _, _ in MAP}
T_rest = {t: rest_world(T, P + t) for _, t, _ in MAP}
pelvis0 = (S.matrix_world @ S.pose.bones[P + 'Hips'].head).copy()
hips_rest_t = T.matrix_world @ T.data.bones[P + 'Hips'].head_local

T.animation_data_create()
newact = bpy.data.actions.new('motion'); T.animation_data.action = newact
Tinv = T.matrix_world.inverted()
for fr in range(f0, f1 + 1):
    sc.frame_set(fr)
    for s, t, mode in MAP:
        spb = S.pose.bones[s]; tpb = T.pose.bones[P + t]
        sw = S.matrix_world @ spb.matrix
        rest_t = T_rest[t]
        if mode == 'delta':
            delta = ALIGN @ (sw.to_3x3() @ S_rest[s].to_3x3().inverted()).to_4x4() @ ALIGN.inverted()
            rw = (delta.to_3x3() @ rest_t.to_3x3()).to_4x4()
        else:
            sdir = (S.matrix_world @ spb.tail) - (S.matrix_world @ spb.head)
            sdir = (ALIGN.to_3x3() @ sdir).normalized()
            # parent-carried rest direction: rest bone dir rotated by parent's current delta
            cur_parent = T.matrix_world @ tpb.parent.matrix if tpb.parent else Matrix()
            par_rest = rest_world(T, tpb.parent.name) if tpb.parent else Matrix()
            carried = (cur_parent.to_3x3() @ par_rest.to_3x3().inverted() @ rest_t.to_3x3())
            tdir = (carried @ Vector((0, 1, 0))).normalized()
            if t.endswith('Hand') and HAND_FOLLOW < 1.0:
                # wrist: blend source hand direction toward the (already posed) forearm direction -> no hooked / 拎裙子 wrists
                fdir = ((T.matrix_world @ tpb.parent.tail) - (T.matrix_world @ tpb.parent.head)).normalized()
                sdir = fdir.lerp(sdir, HAND_FOLLOW).normalized()
            q = tdir.rotation_difference(sdir)
            rw = (q.to_matrix() @ carried).to_4x4()
        rw.translation = (T.matrix_world @ tpb.matrix).translation
        if t == 'Hips':
            off = (S.matrix_world @ spb.head) - pelvis0
            off = ALIGN.to_3x3() @ off
            rw.translation = hips_rest_t + off * RATIO
        tpb.matrix = Tinv @ rw
        bpy.context.view_layer.update()
        tpb.keyframe_insert('rotation_quaternion', frame=fr)
        if t == 'Hips': tpb.keyframe_insert('location', frame=fr)
sc.frame_start, sc.frame_end = f0, f1
bpy.data.objects.remove(S)
for x in list(bpy.data.actions):
    if x is not newact: bpy.data.actions.remove(x)
bpy.ops.export_scene.gltf(filepath=out_glb, export_format='GLB', export_animations=True)
if out_fbx:
    bpy.ops.export_scene.fbx(filepath=out_fbx, add_leaf_bones=False, bake_anim=True, path_mode='COPY', embed_textures=True)
print('RETARGET DONE', out_glb)
