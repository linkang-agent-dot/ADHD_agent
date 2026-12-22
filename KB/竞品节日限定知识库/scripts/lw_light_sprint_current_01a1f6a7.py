"""Idempotent current entry, exact reviewed batch index and handoff. Preserve historical reports and frozen media."""
import json,hashlib,shutil,re
from pathlib import Path
from datetime import datetime
from competitor_awm_submission_counts_01a1f6a7 import effective_awm_limits
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';C=A/'LW角色发黑_01a1f6a7';D=C/'冲刺_1356';E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();s=read(D/'状态.json');now=datetime.now().astimezone().isoformat();events=s['LW_bulk_review_events'];ids={x['id'] for x in events};risk=set(read(A/'LW角色发黑_修复清单_20261120.json')['repair_candidate_ids']);reviewed=[]
no_replacement=s.get('LW_no_replacement_resolutions',[])
for rec in no_replacement:assert sha(Path(rec['evidence']))==rec['sha256']
resolved_ids={r['id'] for r in no_replacement};assert not resolved_ids&ids
approval_events=s.get('LW_bulk_approval_events',[]);approved_by_source={};approved_ids=set()
for event in approval_events:
 assert sha(Path(event['approved_manifest']))==event['approved_manifest_sha256'] and sha(Path(event['source_manifest']))==event['source_manifest_sha256']
 approved=read(Path(event['approved_manifest']));assert approved['leader_verdict']=='approved' and approved['ids']==event['ids']
 approved_by_source[event['source_manifest_sha256']]=event;approved_ids.update(event['ids'])
assert approved_ids<=ids
withdrawals=[r for r in s.get('LW_bulk_withdrawal_events',[]) if r.get('active',True)];withdrawn_ids={r['id'] for r in withdrawals};preserved_ids={r['id'] for r in s.get('LW_original_preservation_events',[]) if r.get('active',True)}
for r in withdrawals:assert sha(Path(r['source_manifest']))==r['source_manifest_sha256'] and sha(Path(r['evidence']))==r['evidence_sha256']
assert withdrawn_ids<=ids and not withdrawn_ids&approved_ids
pending_ids=ids-approved_ids-withdrawn_ids;closeout=s.get('LW_closeout')
if closeout:assert sha(Path(closeout['json']))==closeout['sha256']
for p in sorted(set(C.glob('报审_修复*/manifest.json'))|{Path(e['manifest']) for e in events}):
 proof=p.parent/'逐款视觉复核.json'
 if not proof.is_file():continue
 v=read(proof)
 if v['source_manifest_sha256']!=sha(p):continue
 m=read(p);reviewed.append({'directory':p.parent.name,'ids':m['ids'],'count':len(m['ids']),'SHA256':sha(p),'manifest':str(p),'leader_verdict':m['batch_leader_verdict']})
for batch in reviewed:
 if batch['SHA256'] in approved_by_source:batch.update(leader_verdict='approved',approval=approved_by_source[batch['SHA256']])
 if set(batch['ids'])<=withdrawn_ids:batch.update(leader_verdict='retain_original_no_media_replacement',withdrawal=withdrawals)
native_ids=set();encoded_ids=set();unreturned=[];batches=[]
for p in sorted(set(E.glob('冲刺准备_*/jobs.json'))|set(Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120').glob('冲刺准备_*/jobs.json'))):
 rows=read(p)['jobs'];er=p.parent/'encode_jobs.json';enc=read(er) if er.is_file() else {};captured={sid for sid,x in rows.items() if x.get('released') and x.get('native_captured')};encoded={sid for sid,x in enc.items() if x.get('verified')};native_ids|=captured;encoded_ids|=encoded
 for sid,x in rows.items():
  if not x.get('released'):unreturned.append({'id':sid,'job':x['job'],'serial':x['serial']})
 batches.append({'directory':p.parent.name,'native_returned_captured':len(captured),'encoded_verified':len(encoded),'total':len(read(p.parent/'sample_stage.json')['ids'])})
summary={'at':now,'method_approved':s['LW_color_approval'],'reviewed_bulk_IDs':sorted(ids),'reviewed_bulk_count':len(ids),'samples':3,'risk98_remaining':len(risk-ids-{'16166','16216','16054'}),'all_character_scope':280,'other182_character_scope_still_pending':182,'native_completed_count':len(native_ids),'encoded_completed_count':len(encoded_ids),'formal_replacement_count':len(s['official_replacement_ids']),'SS_complete':40,'reviewed_batches':reviewed,'pipeline_batches':batches,'unreturned_device_jobs':unreturned,'disk_free_GiB':{x:round(shutil.disk_usage(x+':/').free/2**30,3) for x in ['C','D','E']},'web_modified':False,'files_deleted':False,'known_deferred_ids':s.get('LW_route_deferred_ids',[])};(D/'当前进度与接管.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
supplement=D/'筛外182_视觉补列候选.json';extra=set(read(supplement)['candidate_ids']) if supplement.is_file() else set();summary.update(supplement_candidate_count=len(extra),supplement_remaining=len(extra-ids),total_comparison_candidate_count=len(risk|extra),total_comparison_remaining=len((risk|extra)-ids-{'16166','16216','16054'}),other182_cover_three_timepoint_screened=bool(extra),other182_character_scope_still_pending=182-len(extra));(D/'当前进度与接管.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
references=read(D/'剩余候选与原参考_当前.json') if (D/'剩余候选与原参考_当前.json').is_file() else {};summary.update(original_PNG_missing_ids=references.get('missing_original_PNG_ids',[]),native_count_includes_host_probe=True,formal_replacement_scope='Only received receipts; external night publication not inspected');(D/'当前进度与接管.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
summary.update(no_replacement_resolutions=no_replacement,risk98_remaining=len(risk-ids-resolved_ids-{'16166','16216','16054'}),supplement_remaining=len(extra-ids-resolved_ids),total_comparison_remaining=len((risk|extra)-ids-resolved_ids-{'16166','16216','16054'}));(D/'当前进度与接管.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
cleanup_path=D/'渲染清理1450_当前指针.json';cleanup=read(cleanup_path) if cleanup_path.is_file() else None
if cleanup:
 assert sha(Path(cleanup['receipt']))==cleanup['receipt_sha256'];summary.update(files_deleted=bool(cleanup['deleted_files']),render_cleanup=cleanup);(D/'当前进度与接管.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
summary.update(bulk_approved_IDs=sorted(approved_ids),bulk_approved_count=len(approved_ids),bulk_pending_approval_count=len(pending_ids),bulk_approval_events=approval_events,bulk_withdrawn_candidate_ids=sorted(withdrawn_ids),original_preserved_ids=sorted(preserved_ids),LW_closed=bool(closeout),closeout=closeout);(D/'当前进度与接管.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
summary.update(original98_approved_bulk_count=len(risk&approved_ids),original98_pending_new_media_approval_count=len(risk&pending_ids),original98_method_sample_count=len(risk&{'16166','16216','16054'}),original98_no_replacement_ids=sorted(risk&(resolved_ids|preserved_ids)),supplement56_approved_bulk_count=len(extra&approved_ids),supplement56_pending_new_media_approval_count=len(extra&pending_ids));(D/'当前进度与接管.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
accounting_path=D/'原98风险池_26款去向_当前指针.json';accounting=read(accounting_path) if accounting_path.is_file() else None
if accounting:
 assert sha(Path(accounting['json']))==accounting['sha256'];summary['original98_accounting_snapshot']=accounting;(D/'当前进度与接管.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
special_path=D/'原请求15_特殊30对账_当前指针.json';special=read(special_path) if special_path.is_file() else None
if special:
 assert sha(Path(special['json']))==special['sha256'];summary['special30_request15_reconciliation']=special;(D/'当前进度与接管.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
legacy13_path=D/'旧13PNG清理核验_当前指针.json';legacy13=read(legacy13_path) if legacy13_path.is_file() else None
if legacy13:
 assert sha(Path(legacy13['json']))==legacy13['sha256'];summary['legacy13_cleanup_audit']=legacy13;(D/'当前进度与接管.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
fallback20_path=D/'旧参考MP4替代_1852授权与20款现状.json';fallback20=read(fallback20_path) if fallback20_path.is_file() else None
if fallback20:
 assert sha(Path(fallback20['json']))==fallback20['sha256'];summary['historical_missing20_MP4_reference_authorization']=fallback20;(D/'当前进度与接管.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
cache2008_path=D/'构建缓存2008_授权与核验.json';cache2008=read(cache2008_path) if cache2008_path.is_file() else None
if cache2008:
 assert sha(Path(cache2008['receipt']))==cache2008['receipt_sha256'];summary['finished_build_cache_permission_and_check']=cache2008;(D/'当前进度与接管.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
awm_policy_path=D/'AWM限流_1710_现行规则.json';awm_policy=read(awm_policy_path) if awm_policy_path.is_file() else None
awm_limits=effective_awm_limits(datetime.fromisoformat(now)) if awm_policy else None
if awm_policy:summary.update(AWM_policy_current=awm_policy,AWM_effective_limits_now=awm_limits);(D/'当前进度与接管.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
old=C/'README.md';backup=C/'README_历史_至首10.md'
if not backup.exists():shutil.copyfile(old,backup)
doc=f'''# LW角色V28受光修复：当前交付与接管

更新时间：{now}。leader最新14:04已批准16166/16216/16054同机位同帧修法，颜色门槛解除。当前批修自验并报审 **{len(ids)}款**，另3款样本；正式替换 **{len(s['official_replacement_ids'])}款**。本批新媒体仍须leader逐批批准，再由夜班仅换媒体、保ID。SS40此前已交齐，不重复录制。

当前原生完整且卸载归还 {len(native_ids)}款，编码校验 {len(encoded_ids)}款；未归还登记 {len(unreturned)}个（不把此数冒充后台running状态）。精确在途job/ID、各批状态与E实测见[当前机器账](冲刺_1356/当前进度与接管.json)。磁盘GiB：{summary['disk_free_GiB']}。旧磁盘阻塞已解除，16100 PNG也已补齐；先前低空间/待颜色的说法仅属历史。

## 已报审的冻结版本

|交付入口|数量|精确ID|manifest SHA256|
|---|---:|---|---|
'''
for row in reviewed:
 link=row['directory']+'/README.md' if Path(row['manifest']).parent.parent==C else (Path(row['manifest']).parent/'README.md').as_posix()
 doc+='|['+row['directory']+']('+link+')|'+str(row['count'])+'|'+', '.join(row['ids'])+'|'+row['SHA256']+'|\n'
doc+='''
第一10的16100 PNG另取回执和夜班补充PNG映射在其目录；原冻结报审未改。第三10以“高光”后缀版本为当前报审，原无后缀仅预备历史，未计第二次。每款完整GIF/MP4/原PNG来源及新旧同帧对照路径在各manifest；不要用旧原生版本或旧批准替新APK/新媒体背书。

## 范围、保留与待续

- [全部280角色Shader精确清单](冲刺_1356/全部角色Shader精确ID_1404.json)来自314个既有已批LW ID及逐根实际Renderer→材质→Shader引用。98为低亮优先风险池，不等于所有含角色ID，也不等于98都已证错色。优先池目前剩 '''+str(summary['risk98_remaining'])+''' 款；筛外182原封面三时点抽看已完成，补列 '''+str(len(extra))+''' 疑似主体近黑款，另见[精确补列清单](冲刺_1356/筛外182_视觉补列候选.json)，补列尚待 '''+str(len(extra-ids))+''' 款对照。其余126仅封面未见明显异常，非全周期无问题结论。280旧probe未记光照旗标，不把“字段缺失”当成“没有灯”。
- 常规用97ef冻结宿主；完整原组件R2宿主ac2867…保同一44e357…光照管线，原游戏组件代码逐字节不改。16024原生194帧组件/原Default状态探针已通过，但缺旧PNG，不计交付；15011原WorldBuildingAniEffect+Simple路线已132帧同帧/同状态对照通过并单款报审。见[全组件探针](冲刺_1356/全原组件宿主_R2_探针回执.json)。不能据此泛放Nova/LookAt、禁用/空Default、原Mesh空槽或原霓虹例外。
- 原缺13份请求中的12款已恢复并交审；筛外补列9份也已按旧PNG ZIP SHA及probe/done/frames三元数据唯一绑定，见[补列9来源](冲刺_1356/补列9根原请求_旧PNG元数据绑定.json)。其中16203保原宽幅版本，不拿封面回补混源。原宽高、机位、原周期不变。
- 当前旧PNG失效精确清单和其余在途看[原参考机器账](冲刺_1356/剩余候选与原参考_当前.json)。11款命中原窗核实的清理回执，其余分别查来源；不能把缺路径一律叫资产丢失，也不能新重录冒充历史原帧。严格旧新原PNG对照缺参考就待续。原16023空Mesh槽、16027原霓虹2点仍需原语义兼容，不填材质/不改色。
- 本窗未改/删旧GIF、MP4和已批准manifest；旧PNG完整性按上面的独立账，不宣称旧档全齐。新增A/B/C=0/0/0，只交候选和替换映射，不写网页、不自动发布。当前正式替换0仅表示未收到新回执，外部夜班替换不作无证声明。空槽、偏小等原标签由夜班保留。

## 可复用执行入口

1. `lw_light_sprint_prepare_batch_01a1f6a7.py plan|stage|attach --label 第四10/第五10/第六10/尾9`：精确原DLC/CRC/SHA、原2019头规范化后必须与旧native SHA同字节，原机位和周期不改。已stage/attach目录不盲重跑。全体第一10/第二10早期准备脚本同样非幂等，不能重建覆盖。
2. 设置`LW_LIGHT_BATCH_ROOT=E:/CompetitorRender/LWLight_01a1f6a7_20261120/冲刺准备_<批名>`，调用`sprint_pump`和`sprint_encode_pump`；现有文件前缀均`lw_light_`，后缀`_01a1f6a7.py`。编码默认node27/cp310，node16同cp310但有外部构建锁，不能动/删外部锁。排队15分钟上限含waiting-lock，仅取消自己的任务；已有离线fallback脚本，但本轮常规批次尚未实际走它，不能说已验证离线成片。
3. 真机只用free且共享登记released的设备，白天本窗≤3台；21–09及周末按最新放宽规则。Vivo314与LEM XNC本工具安装普通确认超时，已排除；R52/OXF/TET/YSE本轮成功。共享ADB异常只留证，不重启daemon、不抢镜像或他人job。工具完成卸载并凭原回执/日志归还；成功原帧直交编码，不重复落散PNG。
4. `lw_light_sprint_review10_01a1f6a7.py`支持实际尾批≤10，环境变量`LW_LIGHT_BATCH_LABEL`决定新报审目录；实际看同帧旧新和GIF四时点后才`--reviewed`，否则不计自验。默认6s窗口若主体晚出现，用完整原PNG择6s高光，保全窗口前景；不重绘/不补色/不改Shader。封面改版须另出冻结manifest，不能偷偷改已报审媒体。

核心源：V28通用管线SHA44e3570dbdbc86c41c0c49fda1d333be219e275d606bc40bfd79b36d7a77eaad；冻结私有APK SHA97ef21d289cdeabc39241d9a0ae892f0cfb5f3bebadb4ec8c1f85102ce4c7b3e。仅原URP每对象LightData/OcclusionProbe及Cull前中性白方向光，固定旧机位字段；原Shader/材质/贴图及原播放状态不改，不宣称原游戏整场景环境等价。冷工程不复制Library，已硬链接APK禁止覆盖重建。

整点Windows任务16:00已实跑exit0，后续每小时到11-22 24:00；仅读已存证据报告，不自动渲染。状态.json由主流程更新自验/批准事件，批泵进度写各自native_progress.json，避免覆盖总账。单款>30分钟待续，先出能出的；周一只留验收补漏。详细早期推导和样本链见[历史说明](README_历史_至首10.md)，最新复用方法见[冲刺入口](冲刺_1356/README.md)。
'''
doc=doc.replace('正式替换 **','已收到正式替换回执 **',1)
if awm_policy:doc=doc.replace('更新时间：','**AWM现行17:10限流（覆盖下方旧并发/夜间周末不限/远程编码流程）**：新编码全部本机ffmpeg；AWM仅必要真机原生，一job至少5–10款，本窗同时≤1、全账号≤3，mac13不得新开镜像；同款失败2次停报，不自动连发重试，在途跑完不强杀。旧单款原生泵/远端编码泵已停；150已录齐，批复流程无需新增AWM job。本机入口 `scripts/lw_light_sprint_local_encode_01a1f6a7.py --id <ID>`；已验语法/依赖，尚未运行新本机成片。整点已加本窗去重提交job数，见[现行规则](冲刺_1356/AWM限流_1710_现行规则.json)及D:/CompetitorRender/LWLight_01a1f6a7_20261120/AWM限流_1710/。\n\n更新时间：',1)
if awm_policy and awm_policy.get('latest_dispatch_at'):
 rule_time=awm_policy['latest_dispatch_at'][11:16];size=str(awm_policy['native_batch_min_skins_per_job'])+'–'+str(awm_policy['native_batch_max_skins_per_job']);hour_limit=str(awm_limits['jobs_per_window_per_hour']);doc=doc.replace('AWM现行17:10限流','AWM现行'+rule_time+'分时规则').replace('一job至少5–10款','每device job打包'+size+'款，不足10先攒；当前时段每窗每小时≤'+hour_limit+' job').replace('本窗同时≤1、全账号≤3','当前窗并发≤'+str(awm_limits['concurrent_per_window'])+'、全账号≤'+str(awm_limits['concurrent_same_account'])+'（上海工作日09–21为5job/h/窗1/账号3，夜间及周末为10job/h/窗2/账号6）').replace('整点已加本窗去重提交job数','整点已加本窗去重job数／device每job平均计划款数（无job显示不适用）')
if resolved_ids:
 doc+='\n## 已有正确受光，保留旧媒体\n\n'+', '.join(sorted(resolved_ids))+'：原已批作业已含同SHA V28管线、真实白方向光及LightData/OcclusionProbe；180帧原空材质槽保持。只提交来源复核，不计新重渲/替换。证据：'+str(no_replacement[0]['evidence'])+'。154风险候选池=150款批量候选＋3方法样本＋1款原已用V28；尚余'+str(summary['total_comparison_remaining'])+'款采集。夜班只按新版本批准回执替换。\n'
doc=doc.replace('原16023空Mesh槽、16027原霓虹2点仍需原语义兼容，不填材质/不改色。','16023已核原V29作业本就含V28受光，保原空Mesh槽，不重复重渲；16027原霓虹已完成新录，192帧不改色，新精确洋红像素0，旧原2点保留在来源证据。')
if Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/原作业旧PNG恢复_16024/回收验证.json').is_file():
 doc=doc.replace('16024原生194帧组件/原Default状态探针已通过，但缺旧PNG，不计交付','16024原194旧PNG已从原job工作目录真实回收至D；R2探针组件通过但预滚194vs原388导致Simple首时钟不齐，不能算同帧交付。新D私有采集器补源预滚等待帧，实测/逐帧复核前不加计')
 if '16024' in ids:doc=doc.replace('新D私有采集器补源预滚等待帧，实测/逐帧复核前不加计','新D宿主371f515e补源388预滚后，194对Simple状态/时钟严格通过，已单款报审且只计一次；新媒体仍待leader批准，完整批次链接见上表')
policy_path=D/'磁盘规则_最新.json'
if policy_path.is_file():
 policy=read(policy_path);doc+='\n## 最新磁盘规则（覆盖早期新文件放E）\n\n按最新收到leader14:25紧急派单，禁止E新落盘；所有新产物写 `'+policy['new_large_outputs_root']+'`，预算后D仍须≥5GiB。每次开工检查C/D/E，任一盘<5GiB立即报leader。旧E目录仅可读盘点，删/挪必须先获leader批准；成品/原帧/冻结APK/源证据保留。旧staging脚本含E硬编码，续做前须先适配新D输出根，不直接复跑。规则和最近实测见[磁盘规则](冲刺_1356/磁盘规则_最新.json)，整点报告已纳入三盘阈值监测。\n'
doc=doc.replace('280旧probe未记光照旗标，不把“字段缺失”当成“没有灯”。','部分旧probe未记光照旗标，不把“字段缺失”当成“没有灯”；16023保有原主光运行回执，已另列原V28来源复核。')
total_pointer=D/'150款报审总索引_当前指针.json'
if total_pointer.is_file():doc+='\n## 待批媒体总索引\n\n[150款本地媒体总索引](D:/CompetitorRender/LWLight_01a1f6a7_20261120/150款报审总索引/README.md)汇总精确ID、冻结批次SHA、接触表及GIF/MP4/新原帧ZIP本地路径。当前指针见[独立总索引指针](冲刺_1356/150款报审总索引_当前指针.json)。仅待批接库，不是新版本批准或上线回执。\n'
if cleanup:doc+='\n## 已授权渲染清理\n\n14:50授权下仅删除16024已废弃R2技术探针194张PNG，估算释放0.008393GiB；原R2元数据、真实旧PNG及已报审R3新媒体保留。600份LW媒体/新原帧ZIP、120份SS成品存在，源闭包/宿主/构建脚本/全部JSON/接触表不动。[独立清理回执](冲刺_1356/渲染清理1450_当前指针.json)记录逐文件清单，不改冻结报审manifest。\n'
if approval_events:
 doc=doc.replace('本批新媒体仍须leader逐批批准，再由夜班仅换媒体、保ID。','批量新媒体已获精确批准'+str(len(approved_ids))+'款，余'+str(len(pending_ids))+'款待批；夜班按独立已批映射仅换媒体、保ID，批准不等于已上线。')
 doc+='\n## 已批准的新媒体版本\n\n'
 for event in approval_events:doc+='- '+event['dispatch_at']+'：'+', '.join(event['ids'])+'。批准清单：'+event['approved_manifest']+'；SHA '+event['approved_manifest_sha256']+'。同目录夜班替换映射可用，未收到实际替换回执前保原帧。\n'
if accounting:doc+='\n## 原98池的72＋26逐款对账\n\n[26款逐项去向表](D:/CompetitorRender/LWLight_01a1f6a7_20261120/原98风险池_26款去向_1700/README.md)回答17:00派单：历史72＝69批量＋3方法样本；余26中12是回收原请求10＋尾2，全部属原98池，不与后补56混计。对账快照截至'+accounting['at']+'：25已重渲自验报审，16023原已正确V28、保旧媒体待复核；无未完成取源或采集。后续批准进度以当前机器账为准，别把历史“尚缺26”当今日待渲数量。\n'
if special:doc+='\n## 17:16原请求15与特殊30款\n\n[逐项对账](D:/CompetitorRender/LWLight_01a1f6a7_20261120/原请求15_特殊30款对账_1716/README.md)：15份交接恰为补列特殊16中除10019之外的15，均与实际采用原请求SHA一致；原98特殊14＋补列特殊16共30，29已重渲自验，16023原已正确V28保旧媒体待复核。16255/16309的宽幅候选仅封面回补，不能混作原完整详情；本次严格同帧版沿原完整PNG的768方图，16203则确为1536×1024宽幅。原26表和此表均为时点快照，后续批准见当前账。无待采集/无新增AWM。\n'
if legacy13:
 doc=doc.replace('11款命中原窗核实的清理回执，其余分别查来源；不能把缺路径一律叫资产丢失，也不能新重录冒充历史原帧。严格旧新原PNG对照缺参考就待续。','17:53专项核验已按完整路径、ID和大小证明13个旧ZIP均被授权清理；此前已恢复到D的13份真实旧PNG逐SHA通过，现有严格对照保留。15011的C原ZIP仍在。后续真缺原帧时，可按最新授权用旧GIF同刻帧，注明有损解码参考，不冒称原PNG；不再找已删旧档。')
 doc+='\n## 17:53旧13款PNG核验\n\n[逐款迁移／删除核验](D:/CompetitorRender/LWLight_01a1f6a7_20261120/旧13PNG_迁移与清理核验_1753/README.md)：13个旧ZIP全部匹配删除回执，此前已恢复的13份D原PNG均在；15011原ZIP保留。LWFront/LWNova现已迁回E普通目录，D旧根缺失不等于整项删除；LWFrontTransfer仍D实目录、E junction。该指令无需新增搜索、AWM或重渲；15011已有132帧对照待批，16023保原正确V28待来源复核。机器证据SHA '+legacy13['sha256']+'。\n'
doc+='\n磁盘18:46补充：C盘uv缓存不清；leader已停止KB自动同步任务并清理.git孤立对象，本窗未执行该清理。新大产物继续D，E禁止新增落盘，任一盘低于5GiB立即回报。已上线批次按精确版本回执清原帧；当前未收新LW替换上线回执，新的原帧继续保留。磁盘窗既有30分钟巡检继续，本窗不另建重复任务。\n'
if '15011' in approved_ids:doc=doc.replace('15011已有132帧对照待批','15011的132帧对照已于18:30获精确批准')
if fallback20:doc+='\n## 18:52历史缺PNG20款：MP4替代授权与现状\n\n[首10＋尾9及16023来源复核](D:/CompetitorRender/LWLight_01a1f6a7_20261120/历史缺PNG20_1852授权对账/README.md)：该历史20款现已全部恢复真实旧PNG，19款V28新媒体已完成报审，16023原正确V28保旧媒体、排除项待复核。76份新媒体及20份旧PNG归档已核SHA；无需重复渲染。18:52授权允许这20款确缺旧原PNG时用旧已批MP4同索引解码帧，接触表明确“旧=有损MP4解码参照”；授权只批准参考方法，不代表批准修复媒体。16024现用恢复的真实旧PNG对照，旧MP4备选仅对此款不再需要，通用授权仍保留。\n'
if cache2008:doc+='\n## 20:08构建缓存授权\n\n本窗已结束且无构建进程的私有工程直属Library／Temp／.gradle可按授权清理，无需逐次报批；保留Assets／Packages／ProjectSettings／outputs／APK／日志／原源／成品，不碰其他窗口或共享Unity工程，不扩大为uv缓存许可。此条覆盖上文一般“删前报批”，仅限该缓存范围。指定UnityProjectOriginalPreroll/Library已由磁盘窗20:11清理，历史释放估计0.4869GiB且缓存外指纹PASS；本窗23:00核验目标已不存在、APK371f515e不变，新增删除0、释放0。[本轮回执与授权](冲刺_1356/构建缓存2008_授权与核验.json)。\n'
review_groups_path=D/'报审分组2035_当前指针.json'
if review_groups_path.is_file():
 review_groups=read(review_groups_path);assert sha(Path(review_groups['index']))==review_groups['sha256'];doc+='\n## 20:35后报审按5～10款分组\n\n[余11款6＋5分组及接触表](D:/CompetitorRender/LWLight_01a1f6a7_20261120/余11_2035分组报审/README.md)，索引为23:03时点快照，后续批准见当前机器账；16023来源复核单列，不计入新媒体。此口径只管报审，不改变AWM每job10～20款规则。\n'
tail6_path=D/'尾6一次报审2054_当前指针.json'
if tail6_path.is_file():
 tail6=read(tail6_path);assert sha(Path(tail6['index']))==tail6['sha256'];doc+='\n## 20:54尾6一次报审\n\n[尾6唯一审核入口](D:/CompetitorRender/LWLight_01a1f6a7_20261120/尾6_2054一次报审/README.md)：10019／16013／16027／16039／16193五款新修复媒体＋16023原正确V28来源排除复核，按leader指令一次报齐；不虚计第六款新媒体。23:06已复核20媒体SHA、16023四份原源证据及原180帧首中尾。此审核索引保留原冻结版本，后续批准状态取当前机器账。\n'
if closeout:doc=doc.replace('# LW角色V28受光修复：当前交付与接管','# LW角色V28受光修复：已收口\n\n**最新最终处置：'+str(len(approved_ids))+'款替换媒体已批＋3款方法样本＋'+','.join(sorted(preserved_ids))+'原样保留，共154款；待录制/待批/待来源决策均0。**\n\n[最终接管说明与夜班映射]('+closeout['table'].replace(chr(92),'/')+')。21:13已批准16027冻结新媒体，覆盖21:07该款保原处置；下方旧“待来源复核/待批/16027不替换”均为历史，以本节及当前机器账覆盖；夜班实际上线回执仍另计。')
old.write_text(doc,encoding='utf-8')
sprint_entry=D/'README.md';sprint_text=sprint_entry.read_text(encoding='utf-8-sig')
entry_header='<!--LW_SPRINT_CURRENT_START-->\n# 当前接管：以本节和上级README为准\n\n'+now+'：LW批修已自验报审'+str(len(ids))+'款＋3已批方法样本，已收正式替换回执'+str(len(s['official_replacement_ids']))+'；SS40已交齐。剩'+str(summary['total_comparison_remaining'])+'候选，旧PNG缺失精确清单取[当前参考账](剩余候选与原参考_当前.json)。9款尾批已录齐、编码归档并报审，无未归还登记。16024已出旧MP4有损同帧参考方案供leader确认，未冒充旧PNG、未计交付。\n\n最新冻结批次、媒体与脚本统一看[上级唯一入口](../README.md)和[当前机器账](当前进度与接管.json)。磁盘低空间和待颜色说明均为历史；不得照下文旧首10流程重复执行。未写网页、未删文件。\n<!--LW_SPRINT_CURRENT_END-->\n\n'
entry_header=entry_header.replace('16024已出旧MP4有损同帧参考方案供leader确认，未冒充旧PNG、未计交付。','16024已用恢复的真实旧PNG完成严格对照；旧MP4备选方案作废。'+('16023已用原正确V28，保旧媒体及原空槽标签，来源复核单独报leader，不冒算重渲。' if resolved_ids else ''))
if '16024' in ids:entry_header=entry_header.replace('16024已出旧MP4有损同帧参考方案供leader确认，未冒充旧PNG、未计交付。','16024已从原job回收194张真实旧PNG；D新宿主补旧388预滚后194对时钟/状态通过并已报审，旧MP4方案不再作为本款参考。')
if awm_policy:entry_header=entry_header.replace('# 当前接管：以本节和上级README为准','# 当前接管：以本节和上级README为准\n\nAWM17:10现行：本机编码；真机每job5–10款，本窗≤1/全账号≤3，mac13不新镜像，同款失败2次停报；旧泵禁用、在途不强杀。150已录齐，无新AWM任务需求。')
if awm_policy and awm_policy.get('latest_dispatch_at'):entry_header=entry_header.replace('AWM17:10现行','AWM'+awm_policy['latest_dispatch_at'][11:16]+'分时现行').replace('真机每job5–10款','真机每job10–20款，不足10先攒；当前小时≤'+str(awm_limits['jobs_per_window_per_hour'])+' job；整点报job数／device平均计划款数').replace('本窗≤1/全账号≤3','当前窗并发≤'+str(awm_limits['concurrent_per_window'])+'/账号≤'+str(awm_limits['concurrent_same_account'])+'；白天5/1/3、夜周末10/2/6（上海时间）')
if approval_events:entry_header=entry_header.replace('；SS40已交齐。','；精确已批'+str(len(approved_ids))+'、待批'+str(len(pending_ids))+'，批准不当作上线；SS40已交齐。')
if closeout:entry_header=entry_header.replace('# 当前接管：以本节和上级README为准','# 当前接管：LW154款已收口；'+str(len(approved_ids))+'替换媒体＋3样本＋'+str(len(preserved_ids))+'保原\n\n21:13批准16027新媒体；16023原空槽保原结案，所有来源决定闭合，下面旧待复核仅历史。最终接管见上级README的最新收口入口。')
if legacy13:entry_header=entry_header.replace('旧PNG缺失精确清单取[当前参考账](剩余候选与原参考_当前.json)。','旧参考历史账保留；最新[13款清理核验](旧13PNG清理核验_当前指针.json)确认旧ZIP已删、D真实旧PNG已提前恢复齐，不再搜索；15011原ZIP仍在。')
if cleanup:entry_header=entry_header.replace('未写网页、未删文件。','未写网页；14:50授权清理仅删旧R2技术探针194张PNG，成品/JSON/真实原源/宿主保留，见独立清理指针。')
if '<!--LW_SPRINT_CURRENT_START-->' in sprint_text:sprint_text=re.sub(r'<!--LW_SPRINT_CURRENT_START-->.*?<!--LW_SPRINT_CURRENT_END-->\s*',lambda _:entry_header,sprint_text,count=1,flags=re.S)
else:sprint_text=entry_header+'> 下方保留早期记录，仅供溯源。\n\n'+sprint_text
sprint_entry.write_text(sprint_text,encoding='utf-8')
report=Path('C:/ADHD_agent/CodexDispatch/reports/01a1f6a7-0341-7dd2-8bad-1c1403d0e1c7.md');text=report.read_text(encoding='utf-8-sig');header='<!--LW_CURRENT_START-->\n# 当前LW修复：自验'+str(len(ids))+'款＋3样本，正式替换'+str(len(s['official_replacement_ids']))+'\n\n'+now+'：优先98剩'+str(summary['risk98_remaining'])+'；另182角色续核。原生已完成/归还'+str(len(native_ids))+'，编码'+str(len(encoded_ids))+'；新媒体逐批待leader批准。SS40已齐，E当前'+str(summary['disk_free_GiB']['E'])+'GiB，旧空间/颜色阻塞已解除；源/旧ID/旧媒体保留。当前入口LW角色发黑_01a1f6a7/README.md及冲刺_1356/当前进度与接管.json。\n<!--LW_CURRENT_END-->\n\n'
header=header.replace('；另182角色续核','；补列'+str(len(extra))+'待'+str(len(extra-ids))+'，另126仅封面抽看').replace('；源/旧ID/旧媒体保留','；旧ID不变，旧GIF/MP4引用不改，旧PNG缺档看独立账')
header=header.replace('正式替换','已收正式替换回执',1)
if approval_events:header=header.replace('；新媒体逐批待leader批准','；批量媒体已批'+str(len(approved_ids))+'、余'+str(len(pending_ids))+'待批；夜班仅换媒体')
if closeout:header=header.replace('# 当前LW修复：','# LW已收口（'+str(len(approved_ids))+'媒体已批＋3样本＋'+str(len(preserved_ids))+'保原）：')
if '<!--LW_CURRENT_START-->' in text:text=re.sub(r'<!--LW_CURRENT_START-->.*?<!--LW_CURRENT_END-->\s*',lambda _:header,text,count=1,flags=re.S)
else:text=header+text
report.write_text(text,encoding='utf-8');print(json.dumps({k:summary[k] for k in ['at','reviewed_bulk_count','native_completed_count','encoded_completed_count','risk98_remaining','formal_replacement_count','disk_free_GiB']},ensure_ascii=False))
