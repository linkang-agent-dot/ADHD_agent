"""Audit only this window's frozen172-root scope; never write shared root reports."""
import json,sys,warnings
from pathlib import Path
from collections import Counter
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
R=Path(__file__).resolve().parent.parent;OUT=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316'
D=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119');CACHE=D/'half_01a1f316';CACHE.mkdir(exist_ok=True)
scope=json.loads((OUT/'范围与避撞.json').read_text(encoding='utf-8'));results=[]
for record in scope['records']:
 result={k:record[k] for k in ['ordinal','id','key','name','configured_root','component_counts','source']}
 try:
  env=UnityPy.load(Path(record['source']['path']).read_bytes());objects={o.path_id:o for o in env.objects}
  scripts=[];directors=[];animators=[]
  for o in objects.values():
   if o.type.name not in ['MonoBehaviour','PlayableDirector','Animator']:continue
   t=o.read_typetree()
   if o.type.name=='MonoBehaviour':
    p=t['m_Script'];s=objects[int(p['m_PathID'])].read_typetree() if not p['m_FileID'] else None
    scripts.append({'class':s['m_ClassName'] if s else 'EXTERNAL','assembly':s.get('m_AssemblyName') if s else None,'path_id':str(o.path_id),'script_ptr':p,'fields':list(t),'data':t})
   elif o.type.name=='PlayableDirector':directors.append({'path_id':str(o.path_id),'data':t})
   else:animators.append({'path_id':str(o.path_id),'data':t})
  result.update(scripts=scripts,directors=directors,animators=animators)
 except Exception as e:result['error']=repr(e)
 (CACHE/(record['id']+'_components.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');results.append(result)
summary={'count':len(results),'errors':[{'id':r['id'],'error':r['error']} for r in results if 'error' in r],'script_classes':dict(Counter(s['class'] for r in results for s in r.get('scripts',[]))),'records':[{k:r[k] for k in ['ordinal','id','key','name','configured_root','component_counts']}|{'script_classes':[s['class'] for s in r.get('scripts',[])],'director_count':len(r.get('directors',[])),'detail':str(CACHE/(r['id']+'_components.json'))} for r in results]}
(CACHE/'component_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'count':summary['count'],'errors':summary['errors'],'script_classes':summary['script_classes'],'first':summary['records'][:3],'out':str(CACHE/'component_summary.json')},ensure_ascii=False))
