"""Trace every original PPtr reachable from each exact world root; retain whole original bundles."""
import json,sys
from pathlib import Path
from collections import Counter
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
sys.stdout.reconfigure(encoding='utf-8')
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');O=E/'官方DLC_0554';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
logical=read(O/'原逻辑依赖已解包.json');plan=read(O/'十根与依赖下载计划_原生组件10.json');bycab={};cache={};byid={r['catalog']['id']:r for r in logical['records']}
for r in logical['records']:
 for n in r['nodes']:
  if n['name'].lower().startswith('cab-') and not n['name'].lower().endswith(('.ress','.resource')):bycab[n['name'].lower()]=r
def load(cab):
 if cab not in cache:
  env=UnityPy.load(bycab[cab]['path']);fs={str(o.assets_file.name).lower():o.assets_file for o in env.objects};cache[cab]=(env,fs[cab])
 return cache[cab][1]
def pointers(tree):
 if isinstance(tree,dict):
  if 'm_FileID' in tree and 'm_PathID' in tree:yield tree
  else:
   for v in tree.values():yield from pointers(v)
 elif isinstance(tree,(list,tuple)):
  for v in tree:yield from pointers(v)
records=[];union=set()
for root in plan['selected_roots']:
 row=byid[root['bundle']['id']];cab=next(n['name'].lower() for n in row['nodes'] if n['flags']&4);f=load(cab);ab=next(o for o in f.objects.values() if o.type.name=='AssetBundle');bindings=[v for k,v in ab.read_typetree()['m_Container'] if k==root['resource_key']];assert len(bindings)==1 and bindings[0]['asset']['m_FileID']==0
 todo=[(cab,bindings[0]['asset']['m_PathID'])];seen=set();bids=set();builtin=[];counts=Counter();clips=[];unsupported=[]
 while todo:
  cname,pid=todo.pop()
  if (cname,pid) in seen:continue
  seen.add((cname,pid));af=load(cname);obj=af.objects[pid];bids.add(bycab[cname]['catalog']['id']);counts[obj.type.name]+=1
  if obj.type.name=='MonoBehaviour':unsupported.append({'cab':cname,'path_id':str(pid),'type':obj.type.name})
  t=obj.read_typetree()
  if obj.type.name=='AnimationClip':clips.append({'cab':cname,'path_id':str(pid),'name':t.get('m_Name'),'muscle_start':t.get('m_MuscleClip',{}).get('m_StartTime'),'muscle_stop':t.get('m_MuscleClip',{}).get('m_StopTime'),'settings':t.get('m_AnimationClipSettings')})
  for ref in pointers(t):
   if not ref['m_PathID']:continue
   target=cname
   if ref['m_FileID']:
    target=af.externals[ref['m_FileID']-1].path.replace('\\','/').split('/')[-1].lower()
    if target in ('unity default resources','unity_builtin_extra'):builtin.append({'from_cab':cname,'from_path_id':str(pid),'ref':ref,'target':target});continue
   assert target in bycab,('Original required external absent',target)
   todo.append((target,ref['m_PathID']))
 union.update(bids);records.append({'id':root['id'],'root_bundle_id':root['bundle']['id'],'resource_key':root['resource_key'],'object_count':len(seen),'object_type_counts':dict(counts),'logical_bundle_ids':sorted(bids),'bundle_count':len(bids),'bundle_bytes':sum(Path(byid[b]['path']).stat().st_size for b in bids),'native_engine_builtin_refs':builtin,'unsupported_MonoBehaviour':unsupported,'original_clips':clips,'all_original_PPtrs_resolved':True,'entire_selected_bundle_bytes_unchanged':True})
 print(json.dumps({'id':root['id'],'objects':len(seen),'bundles':len(bids),'MiB':round(records[-1]['bundle_bytes']/2**20,2),'MonoBehaviour':len(unsupported),'clips':len(clips)},ensure_ascii=False),flush=True)
report={'selected_ids':plan['selected_ids'],'records':records,'union_bundle_ids':sorted(union),'union_bundle_count':len(union),'union_bundle_bytes':sum(Path(byid[b]['path']).stat().st_size for b in union),'source_scope':'Every serialized object PPtr reachable from each original root, including source renderer/material/Shader/texture/sprite/Animator/clip and all referenced dependencies. Bundles retained whole and byte-identical; no object, component, script, material or Shader edited. Native load and visual verification still required.','qualified_count':0}
out=O/'十根原对象引用闭包.json';out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in report.items() if k!='records'},ensure_ascii=False))
