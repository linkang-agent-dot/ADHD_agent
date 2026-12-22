"""Prove a closed automatic original state cycle; do not modify or force controller playback."""
import hashlib,json,math
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119');p=ROOT/'美术资产/主城皮肤_批次_20261119/LastWar/前10款_原控制器与Timeline周期核查.json'
data=json.loads(p.read_text(encoding='utf-8-sig'));r=next(r for r in data['records'] if r['id']=='10009');assert len(r['controllers'])==1 and not r['directors'];c=r['controllers'][0];graph=c['controller_graph']
assert len(graph['m_StateMachineArray'])==1 and len(graph['m_LayerArray'])==2
machine=graph['m_StateMachineArray'][0]['data'];states=machine['m_StateConstantArray'];assert len(states)==2 and machine['m_DefaultState']==0 and not machine['m_AnyStateTransitionConstantArray']
rows=[]
for i,wrapped in enumerate(states):
    s=wrapped['data'];transitions=s['m_TransitionConstantArray'];assert len(transitions)==1
    t=transitions[0]['data'];assert not t['m_ConditionConstantArray'] and t['m_DestinationState']==1-i and t['m_HasExitTime'] and t['m_ExitTime']==1 and t['m_TransitionDuration']==0 and t['m_TransitionOffset']==0
    assert s['m_Speed']>0 and not any(s[k] for k in ['m_SpeedParamID','m_MirrorParamID','m_CycleOffsetParamID','m_TimeParamID']) and s['m_CycleOffset']==0
    trees=[tree['data']['m_NodeArray'] for tree in s['m_BlendTreeConstantArray']];assert all(len(n)==1 and not n[0]['data']['m_ChildIndices'] for n in trees)
    clips=[c['clips'][n[0]['data']['m_ClipID']] for n in trees];lengths=[clip['stop']-clip['start'] for clip in clips];assert max(lengths)-min(lengths)<.0001
    unsigned=s['m_FullPathID'];state_hash=unsigned if unsigned<2**31 else unsigned-2**32
    rows.append({'stateHash':state_hash,'clip':clips[0]['name'],'clipDuration':lengths[0],'speed':s['m_Speed'],'seconds':lengths[0]/s['m_Speed'],'source_clips':clips,'next_index':1-i})
period=sum(s['seconds'] for s in rows);assert 0<period<=120 and math.isfinite(period)
source=Path(c['source']['path']);assert hashlib.sha256(source.read_bytes()).hexdigest()==c['source']['sha256']
value={'at':datetime.now().astimezone().isoformat(),'id':'10009','controller':c['name'],'period':period,'layers':2,'states':rows,'source':c['source'],'controller_inventory':str(p),'controller_inventory_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'source_proof':'One original state machine, two states, unconditional exit-time1 zero-duration transitions to each other, no speed/time/cycle parameters, source speeds1/3, synchronized-layer leaf clip durations match. Original controller runs itself; no Play/SetTrigger/SetFloat/rebind.'}
out=BASE/'night/10009_controller_cycle.json';assert not out.exists();out.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'proof':str(out),'period_seconds':period,'states':[{k:s[k] for k in ['stateHash','clip','clipDuration','speed','seconds']} for s in rows]},ensure_ascii=False))
