"""FBX → glb 原样转（不减面），让各动作文件和 decimate_bake 输出走同一条导出链（骨骼单位一致，否则 Unity 里切动作人会忽大忽小）。
blender -b --python fbx_to_glb.py -- <in.fbx> <out.glb>"""
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=a[0])
bpy.ops.export_scene.gltf(filepath=a[1], export_format='GLB')
print('GLB', a[1])
