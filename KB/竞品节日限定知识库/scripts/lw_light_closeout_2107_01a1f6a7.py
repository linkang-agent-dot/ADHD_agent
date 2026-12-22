"""Close the LW light repair scope with original-preservation dispositions, not fabricated media approvals."""
import json,hashlib
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';C=A/'LW角色发黑_01a1f6a7';S=C/'冲刺_1356';D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(4*1024*1024):h.update(b)
 return h.hexdigest()
s=read(S/'状态.json');approved=set();media=[]
for event in s['LW_bulk_approval_events']:
 p=Path(event['approved_manifest']);assert sha(p)==event['approved_manifest_sha256'] and sha(Path(event['source_manifest']))==event['source_manifest_sha256']
 m=read(p);assert m['ids']==event['ids'] and m['leader_verdict']=='approved';assert not approved&set(m['ids']);approved.update(m['ids'])
 for r in m['records']:
  for kind in ['cover','detail','mp4','original_frames']:
   f=r[kind];q=Path(f['path']);assert q.is_file() and q.stat().st_size==f['bytes']
  media.append({'id':r['id'],'approved_manifest':str(p),'approved_manifest_sha256':event['approved_manifest_sha256'],'media':{k:r[k] for k in ['cover','detail','mp4','original_frames']}})
assert len(approved)==149
a23=D/'已用V28无需重渲_16023/audit.json';assert sha(a23)=='3712ba00a0259522ddf0637ebe0570c832b243447aff8becabd39a9ce0ea5c40';v23=read(a23)
assert v23['neutral_runtime_verified'] and v23['native_visible_lights']>=1 and v23['source_null_slot_label_retained']
sel=D/'16027已批旧来源绑定/批准来源选择.json';choice=read(sel);v27=Path(choice['published_visual_review']);assert sha(v27)==choice['published_visual_review_SHA256'];old=read(v27)
assert old['max_exact_magenta_pixels_preserved']==2 and old['active_diagnostic_materials_supported']==10 and old['native_material_gate_completed_whole_interval'] and not old['source_pixels_changed']
candidate=D/'报审_修复原霓虹16027/manifest.json';assert sha(candidate)=='f754e3f5afbba5be2b68b514c84312355002359933b89f2117e360a753ae8f3c'
risk=set(read(A/'LW角色发黑_修复清单_20261120.json')['repair_candidate_ids']);extra=set(read(S/'筛外182_视觉补列候选.json')['candidate_ids']);samples={'16166','16216','16054'};preserved={'16023','16027'}
assert len(risk)==98 and len(extra)==56 and not risk&extra and risk==((approved&risk)|samples|preserved) and extra<=approved and len(approved&risk)==93
now=datetime.now().astimezone().isoformat();out=D/'LW收口_2107';assert not out.exists();out.mkdir()
preservation=[{'id':'16023','verdict':'approved_keep_original_no_replacement','reason':'原空Mesh槽源数据如此；原作业已有正确V28受光，保原媒体和标签，不填槽、不重复修复。','evidence':str(a23),'sha256':sha(a23)}, {'id':'16027','verdict':'approved_keep_original_no_replacement','reason':'原第149帧两处洋红像素属于连续紫色霓虹渐变；原10材质均受支持，保原源/原媒体，不涂改两点；新V28候选不进入替换队列。','evidence':str(v27),'sha256':sha(v27),'candidate_not_selected':str(candidate),'candidate_sha256':sha(candidate)}]
mapping=out/'夜班_149已批替换与2原样保留.json';mapping.write_text(json.dumps({'at':now,'only_replace_approved_exact_media':True,'replace_count':149,'records':media,'keep_original':preservation,'original_IDs_metadata_labels_unchanged':True,'publication_receipts_received':len(s['official_replacement_ids']),'no_new_appearance_count':True},ensure_ascii=False,indent=2),encoding='utf-8')
result={'at':now,'authority_dispatch_at':'2026-11-20T21:07:00+08:00','status':'LW light repair source/render/review work closed; night publication receipts separate','original98':{'new_media_approved':93,'method_samples_approved':3,'original_preserved':2,'total':98},'supplement56':{'new_media_approved':56,'total':56},'total_scope':154,'historical_bulk_candidates_self_reviewed':150,'new_media_approved':149,'new_candidate_not_selected_ids':['16027'],'original_preservation':preservation,'pending_new_media_approval':0,'pending_source_decisions':0,'pending_capture':0,'night_mapping':str(mapping),'night_mapping_sha256':sha(mapping),'verified_approved_media_presence_and_sizes':596,'approved_source_manifest_SHA_verified':True,'original_frozen_manifests_or_media_modified':False,'publication_receipts_received':len(s['official_replacement_ids']),'new_AWM_jobs':0,'new_renders':0,'new_deletions':0,'SS_next':'Request sent to LZ01a1f316; wait exact unclaimed/unstarted IDs before claim; keep job policy17:43'}
p=out/'收口结论.json';p.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');pointer={'at':now,'json':str(p),'sha256':sha(p),'table':str(out/'README.md'),'night_mapping':str(mapping),'night_mapping_sha256':sha(mapping),'new_media_approved':149,'original_preserved_ids':['16023','16027'],'pending_approval':0}
s['LW_original_preservation_events']=[{**r,'dispatch_at':'2026-11-20T21:07:00+08:00','received_at':now} for r in preservation]
s['LW_bulk_withdrawal_events']=[{'id':'16027','source_manifest':str(candidate),'source_manifest_sha256':sha(candidate),'reason':'Leader21:07 preserve source-original neon, no replacement; candidate retained as history','evidence':str(p),'evidence_sha256':sha(p)}]
for r in s.get('LW_no_replacement_resolutions',[]):
 if r['id']=='16023':r.update(leader_verdict='approved_keep_original_no_replacement',approval_dispatch_at='2026-11-20T21:07:00+08:00')
s.update(LW_closeout=pointer,checkpoint_at=now,current_phase='LW closed149 replacements approved plus3 method samples and2 originals retained; waiting night receipts; SS LZ handoff requested')
(S/'状态.json').write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8');(S/'LW收口2107_当前指针.json').write_text(json.dumps(pointer,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# LW角色发黑修复：已收口','','结论：149款新修复媒体获批＋3款方法样本＋16023/16027两款保留原样，共154款，待录制/待验收/待来源决策均0；夜班实际发布回执另计，不冒称已上线。','','- 原98池：93替换媒体＋3样本＋2保原；补列56：56替换媒体。','- 150个历史批修自验候选保留冻结，其中16027新候选不采用，未重复算外观新增。','- 16023：原空Mesh槽且原已正确V28受光，保原媒体、原空槽标签，不补材质。','- 16027：原两处洋红像素是紫色霓虹高光，原10材质受支持，保原媒体/像素，不补色；候选留历史，未批作替换媒体。','','## 夜班接库','','使用[149已批替换及2原样保留映射](夜班_149已批替换与2原样保留.json)，每条均绑定独立批准manifest和四媒体SHA；本轮核149批准来源SHA及596文件实际存在/大小。仅换媒体、保ID/标签/配置，旧GIF/MP4保留。原冻结报审和150来源总索引不改。当前收到实际上线回执0，新的原帧保留；收到精确新版本上线回执后按授权清本批帧。','','## 可复用方法与边界','','V28只补原URP每对象LightData/OcclusionProbe及Cull前中性白方向光；原Shader/材质/纹理/源组件/机位/周期不改。原预滚、manual片段、禁用Simple、Nova Counter/UV/Apply、空槽和小主体标签均保留。常规APK97ef21d2；原组件预滚宿主371f515e；两者管线44e3570d同源。恢复的真实旧PNG用于严格对照；历史20款若真缺原帧已获MP4同索引有损参考许可，必须显式标注。','','所有脚本/宿主/源闭包留存，新大产物D、D>=5GiB，E不新增，uv缓存不清。自有结束工程Library/Temp/.gradle按20:08许可清，不碰源码/输出/APK/日志/成品。不得照旧流水账重录或重复领批准。','','## 下一步','','LW生产线关闭，夜班负责已批媒体替换及回执。本窗已联系LZ索要SS尾部未开工精确ID，收到并核无重叠后在分工顶部认领再开工；AWM仍按17:43分时、每job10–20款，encode本机。','']
(out/'README.md').write_text('\n'.join(lines),encoding='utf-8');print(json.dumps(pointer,ensure_ascii=False))
