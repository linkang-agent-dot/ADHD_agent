"""Read existing original fields, classify only by verified native predicate; do not mutate bundles."""
import json,hashlib
from pathlib import Path
from collections import Counter
E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
front=read(E/'来源证据/前窗20_原字段复核.json');back=read(E/'来源证据/Night20_原序列化字段.json')
rows=[]
for label,data in [('front20',front),('back20',back)]:
 for r in data['records']:
  ns=[];sorting=[]
  for c in r['scripts']:
   typ=c.get('class',c.get('class_name','NightElement' if label=='back20' else ''))
   t=c.get('source_fields',c.get('original_tree',{}))
   if typ=='RendererSortingLayerModifier':sorting.append(t['m_SortingLayerName']);continue
   if typ!='NightElement':continue
   nonnull=[k for k in ['inAnim','inSprite','inLight'] if t[k]['m_PathID']]
   inferred=1 if 'inAnim' in nonnull else 2 if 'inSprite' in nonnull else 3 if 'inLight' in nonnull else 4 if t['inAmbientIntensity'] else 5 if t['inBloom'] else 0
   original=t['type'];ns.append({'component':c.get('component_path_id',c.get('path_id')),'serialized_type':original,'original_IsTypeValid':0<=original<6,'FigureOutType_if_original_caller_corrects':inferred,'effective_type_only_after_original_CorrectElementType':original if 0<=original<6 else inferred,'nonnull_refs':nonnull,'ambient':t['inAmbientIntensity'],'bloom':t['inBloom'],'SpriteName':t.get('SpriteName'),'source_m_Enabled':t.get('m_Enabled')})
  assert ns,(label,r['id'],list(r['scripts'][0]))
  rows.append({'id':str(r['id']),'pool':label,'night':ns,'sorting_layers':sorting})
report={'source_assets_mutated':False,'count':len(rows),'records':rows,'serialized_type_counts':dict(Counter(str(n['serialized_type']) for r in rows for n in r['night'])),'conditional_type_counts':dict(Counter(str(n['effective_type_only_after_original_CorrectElementType']) for r in rows for n in r['night'])),'native_rule':'IsTypeValid uses unsigned type<6; only Show/Hide calls CorrectElementType, which uses existing inAnim,inSprite,inLight,ambient,bloom in that priority, else Visibility0. Never correct in Awake/Start/OnEnable just for capture.','source_native':'E:/CompetitorRender/SSCity_01a1f316_20261120/来源证据/原组件_Night_sorting_ARM64.txt','source_native_sha256':hashlib.sha256(Path('E:/CompetitorRender/SSCity_01a1f316_20261120/来源证据/原组件_Night_sorting_ARM64.txt').read_bytes()).hexdigest(),'OnEnable_original_calls_CorrectElementType':False,'full_world_runtime_restored':False,'outstanding':['IsRuntimeLoad world assignment or ILFix source','PerformanceModule actual context','MapDayAndNightUtils module-driven caller','Actual AssetManager Sprite loading callback/retention paths when requested']}
out=E/'来源证据/Night40_原判型与调用边界.json';out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in report.items() if k not in ['records']},ensure_ascii=False));print('sample30',json.dumps(rows[0],ensure_ascii=False))
