# 多模型协同（Claude 主控 + Codex 干活 + Gemini 参谋）落地入口

> 来源：卡兹克 2026-11 文章，原文和图在 `原文_卡兹克_20261123/`（流程图=images/img_005.png，作者的 CLAUDE.md 在 article.md 末尾）。
> 状态（2026-11-23）：🟡 方案已给用户，等用户定第一轮范围；还没开工。

## 🔒 当前卡点（下一个 agent 先看这里）
1. ✅（11-23 已解决：根因是账户 BUG，不是网络；直连可用，`agy -p --model gemini-pro-orchestrator-neon` 实测正常回复）~~Gemini 在国内用不了~~：已用 winget 装好 `agy` 1.5.14，`agy models` 能列出模型，但 `agy -p` 报「Eligibility check failed: ... not currently available in your location」。用户 11-23 说过不设代理 ⇒ 要接 Gemini，得用户改口同意让 agy 单独走代理。
2. **合规待定**：agy 用的是个人 Google 账号，把公司代码、方案、配置发过去要先确认公司允不允许；不允许就只能发脱敏内容（方案描述、界面文案）。

## 文章做法 × 我们现状（按模块）
| 模块 | 文章做法 | 我们现有 | 缺口 / 第一轮建议 |
|---|---|---|---|
| 派活给 Codex | `codex-worker <工作树> "任务"`，固定模型档位+权限，后台跑，`--resume` 续派；只派接口定死、不牵扯界面的成块后端/算法，几十行的小改动自己做 | leader 派给多个窗口（x3-festival-leader / P:codex_dispatch_leader） | 写 codex-worker 包装脚本（本机 codex-cli 0.170.0，不直接用 `codex exec`，因为它默认完全访问） |
| 合并前审查 | 只有算错钱/丢数据/越权/发错消息/发布出事故才拦上线，其他只算建议；最多 2 轮，过不去交人拍板；涉及钱和权限的文件才深审 | 钉钉 AI 审查 + leader 合并（F:leader_ai_review_loop） | 加分级 + 轮数上限 + 敏感文件清单 |
| 被纠正一次就变检查 | 在修问题的同一个合并请求里加测试/守卫；已有违规记欠账只减不增；文字规则有检查守着就只留一句 | 铁律升级台账 R:rule_ladder（L0~L3） | 补「欠账只减不增」和「同一个合并请求里补检查」 |
| Gemini 独立方案 | 大方案 Claude 一份、Gemini 一份（只给用户原话和背景，不给草稿），Claude 合并后写明采纳/不采纳及理由 | 无 | 被上面两个卡点挡住 |
| Gemini 审文案/交互 | 界面文案 Claude 先写，Gemini 当顾问改，Claude 对照功能实际用法核实后采纳 | 无 | 同上 |

## 上周（11-16~11-23）工作模块分类 × 该归谁（用户 11-23 要求）
来源：x3-project 本人提交 160 条（`git log --all --since=2026-11-16 --author=linkang`）、Claude 会话 34 个、Codex 会话 19 组首条指令。
| # | 模块 | 上周例子 | 主做 | GPT 审查 |
|---|---|---|---|---|
| 1 | 客户端界面实现/原生化 | 远航赛原生化 5 轮、钓鱼规则窗、续册界面、券勾选框 | Claude | 必审（绑定/空引用/生命周期） |
| 2 | 服务端/玩法逻辑代码 | 集卡册同星独立抽、续册存档与到期清理、返券计数键溢出、440 任务排除回收、取景缓存 | Codex 写（成块的）/Claude 改（小的） | **必审，深审** |
| 3 | 配置表 tsv | OAP 累充窗口、团购白名单撞号、签到克隆、老虎机连锁礼包、PackTypeInfo | Claude（x3 配置 skill） | 必审数值与敞口（钱/奖励） |
| 4 | 数值设计 | 挖孔信物×0.76 回 ROI、老虎机币投放 | Claude；Gemini 可出第二份 | 审算式 |
| 5 | 美术/音视频资源 | 至尊底板、感恩表情、入场视频去糊、长吻音、四语嘴型 | Claude + GRFal | 不审代码，人看 |
| 6 | 多语言/界面文案 | 16 语规则、俄语标签缩短、Elite 术语 | Claude；Gemini 当文案顾问 | 只审 key 和占位符 |
| 7 | 分支同步/合并/重建 MR | 同步 dev/master、合集 MR、row_sync 重放 | 脚本 + Claude | 审丢行/串列 |
| 8 | 线上 BUG/客服单排查 | CS-306118 弹珠兑换、双倍券非金砖支付失效、英文端露中文 | Codex（严谨） | 修复代码必审 |
| 9 | 数据分析/回归 | 问卷结果、ARPU 对比、集卡册全齐率 | Claude | — |
| 10 | 竞品/素材调研（浏览器） | 竞品外显收集（LastZ 行军、主城皮肤动态）、gamelab 夜班、UA 素材 | Codex 控浏览器 | — |
| 11 | 节日规划/方案 | 11 月新内容盘点 → 12 月规划、方案拍板 | Claude；Gemini 独立出一份 | — |
| 12 | 调度/巡检/运维 | leader 派活、看板巡检、本人提交审查、磁盘清理 | Claude/定时任务 | — |

## 🔒 分工定案（用户 11-23 拍板，覆盖上表「主做」列）
总指挥 = Claude（拆活、派活、合并结果、对用户汇报）。原因：Claude token 不够，不能再包揽客户端这类大活。
| 模块 | 出方案 / 主做 | 落地执行 | 审查 / 验收 |
|---|---|---|---|
| 客户端界面 | Gemini 出方案 | GPT（Codex）写 | Claude 审 |
| 配置表 | GPT 直接做 | GPT | Claude 审 |
| 数据分析 | GPT 做 | GPT | Claude、Gemini 各审一份 |
| DEBUG/线上 BUG | Gemini 主导定位 | Codex 执行修复 | Gemini 验收 |
| 音视频 | Gemini 直接做 | Gemini | — |
| 美术（图） | 待定 | 待定 | ☠ 不给 GPT 做 |
- 服务端/玩法逻辑、数值、多语言、分支合并、调研：用户这次没改，沿用上表。
- ✅ Gemini 已接通（11-23），表里 Gemini 的格子可以开跑。

## GPT 审查层设计（用户 11-23：代码加一层 GPT 审查，很重要）
- 工具：本机 `codex review --base origin/<目标分支>`（codex-cli 0.170.0 自带，非交互），在稀疏 worktree 里跑，只读。
- 放在哪：现有 pf-robot AI 审查之后、leader 合并之前；leader 合并条件改成「pf-robot 无问题 **且** GPT 无阻断」。
- 分级：阻断 = 发错/多发钱和奖励、丢存档/数据、越权或支付漏洞、线上崩溃卡死、发布事故（协议号、老包不兼容、导表挂）；且必须说得出怎么触发。其余只算建议，记下不挡。
- 最多 2 轮；过不去交用户拍板。
- 深度：碰支付/IAP、Reward/发奖、存档/回收、协议、权限的文件用 xhigh，其余 high。
- 被审出一类错 → 在同一个 MR 里补检查（rule_ladder 升级），已有违规记欠账只减不增。

## 补充：agy 自带的 Orchestrator 模型（用户 11-23 补充）
- `agy models` 里的 `gemini-pro-orchestrator-neon`（Orchestrator (Neon)）会由 AI 自己决定哪些部分交给 Neon、哪些交给 Gemini 4 Hydrogen，是 **Google 自家模型之间的自动分派**。
- 它和本方案不是一回事：本方案是跨厂商分派（Claude 主控 → Codex / Gemini）。Orchestrator 只能替代「Gemini 这一路内部用哪个模型」。
- 落地时 `agy-ask` 默认用 `--model gemini-pro-orchestrator-neon`，就不用自己按任务挑 Neon 还是 Hydrogen。⚠️ 地区限制没解决前还没实测过。

## 被否决 / 暂不采纳
- 让 Gemini 当总指挥：执行工具链太烂、出错多（文章作者的判断，我们同意）。

## 待用户定（11-23 末）
1. ✅ agy 已接通（账户 BUG 已修，不用代理）。
2. ✅ GPT 审查已定（见文末「GPT 审查定案」）。
3. 服务端/玩法逻辑默认 GPT 写 + Claude 审，待确认。
定了之后开工：`codex-worker` 派活脚本 + GPT 审查脚本，拿上周续册、折扣券返券的 MR 试跑。

## 工具
- 每周工作流分类取数：`KB\方法论\tools\weekly_workflow_topics.py <输出txt>`（Claude 会话主题）+ 上面那条 git log（本人提交）。

## 🔒 GPT 审查定案（用户 11-23）
- 每个 MR 提的时候审**一次**；**专门开一个 Codex 窗口**常驻审；GPT **只审代码和逻辑**（配置表 tsv 归 Claude 审，美术/多语言不审）。
- 派单：`CodexDispatch\drafts\20261123_新Codex_GPT代码审查专员.md`（开新 Codex 窗口贴「读并执行 <该路径>」）。
- 取单工具：`KB\方法论\tools\x3_gpt_review_queue.py list / diff <iid> / done <iid> 阻断|通过`（走 GitLab API，不 checkout；已审记录 `~/.x3-gpt-review-done.json`）。11-23 实测 list 出 !5957/!5948/!5908 三个待审。
- 报告：`CodexDispatch\reports\gpt_review\<iid>.md`；只发给 leader，不在 MR 上发评论。
- leader 合并规则：MR 含代码文件 ⇒ 等 GPT 报告无「阻断」再合（加在 pf-robot 无问题之上）。
- 服务端/玩法逻辑由谁写：用户未答，暂按 GPT 写 + Claude 审。
