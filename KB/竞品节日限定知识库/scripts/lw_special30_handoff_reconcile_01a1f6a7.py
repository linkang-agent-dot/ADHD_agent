"""Reconcile leader17:16 request15 with original98 special14 and supplemental special16; no jobs/rerenders."""
import json,hashlib
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';C=A/'LW角色发黑_01a1f6a7';S=C/'冲刺_1356';D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=A/'LW_后半_01a1f316/给6a7_原始请求_15_1713.json';assert source.is_file();handoff=read(source);assert handoff['all_requested_resolved'] and len(handoff['ids'])==15
old_pointer=read(S/'原98风险池_26款去向_当前指针.json');assert sha(Path(old_pointer['json']))==old_pointer['sha256'];old=read(Path(old_pointer['json']));original14=old['other14_ids'];supp=read(S/'筛外182_视觉补列候选.json');special16=[r['id'] for r in supp['records'] if not r['current_APK_compatible']]
assert len(original14)==14 and len(special16)==16 and not set(original14)&set(special16);assert set(handoff['ids'])==set(special16)-{'10019'}
state=read(S/'状态.json');events={r['id']:r for r in state['LW_bulk_review_events']};approved_ids={sid for e in state['LW_bulk_approval_events'] for sid in e['ids']};handoff_rows={r['id']:r for r in handoff['records']};rows=[];unmatched=[];manifest_cache={};stage_cache={}
for sid in original14+special16:
 row={'id':sid,'group':'original98_special14' if sid in original14 else 'supplement56_special16','provided_in_request15':sid in handoff_rows}
 if sid=='16023':
  resolution=next(r for r in state['LW_no_replacement_resolutions'] if r['id']==sid);assert sha(Path(resolution['evidence']))==resolution['sha256'];row.update(status='原已正确V28，保旧媒体/原空槽标签，排除项待leader复核',evidence=resolution['evidence'],evidence_sha256=resolution['sha256']);rows.append(row);continue
 event=events[sid];p=Path(event['manifest'])
 if str(p) not in manifest_cache:manifest_cache[str(p)]=(read(p),sha(p))
 manifest,digest=manifest_cache[str(p)];visual=read(p.parent/'逐款视觉复核.json');assert visual['source_manifest_sha256']==digest and visual['self_visual_review']=='passed';rec=next(r for r in manifest['records'] if r['id']==sid);assert rec['source_bundles_match_old_native_SHA'] and Path(rec['original_frames']['path']).is_file()
 inp=Path(rec['native_input']);request=inp/'requests'/(sid+'-cycle.json');assert request.is_file();cfg=read(request);stage_path=inp.parent.parent/'sample_stage.json';assert stage_path.is_file()
 if str(stage_path) not in stage_cache:stage_cache[str(stage_path)]=read(stage_path)
 stage=next(r for r in stage_cache[str(stage_path)]['records'] if r['id']==sid);oldsha=stage.get('old_capture_request_sha256');matches=[]
 if sid in handoff_rows:
  matches=[r for r in handoff_rows[sid]['requests'] if r['sha256']==oldsha]
  if not matches:unmatched.append({'id':sid,'selected_old_request':stage.get('old_capture_request'),'selected_SHA':oldsha,'provided_candidates':handoff_rows[sid]['requests']})
 notes=''
 if sid in ['10019','16013']:notes='保原manual idle片段及非地图默认循环标签，不强改Default。'
 elif sid in ['16036','16037','16050']:notes='保原Simple禁用、零时钟；仅原Timeline/PS自然动态，不强播。'
 elif sid=='16203':notes='按旧PNG三元数据绑定原1536×1024宽幅完整区间，未凭同ID选源。'
 elif sid in ['16255','16309']:
  assert rec['native_frame_size']==[768,768] and any(r['role']=='detail_adjacent_candidate_peer_must_match_PNG_metadata' for r in matches)
  row['cover_only_candidates_not_used_for_detail']=[r for r in handoff_rows[sid]['requests'] if r['role']=='cover_retake_only_do_not_mix_with_approved_old_detail']
  notes='本次同帧修复保原完整详情768×768方图请求；交接另一宽幅请求仅为封面回补，不混充原完整区间，也不称本次用了宽幅。'
 elif cfg.get('restoreNovaDistortion'):notes='原Nova Counter/UV/Apply与原容器，不重建Shader。'
 row.update(status='已重渲自验报审·待leader批准' if sid not in approved_ids else '新媒体已批·待实际替换回执',frames=rec['frames'],manifest=str(p),manifest_sha256=digest,contacts=manifest['contacts'],decoded_cover_contacts=manifest['decoded_cover_contacts'],old_request_sha256=oldsha,old_request=stage.get('old_capture_request'),provided_candidate_SHA_matches=matches,native_frame_size=rec.get('native_frame_size'),request_width=cfg.get('width'),request_height=cfg.get('height'),comparison_preflight_frames=cfg.get('comparisonPreflightFrames'),label_route_notes=notes,reviewed_at=event['at']);rows.append(row)
assert len(rows)==30 and sum('frames' in r for r in rows)==29
out=D/'原请求15_特殊30款对账_1716';out.mkdir(exist_ok=True)
m={'at':datetime.now().astimezone().isoformat(),'source_handoff':str(source),'source_handoff_sha256':sha(source),'source_warning_preserved':handoff['warning'],'original98_special14':original14,'supplement56_special16':special16,'provided_request15_ids':handoff['ids'],'request15_exactly_supplement_special16_minus10019':True,'already_rendered_self_reviewed':29,'existing_correct_V28_no_rerender_proposed':['16023'],'capture_remaining':0,'AWM_jobs_submitted':0,'media_modified':False,'unmatched_request_SHA_cases':unmatched,'records':rows};target=out/'逐款对账.json';target.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# 17:16交接：15份请求与特殊30款逐项对账','','这15份恰为补列特殊16款中除10019之外的15款；不新增原98风险池，也不和其特殊14重计。原98特殊14＋补列特殊16＝30，截至本表时29已重渲自验报审，16023原已正确V28保旧媒体待复核。0待采集，本次新增AWM job0。','','原交接明确要求按已批旧PNG元数据选择历史版本，不能只看路径/同ID。下表逐款列出实际采用原请求SHA及和交接候选的匹配结果；未匹配项单列，不伪称已由交接指针证明。','','|ID|归属|当前去向|帧数|机位/原语义说明|候选SHA匹配|证据|','|---|---|---|---:|---|---|---|']
for row in rows:
 evidence=row.get('manifest') or row['evidence'];match='不在15份中' if not row['provided_in_request15'] else ('一致' if row.get('provided_candidate_SHA_matches') else '需核差异');lines.append('|'+row['id']+'|'+row['group']+'|'+row['status']+'|'+str(row.get('frames',180))+'|'+row.get('label_route_notes','保原空槽及原已批标签')+'|'+match+'|['+Path(evidence).parent.name+']('+evidence.replace('\\','/')+')|')
lines+=['','原15交接SHA：'+sha(source)+'。逐款冻结SHA、原请求和接触表完整字段见逐款对账.json。','','已完成版本继续逐批报审，不重复原生/编码，不再使用旧单款AWM任务。今后有必要新录时按新规5–10款/job、窗1/全账号3、已有镜像；编码本机，失败2次停报，在途不强杀。',''];(out/'README.md').write_text('\n'.join(lines),encoding='utf-8')
pointer={'at':m['at'],'table':str(out/'README.md'),'json':str(target),'sha256':sha(target),'source_handoff_sha256':sha(source),'original14':14,'supplement16':16,'rendered29':29,'existing_V28':['16023'],'capture_remaining':0,'provided15_SHA_matched':15-len(unmatched),'unmatched_ids':[r['id'] for r in unmatched]};(S/'原请求15_特殊30对账_当前指针.json').write_text(json.dumps(pointer,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(pointer,ensure_ascii=False))
