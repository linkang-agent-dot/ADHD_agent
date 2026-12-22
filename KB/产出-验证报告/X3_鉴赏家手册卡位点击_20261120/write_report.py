import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).parent
UUID = '01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498'
receipt = json.loads((ROOT / 'delivery_receipt.json').read_text(encoding='utf-8'))
rows = receipt['receipts']
for row in rows:
    row.pop('added', None)
    row.update(added_lines=3, deleted_lines=0)
(ROOT / 'delivery_receipt.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding='utf-8')
finish = subprocess.run([sys.executable, '-X', 'utf8', 'C:/ADHD_agent/KB/方法论/tools/gui_sop.py',
    'check', '--manifest', str(ROOT / 'gui-evidence.json'), '--phase', 'finish'], capture_output=True)
(ROOT / 'gui-finish.json').write_bytes(finish.stdout)
outcome = json.loads(finish.stdout.decode('utf-8'))
assert outcome['passed'] is False
assert len(outcome['errors']) == 2 and all('runtime: need one reviewed result' in x for x in outcome['errors'])

table = '|目标|MR|分支|commit|\n|---|---|---|---|\n'
for row in rows:
    table += f"|{row['target']}|[!{row['mr']}]({row['url']})|`{row['branch']}`|`{row['commit']}`|\n"
body = f'''UUID：{UUID}

受众关心：master/df修复是否可审、覆盖哪些卡位、是否实机及怎么生效。

已提交两个MR，均为opened、mergeable、无冲突，**未合入**。master !5940已指派zhangli；df !5941待leader审查后合。

{table}

实际改动：两支均仅`client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs:111-113`，3增0删。OnAutoLoad后给`m_GoSlot/Card`的MiniGameCardItem补同节点现有EventTriggerListener引用，随后克隆卡位时继承此引用，由原Start方法注册原详情回调。未改共享MiniGameCard.prefab、其他业务或B的工作树。

排查范围：普通/黑金两个页签、全部章节共用唯一Slot/Card模板，统一走RefreshPage→CreateAndRefreshChildren→RefreshSlot。两个页签按钮本身在Auto_UICardBookHandbook里已绑定；无需额外改页签。代码仅绑定现有组件，不新增点击处理、不重复注册、不更改奖励/许愿/分享/频道规则。

验证：修前静态绑定断言失败；修后两支通过。两份准确提交树均完成Unity自带Roslyn离线GameMainLogic全量编译，master 7724源/df 7729源，均exit0、0错误、306条warning（详日志）。编译源码SHA与交付文件一致。diff --check通过，正常commit/push钩子，未用--no-verify。ls-remote匹配上述完整commit，两支未推送提交数均为0；GitLab回读均仅1文件、3增0删。

**未实机复现过，未验证修后真实点击，未录屏。**未连接/改动共享Unity或主仓client。派单允许不能独占设备/编辑器时在MR明示未实机。本轮GUI inspect通过；finish仅因普通/黑金两页缺新鲜实机证据未通过，不能算GUI运行验收完成。

线上证据边界：4812起暴露、4818仍在、两名投诉玩家245次点击为派单继承结论；原始UI记录、线上构建源码/CDN清单未随当前任务提供，本轮未重新取得这些原件。已附本轮可复核的最新分支源码、原prefab序列化绑定、静态链路与冻结编译证据，不把继承结论冒充亲验。

生效方式：两支x3-mr-effect-check均判定**服务器不动 × 客户端发DLC**，不改配置/协议，不需为此导表或单独出整包。当前未发DLC、线上未生效。

未决项/主对话下一步：①leader通知B仅吸收本文件OnLoad的3行，避免续册整文件覆盖；②df由leader审查后合，master由zhangli处理，本窗口不合；③发布包含对应commit的DLC后，验证普通/黑金页、已拥有/未拥有卡、切章/退出重进，以及详情后续许愿/分享/频道选择，保留现有资格限制。

证据唯一入口：`C:/ADHD_agent/KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/README.md`。
'''
Path(f'C:/ADHD_agent/CodexDispatch/reports/{UUID}.md').write_text(body, encoding='utf-8')

readme = '# 鉴赏家手册卡位点击修复：交付与接管\n\n' + body
readme += '''
## 决策与复用

根因：Common/Item/MiniGameCard.prefab的MiniGameCardItem组件5064700587575075298，TriggerListener为fileID0；同根现有EventTriggerListener为2370231362753562647、enabled1。MiniGameCardItem.Start只在字段非空时AddListener；手册复用此prefab而没有补引用。选择手册OnLoad补模板引用，避免改共享prefab扩大到其他卡片使用场景，也避免自行重写详情行为；赋值在OnAutoLoad之后、OnShown/RefreshPage克隆之前。现成回调继续读取各克隆的m_Data，刷新/切页不重新AddListener。

骨/皮：骨=手册Slot/Card模板→MiniGameCardItem→EventTriggerListener→UIFirstGetCard；皮=册号/章节/普通黑金外观。本次只修骨中的空引用。未来换皮仍需核模板字段，不因同名组件存在就假设业务引用已接。

本案小改动，交付源仅两支同一文件的3行。所有状态以delivery_receipt.json与MR回读为准；编译产物仅验证用途，未放回共享Unity/主仓，不是已发布DLC。

## 产物目录

- FINAL（MR代码交付，非运行验收）：delivery_receipt.json、mr-*-readback.json、mr-*-diffs.json、compile-master.log、compile-df.log、effect-master.md、effect-df.md。
- 绑定排查：before-master.json为修前RED，after-master.json/after-df.json为修后静态检查；inspection.json、gui-evidence.json、gui-finish.json明确实机缺口。
- mr-master.md/mr-df.md为创建MR时描述；GitLab上的最终状态取回读，不能把本地描述当合入证据。
- inspect_binding.py是本案可复跑的Git只读绑定检查；mr_ops.py只创建/回读本案两MR，绝不合入。finalize_evidence.py核冻结编译和远端指纹，write_report.py仅生成报告。
- prepare_evidence.py、recover_investigation.py、prior-investigation-excerpts.txt为开工辅助/历史，空的旧会话摘录不是线上证据；不要拿它宣称已核玩家记录。
- 冻结编译全部输入、逐文件SHA、343引用快照及完整命令参数：D:/HandbookClick_20261120/master与D:/HandbookClick_20261120/df。WT、日志和中间件全部保留，未删除。

## 验证复跑

```powershell
python -X utf8 ./inspect_binding.py fc8086f8bf55e33696280e57b5411e4aac2122b6 --output ./recheck-master.json --require-fixed
python -X utf8 ./inspect_binding.py 514c545c4d5f9cd1aae700c8d2a87a38ffb37e0e --output ./recheck-df.json --require-fixed
python -X utf8 ./mr_ops.py verify
```

离线编译入口为C:/ADHD_agent/KB/方法论/tools/x3_frozen_rsp_compile.py，两个实际cwd均为C:/Users/linkang（输出在独立D盘目录）。命令参数见各冻结目录rsp/result.json；使用--repo C:/x3-project --ref <准确commit> --reuse-prepared复用同一树，template为x3_client_offline_compile.template.rsp，compiler为Unity2022.3.61f1c1/Data/DotNetSdkRoslyn/csc.dll，依赖白名单含client/Library、Assets、Packages及Program Files/Unity、Microsoft Visual Studio。不得换成主仓当前源码或把输出DLL复制回client来替代分支验证。
'''
(ROOT / 'README.md').write_text(readme, encoding='utf-8')
print(json.dumps({'report': f'C:/ADHD_agent/CodexDispatch/reports/{UUID}.md', 'mrs': [r['mr'] for r in rows],
    'gui_finish': outcome, 'runtime_tested': False}, ensure_ascii=False))
