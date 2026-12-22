import bpy,json,sys
from pathlib import Path
p=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion\blender')
r=[]
for name in ['WorldTroopSkin_Dva02','WorldTroopSkin_Jingche']:
 bpy.ops.wm.open_mainfile(filepath=str(p/name/(name+'.blend')))
 row={'name':name,'objects':[]}
 for o in bpy.data.objects:
  item={'name':o.name,'type':o.type,'matrix':[[v for v in line] for line in o.matrix_world],'properties':{k:str(v)[:200] for k,v in o.items()},'parent':o.parent.name if o.parent else None}
  if o.type=='ARMATURE':item['bones']=[{'name':b.name,'parent':b.parent.name if b.parent else None,'matrix':[[v for v in line] for line in b.matrix_local],'props':{k:str(v)[:200] for k,v in b.items()}} for b in o.data.bones]
  if o.type=='MESH':item['modifiers']=[(m.type,m.object.name if m.type=='ARMATURE' and m.object else '') for m in o.modifiers];item['groups']=[v.name for v in o.vertex_groups]
  row['objects'].append(item)
 r.append(row)
(p.parent.parent.parent.parent/'march_blender_structure.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(r,ensure_ascii=False)[:10000])
