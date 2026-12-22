# 被摸反应（程序法）：在待机动作上叠加「双手合到胸前 + 缩肩 + 歪头笑 + 身体左右开心晃两下」，首尾淡入淡出接回待机
# blender -b --python 本脚本 -- <idle.glb> <out.glb> [秒数=2.6] [风格=clasp|mouth]
import bpy, sys, math
from mathutils import Vector, Quaternion
a = sys.argv[sys.argv.index('--') + 1:]
src, out = a[0], a[1]
dur = float(a[2]) if len(a) > 2 else 2.6
style = a[3] if len(a) > 3 else 'clasp'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=src)
arm = next(o for o in sc.objects if o.type == 'ARMATURE')
act = arm.animation_data.action
f0 = int(act.frame_range[0]); fps = sc.render.fps or 24
N = int(round(dur * fps)); f1 = f0 + N
P = 'mixamorig:'; pb = arm.pose.bones; W = arm.matrix_world
sc.frame_set(f0); bpy.context.view_layer.update()
hd = lambda n: W @ pb[P + n].head
L = hd('LeftUpLeg') - hd('RightUpLeg'); L.z = 0; L.normalize()
U = Vector((0, 0, 1)); F = L.cross(U).normalized()
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def aim(bn, d, w):
    """把骨骼 bn 的世界方向转向 d，按权重 w 混合（在动作原姿势上叠加）"""
    b = pb[P + bn]; M = W @ b.matrix
    cur = (W @ b.tail - W @ b.head).normalized()
    q = cur.rotation_difference(d.normalized())
    q = Quaternion((1, 0, 0, 0)).slerp(q, w)
    R = q.to_matrix().to_4x4(); h = M.translation.copy()
    M2 = R @ M.to_3x3().to_4x4(); M2.translation = h
    b.matrix = W.inverted() @ M2; bpy.context.view_layer.update()
def rot(bn, axis, deg):
    if abs(deg) < 1e-4: return
    b = pb[P + bn]; M = W @ b.matrix; h = M.translation.copy()
    R = Quaternion(axis, math.radians(deg)).to_matrix().to_4x4()
    M2 = R @ M.to_3x3().to_4x4(); M2.translation = h
    b.matrix = W.inverted() @ M2; bpy.context.view_layer.update()
keys = {}
CHAIN = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand', 'RightShoulder', 'RightArm', 'RightForeArm', 'RightHand']
for i in range(N + 1):
    f = f0 + (i % max(1, int(act.frame_range[1]) - f0 + 1)); t = i / fps
    sc.frame_set(f); bpy.context.view_layer.update()
    w = sm(t / 0.45) * sm((dur - t) / 0.55)            # 淡入 0.45s，淡出 0.55s
    sway = math.sin(2 * math.pi * 2 * t / dur) * w      # 两下左右晃
    rot('Spine', F, 4 * sway); rot('Spine2', F, 2 * sway)
    rot('Spine2', L, 3 * w)                             # 胸口微微前含
    for s, sg in (('Left', 1), ('Right', -1)):
        rot(s + 'Shoulder', F, sg * 7 * w)              # 缩肩（往上耸）
        side = L * sg
        if style == 'mouth' and s == 'Right':           # 右手捂嘴：上臂贴身往前，前臂朝上指向嘴
            aim(s + 'Arm', -U * 0.9 + F * 0.28 + side * 0.04, w)
            aim(s + 'ForeArm', U * 0.95 + F * 0.12 - side * 0.3, w)
            aim(s + 'Hand', U * 0.85 + F * 0.15 - side * 0.35, w)
        else:                                           # 双手合在胸前（左手在捂嘴版里也是轻放胸前）
            aim(s + 'Arm', -U * 0.9 + F * 0.22 + side * (0.06 + 1.4 * w * (1 - w)), w)  # 过渡中途手臂往外绕一点，避免手从裙子里穿过
            aim(s + 'ForeArm', U * 0.62 + F * 0.22 - side * 0.75, w)
            aim(s + 'Hand', U * 0.5 + F * 0.08 - side * 0.85, w)
    rot('Neck', F, -6 * w); rot('Head', F, -6 * w)      # 歪头
    rot('Head', L, 6 * w * (0.6 + 0.4 * math.cos(2 * math.pi * 2 * t / dur)))  # 低头笑+点两下
    for b in pb:  # 全身逐帧烘焙（腿等保持原待机）
        keys.setdefault(b.name, []).append((f0 + i, b.matrix_basis.copy()))
# 清掉原动作，写入新的 N+1 帧
for fc in list(act.fcurves): act.fcurves.remove(fc)
sc.frame_start, sc.frame_end = f0, f0 + N
for bn, seq in keys.items():
    b = pb[bn]; b.rotation_mode = 'QUATERNION'
    for fr, mb in seq:
        loc, q, scl = mb.decompose()
        b.location = loc; b.rotation_quaternion = q
        b.keyframe_insert('rotation_quaternion', frame=fr); b.keyframe_insert('location', frame=fr)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_animations=True)
print('PET_PROC ok', style, N, fps)
