"""Exact frozen-batch approval for delegated front50; never mutate review submissions."""
import argparse,copy,hashlib,json
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_前半让渡_01a1f316';MEDIA=('cover','details','original_frames','original_render_frames_mp4')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def books():return [(p,read(p)) for p in sorted(A.glob('leader验收_批*.json'))]
def same(row,snapshot):return all(row[k]['sha256']==snapshot[k]['sha256'] for k in MEDIA)
def apply_front_acceptance(records):
 registry=books()
 for row in records:
  candidates=[(p,b) for p,b in registry if row['id'] in b['ids']]
  if not candidates:continue
  matched=[(p,b) for p,b in candidates if same(row,b['approved_media'][row['id']])]
  p,b=max(matched or candidates,key=lambda pair:pair[1]['leader_directive_at'])
  row.update(leader_verdict='passed' if matched else 'approved_version_retained_current_revision_pending',ready_for_gallery=bool(matched),leader_acceptance_at=b['leader_directive_at'],leader_acceptance_receipt=str(p),leader_body_verdict='passed',leader_cover_verdict='passed' if matched else 'current media SHA differs from approved snapshot')
  warning=b.get('warnings',{}).get(row['id'])
  if warning and matched:row.update(display_label=warning,display_warnings=list(dict.fromkeys([*row.get('display_warnings',[]),warning])),retake_pending=True,retake_priority='future_reframing_no_new_capture_authorized')
 return records
def aggregate(master):
 approved=[r['id'] for r in master['records'] if r.get('ready_for_gallery') and r.get('leader_verdict')=='passed']
 master.update(leader_accepted_count=len(approved),leader_accepted_ids=approved,leader_final_release_pending=len(master['records'])-len(approved),leader_verdict='passed' if len(approved)==len(master['records']) else 'partial_passed' if approved else 'pending',ready_for_gallery=bool(master['records']) and len(approved)==len(master['records']))
 return master
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--batch',type=int,required=True);ap.add_argument('--at',required=True);ap.add_argument('--ids',nargs='+',required=True);ap.add_argument('--authority',required=True);ap.add_argument('--warning',action='append',default=[],help='ID=leader-required retained display label');args=ap.parse_args();stamp=datetime.fromisoformat(args.at);assert stamp.tzinfo
 warnings=dict(s.split('=',1) for s in args.warning);assert set(warnings)<=set(args.ids)
 index=read(A/'报审索引.json');batch=next(b for b in index['batches'] if b['number']==args.batch);assert len(args.ids)==len(set(args.ids)) and set(args.ids)==set(batch['ids'])
 frozen={str(Path(b['manifest'])):b['manifest_sha256'] for b in index['batches']}
 for p,digest in frozen.items():assert sha(Path(p))==digest and read(Path(p).parent/'报审封存.json')['manifest_sha256']==digest
 source=Path(batch['manifest']);m=read(source);assert m['review_batch_frozen'] and m['sealed_at'] and set(m['ids'])==set(args.ids)
 bookpath=A/('leader验收_批'+str(args.batch).zfill(2)+'.json');now=datetime.now().astimezone().isoformat()
 if bookpath.is_file():
  b=read(bookpath);assert b['leader_directive_at']==args.at and set(b['ids'])==set(args.ids) and b['source_manifest_sha256']==sha(source) and b.get('warnings',{})==warnings
 else:
  assert not (set(args.ids)&{sid for _,b in books() for sid in b['ids']}),'Do not recount an already-approved ID'
  snapshots={}
  for row in m['records']:
   assert row['qualified'] and row['cover']['duration_ms']<=6000 and row['cover']['bytes']<=3*2**20
   for key in MEDIA:assert sha(Path(row[key]['path']))==row[key]['sha256']
   snapshots[row['id']]={k:copy.deepcopy(row[k]) for k in MEDIA}
  write(bookpath,{'leader_directive_at':args.at,'applied_at':now,'authority':args.authority,'batch_number':args.batch,'ids':m['ids'],'configuration_count':len(args.ids),'source_manifest':str(source),'source_manifest_sha256':sha(source),'approved_media':snapshots,'warnings':warnings,'new_self_verified_A_B_C':[0,0,0],'website_modified':False})
 before=read(A/'manifest.json');selection=lambda master:{r['id']:{k:r[k]['sha256'] for k in MEDIA} for r in master['records']};old_media=selection(before)
 root=copy.deepcopy(before);root['records']=apply_front_acceptance(root['records']);aggregate(root);root['at']=now;write(A/'manifest.json',root)
 accepted={};receipt_paths=[]
 for p,b in books():
  sm=Path(b['source_manifest']);assert sha(sm)==b['source_manifest_sha256'];rows=apply_front_acceptance(copy.deepcopy(read(sm)['records']))
  assert all(r['ready_for_gallery'] and same(r,b['approved_media'][r['id']]) for r in rows)
  dest=A/('leader已批_批'+str(b['batch_number']).zfill(2))
  for row in rows:write(dest/'逐款JSON'/(row['id']+'.json'),row);accepted[row['id']]=row
  write(dest/'manifest.json',{'at':now,'ids':b['ids'],'configuration_count':len(rows),'appearance_count':len(rows),'records':rows,'leader_verdict':'passed','ready_for_gallery':True,'acceptance_receipt':str(p),'frozen_review_manifest':str(sm),'new_self_verified_A_B_C':[0,0,0],'website_modified':False})
  (dest/'README.md').write_text('本批精确ID：'+','.join(b['ids'])+'。正式已批ready=true，按manifest取封面及原完整区间详情；原冻结报审保持历史，不改写。保留标签：'+json.dumps(b.get('warnings',{}),ensure_ascii=False)+'。原资源中性宿主预览，网页由夜班写。\n',encoding='utf-8');receipt_paths.append(str(p))
 dest=A/'leader已批_汇总';rows=sorted(accepted.values(),key=lambda r:r['ledger_ordinal'])
 for row in rows:write(dest/'逐款JSON'/(row['id']+'.json'),row)
 write(dest/'manifest.json',{'at':now,'ids':[r['id'] for r in rows],'configuration_count':len(rows),'appearance_count':len(rows),'records':rows,'ready_for_gallery':True,'leader_verdict':'passed','acceptance_receipts':receipt_paths,'website_modified':False})
 (dest/'README.md').write_text('前半让渡50的正式已批集合。当前'+str(len(rows))+'配置；精确ID/媒体SHA按manifest。未批批次保持待验；本目录不代表已上线，网页仅夜班写。\n',encoding='utf-8')
 assert selection(read(A/'manifest.json'))==old_media and all(sha(Path(p))==digest for p,digest in frozen.items())
 assert set(accepted)=={sid for _,b in books() for sid in b['ids']}
 progress=read(A/'让渡进度.json');progress.update(at=now,leader_accepted_count=len(accepted),leader_accepted_ids=list(accepted),leader_pending=root['leader_final_release_pending'],accepted_manifest=str(dest/'manifest.json'));write(A/'让渡进度.json',progress)
 state_path=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(state_path);state.update(checkpoint_at=now,LW_front_transfer_accepted_count=len(accepted));state['current_files']['LW_front_transfer_accepted_manifest']=str(dest/'manifest.json');write(state_path,state)
 for sid,warning in warnings.items():assert accepted[sid]['display_label']==warning and accepted[sid]['retake_pending']
 result={'at':now,'result':'PASS','batch_number':args.batch,'ids':args.ids,'approved_total':len(accepted),'self_verified_total':len(root['records']),'leader_pending':root['leader_final_release_pending'],'retained_warnings':warnings,'all_media_selection_unchanged':True,'frozen_manifest_hashes':frozen,'frozen_manifests_byte_identical':True,'new_self_verified_A_B_C':[0,0,0],'website_modified':False}
 write(A/('leader已批_批'+str(args.batch).zfill(2))/'验收应用检查.json',result);print(json.dumps({k:v for k,v in result.items() if k!='frozen_manifest_hashes'},ensure_ascii=False))
if __name__=='__main__':main()
