"""回读 FBX 核对：骨骼数/骨名前缀、三角面、顶点组数、帧范围、身高（首帧）、嵌入贴图尺寸。blender -b --python verify_fbx.py -- <a.fbx> [b.fbx ...]"""
import bpy, sys
for p in sys.argv[sys.argv.index('--') + 1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=p)
    sc = bpy.context.scene
    A = next(o for o in sc.objects if o.type == 'ARMATURE'); M = [o for o in sc.objects if o.type == 'MESH']
    act = A.animation_data.action if A.animation_data else None
    fr = tuple(int(x) for x in act.frame_range) if act else None
    if act: sc.frame_set(fr[0])
    dg = bpy.context.evaluated_depsgraph_get(); zs = []; tris = 0
    for o in M:
        oe = o.evaluated_get(dg); me = oe.to_mesh(); zs += [(oe.matrix_world @ v.co).z for v in me.vertices]; me.calc_loop_triangles(); tris += len(me.loop_triangles); oe.to_mesh_clear()
    imgs = [(i.name, tuple(i.size)) for i in bpy.data.images if i.size[0]]
    bn = [b.name for b in A.data.bones]
    print('VERIFY', p.replace('\\', '/').split('/')[-1], 'bones', len(bn), 'prefix_ok', all(b.startswith('mixamorig:') for b in bn),
          'meshes', len(M), 'tris', tris, 'vgroups', len(M[0].vertex_groups), 'frames', fr, 'height', round(max(zs) - min(zs), 3), 'imgs', imgs)
