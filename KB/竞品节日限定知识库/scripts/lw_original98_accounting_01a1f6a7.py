"""Reconcile the historical original98 risk pool with its first72 and the precise remaining26; no new approvals."""
import json,hashlib,re
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';C=A/'LW角色发黑_01a1f6a7';S=C/'冲刺_1356';E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
risk=read(A/'LW角色发黑_修复清单_20261120.json')['repair_candidate_ids'];assert len(risk)==len(set(risk))==98
baseline=[]
for label in ['第一10','第二10','第三10_高光','第四10','第五10','第六10','尾9']:baseline+=read(C/('报审_修复'+label)/'manifest.json')['ids']
samples=read(C/'报审_三款对照.json')['ids'];assert len(baseline)==69 and len(set(baseline+samples))==72 and set(baseline+samples)<=set(risk)
remaining=[sid for sid in risk if sid not in set(baseline+samples)];assert len(remaining)==26
twelve=[]
for label in ['回收请求10','回收尾2']:twelve+=read(C/('报审_修复'+label)/'manifest.json')['ids']
assert len(set(twelve))==12 and set(twelve)<=set(remaining)
state=read(S/'状态.json');events={r['id']:r for r in state['LW_bulk_review_events']};scope={r['id']:r for r in read(E/'approved_scope.json')['records']}
staged={};bindings=read(S/'13根原请求_旧PNG元数据绑定.json');bound={r['id']:r for r in bindings['records']}
for label in ['回收请求10','回收尾2']:
 p=E/('冲刺准备_'+label)/'sample_stage.json';m=read(p);staged.update({r['id']:{**r,'stage_manifest':str(p),'stage_manifest_sha256':sha(p)} for r in m['records']})
reasons={
 '15011':'原SimpleAnimation/WorldBuildingAniEffect组件未被首批宿主完整承接；后用全原组件宿主恢复，132对原状态/时钟通过。',
 '16020':'原LookAtY组件需恢复；后从原workspace回收旧PNG，按原648预滚保持原机位与原组件，216帧通过。',
 '16013':'原手动idle片段属独立播放路由，不能当默认地图自动循环；保原手动标签及360对状态/时钟，已出图。',
 '16024':'原Simple组件与参考链需恢复；后来旧PNG指针失效，从原job回收，补原388预滚解决同机位首时钟不齐，194对通过。',
 '16014':'原Nova Counter/UV/Apply及Simple需完整原链；后取回原容器9251887f，保原603预滚，201帧通过。',
 '16022':'原Simple组件/原时钟需完整兼容；旧原帧恢复后保原688预滚，172对状态/时钟通过。',
 '16031':'原Nova Counter/UV/Apply需完整原链；后复用原容器9251887f与原212预滚，212帧通过。',
 '16029':'原Nova Counter/UV/Apply需完整原链；后复用原容器9251887f与原392预滚，196帧通过。',
 '16015':'原Nova及双Director拓扑不能套单Director宿主；保原明确主Director、原546预滚，160帧通过。',
 '16030':'原Nova Counter/UV/Apply需完整原链；后复用原容器9251887f与原212预滚，182帧通过。',
 '16023':'原Mesh空材质槽不应填材质；核回原V29快照/原APK/主光回执后确认本就含正确V28，保180帧原空槽，提出无需重复替换，待leader复核。',
 '16027':'原紫色霓虹有2个精确洋红点，需保源颜色并消歧两个旧作业；绑定原视觉核验+receipt后重渲192帧，新精确洋红0，未涂改。',
 '16050':'原Simple禁用，首批宿主不兼容；13请求交接中此根兼容数0，未混入12。后保原禁用/零时钟，真实原Timeline/PS动态200帧通过。',
 '16193':'原Nova及原请求需恢复；从原owned23_D工作区按receipt取回请求/容器、原720预滚后240帧通过。'}
rows=[];manifest_cache={};approved_ids={sid for event in state.get('LW_bulk_approval_events',[]) for sid in event['ids']};assert set(baseline)<=approved_ids
for sid in remaining:
 event=events.get(sid);request_binding=None
 if sid in twelve:
  good=[r for r in bound[sid]['candidates'] if r.get('exact_metadata_binding') and r.get('supported_by_current_APK')];assert len(good)==bound[sid]['exactly_bound_compatible_candidates']==1 and good[0]['request_sha256']==staged[sid]['old_capture_request_sha256'];request_binding=good[0]
  if sid=='16176':reason='原后半宽画幅回补1536×1024；同ID方图候选probe不匹配，先排除旧版，再绑定原宽幅请求进入回收批。'
  elif sid in ['16149','16154','16189','16215']:reason='原后半清晰重录的独立请求未在首轮汇总索引；从原证据找回并与旧PNG的probe/done/frames逐字节绑定后进入回收批。'
  elif sid in ['16041','16124']:reason='原前半让渡Q/V14的独立请求未在首轮汇总索引；找回原请求并按旧PNG三元数据精确绑定后进入回收批。'
  else:reason='原前半让渡R8竖画幅请求需单独找回；原1024×1536机位/画幅及旧PNG三元数据绑定后进入回收批。'
 else:reason=reasons[sid]
 row={'id':sid,'name':scope[sid]['name'],'pool':'original98','in_original_request12':sid in twelve,'reason_for_not_in_first69_and_subsequent_resolution':reason,'original_request_binding':request_binding}
 if event:
  p=Path(event['manifest'])
  if str(p) not in manifest_cache:manifest_cache[str(p)]=(read(p),sha(p))
  manifest,digest=manifest_cache[str(p)];review=read(p.parent/'逐款视觉复核.json');assert review['source_manifest_sha256']==digest and review['self_visual_review']=='passed';rec=next(r for r in manifest['records'] if r['id']==sid)
  assert rec['source_bundles_match_old_native_SHA'] and rec['source_shader_material_texture_changes'] is False and Path(rec['original_frames']['path']).is_file()
  request=Path(rec['native_input'])/'requests'/(sid+'-cycle.json');assert request.is_file();capture=read(request)
  if re.search(r'原\d+预滚',reason):
   assert isinstance(capture.get('comparisonPreflightFrames'),int);reason=re.sub(r'原\d+预滚','原'+str(capture['comparisonPreflightFrames'])+'预滚',reason);row['reason_for_not_in_first69_and_subsequent_resolution']=reason
  row.update(status='已重渲自验报审·新媒体待leader批准',frames=rec['frames'],reviewed_at=event['at'],manifest=str(p),manifest_sha256=digest,contacts=manifest['contacts'],decoded_cover_contacts=manifest['decoded_cover_contacts'],original_source_request_current_input=str(request),comparison_preflight_frames=capture.get('comparisonPreflightFrames'),native_original_bundle_SHA_matched=True,ready_for_new_batch_review=True)
  assert sid not in approved_ids
 else:
  assert sid=='16023';resolution=next(r for r in state['LW_no_replacement_resolutions'] if r['id']==sid);assert sha(Path(resolution['evidence']))==resolution['sha256'];row.update(status='原已使用正确V28·保旧媒体·排除项待leader复核',frames=180,evidence=resolution['evidence'],evidence_sha256=resolution['sha256'],ready_for_new_batch_review=False)
 rows.append(row)
assert len(rows)==26 and sum(r['ready_for_new_batch_review'] for r in rows)==25
supplement=set(read(S/'筛外182_视觉补列候选.json')['candidate_ids']);assert len(supplement)==56 and not supplement&set(risk)
output=D/'原98风险池_26款去向_1700';output.mkdir(exist_ok=True)
report={'at':datetime.now().astimezone().isoformat(),'goal':'Explain every original98 minus first69 bulk plus3 method samples, separate historical request blockers from current completed candidates','original_pool_98':risk,'historical_first69_bulk_ids':baseline,'method_sample3_ids':samples,'historical72_count':72,'remaining26_ids':remaining,'original_request12_ids':twelve,'other14_ids':[sid for sid in remaining if sid not in twelve],'request12_all_currently_completed':True,'original98_current_counts':{'bulk_approved':69,'method_samples_approved':3,'new_media_self_reviewed_pending':25,'existing_V28_no_new_replacement_proposed':1,'source_blocked_unfinished':0,'capture_unfinished':0},'supplement56_separate_pool':True,'global_bulk_approved':len(approved_ids),'global_bulk_pending':150-len(approved_ids),'formal_publication_receipts_received':len(state['official_replacement_ids']),'request_binding_source':str(S/'13根原请求_旧PNG元数据绑定.json'),'request_binding_source_sha256':sha(S/'13根原请求_旧PNG元数据绑定.json'),'historical_request_note':bindings['note'],'classification_scope':'Not all98 are proven wrong colors.16023 exclusion proposed from actual original V28 runtime; original null-slot warning retained. Raw rendered-ZIP retention is distinct from original resource availability.','records':rows};target=output/'逐款去向.json';target.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# 原98风险候选：72与剩26逐款对账','','98＝69款批量已批＋3方法样本已批＋25款新媒体已自验报审待批＋16023原已正确V28、保旧媒体待复核。后补56另池，不混入98；当前0款卡原资源、0款尚未采集。','','当时所说12款全部来自这26款：'+', '.join(twelve)+'。原请求分散在后半清晰重录/宽幅回补及前半让渡Q/R8，旧AWM接口404时用本地已批旧PNG及probe/done/frames三元数据绑定。13份交接中16050因原Simple不兼容被明确排除，得到可继续的12；不是另12款新增，也不等于26款都已证错色。','','这12款已经分“回收请求10”与“回收尾2”完成。首轮未进批原因与后续处理在下表；保旧机位/画幅/原组件和标签，原JSON/资源不改。','','|ID|名称|未进前批的原因及后续处理|当前去向|原帧数|报审/审计证据|','|---|---|---|---|---:|---|']
for r in rows:
 evidence=r.get('manifest') or r['evidence'];lines.append('|'+r['id']+'|'+r['name'].replace('|','/')+'|'+r['reason_for_not_in_first69_and_subsequent_resolution']+'|'+r['status']+'|'+str(r['frames'])+'|['+Path(evidence).parent.name+']('+evidence.replace('\\','/')+')|')
lines+=['','12款的两个精确新版本：']
for label in ['回收请求10','回收尾2']:
 p=C/('报审_修复'+label)/'manifest.json';m=read(p);lines+=['','- '+label+'：'+', '.join(m['ids'])+'；'+str(m['native_frame_pairs'])+'同帧；冻结SHA '+sha(p)+'；旧新/封面解码接触表见 '+str(p.parent)+'。']
lines+=['','“缺源0”指没有未完成款正卡原DLC/原请求；不宣称所有历史旧渲染ZIP仍物理保留。已形成逐帧比较的新媒体及源请求证据仍在；历史清理指针另记。新媒体待逐批批准，批准不等于实际上线，不据此清新原帧。',''];(output/'README.md').write_text('\n'.join(lines),encoding='utf-8')
pointer={'at':report['at'],'json':str(target),'sha256':sha(target),'table':str(output/'README.md'),'original98':98,'first72':72,'remaining26':26,'original_request12':twelve,'new_media_pending':25,'existing_V28_no_replacement':['16023'],'source_blocked_unfinished':0};(S/'原98风险池_26款去向_当前指针.json').write_text(json.dumps(pointer,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(pointer,ensure_ascii=False))
