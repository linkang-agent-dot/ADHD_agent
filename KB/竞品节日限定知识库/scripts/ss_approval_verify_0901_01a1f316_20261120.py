"""Bounded approval reconciliation: exact frozen versions, flags, live counts, unchanged production events."""
import hashlib,json
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
S=A/'报审_批量001_10款_0901/manifest.json';F=A/'leader已批_批量001_0901/manifest.json';assert sha(S)=='45e371030903fd84c47289ad83f668f9d1095698b7a762e91777d0406a90784a';assert sha(F)=='a7cb33def39cb624ce034045f69ed022b7aa8f79ae7307a3e85210e7d4d50a84'
source=read(S);formal=read(F);aggregate=read(A/'leader已批_汇总/manifest.json');root=read(A/'manifest.json');progress=read(A/'本窗当前_范围与进度.json');statefile=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(statefile)
assert not source['ready_for_gallery'] and formal['ready_for_gallery'] and formal['new_A_B_C']==[0,0,0];assert aggregate['configuration_count']==20 and len(aggregate['records'])==20 and all(r['ready_for_gallery'] and r['leader_verdict']=='通过' for r in aggregate['records'])
for s in aggregate['approval_sources']:assert sha(Path(s['manifest']))==s['sha256']
original={r['id']:r for r in source['records']};live={r['id']:r for r in root['records']}
for rec in formal['records']:
 old=original[rec['id']];assert rec['combined_media_sha256']==old['combined_media_sha256']==live[rec['id']]['combined_media_sha256'];assert rec.get('warnings')==old.get('warnings')
 for key in ['cover','detail','mp4','original_frames']:assert rec[key]==old[key]
assert root['leader_accepted_count']==20 and root['own_assigned_leader_approved_count']==10 and root['own_assigned_leader_pending_count']==36
assert progress['count']==173 and progress['self_verified_count']==46 and progress['leader_approved_count']==10 and progress['leader_pending_count']==36 and progress['remaining_count']==127
assert len(state['qualified_events'])==259 and state['SS_leader_approved_count']==20
state['phase']='SS当前173：自验46中10已批36待批，余127；SS累计含原首10共20已批。V9两根已编译/冻结，但mac13空间低于3GiB，无新job/无安装；网页未动。';state['checkpoint_at']=datetime.now().astimezone().isoformat();statefile.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
pointer=A/'当前剩余.json';p=read(pointer);p['current_approval_status']={'at':state['checkpoint_at'],'approved_total_including_first10':20,'own_self_verified':46,'own_approved':10,'own_pending_leader':36,'remaining':127,'approved_manifest':str(A/'leader已批_汇总/manifest.json'),'frozen_remaining_snapshots_not_rewritten':True};pointer.write_text(json.dumps(p,ensure_ascii=False,indent=2),encoding='utf-8')
result={'at':state['checkpoint_at'],'passed':True,'source_frozen_SHA256':sha(S),'approved_batch_SHA256':sha(F),'approved_total':20,'own_approved':10,'own_pending_leader':36,'remaining':127,'media_and_source_report_unchanged':True,'production_events_unchanged':259,'new_A_B_C':[0,0,0]};out=A/'leader已批_批量001_0901/登记核对.json';assert not out.exists();out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
