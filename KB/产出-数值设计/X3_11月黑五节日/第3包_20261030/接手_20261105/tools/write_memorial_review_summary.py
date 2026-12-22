"""Deduplicate review concerns without turning missing evidence into config bugs."""
from pathlib import Path
import csv,json
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';O=E/'纪念卡返场补充';D=E/'配置审查_纪念卡返场_最终'
all_rows=[]
for n in range(1,5):all_rows+=list(csv.DictReader((D/f'ledger_part{n}.csv').open(encoding='utf-8-sig',newline='')))
failed={x['条目ID']:x for x in all_rows if x['结论']=='不通过'}
groups={
'价值、真实供需与回收敞口':'gate-config-008 must-check-074 must-check-118 must-check-126 must-check-123 must-check-028 must-check-120 must-check-128 precheck-list-028 precheck-list-029 precheck-list-030 gate-festival-013 gate-festival-006',
'目标服窗口、本体/卡册前置与跨服':'precheck-list-023 must-check-082 must-check-075 must-check-079 must-check-083 precheck-list-049 precheck-list-046 bug-lib-015 bug-index-051 bug-index-040 bug-index-037 bug-index-065',
'美术交付、资源实载与占号登记':'must-check-094 must-check-098 must-check-146 gate-config-009 bug-index-015 bug-index-032 must-check-044 must-check-068 precheck-list-034 bug-index-025',
'运行回归与历史修复继承':'bug-index-030 bug-index-062 precheck-list-044 bug-index-003 bug-index-079 bug-index-095 bug-index-099 bug-index-103 bug-index-155 precheck-list-045 bug-lib-018 bug-index-008 must-check-140 bug-lib-003 bug-lib-011',
'前置报告与历史库覆盖资料':'PC-001 gate-festival-001 gate-festival-002'}
ids=[k for v in groups.values() for k in v.split()];assert len(ids)==len(set(ids))==53 and set(ids)==set(failed)
md='''### 配置审查：按问题处置与未核分类

**真实发现并已修的配置缺口，共2类**：①卡册/背包仍只提示旧节日，实际消费者不走新增Item.ObtainID；现已修15个获取提示16语。②五行商品Label最初只配通用键，客户端按自动TXT_ActvExchange_Label_ID取值；现已补五行实际键。相关台账must-check-036/037/038/040、gate-festival-008均已核，实际352个导出语言值已反查。证据：获取提示修复.json、本轮离线验证.json。

**明确保留的实现边界**：满级卡首次仍可能有NEW提醒，已交leader/eb；囤够未用卡、近满批量不裁剪不是当前“实际已升满禁买”的判断范围。未把它们声称为已运行通过。原福箱排序和五卡按期/卡号的顺序是有理由的获准试配例外，非正式商业定稿。

**未核共53条台账，合并为以下5组**，不是53个确定配置BUG；每行只归一组，未擅自豁免完整价值或实机项目：

|问题组|台账条数|关联条目ID|
|---|---|---|
'''
for name,items in groups.items():md+=f"|{name}|{len(items.split())}|{'、'.join(items.split())}|\n"
md+='''
**历史单未找到对应修复提交：本轮明确记载2项**，X3NEW-2946（bug-index-030，皮肤/纪念卡属性战力）、X3NEW-611（bug-index-062，榜资格/旧期清理）。这2项属于上述53条的子集，不重复加总；“未找到提交”不等于确认从未修过。其余历史问题按本轮缺运行回归保留，不能沿用旧稿的四项缺提交名单。

主复核把precheck-list-050按新attempt8及真实bytes证据改通过；bug-lib-019按用户授权的明确试配排序例外改通过。原结论保存在主复核前两条原始结论.json，其余未核原判保留。最终433条：154通过、53不通过/未核、226不适用，verify✅只证明完整填审，不是全通过。

下一步由leader安排：数值估值/持有分布与商业推荐值讨论；资料/占号/美术归属确认；批准具体共享窗口后测真入口、满级拒绝不扣币、支付、跨日、跨服及回收连续录屏。当前未写共享、未部署、未推合，不取得完整证据不放行完整数值与运行验收。
'''
(O/'审查问题处置.md').write_text(md,encoding='utf-8')
(O/'审查问题处置.json').write_text(json.dumps({'snapshot':'a468cd57b09db3f58e2d42cd0350d6798ca99da0','fixed_config_problem_categories':2,'unverified_rows':53,'groups':{k:v.split() for k,v in groups.items()},'historical_missing_commit_ids':['X3NEW-2946','X3NEW-611'],'historical_rows_are_subset':True,'all_failed_rows_retained':failed},ensure_ascii=False,indent=2),encoding='utf-8')
print('53 unresolved rows grouped without double counting; 2 historical commit gaps identified')
