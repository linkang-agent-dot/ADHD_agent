"""Resolve the selected roots' original serialized-file externals, without dropping dependencies."""
import sys,json
from pathlib import Path
from collections import Counter
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
sys.stdout.reconfigure(encoding='utf-8')
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');O=E/'官方DLC_0554';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
prepared=read(O/'原逻辑依赖已解包.json');plan=read(O/'十根与依赖下载计划_原生组件10.json');byid={r['catalog']['id']:r for r in prepared['records']};bycab={};cache={}
for bid,r in byid.items():
 for node in r['nodes']:
  name=node['name'].lower()
  if not name.startswith('cab-') or name.endswith(('.ress','.resource')):continue
  assert name not in bycab or byid[bycab[name]]['sha256']==r['sha256'],('CAB collision',name)
  bycab[name]=bid
def metadata(bid):
 if bid in cache:return cache[bid]
 r=byid[bid];env=UnityPy.load(r['path']);objects=list(env.objects);files={o.assets_file for o in objects};ext=[]
 for f in files:
  ext.extend({'file':str(f.name),'path':e.path,'basename':e.path.replace('\\','/').split('/')[-1].lower()} for e in f.externals)
 cache[bid]={'id':bid,'name':r['catalog']['name'],'path':r['path'],'sha256':r['sha256'],'bytes':Path(r['path']).stat().st_size,'externals':ext,'bundle_object_counts':dict(Counter(o.type.name for o in objects))}
 return cache[bid]
records=[];unresolved=[]
for root in plan['selected_roots']:
 todo=[root['bundle']['id']];seen=set();missing=[];engine=[]
 while todo:
  bid=todo.pop()
  if bid in seen:continue
  seen.add(bid);info=metadata(bid)
  for ref in info['externals']:
   name=ref['basename']
   if name in bycab:todo.append(bycab[name])
   elif name in ('unity default resources','unity_builtin_extra'):engine.append(ref)
   else:missing.append(dict(ref,referenced_from=bid))
 records.append({'id':root['id'],'resource_key':root['resource_key'],'root_bundle_id':root['bundle']['id'],'logical_bundle_ids':sorted(seen),'bundle_count':len(seen),'bundle_bytes':sum(metadata(b)['bytes'] for b in seen),'engine_builtin_refs':engine,'unresolved':missing,'externals_closed':not missing,'source_root_or_dependencies_modified':False})
 unresolved.extend(missing);print(json.dumps({'id':root['id'],'bundles':len(seen),'unresolved':len(missing)}),flush=True)
report={'status':'original_external_file_dependencies_closed' if not unresolved else 'original_external_file_dependencies_unresolved','selected_ids':plan['selected_ids'],'records':records,'union_bundle_count':len(cache),'union_bundle_bytes':sum(r['bytes'] for r in cache.values()),'logical_bundles':list(cache.values()),'unresolved_count':len(unresolved),'qualified_count':0,'note':'Serialized-file external closure only. It includes every original external of each loaded file; no referenced material, Shader, mesh, sprite or Animator data was pruned. Runtime and visual validation remain required.'}
out=O/'原CAB依赖闭合.json';out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in report.items() if k not in ('records','logical_bundles')},ensure_ascii=False));raise SystemExit(0 if not unresolved else 2)
