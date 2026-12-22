"""Check live pending delivery sizes/counts and matching tool receipts, without rehashing all media."""
import argparse,json,shutil,hashlib
from pathlib import Path
from datetime import datetime
from ss_scope_guard_01a1f316_20261120 import current_scope

R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
ap=argparse.ArgumentParser();ap.add_argument('--revision',required=True);ap.add_argument('--pending-encode');a=ap.parse_args()
assert a.revision.isascii() and a.revision.replace('_','').isalnum()
scope=current_scope();root=read(A/'manifest.json');rows=[r for r in root['records'] if r['id'] in scope['active'] and r.get('qualified')];ids={r['id'] for r in rows};assert len(ids)==len(rows) and not ids&scope['completed']
progress=read(A/'本窗当前_范围与进度.json');remaining=read(Path(read(A/'当前剩余.json')['manifest']));index=read(Path(read(A/'当前待审索引.json')['manifest']))
assert set(progress['self_verified_ids'])==ids==set(index['ids'])
assert {r['id'] for r in remaining['records']}==scope['active']-ids
checked=0;missing=[]
for row in rows:
 assert row['leader_verdict']=='pending' and not row['ready_for_gallery']
 for key in ['cover','detail','mp4','original_frames']:
  info=row[key];p=Path(info['path']);actual=p.stat().st_size if p.is_file() else None
  if actual!=info['bytes']:missing.append({'id':row['id'],'kind':key,'path':str(p),'expected_bytes':info['bytes'],'actual_bytes':actual})
  else:checked+=1
 assert row['cover']['bytes']<=3*2**20 and row['cover']['duration_ms']<=6000
state=read(R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json');keys=[e['key'] for e in state['qualified_events']];assert len(keys)==len(set(keys))
regpath=A/'批量原生作业.json';reg=read(regpath);returned=[]
for group,task in reg['jobs'].items():
 if not task.get('encode_job') or not task.get('encode_input'):continue
 data=Path(task.get('data_root',str(E)));source=data/'导出输入'/task['encode_input']/'source_job.json';receipt=data/'导出作业'/task['encode_job']/'out/device_receipt.json'
 if not source.is_file() or not receipt.is_file() or read(source)['job']!=task.get('native_job'):continue
 v=read(receipt)
 if v.get('uninstall')!='Success' or v.get('viewer_present_after') is not False:continue
 task.update(released=True,return_evidence={'native_job':task['native_job'],'encode_job':task['encode_job'],'receipt':str(receipt),'receipt_sha256':hashlib.sha256(receipt.read_bytes()).hexdigest(),'uninstall':'Success','viewer_present_after':False});returned.append(group)
regpath.write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8')
receipt=read(A/'清理申请_已归档重复原PNG_1532/执行回执_用户已确认.json');assert receipt['deleted_files']==7931 and receipt['deleted_logical_bytes']==1241012778 and receipt['all_listed_PNG_absent'] and receipt['all_required_ZIP_media_and_metadata_present'] and not receipt['directories_deleted'] and not receipt['other_files_deleted']
proposal=read(Path(receipt['proposal']));redirectfile=A/'原帧同SHA恢复路径.json';redirects=read(redirectfile)['records'] if redirectfile.is_file() else {};missing_preserved=[];resolved=[]
for row in proposal['rows']:
 original=Path(row['retained_original_PNG_ZIP']).resolve()
 if original.is_file():continue
 mapped=redirects.get(str(original));p=Path(mapped['path']) if mapped else None
 if mapped and mapped['sha256']==row['ZIP_SHA256'] and p.is_file() and p.stat().st_size==mapped['bytes']:resolved.append(mapped)
 else:missing_preserved.append({'id':row['id'],'path':str(original)})
free={d:round(shutil.disk_usage(d+':/').free/2**30,3) for d in ['C','D','E']}
approved_missing=[]
for row in read(A/'leader已批_汇总/manifest.json')['records']:
 for kind in ['cover','detail','mp4','original_frames']:
  info=row[kind];p=Path(info['path'])
  if not p.is_file() or p.stat().st_size!=info['bytes']:approved_missing.append({'id':row['id'],'kind':kind,'path':str(p),'bytes':info['bytes'],'sha256':info['sha256']})
out={'at':datetime.now().astimezone().isoformat(),'own_unapproved_scope':len(scope['active']),'qualified_pending':len(ids),'remaining':len(scope['active']-ids),'globally_completed':len(scope['completed']),'live_pointers_consistent':True,'audit_passed':not missing,'media_exists_and_size_checked':checked,'media_missing_or_size_mismatch':missing,'full_media_SHA_recheck_claimed':False,'unique_qualified_event_count':len(keys),'matching_current_native_return_receipts':returned,'approved_cleanup_only':{'deleted_PNG':receipt['deleted_files'],'logical_bytes':receipt['deleted_logical_bytes'],'other_files_or_directories_deleted':False},'free_GiB':free,'new_render_blocked_by_D_floor':free['D']<5,'pending_encode_job':a.pending_encode,'counts_added_by_audit':0,'web_modified':False}
out.update(audit_passed=not missing and not missing_preserved and not approved_missing,cleanup_preserved_ZIPs_currently_missing=missing_preserved,approved_media_currently_missing_or_size_mismatch=approved_missing,original_ZIPs_resolved_by_identical_SHA_D_path=resolved,cleanup_receipt_proves_preservation_at_execution_time_only=True)
p=A/('交付新鲜复核_'+a.revision+'.json');assert not p.exists();p.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
(A/'当前交付文件可用性.json').write_text(json.dumps({'at':out['at'],'report':str(p),'audit_passed':out['audit_passed'],'own_pending_count':len(ids),'own_missing_original_archive_ids':sorted({r['id'] for r in missing}),'cleanup_preserved_ZIPs_currently_missing':missing_preserved,'approved_media_currently_missing_or_size_mismatch':approved_missing,'historical_qualification_is_not_current_file_availability':True},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False))
