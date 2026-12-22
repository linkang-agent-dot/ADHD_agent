"""重定向后的 glb → Unity 用 FBX（照第一款 kr_*.fbx 的做法）：删 Icosphere；材质只留底色 + 法线（去掉金属/粗糙度贴图）；
贴图改名 <prefix>_Color / <prefix>_Normal 嵌进 FBX（避免和 kr 的 Color.png 同名互相覆盖）；24 fps；可选把胯部前后位移锁住（走路原地）。
blender -b --python export_unity_fbx.py -- <in.glb> <out.fbx> --prefix gl [--lock_fwd 1] [--tex_dir <dir>]"""
import bpy, sys, os, argparse
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('--prefix', default='gl')
ap.add_argument('--lock_fwd', type=int, default=0); ap.add_argument('--tex_dir', default='')
a = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 24
bpy.ops.import_scene.gltf(filepath=a.src)
for o in list(sc.objects):
    if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers) and o.parent is None: bpy.data.objects.remove(o)
for o in list(sc.objects):
    if o.type == 'EMPTY': 
        for c in o.children: 
            mw = c.matrix_world.copy(); c.parent = None; c.matrix_world = mw
        bpy.data.objects.remove(o)
A = next(o for o in sc.objects if o.type == 'ARMATURE')
act = A.animation_data.action if A.animation_data else None
if act:
    f0, f1 = int(round(act.frame_range[0])), int(round(act.frame_range[1])); sc.frame_start, sc.frame_end = f0, f1
    act.name = 'Scene'
    if a.lock_fwd:
        hb = A.pose.bones['mixamorig:Hips']
        # find which local location axis moves along the character forward (world), lock it to its first-frame value
        fcs = {fc.array_index: fc for fc in act.fcurves if fc.data_path == 'pose.bones["mixamorig:Hips"].location'}
        l = A.matrix_world @ A.data.bones['mixamorig:LeftUpLeg'].head_local; r = A.matrix_world @ A.data.bones['mixamorig:RightUpLeg'].head_local
        fwd = Vector((0, 0, 1)).cross(r - l); fwd.z = 0; fwd.normalize()
        sc.frame_set(f0); p0 = (A.matrix_world @ hb.head).copy(); sc.frame_set(f1); p1 = (A.matrix_world @ hb.head).copy()
        print('walk hips drift world', tuple(round(x, 3) for x in (p1 - p0)), 'fwd', tuple(round(x, 3) for x in fwd))
        # brute force: per frame, remove the forward component of world hips offset by editing pose location
        vals = []
        for fr in range(f0, f1 + 1):
            sc.frame_set(fr); w = A.matrix_world @ hb.head
            off = (w - p0).dot(fwd); vals.append((fr, off))
        for fr, off in vals:
            sc.frame_set(fr)
            mw = A.matrix_world @ hb.matrix; mw.translation -= fwd * off
            hb.matrix = A.matrix_world.inverted() @ mw
            bpy.context.view_layer.update(); hb.keyframe_insert('location', frame=fr)
        print('locked fwd; max removed', round(max(abs(v) for _, v in vals), 3))
for m in bpy.data.materials:
    if not m.use_nodes: continue
    nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    for inp in ('Metallic', 'Roughness'):
        for lk in list(bs.inputs[inp].links): nt.links.remove(lk)
    bs.inputs['Metallic'].default_value = 0.0; bs.inputs['Roughness'].default_value = 0.8
    for n in list(nt.nodes):
        if n.type == 'SEPARATE_COLOR': nt.nodes.remove(n)
    base = bs.inputs['Base Color'].links[0].from_node if bs.inputs['Base Color'].links else None
    nrm = None
    for n in nt.nodes:
        if n.type == 'NORMAL_MAP' and n.inputs['Color'].links: nrm = n.inputs['Color'].links[0].from_node
    for n in list(nt.nodes):
        if n.type == 'TEX_IMAGE' and n not in (base, nrm): nt.nodes.remove(n)
    td = a.tex_dir or os.path.join(os.path.dirname(os.path.abspath(a.dst)), '_tex_tmp'); os.makedirs(td, exist_ok=True)
    for node, tag in ((base, 'Color'), (nrm, 'Normal')):
        if node is None or node.image is None: continue
        im = node.image; im.name = f'{a.prefix}_{tag}'
        p = os.path.join(td, f'{a.prefix}_{tag}.png'); im.filepath_raw = p; im.file_format = 'PNG'; im.save()
        print('TEX', tag, im.size[:], p)
bpy.ops.export_scene.fbx(filepath=a.dst, add_leaf_bones=False, bake_anim=bool(act), bake_anim_use_all_actions=False,
                         bake_anim_use_nla_strips=False, path_mode='COPY', embed_textures=True)
print('FBX DONE', a.dst, 'frames', (sc.frame_start, sc.frame_end) if act else None)
