"""把 glb 里的贴图原样存成 png。blender -b --python save_tex.py -- <in.glb> <out_dir>"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0])
for im in bpy.data.images:
    if im.size[0] == 0: continue
    p = os.path.join(a[1], im.name.replace(' ', '_') + '.png'); im.filepath_raw = p; im.file_format = 'PNG'; im.save(); print('SAVED', p, tuple(im.size))
