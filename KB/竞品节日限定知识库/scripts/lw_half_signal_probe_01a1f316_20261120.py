"""Read the exact16199 SignalReceiver and its original persistent-event bindings."""
import json,sys,warnings
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316'
r=next(r for r in json.loads((A/'范围与避撞.json').read_text(encoding='utf-8'))['records'] if r['id']=='16199');env=UnityPy.load(Path(r['source']['path']).read_bytes());objs={o.path_id:o for o in env.objects};ts={pid:o.read_typetree() for pid,o in objs.items() if o.type.name=='Transform'}
root=next(pid for pid,t in ts.items() if str(t['m_GameObject']['m_PathID'])==str(r['root_path_id']));paths={};todo=[(root,[])]
while todo:
 pid,path=todo.pop();t=ts[pid];go=t['m_GameObject']['m_PathID'];paths[go]=path
 for i,cp in enumerate(t['m_Children']):todo.append((cp['m_PathID'],path+[i]))
receivers=[]
for o in objs.values():
 if o.type.name!='MonoBehaviour':continue
 t=o.read_typetree();gid=t.get('m_GameObject',{}).get('m_PathID')
 if gid not in paths:continue
 sp=t['m_Script'];script=objs[sp['m_PathID']].read_typetree()
 if script['m_ClassName']!='SignalReceiver':continue
 receivers.append({'source_path_id':str(o.path_id),'object_path':paths[gid],'script':script,'serialized':t})
report={'id':'16199','source':r['source'],'configured_root':r['configured_root'],'receivers':receivers}
(A/'源审计/16199_SignalReceiver原绑定.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False)[:16000])
