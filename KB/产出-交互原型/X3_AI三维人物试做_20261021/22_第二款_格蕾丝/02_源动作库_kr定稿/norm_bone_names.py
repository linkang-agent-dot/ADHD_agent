"""调参台导出的 glb 骨名被 three.js 去掉了冒号（mixamorigHips），ai3d_retarget_mixamo.py 只认 mixamorig:Hips。
本脚本把骨名还原成带冒号、删 Icosphere，另存 glb，用作重定向的源动作。
blender -b --python norm_bone_names.py -- <in.glb> <out.glb>"""
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
sc = bpy.context.scene
for o in list(sc.objects):
    if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers) and o.parent is None:
        bpy.data.objects.remove(o)
A = next(o for o in sc.objects if o.type == 'ARMATURE')
n = 0
for b in A.data.bones:
    if b.name.startswith('mixamorig') and not b.name.startswith('mixamorig:'):
        b.name = 'mixamorig:' + b.name[len('mixamorig'):]; n += 1
act = A.animation_data.action
bad = [fc.data_path for fc in act.fcurves if 'mixamorig' in fc.data_path and 'mixamorig:' not in fc.data_path]
print('renamed', n, 'fcurves', len(act.fcurves), 'unconverted paths', len(bad), 'range', tuple(act.frame_range))
bpy.ops.export_scene.gltf(filepath=a[1], export_format='GLB', export_animations=True)
