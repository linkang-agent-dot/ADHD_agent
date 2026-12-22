"""Validate an original unconditional Animator state cycle, rather than forcing its first clip to1."""
import hashlib,json,math
from pathlib import Path
def verify_original_fsm(times,state,cfg,proofs):
 entries=[e for e in proofs if e['controller_name']==state['controller']];assert len(entries)==1
 e=entries[0];p=Path(e['tree']);assert hashlib.sha256(p.read_bytes()).hexdigest()==e['tree_sha256']
 assert e['source_sha256'] in {b['sha256'] for b in cfg['bundles']}
 assert e['original_animator_fields']['m_Enabled']
 tree=json.loads(p.read_text(encoding='utf-8'));assert tree['m_Name']==state['controller'];ms=tree['m_Controller']['m_StateMachineArray'];assert len(ms)==1
 machine=ms[0]['data'];assert not machine['m_AnyStateTransitionConstantArray'];states=[r['data'] for r in machine['m_StateConstantArray']];byhash={s['m_FullPathID']:s for s in states};assert len(byhash)==len(states)
 edges={};default=states[machine['m_DefaultState']]['m_FullPathID']
 for s in states:
  assert s['m_Speed']==1 and not s['m_SpeedParamID'] and not s['m_TimeParamID']
  for t in s['m_TransitionConstantArray']:
   t=t['data'];assert not t['m_ConditionConstantArray'] and t['m_HasExitTime'] and t['m_HasFixedDuration'];dest=states[t['m_DestinationState']]['m_FullPathID'];assert (s['m_FullPathID'],dest) not in edges;edges[s['m_FullPathID'],dest]=t
 seq=[(t['time'],s) for t in times for s in t['animators'] if s['path']==state['path']];assert len(seq)==len(times) and seq[0][1]['state']&0xffffffff==default
 seen=set();observed=set();segments=[];current=[]
 for point in seq:
  tm,s=point;key=s['state']&0xffffffff;assert key in byhash and s['enabled'] and s['speed']==1 and s['length']>0;seen.add(key)
  if current:
   prevtime,prev=current[-1];pk=prev['state']&0xffffffff
   if key!=pk or s['normalizedTime']<prev['normalizedTime']-.001:
    assert (pk,key) in edges,('Transition absent in original controller',pk,key);tr=edges[pk,key];step=1/cfg['fps']/prev['length'];assert tr['m_ExitTime']-2*step<=prev['normalizedTime']<=tr['m_ExitTime']+tr['m_TransitionDuration']/prev['length']+2*step;observed.add((pk,key));segments.append(current);current=[]
  current.append(point)
 if current:segments.append(current)
 for segment in segments:
  if len(segment)<2:continue
  first,last=segment[0],segment[-1];expected=(last[0]-first[0])/first[1]['length'];delta=last[1]['normalizedTime']-first[1]['normalizedTime'];tolerance=max(.0001,2/cfg['fps']/first[1]['length']);assert delta>0 and abs(delta-expected)<=tolerance,('Original FSM clock progression mismatch',delta,expected)
 if edges:assert seen==set(byhash) and observed==set(edges),('Original full state cycle incomplete',sorted(set(byhash)-seen),sorted(set(edges)-observed))
 else:
  assert len(states)==1;delta=seq[-1][1]['normalizedTime']-seq[0][1]['normalizedTime'];assert delta>=min(1,(len(times)-2)/cfg['fps']/state['length'])-.02
 return {'source_controller_tree_sha256':e['tree_sha256'],'source_bundle_sha256':e['source_sha256'],'source_state_count':len(states),'observed_state_count':len(seen),'source_unconditional_edges':len(edges),'observed_original_edges':len(observed),'original_complete_FSM_cycle':bool(edges),'first_clip_not_forced_to_full_normalized1':True}
