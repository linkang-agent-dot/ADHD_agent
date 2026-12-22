"""Reconcile only our fixed front50; never rewrite frozen review manifests or the website."""
import argparse,json,hashlib
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;T=R/'美术资产/交付暂存/A主城_20261119/LW_前半让渡_01a1f316';E=Path('E:/CompetitorRender/LWFrontTransfer_01a1f316_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
ap=argparse.ArgumentParser();ap.add_argument('--final',action='store_true');args=ap.parse_args();now=datetime.now().astimezone().isoformat()
registry=read(T/'作业登记.json');jobs=registry['native_jobs']
for sid,job,serial in [('16068','20261119-211126-dfd1f3','22X0219724008559'),('16095','20261119-211158-65a675','S9H0221902005147')]:
 if not any(j['job']==job for j in jobs):jobs.append({'job':job,'group':'Wide'+sid,'ids':[sid],'input':str(E/'原生输入'/('lw_half_01a1f316_'+sid+'_'+sid+'_front50WideR2_0408')),'native':str(E/'原生暂存'/('Wide'+sid+'_R2')/'out'),'serial':serial,'host':'R8','returned':False})
lease=read(Path('C:/ADHD_agent/KB/方法论/活动程序开发/X3云Unity接入_20261117/awm_device_lease.json'))
audits={}
for p in (E/'_temp').glob('*_全帧门禁.jsonl'):
 rows=[json.loads(line) for line in p.read_text(encoding='utf-8-sig').splitlines() if line.strip()]
 for row in rows:audits[(p.stem.replace('_全帧门禁',''),row['id'])]=(row,str(p))
latest={};unreturned=[]
for j in jobs:
 n=Path(j['native']);receipt=n/'receipt.json';verify=n.parent/'source_verify.json'
 if receipt.is_file():
  receipt_data=read(receipt);assert read(verify)['matches'];assert receipt_data['uninstall'].strip()=='Success' and receipt_data['viewer_present_after'] is False
  j['returned']=any(x.get('ended_job')==j['job'] and x.get('state_after')=='released' for x in lease['history'])
  j.update(source_verify=str(verify),uninstall_receipt=str(receipt))
  for run in receipt_data['runs']:
   assert run['id'] in j['ids'];latest[run['id']]=(j,run)
 if not j['returned']:unreturned.append(j['job'])
write(T/'作业登记.json',registry)
scope=read(T/'范围与避撞.json');progress=read(T/'让渡进度.json');qualified={r['id']:r for r in read(T/'manifest.json')['records']};cap={r['id']:r for r in progress['source_blocked']}
records=[];counts={'leader_approved':0,'self_verified_pending_leader':0,'blocked':0,'pending':0}
for source in scope['records']:
 sid=source['id'];row={'id':sid,'key':source['key'],'configured_root':source['configured_root'],'source':source['source'],'ready_for_gallery':False,'website_modified':False}
 if sid in qualified:
  q=qualified[sid];assert q['qualified'];accepted=q.get('ready_for_gallery') and q.get('leader_verdict')=='passed';row.update(status='leader_approved' if accepted else 'self_verified_pending_leader',qualified=True,ready_for_gallery=bool(accepted),reason='leader按冻结精确ID及媒体SHA放行' if accepted else '原根/原时序/完整区间和实际高光GIF自验通过，等待leader精确ID放行',delivery_manifest=str(T/'leader已批_汇总/manifest.json') if accepted else str(T/'manifest.json'),cover=q['cover'],source_job=q['source_job'])
  if accepted:row['leader_acceptance_receipt']=q['leader_acceptance_receipt']
  for key in ('display_label','display_warnings','retake_pending','visual_caveat'):
   if key in q:row[key]=q[key]
 elif sid in cap:row.update(status='blocked',qualified=False,reason=cap[sid]['reason'],source_component_gap=cap[sid],evidence=str(T/'源审计/own_capabilities.json'))
 elif sid in latest:
  j,run=latest[sid];row.update(source_job=j['job'],native_receipt=str(Path(j['native'])/'receipt.json'),qualified=False)
  if not run.get('captured'):row.update(status='blocked',reason='原生原根未通过：'+run.get('error','capture incomplete'))
  else:
   audit=audits.get((j['group'],sid))
   if audit and not audit[0]['frame_gate_pass']:row.update(status='blocked',reason='全原帧未过：越边/精确洋红/背景或空帧指标见frame_audit；洋红来源未证，不直接归因引擎错误，不判原资源缺',frame_audit=audit[0],evidence=audit[1])
   else:row.update(status='pending',reason='原捕获已完成，等待完整导出/实际GIF自验',frame_audit=audit[0] if audit else None)
 else:row.update(status='pending',qualified=False,reason='尚未形成当前方法的终态证据')
 counts[row['status']]+=1;records.append(row);write(T/'逐款状态'/(sid+'.json'),row)
index=read(T/'报审索引.json');reported=[]
for batch in index['batches']:
 p=Path(batch['manifest']);assert sha(p)==batch['manifest_sha256'],'Frozen review was changed'
 m=read(p);assert m['ids']==batch['ids'];assert sha(p)==read(p.parent/'报审封存.json')['manifest_sha256']
 reported.extend(m['ids'])
assert len(set(reported))==len(reported) and set(reported)<=set(qualified)
if args.final:
 assert counts['pending']==0 and not unreturned,(counts,unreturned)
 assert set(reported)==set(qualified),'Every qualified exact ID must be submitted'
 for q in qualified.values():
  assert q['cover']['duration_ms']<=6000 and q['cover']['bytes']<=3*2**20
  for key in ('cover','details','original_render_frames_mp4','original_frames'):assert sha(Path(q[key]['path']))==q[key]['sha256']
result={'at':now,'scope_count':50,'counts':counts,'self_verified_ids':list(qualified),'leader_accepted_count':counts['leader_approved'],'leader_pending_count':counts['self_verified_pending_leader'],'blocked_ids':[r['id'] for r in records if r['status']=='blocked'],'pending_ids':[r['id'] for r in records if r['status']=='pending'],'submitted_ids':reported,'unreturned_jobs':unreturned,'records':records,'final_checked':args.final,'leader_verdict':'partial_passed' if counts['leader_approved'] else 'pending','website_modified':False}
write(T/'逐款收口总账.json',result)
progress.update(native_or_quality_blocked_count=sum(r['status']=='blocked' and r['id'] not in cap for r in records),blocked_count=counts['blocked'],pending_ids=result['pending_ids'],active_jobs=unreturned,accounting_ledger=str(T/'逐款收口总账.json'))
if args.final:
 phase=f"让渡50执行收口：{len(qualified)}自验，其中已批{counts['leader_approved']}/待leader{counts['self_verified_pending_leader']}；{counts['blocked']}阻塞逐款留证/未决0/自有设备全部归还；网页未动，WOS暂停"
 progress.update(phase=phase,execution_closed_at=now)
 state_path=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(state_path)
 state.update(checkpoint_at=now,phase=phase,owned_active_AWM_jobs=[]);state['current_files'].update(LW_transfer_accounting=str(T/'逐款收口总账.json'));write(state_path,state)
write(T/'让渡进度.json',progress)
print(json.dumps({k:v for k,v in result.items() if k!='records'},ensure_ascii=False))
