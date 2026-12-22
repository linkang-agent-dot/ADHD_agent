"""Audit the existing diagnostic scene before changing bounds or animation bindings."""
import bpy,json,sys
from pathlib import Path
BASE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion\blender')
rows=[]
for name in ['WorldTroopSkin_Dva02','WorldTroopSkin_Jingche']:
    bpy.ops.wm.open_mainfile(filepath=str(BASE/name/'original_motion_preview.blend'))
    scene=bpy.context.scene;scene.frame_set(1)
    objects=[]
    for obj in scene.objects:
        if obj.type!='MESH':continue
        mat=[]
        for item in obj.data.materials:
            if item is None:continue
            images=[n.image.name for n in item.node_tree.nodes if n.type=='TEX_IMAGE' and n.image] if item.use_nodes else []
            mat.append({'name':item.name,'images':images,'diffuse':list(item.diffuse_color)})
        objects.append({'name':obj.name,'vertices':len(obj.data.vertices),'armatures':[m.object.name for m in obj.modifiers if m.type=='ARMATURE' and m.object], 'materials':mat,'world_location':list(obj.matrix_world.translation),'render_hidden':obj.hide_render})
    record={'model':name,'mesh_objects':objects,'armatures':[{'name':o.name,'bones':[b.name for b in o.data.bones]} for o in scene.objects if o.type=='ARMATURE']}
    rows.append(record)
    print(json.dumps(record,ensure_ascii=False),flush=True)
(BASE/'scene_audit.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
