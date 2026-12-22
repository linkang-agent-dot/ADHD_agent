"""Freeze an explicitly dispatched transfer from the unstaged original front-half order."""
import argparse,hashlib,json
from datetime import datetime
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--dispatch',required=True,type=Path);ap.add_argument('--count',type=int,required=True);args=ap.parse_args()
ROOT=Path(__file__).resolve().parent.parent;STAGE=ROOT/'美术资产/交付暂存/A主城_20261119'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
write=lambda p,v:p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
dispatch=args.dispatch.resolve();assert dispatch.name.startswith('01a1f32a-4bea-7b42-981d-5548556a8442__')
raw=dispatch.read_bytes();text=raw.decode('utf-8-sig')
assert 'leader linkang-25' in text and '后 50 个' in text and '01a1f316' in text and args.count==50
target=STAGE/'LW_前半_转交后50_0408.json';scope_path=STAGE/'LW_前半_范围与进度.json';scope=read(scope_path)
assert not target.exists(),'Transfer is immutable; use its frozen ID list instead of recalculating'
unstaged=[r for r in scope['records'] if not r['staged_self_review_pass']]
assert len(unstaged)==scope['not_staged_configuration_count'] and len(unstaged)>args.count
tail=unstaged[-args.count:];remaining=unstaged[:-args.count];ids={r['id'] for r in tail}
jobs=read(STAGE/'LW_前半_在途作业.json')['jobs'];blocked={r['id']:r for r in read(STAGE/'LW_前半_阻塞清单.json')['records']}
records=[]
for row in tail:
    related=[{k:j.get(k) for k in ['id','input','native_dir','receipt','backend_state','serial','captured_ids','blocked_ids']} for j in jobs if row['id'] in j.get('ids',[])]
    records.append({**row,'new_execution_owner':'01a1f316-d2da-7420-be35-e7b1cfa90582','existing_jobs':related,'quality_block':blocked.get(row['id'])})
value={'at':datetime.now().astimezone().isoformat(),'authority':'leader2026-11-20 04:08','dispatch':str(dispatch),'dispatch_sha256':hashlib.sha256(raw).hexdigest(),'source_ledger_sha256':scope['source_ledger_sha256'],
 'selection':'Frozen last50 from original ledger order among not staged_self_review_pass at snapshot: original front172 approved80 + self-review pending14 + unstaged78. Pending14 were already staged and are excluded.',
 'unstaged_at_snapshot':len(unstaged),'count':len(tail),'ids':[r['id'] for r in tail],'records':records,'retained_unstaged_ids':[r['id'] for r in remaining],'retained_current_cursor':remaining[0],
 'inflight_policy':'Already running jobs remain managed by 01a1f32a until completion, own package uninstall, verification and lease return. Provide raw inputs/outputs/receipt to new owner; do not submit duplicate jobs. New owner handles transferred GIF exports/review.',
 'scope':'Transfer execution only; original front172 source ledger and earlier approvals remain immutable. Do not touch original back173-344 project/jobs or web.'}
write(target,value)
scope['delegation']={'authority':value['authority'],'manifest':str(target),'owner':'01a1f316-d2da-7420-be35-e7b1cfa90582','ids':value['ids'],'selection':value['selection']}
for row in scope['records']:row['execution_owner']=scope['delegation']['owner'] if row['id'] in ids else scope['owner']
scope.update(retained_execution_count=scope['count']-len(ids),retained_unstaged_ids=value['retained_unstaged_ids'],retained_unstaged_count=len(remaining),retained_current_cursor=remaining[0])
write(scope_path,scope)
print(json.dumps({'transfer':str(target),'transferred_ids':value['ids'],'retained_unstaged_ids':value['retained_unstaged_ids'],'retained_cursor':remaining[0]['id'],'inflight_overlap':[{ 'job':j['id'],'transferred_ids':[s for s in j['ids'] if s in ids]} for j in jobs if j.get('backend_state')=='running' and ids.intersection(j['ids'])]},ensure_ascii=False))
