import argparse,json
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316';C=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\half_01a1f316')
ap=argparse.ArgumentParser();ap.add_argument('--after-ordinal',type=int,required=True);ap.add_argument('--count',type=int,default=10);a=ap.parse_args()
scope=json.loads((A/'范围与避撞.json').read_text(encoding='utf-8'))['records'];supported={'SceneLODEffect','ParticleRenderAdjuster','TrailRenderAdjuster','ObjectScalePasser','ShadowLODComponent'};rows=[];skips=[]
for r in scope:
 if r['ordinal']<=a.after_ordinal:continue
 if r['component_counts'].get('PlayableDirector',0)!=1:skips.append({'id':r['id'],'ordinal':r['ordinal'],'original_director_count':r['component_counts'].get('PlayableDirector',0),'reason':'Original multiple-director topology not yet supported; preserve source directors'});continue
 d=json.loads((C/(r['id']+'_components.json')).read_text(encoding='utf-8'));classes={s['class'] for s in d['scripts'] if s['data'].get('m_GameObject',{}).get('m_PathID')}
 if classes-supported:skips.append({'id':r['id'],'ordinal':r['ordinal'],'unknown_source_components':sorted(classes-supported)});continue
 rows.append({'id':r['id'],'ordinal':r['ordinal'],'name':r['name']})
 if len(rows)>=a.count:break
out={'records':rows,'ids':[r['id'] for r in rows],'skips':skips,'selection':'only own half, source component supported; capture and visual acceptance pending'}
(C/'next_batch_plan.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(out,ensure_ascii=False))
