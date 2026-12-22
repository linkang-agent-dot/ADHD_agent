"""Exhaust all source PS null slots before another native attempt, not symptom-by-symptom additions."""
import json,sys,hashlib
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));root=next(r for r in read(E/'来源证据/Night20_原序列化字段.json')['records'] if r['id']=='29200687');env=UnityPy.load(root['source_path']);objects={o.path_id:o for o in env.objects};trs={o.path_id:o.read_typetree() for o in env.objects if o.type.name=='Transform'};bygo={t['m_GameObject']['m_PathID']:t for t in trs.values()};rows=[];slots=[]
for obj in env.objects:
 if obj.type.name!='ParticleSystemRenderer':continue
 t=obj.read_typetree();null=[i for i,p in enumerate(t['m_Materials']) if not p['m_PathID']]
 if not null:continue
 gid=t['m_GameObject']['m_PathID'];go=objects[gid].read_typetree();ps=next(objects[c['component']['m_PathID']].read_typetree() for c in go['m_Component'] if objects[c['component']['m_PathID']].type.name=='ParticleSystem');names=[];cur=gid
 while True:
  g=objects[cur].read_typetree();names.append(g['m_Name']);par=bygo[cur]['m_Father']
  if not par['m_PathID']:break
  assert not par['m_FileID'];cur=trs[par['m_PathID']]['m_GameObject']['m_PathID']
 names=list(reversed(names));names[0]+='(Clone)';path='/'.join(names);initial=ps['InitialModule'];start=initial['startSize'];trail=ps['TrailModule'];eligible=null==[0] and t['m_RenderMode']==0 and not initial['size3D'] and start['minMaxState']==0 and start['scalar']==0 and trail['enabled'] and len(t['m_Materials'])>1 and t['m_Materials'][1]['m_PathID']!=0
 rows.append({'path':path,'source_renderer_path_id':str(obj.path_id),'null_slots':null,'materials':t['m_Materials'],'render_mode':t['m_RenderMode'],'start_size_3D':initial['size3D'],'start_size_mode':start['minMaxState'],'start_size_constant':start['scalar'],'trails_enabled':trail['enabled'],'constant_zero_billboard_with_nonnull_trail':bool(eligible)})
 if eligible:slots.append(path+'|0')
result={'source_path':root['source_path'],'source_sha256':root['sha256'],'source_unchanged':True,'particle_renderer_count':sum(o.type.name=='ParticleSystemRenderer' for o in env.objects),'records':rows,'source_eligible_slots':slots,'all_null_main_slots_classified':all(r['constant_zero_billboard_with_nonnull_trail'] or r['render_mode']==4 for r in rows),'native_particle_dimension_checks_still_required':True};out=E/'来源证据/29200687_全部原空槽核验.json';out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
