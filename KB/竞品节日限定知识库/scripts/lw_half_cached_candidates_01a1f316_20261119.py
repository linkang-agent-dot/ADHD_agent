import json
from pathlib import Path
R=Path(__file__).resolve().parent.parent;B=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119');C=B/'half_01a1f316'
scope=json.loads((R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316/范围与避撞.json').read_text(encoding='utf-8'))['records']
mapping=json.loads((B/'city_root_dlc_map.json').read_text(encoding='utf-8'));index=mapping['bundle_index'];byid={r['id']:r for r in mapping['records']};available=set()
for folder in [B/'original_cdn',C/'original_cdn',C/'original_cdn_retry1',C/'original_cdn_retry2']:
 if not folder.is_dir():continue
 for p in folder.glob('*.receipt.json'):
  r=json.loads(p.read_text(encoding='utf-8'))
  if r.get('accepted'):available.add(p.name.removesuffix('.receipt.json'))
rows=[]
for r in scope:
 todo=[b['id'] for b in byid[r['id']]['bundles']];seen=set()
 while todo:
  bid=todo.pop()
  if bid in seen:continue
  seen.add(bid);todo.extend(index[str(bid)]['dependencies'])
 missing=[b for b in seen if index[str(b)]['name'] not in available]
 detail=json.loads((C/(r['id']+'_components.json')).read_text(encoding='utf-8'));components=[s['class'] for s in detail.get('scripts',[]) if s['data'].get('m_GameObject',{}).get('m_PathID')]
 supported=all(s in ['SceneLODEffect','ParticleRenderAdjuster','TrailRenderAdjuster','ObjectScalePasser','ShadowLODComponent'] for s in components)
 directors=[{k:v for k,v in d['data'].items() if k not in ['m_SceneBindings','m_ExposedReferences']} for d in detail['directors']]
 rows.append({'id':r['id'],'ordinal':r['ordinal'],'name':r['name'],'own_offset':r['ordinal']-173,'missing':len(missing),'missing_bytes':sum(index[str(b)]['size'] for b in missing),'total_bundles':len(seen),'supported_scripts':supported,'scripts':components,'directors':directors})
rows.sort(key=lambda r:(not r['supported_scripts'],r['missing_bytes'],r['ordinal']))
(C/'cached_candidate_order.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'fully_cached':sum(not r['missing'] and r['supported_scripts'] for r in rows),'first10':rows[:10]},ensure_ascii=False)[:4400])
