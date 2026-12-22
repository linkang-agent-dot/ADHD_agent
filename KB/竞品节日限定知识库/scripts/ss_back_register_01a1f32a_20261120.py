"""Persist own exact SS job/capture states without touching producer ledgers."""
import json,sys
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;D=R/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));p=D/'作业.json';d=read(p) if p.exists() else {'jobs':{}}
for batch,job in [('004','20261120-010617-af69eb'),('002','20261120-010651-b61930'),('005','20261120-010909-5edb0c'),('007','20261120-011706-f78b34')]:
 t=read(D/f'后处理接管_原批{batch}.json');d['jobs'][batch]={'native_job':t['native_job'],'native_input':t['native_input'],'encode_job':job,'encode_input':str(E/'导出输入'/f'ss_back_encode_{batch}'),'ids':t['ids'],'owner':'01a1f32a'}
retry=read(D/'原批003重试接管.json');d['jobs'].setdefault('003_retry',{'native_job':'20261120-011407-b6aec1','native_input':retry['retry_input'],'encode_job':None,'ids':retry['ids'],'owner':'01a1f32a','serial':'R52N91BQZ0X'})
d['at']=datetime.now().astimezone().isoformat();p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
scope=read(D/'范围与进度.json');byid={r['id']:r for r in scope['records']}
for group,t in d['jobs'].items():
 receipt=E/'原生作业'/t['native_job']/'out/receipt.json'
 if not receipt.exists():continue
 for r in read(receipt)['runs']:
  if r['id'] not in byid:continue
  own=byid[r['id']]
  own.update(native_job=t['native_job'],encode_job=t['encode_job'],native_captured=bool(r['captured']),native_blocker=r.get('error'))
  if not own['qualified']:own['state']='encoding_original_frames' if r['captured'] else 'blocked_native_diagnostic'
for review_file in D.glob('自验选择_*.json'):
 for sid,reason in read(review_file).get('rejected_visual_ids',{}).items():
  if sid not in byid:continue
  if not byid[sid]['qualified']:byid[sid].update(state='blocked_visual_reframe_or_source_audit',visual_blocker=reason)
scope['at']=d['at'];(D/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8');print(p)
