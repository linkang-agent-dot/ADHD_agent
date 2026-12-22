"""Blender 无头探 3D 文件：每个网格的顶点/三角面/尺寸、骨架骨骼名、动画区间、贴图分辨率。blender -b --python ai3d_probe.py -- <文件...>"""
import bpy, sys
args=sys.argv[sys.argv.index('--')+1:]
for f in args:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if f.lower().endswith('.fbx'): bpy.ops.import_scene.fbx(filepath=f)
    else: bpy.ops.import_scene.gltf(filepath=f)
    print('=====',f)
    tri=0
    for o in bpy.data.objects:
        if o.type=='MESH':
            m=o.data; t=sum(len(p.vertices)-2 for p in m.polygons); tri+=t
            print(' MESH',o.name,'verts',len(m.vertices),'polys',len(m.polygons),'tris',t,'dims',tuple(round(x,3) for x in o.dimensions),'mods',[x.type for x in o.modifiers])
        elif o.type=='ARMATURE':
            b=o.data.bones; print(' ARM',o.name,'bones',len(b),'dims',tuple(round(x,3) for x in o.dimensions)); print('  ',[x.name for x in b][:30])
    for a in bpy.data.actions: print(' ACTION',a.name,a.frame_range)
    for im in bpy.data.images: print(' IMG',im.name,im.size[:])
    print(' total tris',tri, 'scene fps',bpy.context.scene.render.fps)
