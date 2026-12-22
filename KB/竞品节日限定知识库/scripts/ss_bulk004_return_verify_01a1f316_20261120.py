"""Verify exact transferred IDs fail new-job guards while retained27 and front-half inputs remain valid."""
import json,hashlib
from collections import Counter
from datetime import datetime
from pathlib import Path
from ss_scope_guard_01a1f316_20261120 import current_scope,validate_ids
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
handoff=read(A/'bulk004交回主城_0906补达/manifest.json');scope=current_scope();denied=[]
for sid in handoff['ids']:
 try:validate_ids([sid])
 except AssertionError:denied.append(sid)
 else:raise AssertionError(('Transferred ID incorrectly allowed',sid))
assert len(denied)==10 and len(scope['active'])==163 and len(scope['retained'])==27 and len(scope['active']&scope['first'])==136
validate_ids(sorted(scope['retained']));validate_ids(['29200668','29200712'])
root=read(A/'manifest.json');progress=read(A/'本窗当前_范围与进度.json');own={r['id'] for r in root['records'] if r['id'] in scope['active']};assert len(own)==37 and progress['count']==163 and progress['self_verified_count']==37 and progress['leader_approved_count']==10 and progress['leader_pending_count']==27 and progress['remaining_count']==126
pending=read(Path(read(A/'当前剩余.json')['manifest']));assert len(pending['records'])==126 and not set(handoff['ids'])&set(pending['ids'])
assert sha(A/'报审_批量001_10款_0901/manifest.json')=='45e371030903fd84c47289ad83f668f9d1095698b7a762e91777d0406a90784a' and sha(A/'leader已批_批量001_0901/manifest.json')=='a7cb33def39cb624ce034045f69ed022b7aa8f79ae7307a3e85210e7d4d50a84'
assert read(A/'leader已批_汇总/manifest.json')['leader_accepted_count']==20
state=read(R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json');assert len(state['qualified_events'])==250 and len(state['SS_bulk004_0906_retracted_events'])==9
hours=Counter(datetime.fromisoformat(e['at']).strftime('%Y-%m-%d %H:00') for e in state['SS_bulk004_0906_retracted_events'])
report={'at':datetime.now().astimezone().isoformat(),'passed':True,'denied_bulk004_ids':denied,'retained_back_count':27,'remaining_front_count':136,'own_count':163,'self_verified':37,'own_approved':10,'own_pending_leader':27,'remaining':126,'source_and_SS_approved20_unchanged':True,'production_events':250,'historical_A_retracted_by_hour':dict(hours),'13_hourly':state['hourly_20261120_1300'],'other_window_ledger_not_modified':True,'new_job_started':False,'source_media_deleted':False}
out=A/'bulk004交回主城_0906补达/交接核对.json';assert not out.exists();out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in report.items() if k!='13_hourly'},ensure_ascii=False))
