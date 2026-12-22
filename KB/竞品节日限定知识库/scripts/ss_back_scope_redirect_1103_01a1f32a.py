"""Record explicit LW ownership redirect; keep completed repair snapshots and SS ownership unchanged."""
from pathlib import Path
from datetime import datetime
import json,hashlib
A=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119');B=A/'SS_后半_01a1f32a';O=A/'LW角色发黑_补达1027_01a1f32a';D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def wr(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8',newline='')
baseline=O/'核对回执.json';r=rd(baseline);assert sha(baseline)=='6fc6010bce7278bc1d375c5c325f4ed140b18a19b517394efacb78f05476c188';assert r['remaining_native_comparison']==['16122']
at=datetime.now().astimezone().isoformat();receipt=dict(at=at,authority='Latest user-forwarded leader11:03: LW character-black repair assigned01a1f6a7, main01a1f32a focusesSS',from_window='01a1f32a',LW_repair_owner='01a1f6a7',LW_repair_owner_session='01a1f6a7-0341-7dd2-8bad-1c1403d0e1c7',main_active_work='SS only',main_LW_production_queue=[],LW_followup_explicit_named_ids=['16122'],Taxi16122_new_native_recording_exists=False,historical_original154_closed=True,completed_repair_partition=dict(approved_new_media=149,method_approved_samples=3,original_preserved=['16023','16027']),do_not_restart_completed154=True,latest_C_technical15_SS_assignment_not_cancelled=True,baseline_reconciliation=str(baseline),baseline_reconciliation_sha256=sha(baseline),V28_method=str(O/'方法与接管.md'),night_web_writer='01a1ef08',new_A_B_C=[0,0,0],new_AWM_jobs=0,ownership_redirect_not_media_approval=True)
out=B/'工作范围_最新改派1103.json';wr(out,receipt);wr(O/'LW后续归属_1103.json',receipt)
p=A/'LW角色发黑_修复清单_20261120_当前指针.json';x=rd(p);x.update(current_followup_owner='01a1f6a7',ownership_redirect=str(O/'LW后续归属_1103.json'),ownership_redirect_sha256=sha(O/'LW后续归属_1103.json'),main_01a1f32a_LW_queue_empty=True);wr(p,x)
p=B/'AWM_本窗规则_当前指针.json';x=rd(p);x['work_scope_overlay']=str(out);x['work_scope_overlay_sha256']=sha(out);x['rule_snapshot_workload_is_historical']=True;wr(p,x)
p=B/'范围与进度.json';s=rd(p);s.update(current_work_category='SS only; LW followup owner01a1f6a7 per11:03',scope_redirect_receipt=str(out),LW_followup_owner='01a1f6a7',LW_active_queue=[]);wr(p,s)
for p in [D/'当前运行与剩余20.json',D/'当前运行与剩余25.json']:
 x=rd(p);x.update(current_work_category='SS only',LW_active_queue=[],LW_followup_owner='01a1f6a7',scope_redirect_receipt=str(out));wr(p,x)
md=B/'交接_LW后续归01a1f6a7_1103.md';text='''# 11:03改派回执：LW后续归01a1f6a7，主城窗专注SS

本窗已收到leader11:03明确改派，后续LW角色发黑由01a1f6a7负责，本窗LW待制队列置空，仅推进SS。既有149已批媒体＋3方法样本＋16023/16027保原组成原154收口，全部保留，不重复重渲、不重复计数、未新增媒体批准。C窗当前22:00 SS技术15正式归属保留，这条补达不重开原154或撤销现行SS交接。

## 原方法与已完成媒体

- 主方法：../LW角色发黑_补达1027_01a1f32a/方法与接管.md。真实白主光在Cull前存在，DrawingSettings保原LightProbe/Lightmaps/ReflectionProbes，并补LightData/OcclusionProbe；原Shader/材质/纹理不改。管线SHA44e3570dbdbc86c41c0c49fda1d333be219e275d606bc40bfd79b36d7a77eaad。原机位/完整区间/预滚/原组件时钟及manual、空槽标签保持。
- 三原机位同帧样本16166/16216/16054：14:04已有方法批准绑定daf3715c…，本窗已复看完整对照/同裁框并核源SHA，不再次要色审；方法批准不自动批准其他新媒体。
- 原154收口与149精确替换/2保原映射：D:/CompetitorRender/LWLight_01a1f6a7_20261120/LW收口_2107/。网页仍仅01a1ef08写，实际新版本发布回执另计，不把批准当上线。

## 单列16122 Taxi Lord

用户10:27点名、但不在原98＋补列56＝154中；C窗已确认没有16122新V28/旧正确受光证据。两块原主体是汽车/宝箱SkinnedMesh，用CharactorV1；全图均亮97.29/饱和0.3675受亮场景干扰，不以此反驳局部黑块。原GIF3时点已看，仍为待同机位V28对照，未证错色、未修复、不计新增。

证据、原源/材质审计SHA、旧GIF及原18.3333秒/220帧/45-0-0/FOV10来源在../LW角色发黑_补达1027_01a1f32a/核对回执.json，SHA6fc6010bce7278bc1d375c5c325f4ed140b18a19b517394efacb78f05476c188。当前风险155是原154＋本点名待核，不是155均已证错色。16122没有本窗新任务/原生/编码可接管；后续由C随其当前任务与合法合批调度处理，不拿原149完成款凑数。

本次只交方法/证据与LW后续归属，SS原生5与C技术15的联合20提案仍待宿主兼容确认，业务归属不变。全部旧冻结/媒体不改；本次新AWM0、新编码0、新ABC0。
''';md.write_text(text,encoding='utf-8',newline='')
p=O/'方法与接管.md';raw=p.read_bytes();s=raw.decode('utf-8-sig').replace('\r\n','\n').replace('\r','');s=s.replace('由主城窗列为10:27范围外待核、已报leader，C原154收口不重开。','按最新11:03改派，16122等LW后续归01a1f6a7，主城窗仅留方法/原源证据、LW队列置空；C原154收口不重开。');s='# 当前归属：11:03已改派LW后续给01a1f6a7\n\n主城01a1f32a专注SS，LW（含单列16122）后续归C。归属回执LW后续归属_1103.json；下方为可复用方法与原证据，不是要求重录已收口154。\n\n'+s;assert p.read_bytes()==raw;p.write_text(s,encoding='utf-8',newline='')
p=B/'接管_续做.md';s=p.read_text(encoding='utf-8');anchor='## 最新接收10:36';assert s.count(anchor)==1;s=s.replace(anchor,'## 最新任务分工11:03：本窗只推进SS\n\nLW角色发黑后续（含补漏16122）归01a1f6a7，本窗LW待制队列已清空，仅留V28方法/原源证据给C；原149新媒体＋3样本＋2保原不重做。具体交接见`交接_LW后续归01a1f6a7_1103.md`与`工作范围_最新改派1103.json`。SS业务仍历史97中53完成/24待审/20未合格，已备5等待与C正式技术15的宿主兼容确认，无本窗5归属变更。\n\n'+anchor,1);p.write_text(s,encoding='utf-8',newline='')
p=A/'接管_续做.md';raw=p.read_bytes();s=raw.decode('utf-8-sig').replace('\r\n','\n').replace('\r','');marker='<!-- MAIN_1103_LW_OWNER_C_SS_FOCUS -->';assert marker not in s;s=marker+'\n11:03补达改派已执行：LW角色发黑后续归01a1f6a7，主城01a1f32a仅推进SS，LW待制队列清空；16122漏项与V28原方法/同帧证据随SS_后半_01a1f32a/交接_LW后续归01a1f6a7_1103.md交C。原154收口不重开，149已批＋3样本＋2保原继续，网站只夜班写。SS当前97历史责任=53完成+24待审+20未合格，联合15+5待兼容、不变归属。本次ABC0/新AWM0。\n\n'+s;assert p.read_bytes()==raw;p.write_text(s,encoding='utf-8',newline='')
assert sha(baseline)=='6fc6010bce7278bc1d375c5c325f4ed140b18a19b517394efacb78f05476c188'
print(json.dumps(dict(ownership_receipt=str(out),handoff=str(md),LW_owner='01a1f6a7',main_scope='SS only',new_A_B_C=[0,0,0]),ensure_ascii=False))
