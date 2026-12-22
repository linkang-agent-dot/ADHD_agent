"""Read-only current local media binding against exact historical publication receipts.

No browser, network, publishing, native job, encoding, cleanup, or approval mutation.
"""
import argparse,hashlib,json,shutil
from datetime import datetime
from pathlib import Path

R=Path(__file__).resolve().parent.parent
A=R/'美术资产'
N=Path('D:/CompetitorRender/SSNightSound4_01a1f6a7_20261121')
L=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/LW新增待核16122_2348')
G=Path('D:/gamelab_cache/skin_catalog_8games_20261117')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
 return h.hexdigest()
def bound(p):return dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size)

def record_owned_status(out):
 result_path=out/'核销结果.json';result=read(result_path)
 assert result['result']=='PASS_LOCAL_BINDING_TO_HISTORICAL_PUBLICATION' and result['matched_media_count']==9
 for item in result['current_local_inputs']:assert sha(Path(item['path']))==item['sha256'],'Inputs changed; run a new independent audit'
 now=datetime.now().astimezone().isoformat();publication=result['records'][0]['publication_receipt'];published_at=result['records'][0]['publication_accepted_at'];construction=result['construction_publication']
 status=dict(recorded_at=now,audit=bound(result_path),media_publication_receipt=publication,media_published_at=published_at,construction_publication=construction,current_local_media_matches_approved=True,fresh_online_or_GUI_verification_this_run=False,new_publication=False)
 def write(p,value):p.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
 s=read(N/'状态.json');s.update(at=now,phase='2静图已于11-21接库；2施工中状态已发布，本轮仅补核销',published_ids=['29200832','29200690'],publication=status)
 for row in s['records']:
  if row['id'] in s['approved_ids']:row.update(published=True,status='原生日间默认PNG已批且历史发布PASS，当前本地SHA匹配',publication=status)
  else:row.update(construction_display_published=True,construction_publication_receipt=construction['receipt'])
 write(N/'状态.json',s)
 C=A/'交付暂存/A主城_20261119';p=C/'SS_01a1f6a7/后续NightSound4_当前指针.json';pointer=read(p);pointer.update(at=now,publication_verified=True,publication_verification_scope='历史发布回执及当前本地媒体SHA；非今日线上验收',publication=status);write(p,pointer)
 p=C/'LW角色发黑_01a1f6a7/冲刺_1356/状态.json';lw=read(p);extra=lw['LW_additional_user_named_followup'];extra.update(status='16122已于11-21同ID接库，历史发布PASS/当前本地SHA匹配',published=True,publication=status);write(p,lw)
 write(N/'恢复1123_已发布核销回执.json',status);write(L/'恢复1123_已发布核销回执.json',status)
 note='''<!-- PUBLICATION_RECONCILED_20261123 -->
## 11-23恢复核销：上轮3款已于11-21发布

SS29200832/29200690静图及LW16122于11-21 02:24:35夜班接库PASS；批准清单SHA与本窗一致，当前本地9项正式媒体逐字节匹配。1233/964施工中状态于11-21 02:04:30发布PASS。此前“待实际上线回执”已解除；原批准/报审/媒体不改、不重复新增。

[本轮核销证据](LINK)。本轮未开网页、未做今日线上GUI/真实SSO验收，不沿用历史PASS冒称今天线上验收。当前C/E<5GiB，停止新构建/渲染、不自行删除；无新精确ID派单，不自动重启已收口根，整点active保持false。

'''.replace('LINK',str(out/'README.md').replace('\\','/'))
 for p in [N/'README.md',L/'README.md',N/'今晚接管_20261121.md',C/'SS_01a1f6a7/README.md',C/'LW角色发黑_01a1f6a7/README.md']:
  text=p.read_text(encoding='utf-8-sig')
  if '<!-- PUBLICATION_RECONCILED_20261123 -->' not in text:p.write_text(note+text,encoding='utf-8')
 checkpoint=Path('C:/ADHD_agent/CodexMemory/CLAUDE_REVIEW_CHECKPOINT.md');text=checkpoint.read_text(encoding='utf-8-sig');lines=text.splitlines(keepends=True);watermark='2026-11-22T11:23:09Z'
 for i,line in enumerate(lines):
  if line.startswith('last_reviewed_utc:'):
   previous=line.split(':',1)[1].strip()
   if datetime.fromisoformat(previous.replace('Z','+00:00'))<datetime.fromisoformat(watermark.replace('Z','+00:00')):lines[i]='last_reviewed_utc: '+watermark+'\n'
 index=Path('C:/Users/linkang/.claude/projects/C--Users-linkang/memory/MEMORY.md')
 if index.is_file():
  for i,line in enumerate(lines):
   if line.startswith('claude_memory_index_sha256:'):lines[i]='claude_memory_index_sha256: '+sha(index)+'\n'
 memo='2026-11-23 competitor6a7 resume: reviewed changed-memory listing through 2026-11-22T11:23:09Z and competitor case-board sections; adopted 11-22 final read-only baseline/unique web ownership over old reset-stage forecasts. Unrelated festival/report/UI increments not copied. Bound own SS832/690 and LW16122 approvals to historical publication and current local media; evidence in D:/CompetitorRender/SSNightSound4_01a1f6a7_20261121/恢复1123_上轮交付核销/README.md. C/E below5GiB, no new builds/renders/cleanup or suspended-root retries.'
 current=''.join(lines)
 if memo not in current:checkpoint.write_text(current+'\n'+memo+'\n',encoding='utf-8')
 print(json.dumps(dict(recorded_owned_metadata=True,website_modified=False,audit=str(result_path)),ensure_ascii=False))

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output-dir',type=Path,required=True);ap.add_argument('--record-owned-status',action='store_true',help='Record an existing passing audit in owned metadata only; never changes site/approvals');args=ap.parse_args();out=args.output_dir
 if args.record_owned_status:record_owned_status(out);return
 assert out.drive.lower()=='d:' and not (out/'核销结果.json').exists(),'Use a new D evidence directory'
 receipt_path=A/'SS日间静图2与LW16122已批合批_线上交付_20261120.json';receipt=read(receipt_path)
 expected_keys={'State_of_Survival-skin-29200832','State_of_Survival-skin-29200690','last_war-skin-16122'}
 assert receipt['result']=='PASS' and set(receipt['keys'])==expected_keys
 scope_path=Path(receipt['approved_scope']);assert sha(scope_path)==receipt['approved_scope_sha256'];scope=read(scope_path)
 own={str(N/'leader已批_Night2_0149/approved_manifest.json'):'dd290b64396f6f7d63024cc94b7b6b9c4ec42c4f22ff996ff321fb4ead5c4963',str(L/'leader已批_16122_0156/approved_manifest.json'):'f88c91ce74d0c3280634bb49aaebfe31300fdb466edffe7ad7575bed0c59e195'}
 assert {str(Path(s['path'])):s['sha256'] for s in scope['sources']}==own
 approvals={}
 for path,digest in own.items():
  p=Path(path);assert sha(p)==digest
  for row in read(p)['records']:approvals[row['id']]=row
 proof_checks=[]
 for item in receipt['proofs']:
  p=Path(item['path']);assert sha(p)==item['sha256'];proof_checks.append(bound(p))
 online=read(next(Path(x['path']) for x in receipt['proofs'] if Path(x['path']).parent.name=='online'))
 assert online['result']=='PASS' and set(online['keys'])==expected_keys
 overlay_path=G/'native_appearance_overlays.json';media_path=G/'demo/media-manifest.json';overlay=read(overlay_path);media=read(media_path);assert isinstance(overlay,dict) and isinstance(media['files'],list)
 records=[];media_checks=[]
 for sid in ['29200832','29200690','16122']:
  key=('last_war-skin-' if sid=='16122' else 'State_of_Survival-skin-')+sid;row=approvals[sid];entry=overlay[key]
  if sid=='16122':wanted={name:row[name] for name in ['cover','detail','mp4']}
  else:
   wanted={name:row['files'][name] for name in ['cover.png','native_full.png','native_observation_6s.mp4']}
   assert entry['static_preview_review']['approval_manifest_sha256']==own[str(N/'leader已批_Night2_0149/approved_manifest.json')]
   assert entry['dynamic_review']['has_dynamic']=='是' and entry['static_preview_review']['night_world_branch_restored'] is False
  cover=wanted['cover' if sid=='16122' else 'cover.png'];assert entry['preview_image']['sha256']==cover['sha256']
  for role,file in wanted.items():
   original=Path(file['path']);assert sha(original)==file['sha256']
   candidates=[item for item in media['files'] if item['sha256']==file['sha256'] and key in item.get('keys',[])]
   assert candidates,(key,role,'approved media absent from current local manifest')
   for item in candidates:
    relative=Path(item['url']);assert not relative.is_absolute() and '..' not in relative.parts
    backing=G/'demo'/relative;assert backing.is_file() and sha(backing)==file['sha256']
    media_checks.append(dict(key=key,role=role,approved_source=bound(original),current_backing=bound(backing),public_url=item.get('public_url',item['url'])))
  records.append(dict(id=sid,key=key,current_local_preview_matches_approved=True,publication_accepted_at=receipt['accepted_at'],publication_receipt=bound(receipt_path),published_historically=True,new_publication_by_this_run=False))
 construction_path=A/'SS施工中追加2_线上交付_20261121.json';construction=read(construction_path);assert construction['result']=='PASS' and set(construction['new_construction_ids'])=={'29201233','29200964'}
 registry_path=G/'appearance_construction_status.json';registry=read(registry_path);mapping=next(x for x in registry['mappings'] if Path(x['original_path'])==N/'施工中映射.json');assert mapping['sha256']==sha(Path(mapping['path']))==sha(N/'施工中映射.json')
 free={x:round(shutil.disk_usage(x+':/').free/2**30,3) for x in 'CDE'}
 result=dict(at=datetime.now().astimezone().isoformat(),result='PASS_LOCAL_BINDING_TO_HISTORICAL_PUBLICATION',ids=[r['id'] for r in records],records=records,media_checks=media_checks,matched_media_count=len(media_checks),published_approval_scope=bound(scope_path),proofs=proof_checks,current_local_inputs=[bound(overlay_path),bound(media_path),bound(registry_path)],construction_publication=dict(receipt=bound(construction_path),accepted_at=construction['accepted_at'],ids=construction['new_construction_ids'],source_mapping=bound(Path(mapping['path']))),new_appearances=0,new_publications=0,new_approvals=0,new_AWM_jobs=0,new_encoding_runs=0,deleted_files=0,website_changed=False,fresh_online_or_GUI_verification_this_run=False,scope='Current local approved-media/SHA binding plus verified historical online receipts; no claim of fresh online/browser/SSO acceptance today.',disk_free_GiB=free,new_render_builds_blocked=any(v<5 for v in free.values()))
 out.mkdir(parents=True,exist_ok=True);(out/'核销结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 (out/'README.md').write_text('# 本窗交付核销：三款历史上线与当前本地版本一致\n\nSS29200832/29200690与LW16122于2026-11-21 02:24:35获夜班发布PASS；批准清单SHA与本窗一致。三款当前本地9项媒体逐字节匹配正式批准版；SS保原动态机制与夜效未还原标签，LW为同ID受光替换。1233/964施工中状态于11-21 02:04:30发布PASS，原映射SHA不变。\n\n[机器证据](核销结果.json)。本轮仅本地文件及历史回执对账，未开网页/浏览器，未做今日线上GUI或真实SSO验收；不是新发布或新生产。旧批准与网页文件只读。C/E低于5GiB，停新构建/渲染、不自行删除；具体余量见机器结果。\n',encoding='utf-8')
 print(json.dumps(dict(result=result['result'],output=str(out/'核销结果.json'),matched_media_count=len(media_checks),disk_free_GiB=free),ensure_ascii=False))
if __name__=='__main__':main()
