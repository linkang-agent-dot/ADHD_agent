"""Audit source PS renderer ownership before considering any native-host null handling."""
import argparse,json,sys,warnings
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
ap=argparse.ArgumentParser();ap.add_argument('--ids',nargs='+',required=True);a=ap.parse_args()
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316';scope=json.loads((A/'范围与避撞.json').read_text(encoding='utf-8'))['records'];out=A/'源审计';out.mkdir(exist_ok=True)
for row in scope:
 if row['id'] not in a.ids:continue
 env=UnityPy.load(Path(row['source']['path']).read_bytes());objs={o.path_id:o for o in env.objects};ts={pid:o.read_typetree() for pid,o in objs.items() if o.type.name=='Transform'}
 root=next(pid for pid,t in ts.items() if str(t['m_GameObject']['m_PathID'])==str(row['root_path_id']));paths={};todo=[(root,[])]
 while todo:
  tid,path=todo.pop();t=ts[tid];paths[t['m_GameObject']['m_PathID']]=path;todo.extend((c['m_PathID'],path+[i]) for i,c in enumerate(t['m_Children']))
 orphan=[];count=0;null_primary=[]
 for o in objs.values():
  if o.type.name!='ParticleSystemRenderer':continue
  t=o.read_typetree();gid=t['m_GameObject']['m_PathID']
  if gid not in paths:continue
  count+=1;go=objs[gid].read_typetree();components=[];particles=[]
  for cp in go['m_Component']:
   p=cp.get('component',cp);component=objs[p['m_PathID']];components.append(component.type.name)
   if component.type.name=='ParticleSystem':particles.append(component.read_typetree())
  if 'ParticleSystem' not in components:orphan.append({'path':paths[gid],'gameObject':go['m_Name'],'rendererPathId':str(o.path_id),'source_components':components})
  if not t['m_Materials'] or not t['m_Materials'][0]['m_PathID']:
   null_primary.append({'path':paths[gid],'gameObject':go['m_Name'],'rendererPathId':str(o.path_id),'materials':t['m_Materials'],'render_mode':t.get('m_RenderMode'),'source_particles':[{'initial_capacity':{k:v for k,v in ps.get('InitialModule',{}).items() if 'max' in k.lower()},'emission_enabled':ps.get('EmissionModule',{}).get('enabled'),'trails_enabled':ps.get('TrailModule',{}).get('enabled')} for ps in particles]})
 result={'id':row['id'],'source_root':row['source'],'source_PSR_count':count,'source_PSR_without_PS':orphan,'conclusion':'Original orphan renderers proven' if orphan else 'No source orphan; do not ignore a runtime missing PS as original configuration'}
 result['source_null_primary_materials']=null_primary
 (out/(row['id']+'_PSR归属.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
