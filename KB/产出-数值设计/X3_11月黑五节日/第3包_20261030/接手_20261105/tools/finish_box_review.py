"""Close the parallel review without changing the already delivered configuration."""
from pathlib import Path
from collections import Counter
import csv,hashlib,json,subprocess
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';O=E/'P2兑换币宝箱补充';D=E/'配置审查_P2兑换币宝箱'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
ref=load(E/'review_snapshot_box_v1.json')['review_commit'];ind=load(O/'独立数值复查.json');assert ind['snapshot']==ref
rows=[]
for n in range(1,5):
 part=list(csv.DictReader((D/f'ledger_part{n}.csv').open(encoding='utf-8-sig',newline='')));assert all(x['结论'] in ['通过','不通过','不适用'] and x['证据'] for x in part);rows+=part
assert len(rows)==436 and '✅' in (E/'verify_box_ledger.log').read_text(encoding='utf-8-sig')
counts=dict(Counter(x['结论'] for x in rows));assert counts=={'通过':166,'不通过':43,'不适用':227}
groups={
'价值、人数供需和实际回收敞口':'precheck-list-028 must-check-074 must-check-118 must-check-126 gate-festival-013 must-check-123 precheck-list-030 must-check-028 must-check-120 must-check-128 gate-config-008',
'目标服时窗、本体前置和跨服部署':'must-check-082 bug-index-051 bug-index-040 must-check-075 must-check-079 must-check-083 precheck-list-046 bug-index-037 bug-index-045 precheck-list-023',
'资源显示、题材复用和中央登记':'gate-config-009 bug-index-015 must-check-094 must-check-098 must-check-146 bug-index-032 bug-index-036 bug-index-025',
'运行回归与历史修复继承':'bug-index-003 bug-index-099 bug-index-155 bug-lib-018 bug-index-008 bug-index-076 bug-lib-003 bug-lib-011 bug-index-001 must-check-140 bug-index-030 bug-index-062',
'历史库覆盖与BLOCK处置':'PC-001 gate-festival-002'}
ids=[i for s in groups.values() for i in s.split()];failed={x['条目ID']:x for x in rows if x['结论']=='不通过'};assert len(ids)==len(set(ids))==43 and set(ids)==set(failed)
md='''### 本轮配置审查：问题与未核分栏

当前审查对象0aec46ef，436条全部填审且verify✅：**166通过、43不通过/未核、227不适用**。这不是43个确定配置BUG，也不等于所有项目已通过。

本次3791003与实际自动名称key的16语已从官方attempt9导出逐值反查。相对a468只有这两处定向改名，数字/奖池/商店/代码/资源没有改变。前版获取提示与Label缺口保持已修；没有为通过审查加一份箱或回收奖励。

|合并后的待办|台账条数|关联条目|
|---|---|---|
'''
for g,s in groups.items():md+=f"|{g}|{len(s.split())}|{'、'.join(s.split())}|\n"
md+='''
边界与归属：

- 完整价值仍有1项独审cannot_verify：55000技能碎片、154002家具、五张返场卡及全渠道/榜奖的完整比较；限定面值材料路线不是完整活动ROI。前20榜额与有效卡需求需目标服组分布，不能拿152498标价当人人有效容量。
- 本轮重判了旧过宽适用：MemorialCard.UseEffect15不等于Date.Memory11，后者的专属同游/地图/展台历史条款没有共用消费者时不硬套；共用RVideoPlayer等真实可达路径仍保留运行回归。三皮肤/五卡原已存在，不能因本次改箱名要求重做新品美术排产。
- 源排序是已记录的试配策略：原福箱特惠优先、五卡按原期/卡号连续，仍不据此宣称价值安全。新类型504/505的中央登记缺回执，不能以源码写了枚举就假称登记。
- 预购19406通用Desc保留旧14天，但当前预购主页/免费档按实际unlockTime动态显示17天及倒计时；未确认该旧Desc在本入口可见，不据旧注释把408小时误判错，也不为此扩大本次两表改动。通用元数据残留交预购owner后续清理。
- 台账中X3NEW-2946、X3NEW-611仍缺明确可继承修复/新鲜运行证据；不把未定位提交说成确认从未修复。其它R3项需要目标号、匹配客户端/服组和真实连续操作，当前未做。

箱本身的原P2身份、真实权重、九分支、X3箱均7、0.315035已包含总5.478445及八预算均已独审通过；按用户要求先交与复查并行，不新增首交审批点。真正共享部署/Unity/3080仍需leader排窗，未推合、未部署或录屏。
'''
(O/'审查问题处置.md').write_text(md,encoding='utf-8')
(O/'审查问题处置.json').write_text(json.dumps({'snapshot':ref,'rows':436,'counts':counts,'groups':{k:v.split() for k,v in groups.items()},'failed_rows':failed},ensure_ascii=False,indent=2),encoding='utf-8')
p=E/'verification_numeric_v1.json';v=load(p);assert v['snapshot']==ref
v['config_review']={'ledger_complete':True,'verify':'✅','rows':436,'counts':counts,'all_checks_passed':False,'log':'verify_box_ledger.log','dir':D.name,'review_ref':ref,'latest_revision_review_complete':True}
v['numeric'].update(review_ref=ref,independent='9/10',blockers=1,all_activity_ROI_verified=False,report='P2兑换币宝箱补充/独立数值复查.json',scope_note='本轮重新复核；宝箱客观项正确，完整活动价值仍不能放行。')
v['box_revision']['independent_review']='并行复查已收口：配置436条完整；数值9/10，完整价值未核。'
pre=load(E/'共享3080待审批/覆盖清单_只读预演.json');assert pre['source_ref']==ref and not pre['shared_mutations'];conf=[x['path'] for x in pre['files'] if 'conflict' in x['action']]
v['environment'].update(preflight_files=len(pre['files']),preflight_text_conflicts=len(conf),preflight_ref=ref)
v['status']='先交版后并行复查已收口；当前配置未再改，官方attempt9 exit0、436条台账完整✅、数值9/10。完整价值与R3未完成，环境仍待leader批准。'
p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
p=O/'复核进度.json';state=load(p);state.update(config_complete=True,config_counts=counts,numeric_independent_complete=True,numeric_independent_passed='9/10',numeric_blockers=1);p.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
p=E/'共享3080待审批/待审批操作清单.md';s=p.read_text(encoding='utf-8');old='a468cd57b09db3f58e2d42cd0350d6798ca99da0';assert old in s;s=s.replace(old,ref)
s+='\n本次宝箱补充：3791003.Name及其实际16语名称已明确；数值与C#不变。当前只读预演来源0aec，文件数'+str(len(pre['files']))+'、冲突'+str(len(conf))+'，具体SHA以最新覆盖清单为准。必须合并共享实际TSV后导出，不以孤立attempt9全量bytes覆盖共享。该清单仍未获批/未执行。\n'
p.write_text(s,encoding='utf-8')
print(json.dumps({'snapshot':ref,'config_rows':436,'counts':counts,'numeric':'9/10','runtime':False,'preflight_files':len(pre['files']),'conflicts':len(conf)},ensure_ascii=False))
