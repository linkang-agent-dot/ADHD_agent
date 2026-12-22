"""Before every new own SS native job, enforce latest active ownership and the retained37 exception."""
import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent.parent
A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def current_scope():
 shared=A/'分工_SS_20261120.md';assert shared.is_file() and shared.read_text(encoding='utf-8-sig')
 mapping=read(A/'加载映射总账.json')['records'];assert isinstance(mapping,list) and len(mapping)==314
 ordered=[str(r['id']) for r in mapping];assert len(set(ordered))==314
 first=set(ordered[:157]);back=set(ordered[157:]);receipt=A.parent/'SS_后半_01a1f32a/37在途归还LZ_裁定0859_0920.json';retained=set(read(receipt)['delegated_ids']);assert len(retained)==37 and retained<=back
 old=set(read(A/'分工对齐_0952.json')['own_front157_plus_retained37_excluding_approved_ids']);base=set(read(A/'当前执行分工_1110.json')['own_ids']);own=set(read(A/'本窗当前_范围与进度.json')['ids']);assert len(old)==193 and len(base)==173
 final=A/'最终口径_0921.json';completed=set();transferred=set();assignment=A/'bulk004_接回主城_执行覆盖_2018.json'
 if final.exists():
  policy=read(final);completed=set(policy['completed_ids']);latest=A/'已批闭集_最新.json'
  if latest.exists():completed|=set(read(latest)['completed_ids'])
  online=set()
  for receipt in A.parent.parent.parent.glob('SS*线上交付*.json'):
   delivery=read(receipt)
   if delivery.get('result')=='PASS':online|={key.rsplit('-',1)[1] for key in delivery.get('keys',[]) if key.startswith('State_of_Survival-skin-')}
  assert online<=completed,('Fresh online-approved SS IDs absent from local closed ledger; reconcile before any new job or review',sorted(online-completed))
  if assignment.exists():
   change=read(assignment)
   if change['active']:
    snapshot=Path(change['source_receipt_snapshot']);assert hashlib.sha256(snapshot.read_bytes()).hexdigest()==change['source_receipt_snapshot_sha256'];transferred=set(change['transferred_unapproved_ids'])-completed;assert transferred<=set(policy['own_ids'])
  technical=A/'技术15_让渡01a1f6a7_2200_执行覆盖.json'
  if technical.exists():
   transfer=read(technical)
   if transfer['active']:
    source=Path(transfer['authority_source']);assert hashlib.sha256(source.read_bytes()).hexdigest()==transfer['authority_source_sha256']
    more=set(transfer['transferred_unapproved_ids']);assert len(more)==15 and more<=set(policy['own_ids'])
    transferred|=more-completed
  active=set(policy['own_ids'])-completed-transferred;retained-=completed|transferred;assert active==base-completed-transferred and not active&completed and active==own
 else:
  correction=A/'bulk004_0906_禁发与交回.json';excluded=set(read(correction)['ids']) if correction.exists() else set();assert excluded<=retained
  active=base-excluded;retained-=excluded;assert len(active)==173-len(excluded) and active==own
 assert active<=old
 assert retained<=active and active-first==retained
 return {'first':first,'back':back,'retained':retained,'active':active,'completed':completed,'released':old-active,'shared_doc':str(shared),'shared_doc_sha256':hashlib.sha256(shared.read_bytes()).hexdigest(),'retained_receipt':str(receipt),'transferred_unapproved':transferred,'assignment_overlay':str(assignment) if assignment.exists() else None}
def validate_ids(ids):
 ids=[str(i) for i in ids];assert ids and len(ids)==len(set(ids))
 progress=read(A/'本窗当前_范围与进度.json')
 if progress.get('workline_closed'):
  closure=Path(progress['closure_manifest']);assert hashlib.sha256(closure.read_bytes()).hexdigest()==progress['closure_manifest_sha256']
  decision=read(closure);authority=Path(decision['authority']);assert hashlib.sha256(authority.read_bytes()).hexdigest()==decision['authority_sha256']
  assert decision['workline_closed'] is True
  raise AssertionError('leader0300_workline_closed: construction backlog is not permission to submit a new native job or review; explicit new dispatch required')
 scope=current_scope()
 assert not set(ids)&scope['completed'],('SS globally approved and completed; no encoding, review or recount',sorted(set(ids)&scope['completed']))
 foreign=set(ids)-scope['active'];assert not foreign,('SS ownership denied; no new foreign or delegated ID',sorted(foreign))
 assert not ((set(ids)&scope['back'])-scope['retained']),('New back-half ID outside retained37',ids)
 return {'ids':ids,'own_scope':len(scope['active']),'retained_back_count':len(scope['retained']),'original_retained37_count':37,'shared_doc':scope['shared_doc'],'shared_doc_sha256':scope['shared_doc_sha256'],'passed':True}
def validate_input(source):
 batch=read(Path(source)/'batch.json');return validate_ids([r['id'] for r in batch['runs']])
if __name__=='__main__':
 from datetime import datetime
 scope=current_scope();done={r['id'] for r in read(A/'manifest.json')['records']};pending=read(Path(read(A/'当前剩余.json')['manifest']))['records'];byid={r['id']:r for r in pending}
 allowed=validate_ids(['29200668','29200712']);negative=[]
 for label,sid in [('foreign_back',sorted(scope['back']-scope['retained'])[0]),('released_front',sorted(scope['released'])[0])]:
  try:validate_ids([sid])
  except AssertionError:negative.append({'case':label,'id':sid,'rejected':True})
  else:raise AssertionError(('Scope negative case erroneously allowed',label,sid))
 records=[{'id':sid,'state':'self_verified_pending_leader' if sid in done else 'blocked','blocker':None if sid in done else byid[sid]['blocker']} for sid in sorted(scope['retained'])]
 out=A/'派单对齐_0859补达.json';assert not out.exists();report={'at':datetime.now().astimezone().isoformat(),'dispatch':'leader2026-11-20 08:59 received late; retain37, forbid new back-half IDs','latest_active_scope':173,'retained37':records,'retained_self_verified_count':len(scope['retained']&done),'retained_remaining_count':len(scope['retained']-done),'prepared_VN2_scope_check':allowed,'scope_negative_checks':negative,'shared_doc_sha256':scope['shared_doc_sha256'],'count_events_added':0,'ownership_changed':False,'new_job_started':False};out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in report.items() if k!='retained37'},ensure_ascii=False))
