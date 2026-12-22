"""验收用：逐帧量骨骼世界坐标，输出 JSON。只读输入 glb。
blender -b --python analyze_motion.py -- <in.glb> <out.json> [--mesh 1]
坐标系：按首帧把模型缩放到身高 1.54 m；X=角色右(+)/左, Y=角色前方, Z=上。
"""
import bpy, sys, json, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
src, out = a[0], a[1]
do_mesh = '--mesh' in a
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene
A = next(o for o in sc.objects if o.type == 'ARMATURE')
meshes = [o for o in sc.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)]
act = A.animation_data.action if A.animation_data else None
if act is None and bpy.data.actions:
    act = max(bpy.data.actions, key=lambda x: x.frame_range[1] - x.frame_range[0])
    A.animation_data_create(); A.animation_data.action = act
f0, f1 = int(math.floor(act.frame_range[0])), int(math.ceil(act.frame_range[1]))
P = 'mixamorig:' if 'mixamorig:Hips' in A.pose.bones else ''
if 'Hip' in A.pose.bones and 'Hips' not in A.pose.bones:  # Tripo native skeleton -> rename in place
    M = {'Hip': 'Hips', 'Spine02': 'Spine2', 'Waist': 'Spine', 'NeckTwist01': 'Neck', 'Head': 'Head'}
    for s_, S_ in (('L_', 'Left'), ('R_', 'Right')):
        M.update({s_ + 'Clavicle': S_ + 'Shoulder', s_ + 'Upperarm': S_ + 'Arm', s_ + 'Forearm': S_ + 'ForeArm', s_ + 'Hand': S_ + 'Hand',
                  s_ + 'Thigh': S_ + 'UpLeg', s_ + 'Calf': S_ + 'Leg', s_ + 'Foot': S_ + 'Foot', s_ + 'ToeBase': S_ + 'ToeBase'})
    for k, v in M.items():
        if k in A.data.bones and k != v: A.data.bones[k].name = v
names = ['Hips', 'Spine', 'Spine2', 'Neck', 'Head', 'HeadTop_End'] + [s + b for s in ('Left', 'Right') for b in
         ('Shoulder', 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'ToeBase')]
names = [n for n in names if P + n in A.pose.bones]

def mesh_bbox():
    dg = bpy.context.evaluated_depsgraph_get()
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in meshes:
        ev = o.evaluated_get(dg); me = ev.to_mesh(); mw = ev.matrix_world
        for v in me.vertices:
            p = mw @ v.co
            lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
        ev.to_mesh_clear()
    return lo, hi

# rest frame: facing from rest hip line
B = A.data.bones
mw = A.matrix_world
lat = (mw @ B[P + 'RightUpLeg'].head_local) - (mw @ B[P + 'LeftUpLeg'].head_local)
lat.z = 0; lat.normalize()                       # character right
fwd = Vector((0, 0, 1)).cross(lat).normalized()  # character forward? check with toes
toe = (mw @ B[P + 'LeftToeBase'].head_local) - (mw @ B[P + 'LeftFoot'].head_local) if P + 'LeftToeBase' in B else fwd
if Vector((toe.x, toe.y, 0)).dot(fwd) < 0: fwd = -fwd
sc.frame_set(f0)
lo, hi = mesh_bbox()
scale = 1.54 / (hi.z - lo.z)
ground = lo.z

def loc(p):
    return [round((p - Vector((0, 0, ground))).dot(lat) * scale * 100, 3),
            round((p - Vector((0, 0, ground))).dot(fwd) * scale * 100, 3),
            round((p.z - ground) * scale * 100, 3)]

frames = []
for fr in range(f0, f1 + 1):
    sc.frame_set(fr)
    rec = {'f': fr}
    for n in names:
        pb = A.pose.bones[P + n]
        rec[n] = loc(mw @ pb.head)
        rec[n + '_t'] = loc(mw @ pb.tail)
    if do_mesh:
        l, h = mesh_bbox()
        rec['mesh_minz'] = round((l.z - ground) * scale * 100, 3)
    frames.append(rec)
json.dump({'src': src, 'f0': f0, 'f1': f1, 'fps': sc.render.fps, 'fps_base': sc.render.fps_base,
           'scale_to_154': scale, 'frames': frames}, open(out, 'w'))
print('ANALYZE DONE', src, f0, f1, sc.render.fps)
