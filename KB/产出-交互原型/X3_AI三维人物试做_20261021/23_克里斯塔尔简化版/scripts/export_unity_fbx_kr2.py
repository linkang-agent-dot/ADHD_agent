"""重定向后的 glb → Unity 用 FBX（在格蕾丝 export_unity_fbx.py 基础上改）：删 Icosphere；材质只留底色（照现役 Role_Gem_Mat：无法线贴图）；
底色换成平涂减色后的 512 贴图 <prefix>_Color.png 嵌进 FBX；24 fps；可选把胯部前后位移锁住（走路原地）。
blender -b --python export_unity_fbx_kr2.py -- <in.glb> <out.fbx> --color <kr2_Color.png> [--prefix kr2] [--lock_fwd 1]"""
import bpy, sys, os, argparse
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('--prefix', default='kr2')
ap.add_argument('--color', required=True); ap.add_argument('--lock_fwd', type=int, default=0)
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
        l = A.matrix_world @ A.data.bones['mixamorig:LeftUpLeg'].head_local; r = A.matrix_world @ A.data.bones['mixamorig:RightUpLeg'].head_local
        fwd = Vector((0, 0, 1)).cross(r - l); fwd.z = 0; fwd.normalize()
        sc.frame_set(f0); p0 = (A.matrix_world @ hb.head).copy()
        vals = []
        for fr in range(f0, f1 + 1):
            sc.frame_set(fr); vals.append((fr, ((A.matrix_world @ hb.head) - p0).dot(fwd)))
        for fr, off in vals:
            sc.frame_set(fr); mw = A.matrix_world @ hb.matrix; mw.translation -= fwd * off
            hb.matrix = A.matrix_world.inverted() @ mw; bpy.context.view_layer.update(); hb.keyframe_insert('location', frame=fr)
        print('locked fwd; max removed', round(max(abs(v) for _, v in vals), 3))
img = bpy.data.images.load(a.color); img.name = f'{a.prefix}_Color'
for m in bpy.data.materials:
    if not m.use_nodes: continue
    nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    for inp in ('Metallic', 'Roughness', 'Normal'):
        for lk in list(bs.inputs[inp].links): nt.links.remove(lk)
    bs.inputs['Metallic'].default_value = 0.0; bs.inputs['Roughness'].default_value = 0.8
    for n in list(nt.nodes):
        if n.type in ('TEX_IMAGE', 'NORMAL_MAP', 'SEPARATE_COLOR'): nt.nodes.remove(n)
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; nt.links.new(t.outputs['Color'], bs.inputs['Base Color'])
    m.name = f'{a.prefix}_Mat'
bpy.ops.export_scene.fbx(filepath=a.dst, add_leaf_bones=False, bake_anim=bool(act), bake_anim_use_all_actions=False,
                         bake_anim_use_nla_strips=False, path_mode='COPY', embed_textures=True)
print('FBX DONE', a.dst, 'frames', (sc.frame_start, sc.frame_end) if act else None)
