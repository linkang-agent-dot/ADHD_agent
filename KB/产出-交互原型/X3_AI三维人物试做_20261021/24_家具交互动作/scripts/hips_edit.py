"""胯部（Hips）世界位移编辑：
 --rot 90       把胯部相对首帧的水平位移绕竖直轴转 θ°（GRFal rig_model 套 Mixamo 时根位移没转进模型朝向：Tripo 模型朝 +X，位移按 Mixamo 朝 -Y 写入 ⇒ 后退变成往左，需 +90°）
 --scale 1      水平位移缩放
 --add x,y,z@a-b  在帧 a..b 间把额外位移（角色坐标 x右 y上 z前，米）从 0 平滑加到满值，b 之后保持
 --zadd v        整段竖直平移
blender -b --python hips_edit.py -- <in.glb> <out.glb> [--rot 90] [--scale 1] [--add ...]* [--zadd 0]"""
import bpy, sys, math, argparse
from mathutils import Vector, Matrix
argv = sys.argv[sys.argv.index('--')+1:]
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst')
ap.add_argument('--rot', type=float, default=0); ap.add_argument('--scale', type=float, default=1)
ap.add_argument('--add', action='append', default=[]); ap.add_argument('--zadd', type=float, default=0)
a = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a.src)
sc = bpy.context.scene; A = next(o for o in sc.objects if o.type == 'ARMATURE')
act = A.animation_data.action; f0, f1 = int(round(act.frame_range[0])), int(round(act.frame_range[1]))
M = A.matrix_world
db = {b.name.split(':')[-1]: b for b in A.data.bones}
l = M @ db['LeftUpLeg'].head_local; r = M @ db['RightUpLeg'].head_local
U = Vector((0, 0, 1)); F = U.cross(r - l); F.z = 0; F.normalize(); R = F.cross(U).normalized()
hb = next(b for b in A.pose.bones if b.name.split(':')[-1] == 'Hips')
adds = []
for s in a.add:
    v, fr = s.split('@'); fa, fb = [int(x) for x in fr.split('-')]
    x, y, z = [float(t) for t in v.split(',')]; adds.append((R * x + U * y + F * z, fa, fb))
def smooth(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
mats = []
for fr in range(f0, f1 + 1):
    sc.frame_set(fr); mats.append((fr, (M @ hb.matrix).copy()))
p0 = mats[0][1].translation.copy()
Rz = Matrix.Rotation(math.radians(a.rot), 3, 'Z')
for fr, mw in mats:
    off = mw.translation - p0; hz = off.z; off.z = 0
    new = p0 + (Rz @ off) * a.scale + Vector((0, 0, hz + a.zadd))
    for v, fa, fb in adds: new += v * smooth((fr - fa) / max(1, fb - fa))
    mw.translation = new
    sc.frame_set(fr); hb.matrix = M.inverted() @ mw; bpy.context.view_layer.update(); hb.keyframe_insert('location', frame=fr)
sc.frame_set(f0); a0 = M @ hb.head; sc.frame_set(f1); a1 = M @ hb.head
print('HIPSEDIT', a.src.split('/')[-1], 'first', tuple(round(x, 3) for x in a0), 'last', tuple(round(x, 3) for x in a1))
for o in list(sc.objects):
    if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers) and o.parent is None: bpy.data.objects.remove(o)
bpy.ops.export_scene.gltf(filepath=a.dst, export_format='GLB', export_animations=True)
