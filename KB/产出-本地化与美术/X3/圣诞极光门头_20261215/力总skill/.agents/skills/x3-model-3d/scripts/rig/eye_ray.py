# 从 hero 机位穿过画面上某像素打射线，求模型表面点（静止姿态）：blender -b <K_rig.blend> -P eye_ray.py -- <px> <py> <分辨率>
# hero 机位与 bake/bake_preview.py 的 hero 相同；取点的图若用 FRAME=auto 出，这里也要设 FRAME=auto（取景算法同 bake_preview.auto_frame）。
import math, os, sys, bpy
from mathutils import Vector
from bpy_extras.view3d_utils import region_2d_to_vector_3d
px, py, res = float(sys.argv[-3]), float(sys.argv[-2]), float(sys.argv[-1])
sc = bpy.context.scene
rig = bpy.data.objects.get("ShipRig")   # 没绑骨的静态资产也能用
if rig is not None:
    rig.data.pose_position = "REST"
bpy.context.view_layer.update()
cd = bpy.data.cameras.new("c"); cd.lens = 50
cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
az, p, d, tgt = 135, 20, 12.0, Vector((0, 0.3, 1.9))
if os.environ.get("FRAME") == "auto":
    ob = bpy.data.objects["Ship"]
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    lo = Vector((min(q.x for q in pts), min(q.y for q in pts), min(q.z for q in pts)))
    hi = Vector((max(q.x for q in pts), max(q.y for q in pts), max(q.z for q in pts)))
    d, tgt = d * max(hi - lo) / 7.0, (lo + hi) / 2
    print("FRAME auto center=(%.2f,%.2f,%.2f) dist=%.3f" % (tgt.x, tgt.y, tgt.z, d))
a, pr = math.radians(az), math.radians(p)
cam.location = tgt + Vector((math.cos(pr) * math.sin(a), -math.cos(pr) * math.cos(a), math.sin(pr))) * d
cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.render.resolution_x = sc.render.resolution_y = int(res)
bpy.context.view_layer.update()
# 相机空间方向：传感器 36mm（AUTO 适配方图）
fx = (px / res - 0.5) * 36.0 / 50.0
fy = (0.5 - py / res) * 36.0 / 50.0
dirc = Vector((fx, fy, -1.0)).normalized()
dw = (cam.matrix_world.to_3x3() @ dirc).normalized()
dg = bpy.context.evaluated_depsgraph_get()
hit, loc, nrm, idx, ob, mat = sc.ray_cast(dg, cam.location, dw)
print("EYE_HIT", hit, tuple(round(v, 3) for v in loc), ob.name if ob else None)
