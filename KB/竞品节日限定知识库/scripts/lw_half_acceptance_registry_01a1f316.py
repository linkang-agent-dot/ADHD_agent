"""Exact-ID/hash-bound approval batches and protected approved media during pending retakes."""
import copy,json,hashlib
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316';UNIFIED=A/'leader已批_汇总';MEDIA=['cover','details','original_frames','original_render_frames_mp4']
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
write=lambda p,d:p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def books():return [(p,read(p)) for p in sorted(A.glob('leader验收_*.json')) if 'approved_media' in read(p)]
def same_media(row,snapshot):return all(row[k]['sha256']==snapshot[k]['sha256'] for k in MEDIA)
def matching_acceptance(row):
 matches=[(p,b) for p,b in books() if row['id'] in b['approved_media'] and same_media(row,b['approved_media'][row['id']])]
 return matches[-1] if matches else None
def apply_acceptance(records):
 registry=books()
 warning_path=A/'主体偏小_0221.json';extra_warnings=read(warning_path).get('warnings',{}) if warning_path.is_file() else {}
 for row in records:
  candidates=[(p,b) for p,b in registry if row['id'] in b['approved_media']]
  if not candidates:continue
  matching=[(p,b) for p,b in candidates if same_media(row,b['approved_media'][row['id']])];p,b=(matching or candidates)[-1];accepted=bool(matching)
  row.update(leader_body_verdict='passed',leader_acceptance_at=b['leader_directive_at'],leader_acceptance_receipt=str(p),leader_verdict='passed' if accepted else 'body_passed_media_revision_pending',ready_for_gallery=accepted,leader_cover_verdict='passed' if accepted else 'new media SHA pending leader',qualification_scope='original resource neutral-host preview; leader accepted' if accepted else 'original resource neutral-host preview; retake pending leader')
  warning=extra_warnings.get(row['id']) or next((book.get('warnings',{}).get(row['id']) for _,book in reversed(candidates) if book.get('warnings',{}).get(row['id'])),None)
  if warning and accepted:row.update(display_label=warning,display_warnings=list(dict.fromkeys([*row.get('display_warnings',[]),warning])),retake_pending=True,retake_priority='R7_retake_requested_0115')
  elif warning:row.update(previous_accepted_warning=warning,retake_pending=True,retake_priority='R7_retake_requested_0115')
 return records
def prefer_for_delivery(previous,candidate):
 if previous is None:return candidate
 pa,ca=bool(matching_acceptance(previous)),bool(matching_acceptance(candidate))
 if pa and not ca:
  if candidate.get('reviewed_at','')>max(previous.get('reviewed_at',''),previous.get('pending_media_revision',{}).get('reviewed_at','')):previous['pending_media_revision']={'cover':candidate['cover']['path'],'manifest':str(Path(candidate['cover']['path']).parent.parent/'manifest.json'),'source_job':candidate['source_job'],'reviewed_at':candidate['reviewed_at'],'retake_goal_assessment':candidate.get('retake_goal_assessment','pending visual comparison'),'ready_for_gallery':False}
  return previous
 if ca and not pa:return candidate
 if pa and ca:return max((previous,candidate),key=lambda row:(matching_acceptance(row)[1]['leader_directive_at'],row.get('reviewed_at','')))
 return candidate if candidate.get('reviewed_at','')>=previous.get('reviewed_at','') else previous
def destination(p,b):
 if b.get('export_directory'):
  assert Path(b['export_directory']).name==b['export_directory']
  return A/b['export_directory']
 return A/('leader已批48_0052' if p.stem.endswith('0052') else f"leader已批{b['configuration_count']}_{p.stem.rsplit('_',1)[-1]}")
def export_accepted(master):
 all_rows={};receipts=[]
 for p,b in books():
  dest=destination(p,b);dest.mkdir(exist_ok=True);(dest/'逐款JSON').mkdir(exist_ok=True);old={r['id']:r for r in read(dest/'manifest.json')['records']} if (dest/'manifest.json').is_file() else {};rows=[]
  for sid in b['ids']:
   row=next((r for r in master['records'] if r['id']==sid and same_media(r,b['approved_media'][sid])),old.get(sid))
   assert row and same_media(row,b['approved_media'][sid]),('Approved version must remain available',sid)
   row=apply_acceptance([copy.deepcopy(row)])[0];assert row['ready_for_gallery'];rows.append(row);write(dest/'逐款JSON'/(sid+'.json'),row);all_rows[sid]=row
  write(dest/'manifest.json',{'at':datetime.now().astimezone().isoformat(),'configuration_count':len(rows),'appearance_count':len(rows),'records':rows,'ids':b['ids'],'ready_for_gallery':True,'leader_verdict':'passed','acceptance_receipt':str(p),'website_modified':False})
  (dest/'README.md').write_text(f"# 已批精确批次\n\n{b['leader_directive_at']}已放行{len(rows)}配置；本批精确ID：{', '.join(b['ids'])}。\n\n只接manifest.json，按逐款cover/详情指针取媒体；小主体标注见display_label/display_warnings。已批旧版保留，R7补录另存且须另验。全量已批见../leader已批_汇总/manifest.json。\n",encoding='utf-8');receipts.append(str(p))
 UNIFIED.mkdir(exist_ok=True);(UNIFIED/'逐款JSON').mkdir(exist_ok=True);rows=sorted(all_rows.values(),key=lambda r:r['ledger_ordinal'])
 for row in rows:write(UNIFIED/'逐款JSON'/(row['id']+'.json'),row)
 write(UNIFIED/'manifest.json',{'at':datetime.now().astimezone().isoformat(),'configuration_count':len(rows),'appearance_count':len(rows),'ids':[r['id'] for r in rows],'records':rows,'ready_for_gallery':True,'leader_verdict':'passed','acceptance_receipts':receipts,'website_modified':False})
 (UNIFIED/'README.md').write_text(f"# 已批汇总\n\n当前{len(rows)}配置，精确ID见manifest.json的ids。来源回执：{', '.join(Path(p).name for p in receipts)}。原批次清单保留历史，汇总按回执顺序采用最近获批媒体；未批新版本另列候选。封面替换只按相应回执改封面，保原已批长版及小主体提醒，不重计外观。网页由夜班写。\n",encoding='utf-8')
def capture_0115(master):
 ids=['16202','16204','16205','16206','16207','16208','16209','16210','16211','16212','16213','16214','16215'];p=A/'leader验收_0115.json';assert not p.exists(),'Receipt immutable'
 rows={r['id']:r for r in master['records']};assert set(ids)<=set(rows) and not(set(ids)&{sid for _,b in books() for sid in b['ids']})
 snapshots={sid:{k:copy.deepcopy(rows[sid][k]) for k in MEDIA} for sid in ids}
 for media in (m for r in snapshots.values() for m in r.values()):assert hashlib.sha256(Path(media['path']).read_bytes()).hexdigest()==media['sha256']
 write(p,{'leader_directive_at':'2026-11-20T01:15:00+08:00','applied_at':datetime.now().astimezone().isoformat(),'authority':'用户本轮转发leader linkang-25：第2批精确13ID已放行；以后报审列本批精确ID；R7修正后回补16184/16189/16215偏小根。','configuration_count':13,'ids':ids,'approved_media':snapshots,'warnings':{'16215':'主体偏小·待重取景'},'website_modified':False})
def capture_exact(master,approved_at,ids,authority,expected_count):
 stamp=datetime.fromisoformat(approved_at);assert stamp.tzinfo and len(ids)==len(set(ids))==expected_count
 p=A/('leader验收_'+stamp.strftime('%H%M')+'.json');assert not p.exists(),'Acceptance receipt immutable'
 rows={r['id']:r for r in master['records']};assert set(ids)<=set(rows)
 assert not(set(ids)&{sid for _,b in books() for sid in b['ids']}),'Batch must not recount previously approved configurations'
 snapshots={sid:{k:copy.deepcopy(rows[sid][k]) for k in MEDIA} for sid in ids}
 for sid in ids:
  assert rows[sid]['qualified'] and not rows[sid].get('ready_for_gallery')
  for media in snapshots[sid].values():assert hashlib.sha256(Path(media['path']).read_bytes()).hexdigest()==media['sha256']
 write(p,{'leader_directive_at':approved_at,'applied_at':datetime.now().astimezone().isoformat(),'authority':authority,'configuration_count':expected_count,'ids':ids,'approved_media':snapshots,'warnings':{},'website_modified':False})
def audit_exports(master):
 approved=read(UNIFIED/'manifest.json');expected={sid for _,b in books() for sid in b['ids']};assert {r['id'] for r in approved['records']}==expected and all(r['ready_for_gallery'] for r in approved['records'])
 assert master['leader_accepted_count']==len(expected) and master['leader_final_release_pending']==len(master['records'])-len(expected)
 result={'at':datetime.now().astimezone().isoformat(),'result':'PASS','approved_configuration_count':len(expected),'leader_pending':master['leader_final_release_pending'],'exact_batches':[{'receipt':str(p),'ids':b['ids']} for p,b in books()],'new_A_B_C':[0,0,0],'website_modified':False};write(UNIFIED/'接库检查.json',result)
 return result
