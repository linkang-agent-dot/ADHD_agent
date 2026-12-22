"""Owned active gaps from exact-source capabilities and latest native receipts, never count candidates."""
import json
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316';C=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\half_01a1f316')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
scope={r['id']:r for r in read(A/'范围与避撞.json')['records']};done={r['id'] for r in read(A/'manifest.json')['records']};gaps={};cap=read(C/'own_capabilities.json')
for r in cap['records']:
 sid=r['id'];count=scope[sid]['component_counts'].get('PlayableDirector',0)
 if sid in done:continue
 if r['unsupported'] or count!=1:
  gaps[sid]={'id':sid,'ordinal':r['ordinal'],'status':'original_component_or_topology_not_supported','reason':'原组件预检未启用：'+','.join(r['unsupported']) if r['unsupported'] else '原PlayableDirector数量='+str(count)+'，当前单导演宿主不覆盖；不删除原导演凑数','source_scripts':r['scripts'],'source_directors':count,'original_source_present':True,'qualified':False}
latest={}
for receipt_path in (A/'原生暂存').glob('*/out/receipt.json'):
 receipt=read(receipt_path);job=receipt.get('job') or ''
 for r in receipt.get('runs',[]):
  sid=r['id']
  if sid not in latest or job>latest[sid][0]:latest[sid]=(job,r,receipt_path)
for sid,(job,row,path) in latest.items():
 if sid in done or row.get('captured'):continue
 error=row.get('error','No completed original native interval');probe=path.parent/sid/'failure-outputs/probe.json'
 if probe.is_file():error=read(probe).get('error') or error
 gaps[sid]={'id':sid,'ordinal':scope[sid]['ordinal'],'status':'native_producer_blocked','reason':error,'source_job':job,'receipt':str(path),'original_source_present':True,'qualified':False}
for p in sorted(A.glob('*/manifest.json'),key=lambda p:read(p).get('at','')):
 for row in read(p).get('records',[]):
  sid=row['id'];review=row.get('self_visual_review','')
  if sid not in done and review.startswith('pending: '):gaps[sid]={'id':sid,'ordinal':scope[sid]['ordinal'],'status':'visual_quality_pending','reason':review,'candidate_manifest':str(p),'original_source_present':True,'qualified':False}
for p in A.glob('*/原证据/excluded_runs.json'):
 excluded=read(p)
 for sid in excluded['ids']:
  if sid not in done:gaps[sid]={'id':sid,'ordinal':scope[sid]['ordinal'],'status':'final_native_frame_gate_blocked','reason':excluded['reason'],'evidence':str(p),'receipt':excluded['native_receipt'],'original_source_present':True,'qualified':False}
book={'at':datetime.now().astimezone().isoformat(),'owner':'01a1f316','scope':'active gaps only; old failed receipts retained; no missing-original-resource claim','records':sorted(gaps.values(),key=lambda r:r['ordinal'])}
(A/'阻塞清单.json').write_text(json.dumps(book,ensure_ascii=False,indent=2),encoding='utf-8');(A/'原组件能力审计.json').write_text(json.dumps(cap,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'active_gaps':len(gaps),'ids':list(gaps)},ensure_ascii=False))
