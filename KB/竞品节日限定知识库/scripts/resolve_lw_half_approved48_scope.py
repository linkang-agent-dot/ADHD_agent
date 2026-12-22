"""Resolve a rolling source manifest via the producer's48-item checkpoint."""
import json
from datetime import datetime
from pathlib import Path
from gallery_external_media import sha
A=Path(__file__).resolve().parent.parent/'美术资产';E=A/'网页验收_LW后半明确8_20261120';out=A/'LW后半48_批准范围冻结_20261120';out.mkdir(exist_ok=True)
packet=json.loads((E/'attachment.json').read_text(encoding='utf-8'));source=Path(packet['immutable_manifest']);master=json.loads(source.read_text(encoding='utf-8'))
producer=Path(r'C:\ADHD_agent\CodexDispatch\reports\01a1f316-d2da-7420-be35-e7b1cfa90582.md')
line=next(s for s in producer.read_text(encoding='utf-8').splitlines() if '2026-11-20 00:51' in s and '累计48配置/48独立原根' in s and '新增J5' in s)
report_snapshot=out/'producer_0051_checkpoint.txt';report_snapshot.write_text(line+'\n',encoding='utf-8')
leader=Path(r'C:\ADHD_agent\CodexDispatch\drafts\20261120_0055_夜班_接库LW后半48.md');leader_snapshot=out/'leader_0052_dispatch.md';leader_snapshot.write_bytes(leader.read_bytes());assert '48 配置/48 外观' in leader_snapshot.read_text(encoding='utf-8')
j5=[r for r in master['records'] if '清晰批J_五根_r6' in r['cover']['path']];assert {r['id'] for r in j5}=={'16195','16196','16197','16198','16200'}
cutoff=max(datetime.fromisoformat(r['reviewed_at']) for r in j5)
approved=[r for r in master['records'] if datetime.fromisoformat(r['reviewed_at'])<=cutoff]
assert len(approved)==48 and len({r['configured_root'] for r in approved})==48 and approved[-1]['id']=='16200'
already=set(packet['keys']);assert already.issubset({r['key'] for r in approved})
remaining=[r for r in approved if r['key'] not in already];assert len(remaining)==40
scope={'result':'RESOLVED_FROM_CHECKPOINT','at':datetime.now().astimezone().isoformat(),'method':'Producer00:51 states43 prior +J5 =48; leader immediately approves this48-item delivery. Frozen source review timestamps select that unique checkpoint, not the rolling later total.',
 'authority':{'producer_checkpoint':str(report_snapshot),'producer_checkpoint_SHA':sha(report_snapshot),'leader_dispatch':str(leader_snapshot),'leader_dispatch_SHA':sha(leader_snapshot)},
 'source_manifest_snapshot':str(source),'source_manifest_snapshot_SHA':sha(source),'source_records_at_snapshot':len(master['records']),
 'cutoff':cutoff.isoformat(),'approved_ids':[r['id'] for r in approved],'approved_keys':[r['key'] for r in approved],'already_published_keys':sorted(already),'remaining_keys':[r['key'] for r in remaining],
 'excluded_later_ids':[r['id'] for r in master['records'] if r['key'] not in {v['key'] for v in approved}], 'records':approved}
p=out/'approved_scope.json';p.write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
for n,rows in enumerate([remaining[:20],remaining[20:]],2):
 (out/f'part{n}_keys.json').write_text(json.dumps({'scope':str(p),'scope_SHA':sha(p),'keys':[r['key'] for r in rows]},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':scope['result'],'approved':48,'existing':8,'remaining':40,'J5_ids':[r['id'] for r in j5],'last_id':'16200','scope':str(p)},ensure_ascii=False))
