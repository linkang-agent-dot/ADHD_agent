"""Exact selected-root component audit; sibling prefabs cannot falsely block another root."""
import json,sys,warnings,argparse
from pathlib import Path
from lw_half_native_components_01a1f316 import original_empty_signal_receiver
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316';C=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\half_01a1f316')
ap=argparse.ArgumentParser();ap.add_argument('--front-transfer',action='store_true');args=ap.parse_args()
if args.front_transfer:
 A=R/'美术资产/交付暂存/A主城_20261119/LW_前半让渡_01a1f316';C=A/'源审计'
supported={'SceneLODEffect','ParticleRenderAdjuster','TrailRenderAdjuster','ObjectScalePasser','ShadowLODComponent'};records=[]
for row in json.loads((A/'范围与避撞.json').read_text(encoding='utf-8'))['records']:
 env=UnityPy.load(Path(row['source']['path']).read_bytes());objs={o.path_id:o for o in env.objects};ts={pid:o.read_typetree() for pid,o in objs.items() if o.type.name=='Transform'}
 root=next(pid for pid,t in ts.items() if str(t['m_GameObject']['m_PathID'])==str(row['root_path_id']));gids=set();todo=[root]
 while todo:
  t=ts[todo.pop()];gids.add(t['m_GameObject']['m_PathID']);todo.extend(p['m_PathID'] for p in t['m_Children'])
 scripts=[]
 for o in objs.values():
  if o.type.name!='MonoBehaviour':continue
  d=o.read_typetree()
  if d.get('m_GameObject',{}).get('m_PathID') not in gids:continue
  sp=d['m_Script'];assert sp['m_FileID']==0;s=objs[sp['m_PathID']].read_typetree();scripts.append({'class':s['m_ClassName'],'assembly':s['m_AssemblyName'],'namespace':s['m_Namespace'],'original_native_empty_signal':original_empty_signal_receiver(s,d)})
 classes=sorted({s['class'] for s in scripts});unsupported={s['class'] for s in scripts if s['class'] not in supported and not s['original_native_empty_signal']};records.append({'id':row['id'],'ordinal':row['ordinal'],'source_sha256':row['source']['sha256'],'classes':classes,'scripts':scripts,'director_count':row['component_counts'].get('PlayableDirector',0),'unsupported':sorted(unsupported)})
result={'records':records,'scope_count':len(records),'class_supported_count':sum(not r['unsupported'] for r in records),'supported_count':sum(not r['unsupported'] and r['director_count']==1 for r in records),'unsupported_records':[r for r in records if r['unsupported'] or r['director_count']!=1]}
(C/'own_capabilities.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'count':len(records),'supported':result['supported_count'],'unsupported':[(r['id'],r['unsupported'],r['director_count']) for r in result['unsupported_records']]},ensure_ascii=False))
