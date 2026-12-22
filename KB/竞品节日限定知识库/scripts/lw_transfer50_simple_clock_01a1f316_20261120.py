"""Read original Default state clock evidence, without altering playback or acceptance."""
import json,sys,warnings,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent.parent
A=R/'美术资产/交付暂存/A主城_20261119/LW_前半让渡_01a1f316'
N=Path('E:/CompetitorRender/LWFrontTransfer_01a1f316_20261120/原生暂存/Simple_0408/out')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1'
warnings.filterwarnings('ignore',message='No valid Unity version found.*')
scope={r['id']:r for r in read(A/'范围与避撞.json')['records']}
rows=[]
for run in read(N/'receipt.json')['runs']:
 sid=run['id'];folder=N/sid/'cycle';ts=[json.loads(s) for s in (folder/'frames.jsonl').read_text(encoding='utf-8').splitlines()];states=[];done=read(folder/'done.json')
 for state in ts[0].get('simpleStates',[]):
  samples=[s for frame in ts for s in frame.get('simpleStates',[]) if s['path']==state['path']]
  times=[s['time'] for s in samples]
  states.append(dict(state,sampled_min=min(times),sampled_max=max(times),playing_frames=sum(bool(s['playing']) for s in samples),clock_gate_pass=max(times)-min(times)>=state['length']-2/done['fps']))
 source=Path(scope[sid]['source']['path']);assert hashlib.sha256(source.read_bytes()).hexdigest()==scope[sid]['source']['sha256']
 env=UnityPy.load(source.read_bytes());objects={o.path_id:o for o in env.objects};original=[]
 transforms={o.path_id:o.read_typetree() for o in env.objects if o.type.name=='Transform'}
 root=next(pid for pid,t in transforms.items() if str(t['m_GameObject']['m_PathID'])==str(scope[sid]['root_path_id']))
 paths={};todo=[(root,[])]
 while todo:
  pid,names=todo.pop();t=transforms[pid];gid=t['m_GameObject']['m_PathID'];names=names+[objects[gid].read_typetree()['m_Name']];paths[gid]='/'.join(names)
  todo.extend((c['m_PathID'],names) for c in t['m_Children'])
 for o in env.objects:
  if o.type.name!='MonoBehaviour':continue
  t=o.read_typetree();sp=t.get('m_Script',{})
  if sp.get('m_FileID') or not sp.get('m_PathID'):continue
  gid=t.get('m_GameObject',{}).get('m_PathID')
  if gid in paths and objects[sp['m_PathID']].read_typetree().get('m_ClassName')=='SimpleAnimation':
   go=objects[gid].read_typetree();assert any(x.get('component',x).get('m_PathID')==o.path_id for x in go['m_Component'])
   original.append({'path_id':str(o.path_id),'relative_path':paths[gid],'serialized_fields':t})
 for state in states:
  match=[o for o in original if state['path']=='OriginalTypeActivationGate/'+o['relative_path']];assert len(match)==1
  state['original_enabled']=bool(match[0]['serialized_fields']['m_Enabled'])
  state['source_component_path_id']=match[0]['path_id']
  state['source_state_gate_pass']=state['clock_gate_pass'] if state['original_enabled'] else state['sampled_min']==state['sampled_max']==0 and state['playing_frames']==0
  state['gate']='original enabled Default advances' if state['original_enabled'] else 'original serialized disabled component remains stopped; dynamic preview is original Timeline/PS, not this disabled clip'
 rows.append({'id':sid,'captured':run['captured'],'frames':len(ts),'states':states,'original_serialized_simple':original,'clock_gate_pass':bool(states) and all(s['clock_gate_pass'] for s in states),'source_state_gate_pass':bool(states) and all(s['source_state_gate_pass'] for s in states),'source_sha256':scope[sid]['source']['sha256'],'source_job':'20261119-205253-e06037','evidence':str(folder/'frames.jsonl'),'frames_jsonl_sha256':hashlib.sha256((folder/'frames.jsonl').read_bytes()).hexdigest(),'qualified':False})
p=A/'源审计/Simple五根_原Default时钟.json';p.write_text(json.dumps({'records':rows,'source_unchanged':True},ensure_ascii=False,indent=2),encoding='utf-8')
for r in rows:print(json.dumps({'id':r['id'],'source_state_gate_pass':r['source_state_gate_pass'],'states':r['states']},ensure_ascii=False))
