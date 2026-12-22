"""Read exact failing source PS/renderer fields; no render gate or source asset changes."""
import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');audit=json.loads((E/'来源证据/Night20_原序列化字段.json').read_text(encoding='utf-8'));root=next(r for r in audit['records'] if r['id']=='29200687');env=UnityPy.load(root['source_path']);objects={o.path_id:o for o in env.objects};rows=[]
for obj in env.objects:
 if obj.type.name!='ParticleSystemRenderer':continue
 t=obj.read_typetree();go=objects[t['m_GameObject']['m_PathID']].read_typetree()
 if go['m_Name']!='vfx_tex_zw_31130_10':continue
 ps=[objects[c['component']['m_PathID']] for c in go['m_Component'] if objects[c['component']['m_PathID']].type.name=='ParticleSystem'];assert len(ps)==1;q=ps[0].read_typetree()
 rows.append({'game_object':go,'renderer_path_id':str(obj.path_id),'renderer':t,'particle_system_path_id':str(ps[0].path_id),'particle_system':q})
out=E/'来源证据/29200687_原空主材质对象.json';out.write_text(json.dumps({'source':root['source_path'],'source_sha256':root['sha256'],'source_unchanged':True,'records':rows},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'out':str(out),'matches':len(rows),'summaries':[{'materials':r['renderer']['m_Materials'],'renderer_mode':r['renderer'].get('m_RenderMode'),'mesh_count':r['renderer'].get('m_MeshCount'),'meshes':{k:v for k,v in r['renderer'].items() if 'mesh' in k.lower()},'initial_size':{k:v for k,v in r['particle_system']['InitialModule'].items() if 'size' in k.lower()},'trails':r['particle_system'].get('TrailModule')} for r in rows]},ensure_ascii=False)[:7000])
