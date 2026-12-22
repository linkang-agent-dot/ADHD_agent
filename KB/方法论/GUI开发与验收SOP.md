# GUI 开发与验收 SOP

适用于所有项目的 GUI 实现、布局修复与交互修改（Unity、网页、原生桌面等）。纯讨论、设计文档、只读评审不强制建立实现验收记录。用户指定的工作范围、视觉要求与操作授权优先；本 SOP 不增加发版、购买、领奖或发消息的权限。

## 固定入口

全局 CLAUDE.md 路由到本文件；`gui-implementation-sop` 技能提供执行入口。Codex/Claude 的 UserPromptSubmit 与 SessionStart hook 召回本 SOP；识别到界面改动时建立会话状态，后续“继续”也保留。PreToolUse 对可识别的 GUI 文件/布局写入核查排查证据；Stop 对“已完成”等肯定声明核查验收记录。不靠关键词召回代替证据检查。

## 开工：先定位规则

1. 查同项目已确认案例、设计系统、现役组件、历史验收脚本；记录采用哪一个及原因。X3 另读 `活动程序开发/X3客户端GUI知识.md` 和整界面链路，其他项目查自己的规范，不照搬 X3 的字体和数值。
   - **X3 复刻、换皮、改版活动界面：先读 `活动程序开发/X3活动UI复刻换皮错题本.md`（15 条高频坑）**；
   - 验收派 task-checker，`type=ui-reskin`（清单在 `C:\ADHD_agent\.claude\quality-gate\ui-reskin-checklist.md`）。
2. 用当前控件树/DOM/原生布局一次导出：目标节点父链、实际布局控制者、约束/anchor/pivot、布局组/Flex/Grid/Fitter、裁切、文本行高/字号/溢出、代码绑定和显示状态。缺标题先查节点与绑定；缺图先查配置→资源键→路径→文件→运行时加载。
3. 记录可观察的成功条件及受影响页面/状态。小改动只检查受影响范围与共享组件的使用页，不强制全产品测试。

将真实导出结果存为 inspection.json：`references` 是现有案例文件路径列表；`targets` 是本轮已排查/计划修改的精确文件路径列表；`nodes` 每项含 `path`、`parent_chain`、`layout_owner`、`layout`（平台实际属性字典）、`binding_review`（有绑定写来源，无绑定写明确原因）。不得用空壳检查表冒充实测导出。新增未排查文件时先补对应排查，不借旧inspection给另一界面放行。

## 实现：按一轮问题批量处理

- 修布局归属/约束与绑定根因，不用截图反复试坐标。合理的少量视觉微调允许，但必须基于已知坐标与布局规则。
- Unity 的探活、读取、修改和取证合并成批次或使用持久连接；禁止每改一个值、问一个状态就新起 bridge Python。状态轮询要有真正的等待条件，不能空转。
- 同一轮修改覆盖已列页面/状态，再一次写回、编译、批量取证。共享控件的选中、压暗、字宽、红点由一个状态规则控制，不在各页面重复修。
- 共享 Editor/服务必须取得交接，不抢占；可继续离线排查和编译。真实外部阻塞写清具体条件，不能报完成，也不要求用户反复说“继续”。

## 验收：自己过完整受影响流程

- 逐页/状态检查：边界与遮挡、文字可读性与本地化、资源及数据、选中/禁用/红点、点击反馈与返回路径。相关长文本、空态、可领取/不可领取等边界进入 coverage。
- 每项有新鲜实机证据，并关联被测源文件 SHA256；改动后旧截图不能继续证明通过。截图只能证明页面表现；交互要实际操作。配置缺失、空页面、兜底图不能当成功。
- 改代码则保存本轮编译结果；不需编译的修改注明原因。用户要求录屏或交付交互验收时必须连续录屏，先自看，再核解码、时间点和步骤；截图拼片不能替代。X3 复用 x3_game_rec.py + x3_review_rec.py。
- 真实购买/领奖/回收的验证按任务授权执行，纯布局任务不为了验收扩大交易范围。

## 收口与门禁

工具：`C:/ADHD_agent/KB/方法论/tools/gui_sop.py`。

1. `begin --session-id <hook给出的ID> --manifest <本任务/gui-evidence.json> --name <任务> --view <页/状态> [--view ...]`；任务产物仍归档在项目目录。
2. 填真实 `inspection` 文件路径，`targets`（待交付源文件路径与 SHA256），`build`（`pass` + 日志路径 + `exit_code=0`，或 `not_applicable` + 原因），`runtime`（每个 view 的截图、四类检查结论和本次 targets 的 SHA256）。四类检查键为 `bounds`、`text`、`resources`、`interaction_states`，通过时为 `true`；源码指纹放在 `tested_targets`，与当前 `targets` 一致。
3. `check --manifest <路径> --phase inspect` 通过才改布局；`--phase finish` 检查所有 view、文件新鲜度和源码版本，有失败不能标记完成。需要录屏时置 `recording_required=true`，登记 `recording` 的 path、capture_kind=`continuous`、reviewed=true；工具另用 ffprobe 检查可读视频流。
4. 验收通过后 `complete --session-id <ID>`。汇报分清：开发、配置、编译、实机、录屏、提交/合入；不得用进度汇报冒充任务交付。

### 非实现会话与报告豁免（2026-11-04）

- **非实现会话声明**：只派单/验收/写报告、自己不改界面的会话（如 leader），执行 `gui_sop.py role --session-id <ID> --role dispatcher --reason <原因>`。声明后，用户消息里出现界面类词语也不会再自动激活 GUI 任务，Stop 也不再因此拦截；之前被误激活、但还没有 manifest 的状态会一并清掉。
- **声明不能当绕过手段**：
  - 只有确实不改界面的会话才能声明，并且要由用户或 leader 确认，`--reason` 写明是谁确认的。每次声明都会追加到 `CodexMemory/gui-sop/role_audit.jsonl`，供周检核对。
  - 已经 begin、带 manifest 的任务拒绝声明，要先 complete，或由用户说「暂停GUI任务」。
  - dispatcher 会话一旦真的写 prefab/uxml/xaml、UI 目录下的 .cs、css/tsx/vue 或非报告 HTML，或者用 execute_code 改布局，角色立即作废（state 记 `role_revoked`），按原规则拦截并要求建立验收记录。作废后不能再次声明。只靠 Bash 命令内容的猜测性匹配不会作废角色。
  - 改回实现会话用 `--role implementer`；`begin` 会自动去掉 dispatcher 角色。
  - 已知缺口：UnityMCP 改节点、不在 UI 目录下的 .cs 这类写入，门禁本来就识别不了。声明 dispatcher 后，Stop 也不再兜底这类写入，所以错误声明的后果由审计日志和人工抽查承担。
- **已激活但没有 manifest**：complete、Stop 和写入拦截都会给出两条出路，一是 `begin`，二是在确认后用 `role --role dispatcher` 声明，不再抛出 KeyError。用户说「暂停GUI任务」的机制照旧。
- **HTML 报告豁免**：
  - 仅适用于还没建 manifest 的会话；已经 begin 的任务一律按 inspection 目标检查。
  - 判定条件：一次写入涉及的 GUI 类文件全部是 `.html`，且满足以下任一项，同时不夹带强信号（prefab/uxml/uss/xaml/qml、UI 目录下的 .cs/.py/.swift、execute_code 布局赋值）：
    - 位于 `KB/产出-*/` 或 `KB/_自动流水/` 下；
    - 文件名带 报告/汇总/对比/审查/复盘/周报/日报/回归；
    - 文件名带独立英文词 report/summary/comparison/review，要有词边界，preview 不算。
  - 满足时按报告处理：不激活任务，也不拦截。
  - css/tsx/vue 不在豁免之列；与 prefab 混在同一次写入时照样拦截。
  - 边界：在还没 begin 时，把真页面起名为「报告.html」也会被豁免。这类任务需要手动 begin。

自动门禁能检查证据是否存在、新鲜、覆盖声明范围和对应源码，不能自动证明视觉审美或业务结论正确。检查结论必须来自实际观察；用户仍可抽查。关键词与写入识别存在覆盖边界，漏识别时全局规则要求手动 begin；不要宣称“绝不会漏”。用户明确暂停/取消必须立即响应，不能被 SOP 拦住。

门禁运行依赖本机 Python、Pillow（截图完整解码）和需要视频时的 ffprobe。`gui_sop.enabled.json` 为已验收版本的启用标记；没有标记时仍召回规范，但强拦截仅观察并记stderr。门禁本身改动须先隔离回归及独立检查，再启用；既有在途客户端是否热加载须实测，注册文件不等于宿主执行已验证。一般任意shell脚本无法可靠推断内部GUI写入，不据脚本文字自动给非GUI任务上锁；已识别GUI任务仍需主动执行inspect/check，不得借此绕过。

## 宿主首次激活与实测边界（2026-10-30）

本机 FIXLOG 的已有要求为「新 hook 需在 TUI `/hooks` 信任一次」。注册 JSON、独立脚本通过及启用SHA标记均不等于宿主已执行；禁止使用 `--dangerously-bypass-hook-trust` 代替正式信任。新增后须经官方信任/启用入口，在实际宿主执行一次隔离的缺证据 GUI 写入探针，确认它被拒且会话状态产生，再报自动门禁生效。Codex/Claude分别验证，不用一端结果代替另一端。

本次脚本34项回归与独立复验通过；当前会话及新子agent真实探针未拦截（已补官方command字段适配并重测，仍未拦截），尚不能确认宿主加载/信任已完成。验收记录和备份：`D:/gui_sop_setup_20261030_114545/verification.json`；独立报告：`D:/gui_sop_independent_20261030/v2/final-review.md`。在宿主激活完成前，依旧必须人工调用本SOP的inspect/finish检查，不能跳过。

## 补充：memory 并入（2026-12-01 清理）

> 以下原在 memory `reference_gui_sop_gate.md`。

- 🔴**2026-11-10 用户令「这个 GUI 的东西干掉」：已从 `~/.claude/settings.json` 移除全部 4 处 gui_sop.py hook（PreToolUse/SessionStart/Stop/UserPromptSubmit）**，备份 `settings.json.bak_gui_sop_20261110`；`gui_sop.py` 脚本本身保留未删。弱点：跨会话消息被当成用户 prompt 触发 implementation_request 反复重新激活、暂停失效、role 声明被拦。恢复＝从备份把 4 段 hook 加回。上文「hook 召回/拦截」描述的是移除前的状态；SOP 本身仍要求手动执行。
- 会话状态存放 `C:\ADHD_agent\CodexMemory\gui-sop\<sha256(会话ID)>.json`；角色声明审计 `CodexMemory\gui-sop\role_audit.jsonl`。
- 改门禁本身的流程：①先备份 ②跑 `test_gui_sop.py` 必须全过 ③补新用例 ④派独立子代理复核 ⑤复核通过后才把新 SHA 写进 `gui_sop.enabled.json` 的 `validated_script_sha256`；SHA 对不上时门禁只观察不拦截。11-04 那次：53 项回归通过，SHA=`c703c4f9…`，备份 `D:\gui_sop_backup_20261104\`，复核记录 `D:\gui_sop_review_20261104\review.md`。
- ☠用 Python `write_text` 改 gui_sop.py 时 Windows 会写成 CRLF，diff 变全文件差异；改完转回 LF 再算 SHA。
- 残留风险：`--reason` 是自由文本无法核实 ⇒ 每周归纳清单专门列 `cleared_activation=true` 的声明（已挂进 `~\.claude\scripts\handover_review_prompt.txt`）。
