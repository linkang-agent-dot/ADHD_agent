"""Unity 导入前回读校验：骨架对象缩放=1、骨骼静止长度与参考 idle.fbx 一致、Hips 静止高度 ±2%、Root 无位移/缩放动画、无物体级动画曲线。
blender -b --python verify_fbx.py -- <参考idle.fbx> <动作.fbx>..."""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]
def load(p):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=p)
    sc = bpy.context.scene; A = next(o for o in sc.objects if o.type == 'ARMATURE')
    rest = {b.name: (A.matrix_world @ b.head_local).copy() for b in A.data.bones}
    meshes = [o for o in sc.objects if o.type == 'MESH']
    return sc, A, rest, meshes
_, RA, RREST, _ = load(a[0]); ref_scale = tuple(RA.scale); ref_h = RREST['mixamorig:Hips'].z
PAR = [(b.name, b.parent.name) for b in RA.data.bones if b.parent]
seglen = lambda rest: {n: (rest[n] - rest[p]).length for n, p in PAR}
ref_seg = seglen(RREST)
print('REF', os.path.basename(a[0]), 'scale', ref_scale, 'hips_rest_z', round(ref_h, 4))
for p in a[1:]:
    sc, A, rest, meshes = load(p); act = A.animation_data.action if A.animation_data else None
    seg = seglen(rest); dmax = max(abs(seg[k] - ref_seg[k]) for k in ref_seg)
    hz = rest['mixamorig:Hips'].z; okh = abs(hz - ref_h) / ref_h <= 0.02
    root_bad = []
    for fc in act.fcurves:
        if fc.data_path.startswith('pose.bones["Root"]') and not fc.data_path.endswith('rotation_quaternion'):
            vs = [k.co[1] for k in fc.keyframe_points]
            if max(vs) - min(vs) > 1e-4: root_bad.append(fc.data_path + str(fc.array_index))
    nonbone = sorted(set(fc.data_path for fc in act.fcurves if not fc.data_path.startswith('pose.bones')))
    objanim = [o.name for o in sc.objects if o is not A and o.animation_data and o.animation_data.action]
    ok = tuple(round(x, 4) for x in A.scale) == (1.0, 1.0, 1.0) and okh and dmax < 0.005 and not root_bad and not nonbone and not objanim
    print('VERIFY', 'OK ' if ok else 'BAD', os.path.basename(p), 'scale', tuple(round(x, 4) for x in A.scale), 'hips_rest_z', round(hz, 4),
          'bone_len_maxdiff', round(dmax, 5), 'frames', tuple(act.frame_range), 'fps', sc.render.fps, 'root_anim', root_bad, 'nonbone', nonbone, 'objanim', objanim,
          'mesh_verts', [len(m.data.vertices) for m in meshes])
