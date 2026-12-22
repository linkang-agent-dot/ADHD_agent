"""测：把胯水平位移绕 Z 转 θ 后，脚的世界水平滑动量（支撑脚应不动）。blender -b --python footslide.py -- <glb> """
import bpy, sys, math
from mathutils import Vector, Matrix
p = sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=p)
sc = bpy.context.scene; A = next(o for o in sc.objects if o.type == 'ARMATURE')
act = A.animation_data.action; f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
M = A.matrix_world
def pb(n): return next(b for b in A.pose.bones if b.name.split(':')[-1] == n)
H = pb('Hips')
rows = []
for fr in range(f0, f1+1):
    sc.frame_set(fr)
    h = M @ H.head
    feet = {n: M @ pb(n).head for n in ('LeftToeBase','RightToeBase','LeftFoot','RightFoot')}
    rows.append((h.copy(), {k: v.copy() for k, v in feet.items()}))
h0 = rows[0][0]

best=[]
for th in range(-180,180,15):
  for sc_ in (0.25,0.5,0.75,1.0,1.25,1.5,2.0,3.0):
    R = Matrix.Rotation(math.radians(th), 3, 'Z'); tot=0
    for n in ('LeftToeBase','RightToeBase'):
        pts=[]
        for h,f in rows:
            off=h-h0; off.z=0; q=f[n]-off+(R@off)*sc_; pts.append(q)
        low=[q for q in pts if q.z<0.15] or pts
        xs=[q.x for q in low]; ys=[q.y for q in low]; tot+=math.hypot(max(xs)-min(xs),max(ys)-min(ys))
    best.append((round(tot,3),th,sc_))
best.sort(); print('BEST',p.split('/')[-1],best[:6])
