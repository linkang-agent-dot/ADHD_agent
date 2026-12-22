import json
from pathlib import Path
ROOT=Path(__file__).parent
notes='''> **用户最新确认：海域藏品里主动选黑五，也必须走原主书架和原UICardBook详情。**
>
> [当前4文件修订与重验入口](C:/ADHD_agent/KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/黑五走原界面_用户确认/README.md)。!5953 / !5954已收回Draft，最新master `c24fd61b3bb`、df `86482982f7d`，最终全量编译均0错、正常push并核远端SHA一致。新范围未实机，旧50秒录像只证明旧默认入口方案，不能作为完整预期通过。
>
> 上轮主仓文件/HEAD/index/status/偏好已还原、原MVID93900a16加载、共享owner已leader。新范围需临时叠4个C#，已向leader申请新增CardGroupItem/UICardBook两文件的专项授权与新时段，当前未重新占Unity、不合任何MR。下方默认入口试录/待实机旧状态均为历史，以本段为准。

'''
for p in [ROOT.parent/'README.md',ROOT.parent/'海域藏品入口修复_1345/README.md',Path('C:/ADHD_agent/CodexDispatch/reports/01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498.md')]:
    old=p.read_text(encoding='utf-8')
    if not old.startswith('> **用户最新确认：海域藏品里主动选黑五'):p.write_text(notes+old,encoding='utf-8')
p=ROOT/'README.md';s=p.read_text(encoding='utf-8');s=s.replace('最终版尚未push、未实机。接下来正常push原两分支并更新原Draft MR，不新建分叉MR、不合并。','最终版已正常push原两分支并更新!5953/!5954 Draft MR；远端SHA一致、未推提交0。未实机、不合并。')
s=s.replace('补齐卡包选册/回收货币后正在master-v2/df-v2做最终全量编译，当前不能用初版0错替代最终版。','补齐卡包选册/回收货币后，最终master-v2（tree a80a6ed）/df-v3（tree2668c55）全量编译均exit0、0错。df-v2是旧tree的中间产物，不作最终证据。')
s=s.replace('待最终编译/MR变更可审后，向leader申请明确的4文件叠加/重编/还原范围与时段。','两MR现已可审，已向leader申请明确的4文件叠加/重编/还原范围与时段。')
p.write_text(s,encoding='utf-8')
proof={t:json.loads((ROOT/f'delivery-{t}.json').read_text(encoding='utf-8')) for t in ['master','df']}
(ROOT/'delivery.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'master':proof['master']['sha'],'df':proof['df']['sha'],'both_compile_errors':0,'both_draft':True,'runtime':'pending permission/handoff'},ensure_ascii=False))
