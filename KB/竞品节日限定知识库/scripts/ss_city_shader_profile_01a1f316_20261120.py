"""Inspect exact fetched original SS Shader pass tags/platform IDs without replacement."""
import json,sys,zlib,hashlib
from pathlib import Path
from collections import Counter
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
from ss_city_dlc_assemble_01a1f316_20261120 import unwrap
sys.stdout.reconfigure(encoding='utf-8')
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');O=E/'官方DLC_0554';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
plan=read(E/'下载输入/ss_city_native10_0554_r2/download_plan.json');rows=plan['downloads'];records=[];missing=[];passes=Counter()
for r in read(O/'十根与依赖下载计划_原生组件10.json')['physical_downloads']:
 if not r['name'].startswith('ota+shader'):continue
 own=next((q for q in plan['local_reuse'] if q['source']['id']==r['id']),None);p=Path(own['path']) if own else E/'下载作业/20261119-222825-b1b626/out/physical'/r['group']/r['hash']
 if not p.is_file() or p.stat().st_size!=r['size']:missing.append(r['name']);continue
 raw=p.read_bytes();assert zlib.crc32(raw)==r['crc'];bundle,header=unwrap(raw);env=UnityPy.load(bundle)
 for obj in env.objects:
  if obj.type.name!='Shader':continue
  t=obj.read_typetree();sub=[]
  for s in t['m_ParsedForm']['m_SubShaders']:
   ps=[]
   for p0 in s['m_Passes']:
    tag=p0.get('m_State',{}).get('m_Tags',{}).get('tags',[]);light=[v for k,v in tag if k.lower()=='lightmode'];passes.update(light or ['<no explicit LightMode>']);ps.append({'name':p0.get('m_Name'),'state_tags':tag,'pass_tags':p0.get('m_Tags')})
   sub.append({'tags':s['m_Tags'],'passes':ps})
  records.append({'source_bundle':r['name'],'source_path':str(p),'source_original_crc32':r['crc'],'source_sha256':hashlib.sha256(raw).hexdigest(),'shader_path_id':str(obj.path_id),'shader_name':t['m_ParsedForm']['m_Name'],'platform_ids':t['platforms'],'subshaders':sub})
report={'shader_bundle_names_not_yet_local':missing,'shader_count':len(records),'pass_LightMode_counts':dict(passes),'records':records,'scope':'Original Shader metadata only; no Shader replacement, runtime support claim, or media qualification.'}
out=O/('Shader原pass预检_部分.json' if missing else 'Shader原pass预检.json');out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'evidence':str(out),'shaders':len(records),'LightModes':dict(passes),'not_yet_local':missing},ensure_ascii=False))
