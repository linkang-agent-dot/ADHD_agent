"""Apply explicit approved-ID completion; select approved original versions, withdraw duplicate cover requests, never re-approve new media."""
from pathlib import Path
from datetime import datetime
import json,hashlib,copy
B=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a');L=B.parent/'SS_01a1f316';D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120')
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def wr(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
at=datetime.now().astimezone().isoformat();out=B/'已批即完成_补达0921';assert not out.exists();out.mkdir()
incoming=['29201419','29201479','29201179','29201180','29201418','29201259','29201257','29201258','29201417','29201249']
gp=L/'leader已批_汇总/manifest.json';gb=gp.read_bytes();global_manifest=rd(gp);glob={r['id']:r for r in global_manifest['records']};assert set(incoming)<=set(glob)
for sid in ['29201257','29201258']:assert '主体偏小·待重取景' in glob[sid]['warnings']
sp=B/'范围与进度.json';sb=sp.read_bytes();s=rd(sp);own=[r for r in s['records'] if not r.get('delegated_to')];approved={r['id'] for r in own}&set(glob);assert len(own)==97 and len(approved)==53
bp=B/'验收同步_补达0911_2130/approved_manifest.json';base=rd(bp);assert len(base['records'])==50 and sha(bp)=='e1eec5621b9bab774fd9693bb47f747a1e94208e3c54530f8a33c75be4b63cfb'
extra=approved-{r['id'] for r in base['records']};assert extra=={'29201189','29201190','29201472'};selected=copy.deepcopy(base['records']);changes=[]
for sid in sorted(extra):
 item=next(r for r in own if r['id']==sid);v=item['media_record'];current=copy.deepcopy(v if isinstance(v,dict) else rd(Path(v)));r=copy.deepcopy(glob[sid]);assert r['ready_for_gallery'] and r['qualified'];checks={}
 for key in ['cover','detail','mp4','original_frames']:
  original=Path(r[key]['path']);p=original
  if not p.is_file() and key=='original_frames':
   fallback=current[key];assert fallback['sha256']==r[key]['sha256'];p=Path(fallback['path']);r['original_frames']['path']=str(p);r['original_frames_same_bytes_relocation']={'retired_original_path':str(original),'existing_verified_copy':str(p),'sha256':r[key]['sha256'],'no_new_download_or_reencoding':True}
  assert p.is_file() and sha(p)==r[key]['sha256'];checks[key]={'path':str(p),'sha256':r[key]['sha256'],'matches_approved_original':True}
 assert current['cover']['sha256']!=r['cover']['sha256'] and all(current[k]['sha256']==r[k]['sha256'] for k in ['detail','mp4','original_frames'])
 r.update(selection_reason='已批ID即完成，沿用正式已批准版本；新版封面取消待审，未获批准且不采用',approval_selection_sync_only=True)
 selected.append(r);changes.append(dict(id=sid,approved_media_checks=checks,withdrawn_new_cover_sha256=current['cover']['sha256'],withdrawn_new_cover_path=current['cover']['path'],withdrawn_cover_record=current,previous_scope_manifest=item['manifest'],new_cover_approved=False,ID_already_approved=True))
assert gp.read_bytes()==gb and sp.read_bytes()==sb
(out/'范围账_处理前.json').write_bytes(sb)
m=dict(at=at,records=selected,configuration_count=53,leader_accepted_count=53,ready_for_gallery=True,new_A_B_C=[0,0,0],approval_sync_only_no_new_human_approval=True,source_base_manifest=str(bp),source_base_manifest_sha256=sha(bp),global_approved_manifest=str(gp),global_approved_manifest_sha256=hashlib.sha256(gb).hexdigest(),original_frozen_submissions_unchanged=True,selection_rule='已批ID完成；采用原批准媒体组合，不把新封面按ID继承批准',ids=sorted(approved))
wr(out/'approved_manifest.json',m)
for r in selected:wr(out/'逐款JSON'/(r['id']+'.json'),r)
for c in changes:
 item=next(r for r in own if r['id']==c['id']);item.update(state='completed_approved_original_version_selected',completed=True,ready_for_gallery=True,current_cover_approval_pending=False,unrequested_cover_update_withdrawn=True,latest_unapproved_cover_record=c['withdrawn_cover_record'],media_record=str(out/'逐款JSON'/(c['id']+'.json')),manifest=str(out/'approved_manifest.json'),manifest_sha256=sha(out/'approved_manifest.json'),warnings=glob[c['id']]['warnings'],current_version_approval={'manifest':str(out/'approved_manifest.json'),'sha256':sha(out/'approved_manifest.json'),'existing_original_approval':True,'new_cover_approved':False})
for item in own:
 if item['id'] in approved:item['completed']=True
s.update(at=at,ready_count=53,completed_configuration_count=53,approved_configuration_count=53,unapproved_configuration_count=44,self_reviewed_current_version_pending_count=24,self_reviewed_unapproved_configuration_count=24,pending_approved_ID_cover_updates=0,withdrawn_unrequested_approved_ID_cover_updates=3,selected_approved_manifest=str(out/'approved_manifest.json'),latest_completion_sync=str(out/'闭合回执.json'),next_work='53已批ID完成，禁止再编码/报审/重计；仅44未批=24自验待批+20未合格。7新候选待凑10；原生合批5根继续等精确兼容来源。')
assert sum(bool(r['ready_for_gallery']) for r in own)==53 and sum(bool(r['qualified']) for r in own)==77
wr(sp,s);receipt=dict(at=at,incoming_0921_ids=incoming,incoming_already_approved=True,warning_ids_preserved=['29201257','29201258'],approved_IDs_completed=53,unapproved_IDs=44,pending_self_reviewed_unapproved_IDs=24,unqualified_remaining=20,selected_approved_media_versions=53,withdrawn_duplicate_cover_requests=changes,new_approved_ID_events=0,new_A_B_C=[0,0,0],AWM_jobs_submitted=0,encoding_runs=0,approved_manifest=str(out/'approved_manifest.json'),approved_manifest_sha256=sha(out/'approved_manifest.json'),original_frozen_submissions_unchanged=True,existing_explicit_later_delegations_unchanged=True);wr(out/'闭合回执.json',receipt)
for p in [D/'当前运行与剩余25.json',D/'当前运行与剩余20.json']:
 x=rd(p);x.update(at=at,ready=53,current_version_ready=53,self_reviewed_current_version_pending=24,pending_approved_ID_cover_updates=0,completed_IDs=53,latest_completion_sync=str(out/'闭合回执.json'));wr(p,x)
note='''# SS已批即完成：09:21补达闭合

本窗历史97个ID中53已批完成；仅44未批＝24自验待批＋20未合格。主城0912精确10、SS首10和LZ001原已进入全局已批，不重录、不编码、不重报、不重计。1257/1258偏小警示保留。

1189/1190/1472的新封面此前仍挂待审，本次撤下并选择既有正式已批准原版本；53份选择记录见approved_manifest.json，原cover/GIF/MP4/PNG SHA不变，不把新封面继承为已批。两份原PNG ZIP的旧E路径已退休，直接引用此前已回收的D盘同SHA副本，本次0下载/0编码。新封面仍留档、未采用；旧冻结报审和媒体不改，bulk004旧单有效待审只剩1052/1475/1178，另3已批新封面不再重报。

本回执是归属/版本选择与队列闭合，新增A/B/C与新批准事件均0；不修改网页。后续明确让渡及各窗现有未批录制归属保留，有冲突先在共享分工顶部精确认领，不新抢做。
'''
(out/'README.md').write_text(note,encoding='utf-8')
print(json.dumps(dict(completed=53,unapproved=44,pending=24,unqualified=20,new_A_B_C=[0,0,0],withdrawn_duplicate_cover_requests=3,approved_manifest=str(out/'approved_manifest.json'),approved_manifest_sha256=sha(out/'approved_manifest.json'),receipt=str(out/'闭合回执.json')),ensure_ascii=False))
