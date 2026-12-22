"""Bind original25 Santa controller transitions to its own immutable capture; encode25 only."""
import json,os,shutil,hashlib
from datetime import datetime
from pathlib import Path
S=Path(__file__).resolve().parent
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120')
D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
job='20261120-054149-a4e111';sid='29200025'
diag=E/'原时钟诊断'/sid/job
source=read(diag/'原控制器与实录状态序列.json')
assert source['id']==sid and source['job']==job
original=next(r for r in source['records'] if r['controller_name']=='ctl_citybuilding_stronghold_christmas_santa')
controller=Path(original['controller_object_tree'])
assert sha(Path(original['original_controller_source_path']))==original['original_controller_source_sha256']
tree=read(controller);machine=tree['m_Controller']['m_StateMachineArray'][0]['data']
states=[r['data'] for r in machine['m_StateConstantArray']]
assert machine['m_DefaultState']==0
edges={}
for index in (0,2):
 state=states[index];assert not state['m_Loop'] and state['m_Speed']==1
 trs=state['m_TransitionConstantArray'];assert len(trs)==1
 t=trs[0]['data']
 assert t['m_HasExitTime'] and t['m_ExitTime']==1 and t['m_TransitionDuration']==0 and t['m_TransitionOffset']==0 and not t['m_ConditionConstantArray']
 edges[state['m_FullPathID']]=states[t['m_DestinationState']]['m_FullPathID']
assert edges=={1886490859:3829980207,3829980207:1886490859}
folder=E/'原生作业'/job/'out'/sid/'cycle'
times=[json.loads(x) for x in (folder/'frames.jsonl').read_text(encoding='utf-8').splitlines()]
path='stronghold_dress_up_christmas_01_kingdom(Clone)/anim/chimney/fbx_citybuilding_stronghold_christmas_santa'
values=[next(a for a in t['animators'] if a['path']==path) for t in times]
changes=[];same_errors=[];transition_errors=[]
for i,(a,b) in enumerate(zip(values,values[1:]),1):
 assert a['enabled'] and b['enabled'] and a['speed']==b['speed']==1
 if a['state']==b['state']:
  same_errors.append(abs((b['normalizedTime']-a['normalizedTime'])*a['length']-1/12))
 else:
  assert edges[a['state']&0xffffffff]==b['state']&0xffffffff
  expected=(a['normalizedTime']-1)*a['length']+1/12
  actual=b['normalizedTime']*b['length']
  transition_errors.append(abs(expected-actual))
  changes.append(dict(frame=i,from_state=a['state'],to=b['state'],source_exit_time=1,expected_overshoot_seconds=expected,actual_destination_clock_seconds=actual))
assert len(times)==240 and len(changes)==3
assert [values[0]['state']]+[r['to'] for r in changes]==[1886490859,-464987089,1886490859,-464987089]
assert max(same_errors)<.0001 and max(transition_errors)<.0001
native=E/'原生输入/ss_back_unknown4_r9_keepawake'
proof=dict(id=sid,native_job=job,exact_path=path,controller=tree['m_Name'],source_controller_bundle=original['original_controller_source_path'],source_controller_bundle_sha256=original['original_controller_source_sha256'],source_controller_tree_sha256=sha(controller),source_controller_edges=edges,probe_sha256=sha(folder/'probe.json'),frames_jsonl_sha256=sha(folder/'frames.jsonl'),request_sha256=sha(native/'requests'/(sid+'-cycle.json')),transitions=changes,max_same_state_clock_error_seconds=max(same_errors),max_transition_overshoot_error_seconds=max(transition_errors),original_full_controller_cycle_observed=True,original_pixels_or_timing_changed=False,reason='Original nonloop A exits at authored1 between12fps samples. A→B→A→B plus exact time continuity proves the complete original controller cycle; .9765625 last sampled A is expected. No forced state, replay, speed or pixels changed.')
P=diag/'原ExitTime1_12fps跨帧时钟证明.json';assert not P.exists()
P.write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
src=E/'导出输入/ss_back_encode_own_unknown4_r9'
out=E/'导出输入/ss_back_encode_own_unknown25_post'
assert not out.exists();shutil.copytree(src,out,copy_function=os.link)
shutil.copyfile(P,out/'original_transition_clock_proof.json')
worker=out/'encode.py';s=worker.read_text(encoding='utf-8')
anchor="for row_index,run in enumerate(batch['runs']):";assert s.count(anchor)==1
s=s.replace(anchor,"for row_index,run in enumerate(r for r in batch['runs'] if r['id']=='29200025'):")
old="if state['enabled'] and state['speed']>0 and state['length']>0:assert delta>=min(1,(len(times)-2)/cfg['fps']/state['length'])-.02,('Original Animator clock incomplete',state['path'],delta)"
assert s.count(old)==1
new="""if state['enabled'] and state['speed']>0 and state['length']>0:
    if sid=='29200025' and state['path']=='stronghold_dress_up_christmas_01_kingdom(Clone)/anim/chimney/fbx_citybuilding_stronghold_christmas_santa':
     cp=read(Path('original_transition_clock_proof.json'));assert read(Path('source_job.json'))['job']==cp['native_job'] and sha(folder/'probe.json')==cp['probe_sha256'] and sha(folder/'frames.jsonl')==cp['frames_jsonl_sha256'] and sha(Path('requests')/(sid+'-cycle.json'))==cp['request_sha256'] and cp['original_full_controller_cycle_observed'] and cp['max_same_state_clock_error_seconds']<.0001 and cp['max_transition_overshoot_error_seconds']<.0001;animator_clocks[-1]['original_ExitTime1_transition_proof']=cp
    else:assert delta>=min(1,(len(times)-2)/cfg['fps']/state['length'])-.02,('Original Animator clock incomplete',state['path'],delta)"""
s=s.replace(old,new);compile(s,str(worker),'exec')
tmp=out/'encode.py.new';tmp.write_text(s,encoding='utf-8');os.replace(tmp,worker)
takeover=dict(at=datetime.now().astimezone().isoformat(),original_batch='own_unknown25_post',native_job=job,native_input=str(native),ids=[sid],source_native_ids=[r['id'] for r in read(native/'batch.json')['runs']],postprocessing_owner='01a1f32a',upstream_encode_job_at_claim='20261120-054611-351680',policy='New25-only postprocess from original4 immutable capture; original4 registry/frozen44/45 remain unchanged; no recapture or recount.')
T=D/'后处理接管_原批own_unknown25_post.json';assert not T.exists();T.write_text(json.dumps(takeover,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(proof=str(P),input=str(out),clock_errors=[max(same_errors),max(transition_errors)],new_qualified_count=0),ensure_ascii=False))
