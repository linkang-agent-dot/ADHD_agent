"""Scoped, hash-bound leader acceptance; newer unreviewed media never inherits ready by ID alone."""
import argparse,copy,json,hashlib
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316';BOOK=A/'leader验收_0052.json';EXPORT=A/'leader已批48_0052'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
write=lambda p,d:p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
MEDIA=['cover','details','original_frames','original_render_frames_mp4']

def apply_acceptance(records):
 if not BOOK.is_file():return records
 book=read(BOOK);approved=book['approved_media'];warnings=book['warnings']
 for row in records:
  if row['id'] not in approved:continue
  accepted=approved[row['id']];same=all(row[k]['sha256']==accepted[k]['sha256'] for k in MEDIA)
  row.update(leader_body_verdict='passed',leader_acceptance_at=book['leader_directive_at'],leader_acceptance_receipt=str(BOOK),leader_verdict='passed' if same else 'body_passed_media_revision_pending',ready_for_gallery=same,leader_cover_verdict='passed; instruction-compliant excerpt revision recorded in acceptance snapshot' if same else 'new media differs from accepted snapshot; pending')
  row['qualification_scope']='self-verified original resource neutral-host preview; leader accepted within00:52 48-config scope' if same else 'self-verified original resource neutral-host preview; media revision pending leader'
  if row['id'] in warnings:
   row.update(display_label=warnings[row['id']],retake_pending=True,retake_priority='last_after_remaining_scope')
   row['display_warnings']=list(dict.fromkeys([*row.get('display_warnings',[]),warnings[row['id']]]))
 return records

def aggregate_status(master):
 records=master['records'];passed=[r for r in records if r.get('ready_for_gallery') and r.get('leader_verdict')=='passed']
 master.update(leader_accepted_count=len(passed),leader_accepted_ids=[r['id'] for r in passed],leader_body_accepted_count=sum(r.get('leader_body_verdict')=='passed' for r in records),leader_body_accepted_ids=[r['id'] for r in records if r.get('leader_body_verdict')=='passed'],leader_final_release_pending=len(records)-len(passed),leader_verdict='passed' if len(passed)==len(records) else 'partial_passed' if passed else 'pending',ready_for_gallery=bool(records) and len(passed)==len(records))
 return master

def export_accepted(master):
 if not BOOK.is_file():return
 rows=[copy.deepcopy(r) for r in master['records'] if r.get('ready_for_gallery') and r.get('leader_verdict')=='passed']
 EXPORT.mkdir(exist_ok=True);(EXPORT/'逐款JSON').mkdir(exist_ok=True)
 for row in rows:write(EXPORT/'逐款JSON'/(row['id']+'.json'),row)
 write(EXPORT/'manifest.json',{'at':datetime.now().astimezone().isoformat(),'owner':'01a1f316','configuration_count':len(rows),'appearance_count':len(rows),'records':rows,'leader_verdict':'passed','ready_for_gallery':True,'acceptance_receipt':str(BOOK),'website_modified':False})
 (EXPORT/'README.md').write_text(f'''# LW后半：leader00:52已批集合

当前清单{len(rows)}配置/不同原world根，全部逐款ready=true。范围由00:51上报48个最初唯一自验事件与当时原批次交集核定；不是当前154台账前48行。验收原文与本次媒体SHA在../leader验收_0052.json。

网页只接本目录manifest.json，按cover.path取封面、details及原生MP4/PNG指针取详情。首11采用23:53要求的高光6秒修订，已解码自验；处理记录逐款保留。16184/16189显示“主体偏小·待重取景”（display_label/display_warnings），允许先上线，retake_pending=true、留最后补。

其余106自验待leader，不在本清单；18阻塞见根阻塞清单。后续换任何媒体SHA不自动继承验收。新放行不增加原自验A事件；本窗口未改网页。
''',encoding='utf-8')

from lw_half_acceptance_registry_01a1f316 import apply_acceptance,export_accepted,prefer_for_delivery,capture_0115,capture_exact,audit_exports,UNIFIED

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--capture-0052',action='store_true');ap.add_argument('--capture-0115',action='store_true');ap.add_argument('--approve-at');ap.add_argument('--ids',nargs='+');ap.add_argument('--authority');ap.add_argument('--expected-count',type=int);args=ap.parse_args()
 master=read(A/'manifest.json');state_path=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(state_path)
 if args.capture_0052:
  assert not BOOK.exists(),'Keep the existing leader receipt immutable'
  names=['首根_16146_r1','清晰回归_16149_r2','清晰批A_五根_r3','清晰批B_四根_r5','清晰批C_五根_r5','清晰批D_两根_r5','清晰批E_四根_r5','清晰批F_五根_r5','清晰批G_五根_r5','清晰批H_五根_r5','清晰批I_五根_r5','原孤立PSR回归_两根_r6','清晰批J_五根_r6']
  expected=set()
  for name in names:expected.update(r['id'] for r in read(A/name/'manifest.json')['records'] if r.get('qualified'))
  events=state['qualified_events'][:48];ids=[r['key'].rsplit('-',1)[-1] for r in events]
  assert len(set(ids))==48 and set(ids)==expected,(len(expected),set(ids)^expected)
  rows={r['id']:r for r in master['records']};assert set(ids)<=set(rows) and {'16184','16189'}<=set(ids)
  snapshots={sid:{k:copy.deepcopy(rows[sid][k]) for k in MEDIA} for sid in ids}
  for row in snapshots.values():
   for media in row.values():assert Path(media['path']).is_file() and hashlib.sha256(Path(media['path']).read_bytes()).hexdigest()==media['sha256']
  write(BOOK,{'leader_directive_at':'2026-11-20T00:52:00+08:00','applied_at':datetime.now().astimezone().isoformat(),'authority':'用户本轮转发leader linkang-25：LW后半48配置验收通过；16184/16189可先上线并标主体偏小·待重取景，最后再补。','scope_basis':'00:51累计48上报；最初48个唯一自验事件与当时原批次qualified集合双向相等，不取当前清单前48行。','configuration_count':48,'ids':ids,'source_manifests':names,'warnings':{'16184':'主体偏小·待重取景','16189':'主体偏小·待重取景'},'media_snapshot_note':'按获批48配置映射当前交付媒体；首11封面已按23:53明确高光择窗指令完成自验转码，未新增配置。原16146后续R7对照重录也已单独自验；这些处理记录在逐款JSON，未声称leader逐帧看过后续修订。后续更换任何媒体SHA须重新取得放行，不自动继承。','approved_media':snapshots,'website_modified':False})
 if args.capture_0115:capture_0115(master)
 if args.approve_at:
  assert args.ids and args.authority and args.expected_count
  capture_exact(master,args.approve_at,args.ids,args.authority,args.expected_count)
 master['records']=apply_acceptance(master['records']);aggregate_status(master);master['at']=datetime.now().astimezone().isoformat();write(A/'manifest.json',master);export_accepted(master)
 # Update only the active per-item metadata and matching source-manifest rows, never media bytes or older versions.
 for p in A.glob('*/manifest.json'):
  if p.parent==EXPORT:continue
  m=read(p);changed=False
  if m.get('review_batch_frozen') or m.get('sealed_at'):continue
  for i,row in enumerate(m.get('records',[])):
   current=next((r for r in master['records'] if r['id']==row['id']),None)
   if current and current.get('ready_for_gallery') and all(row[k]['sha256']==current[k]['sha256'] for k in MEDIA):
    m['records'][i]=copy.deepcopy(current);changed=True;item=p.parent/'逐款JSON'/(row['id']+'.json')
    if item.is_file():write(item,current)
  if changed:aggregate_status(m);write(p,m)
 progress=read(A/'后半进度.json');progress.update(at=master['at'],leader_accepted_count=master['leader_accepted_count'],leader_pending=master['leader_final_release_pending']);write(A/'后半进度.json',progress)
 state.update(checkpoint_at=master['at'],phase=f"LW后半{master['configuration_count']}自验：已批{master['leader_accepted_count']}、待验{master['leader_final_release_pending']}；{len(master.get('blocked',[]))}阻塞；16184/16189/16215 R7补录另存已批版保留",leader_accepted_count=master['leader_accepted_count']);state['current_files']['LW_leader_accepted_manifest']=str(UNIFIED/'manifest.json');write(state_path,state)
 exported=read(EXPORT/'manifest.json');book=read(BOOK);assert len(exported['records'])==48 and {r['id'] for r in exported['records']}==set(book['ids'])
 for row in exported['records']:
  assert row['ready_for_gallery'] and row['leader_verdict']=='passed'
  assert all(row[k]['sha256']==book['approved_media'][row['id']][k]['sha256'] for k in MEDIA)
  if row['id'] in book['warnings']:assert row['display_label']=='主体偏小·待重取景' and row['retake_pending']
 assert master['configuration_count']==len(master['records'])<=172
 write(EXPORT/'接库检查.json',{'at':master['at'],'result':'PASS','approved_configuration_count':48,'root_self_verified':master['configuration_count'],'root_leader_accepted':master['leader_accepted_count'],'root_leader_pending':master['leader_final_release_pending'],'blocked_count':len(master['blocked']),'source_scope_matches_first48_and_original_batches':True,'accepted_media_hashes_match_receipt':True,'display_labels':book['warnings'],'new_A_B_C':[0,0,0],'website_modified':False})
 result=audit_exports(master);print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':main()
