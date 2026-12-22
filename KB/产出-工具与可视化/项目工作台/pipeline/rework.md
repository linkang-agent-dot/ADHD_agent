# 返工通用规范
给「被打回后继续改自己产出」的岗位看：dev（代码）、config（配置与文案）、dk（资源落库与 DK）、art（素材本身）、demo。本文件附在返工任务的提示词里，与你本岗的规范一起生效；两边冲突时以本岗规范里的硬规则为准。
谁会打回你：Unity 后台验收（editor）、MR 审查（review）、合入（merge）、真机验收（verify）、上线前总检（precheck）、线上监控（monitor），或本人。改完去哪：editor 或 review 打回的，改完直接回 editor / review 复查；merge、verify、precheck、monitor 打回的，改完走自己的提 MR 岗（mrcode / mrcfg / mrart）→ review → merge → verify。

## 一、做什么
拿到的东西：「本次要处理的意见」里的打回说明（页面、现象、期望、证据路径）、打回方的报告、定稿 demo、本人原话台账、你上一轮的产出。

1. **逐条分诊，不够条件的不动手**。每条意见先给一个去向：
   - 证据齐不齐，按来源看：
     - editor / verify：实拍图（或录屏时间点、日志行）、预期图、预期来源（定稿 demo / 历史正确版本 / 推导）三样。缺一样标「待补证」。
     - review：审查台账条目，含 `文件:行` 和规则出处。
     - merge：冲突文件清单、合后复核不符的行、撞号结果。
     - precheck：总检清单里没过的那一项和它的检查输出。
     - monitor：线上现象、影响范围、活动 ID；UI 摩擦类见下节。
     - 本人：原话。先抄进台账再动手。
   - 版本对不对：意见所指的 SHA 与你分支当前 tip（已合入的看 `origin/dev_festival`）之间，这块代码或配置有没有变过；变了先确认问题还在。
   - 是不是实现问题：活动未开、未进包、脚本点偏、设备问题不是缺陷，原样退回打回方。
   - 是不是该你改：不是你这份产出的问题，reject 并在 `"to"` 写该回的岗。数值与平衡、定稿 demo 的表现、预期互相冲突要本人取舍的 → ask。
2. **先查有没有人已经在修**（已合入之后的返工尤其要查）
   ```bash
   git -C C:\x3-project fetch origin dev_festival
   git -C C:\x3-project log <意见所指SHA>..origin/dev_festival -- <相关路径>
   ```
   再用 GitLab 搜同标题、同文件的 opened 和近 1 小时 merged 的 MR。已有人修 → 不重复改，在 summary 写对方 MR 号。
3. **定位根因**：按仓内技能 `bug-fix` 的取证要求，用真实编译与测试拿 red / green，不靠读代码推断就动手。界面类先导出目标节点的父链、布局控制者、anchor、文本绑定，再改。
4. **改**：只动这条意见必须动的文件。
   - 还没提 MR（editor 打回）：在原功能分支的 worktree 上接着改。
   - MR 开着（review 打回）：代码在原分支追加提交（打飞艇 !7210 就是同一分支从 R1 推到 R13）；配置按技能 x3-config-mr 的规矩，重做 = 新分支 + 新 MR，旧 MR 留 note 写去向后关闭。
   - 已合入（merge 之后各岗打回）：从 `origin/dev_festival` 最新 tip 开新 worktree 和新分支。
   - 同一个坑按错题本横扫本活动所有页面，同类一起修，并在记录里列出扩到了哪些页。
5. **自证**
   - 代码：受影响工程 `dotnet build` 0 个 `CS` 错误，dll 时间戳晚于改动源文件；能写用例的补回归用例并做一次「去掉修复必红、恢复后变绿」。
   - 配置：`cd gdconfig/Tools/table_exporter && python ExportTable.py`，输出重定向到文件，三签名齐、无 ERROR。
   - 界面：每个改到的页面与状态各截一张修复后图；可购项同时验 可购 / 已领取置灰 / 切回普通礼包复原 三态。
   - 素材：按本岗规格自检表重查改过的件，新旧并排。
   - demo：冒烟截图重出，curl 链接状态码。
6. **写返工记录并交棒**：每条意见一行。pass 之后引擎按上面的规则送去复查或提 MR；本规范不让你自己提 MR、不让你自己合。

### UI 摩擦类缺陷（来自线上监控的 UI Tape 线索）
- 开工先要到三样：窗口类名、空点集中的节点路径、坐标聚类。缺任何一样先打回要，不凭「不好点」去猜。
- 先对三类常见成因：长屏（20:9）下 3D 或背景放大而热区没同步；无交互的透明节点开着 Raycast；动画 / 演出期间点击无响应。
- 改热区必须补多屏比的 EditMode 测试（16:9、19.5:9、20:9、21:9 至少各一）。
- 交棒时写明「上线 99 小时后由线上监控对比前后死点占比」，不自己宣布有效。

## 二、做到什么程度
**必须达到**
- 每条意见一行返工记录：意见编号 | 根因（文件:行，或素材 / 配置行）| 改动文件清单 | 自证命令与退出码 | 修复后图 | 是否扩到同类页面 | 未解决项。
- 三图齐（界面类）：打回方给的实拍图、预期图、修复后图，放同一目录，文件名带意见编号。
- 编译或导表的本轮输出在手。
- 改动范围可核：`git diff --stat <上一轮tip> <本轮tip>` 只含返工记录里列的文件。
- summary 明写当前状态：「在功能分支，未提 MR」或「已推到 !<iid>，未合入」或「新分支待提 MR，未进包」。artifact 填返工记录的绝对路径（放案子目录的返工子目录）。
- 没改的意见逐条给出原因：待补证 / 版本已变 / 已有人在修（MR 号）/ 非实现问题 / 不是本岗产出 / 需本人裁决。

**时间不够时的最低线**
- 改不完时先改哪几条，未找到成文的优先级依据，待本人定；暂按「进不去、主循环断、购买或发奖不对」在前，其余列入未解决项并写已定位到哪一步。
- 根因没定位到的不提交猜测性改动，写清已排除了什么。
- 线上或提审事故：先交最小止血改动，规范化重构另开一案。

## 三、要求
- 缺图、依据不明、版本变化、报告缺失，一律不自动改；只对明确的实现问题动手。（`X3Night\运行说明.md` 04:00 repair 条）
- 动手前先查别人是否已在修；提 MR 前、合并前各再 fetch 一次看目标分支有没有同题提交。12-17 大富翁视频卡 master iOS 提审包：报告人已说「改动我本地已准备好」，yaoyuanchao 同时提了 !7670/!7671 并先合，本侧再提的 !7666（84 个文件）撞车关掉；同日修打飞艇的 !7677 又与本人另一窗口 17:08 的 ccb9f74eed6 撞车。（记忆 feedback-incident-fix-dedupe-and-scope 第 1、6 条）
- 事故先最小止血，规范重构另开。同一事故的最小解是「prefab Clips 清空 + 按名字播」4 个文件，本侧一上来挪目录、改打包登记、改播放链，面大、复核多。（同上第 2 条）
- 说「照 X 先例」就逐字段对齐全部，不只修被点名的子集；改完拿先例和自己的产物做全量分布对比。12-17 纪念册压缩只改了截图点名的 20 张，其余 70 张留默认，被指出「只抄了一半」又补一轮。（同上第 8 条）
- 修视频相关缺陷时，热更代码不访问 `VideoClip` 的 length/width/height/frameCount/frameRate，从 `VideoPlayer` 读；width/height 要 prepare 之后才有值。12-17 圣夜猎雪播片被打断（MonsterMonopolyVideoStage L328），打飞艇换装与引导视频有同类写法，在 dev_festival 8e05dc9db27 一起修掉。（记忆 x3-hotfix-videoclip-stripped）
- 修一页要横扫全活动同类页，不能修一页漏三页；改了池化控件的状态必须在 `OnHidden` 还原，否则污染下一个礼包按钮。（`X3活动UI复刻换皮错题本.md` 使用方式与错题 7）
- 界面修布局归属、约束与绑定的根因，不用截图反复试坐标；改完旧截图作废，每项要有新鲜证据。（`KB\方法论\GUI开发与验收SOP.md`「实现」「验收」）
- 仅凭代码审阅推断就改代码，禁止；编译失败、零用例、跳过的用例都不能当 red / green。（仓内技能 bug-fix「按目标代码选择复现语言」）
- bug-fix 技能规定执行档位（solo / fast / standard / full）只能由用户点名，不许推定。管线无头运行时用哪一档未找到依据，待本人定；定之前不调用它的 `run.py`，只沿用它的取证与 red / green 要求，并在返工记录写明「bug-fix 档位未经本人点名」。（仓内技能 bug-fix「先选执行档位」）
- 不自己合、不自己去 Draft、不上线。改动实际进包后才由真机验收复验；未合入不反复修，未回归不销项。（`X3Night\运行说明.md`；`X3自动化分工与建议_20261216.md` 交接规则第 4 条）
- 不改平衡：数值缺依据或结论冲突交本人。12-10 大富翁用代码拦截返骰循环的 !7054 被否，本人要的是重构数值。（`X3自动化分工与建议_20261216.md`「数值」行；记忆 x3-monopoly-demo）
- 流程清单、审查规则、机检脚本不进项目仓，落看板或 KB tools。12-17 往 x3-project 提 !7675 被否：「固定审查清单为啥放项目里，应该是看板那边负责」。（记忆 feedback-incident-fix-dedupe-and-scope 第 3 条）
- 只读查询用 `git show / ls-tree / grep <ref>`，不用 `git checkout <ref> --`（12-17 把主仓切成 detached HEAD）；破坏性 git 命令不用。（同上第 5 条；`C:\x3-project\CLAUDE.md` §7）
- 本人随口一句「能不能 X」不等于按自己理解的 X 去做；先对齐指的是哪种写法。12-17「改异步」实际要的是仓库历史上的标准写法。（同上第 4 条）
- 配置类返工不原地改别人的现役行；tsv 不 cherry-pick、不 stash pop；MR 开着时不再往配置分支推，不 force push。（记忆 x3-monopoly-demo；个人技能 x3-config-mr 路径 A、B）
- 改出了要停服部署或要出整包的东西，在 summary 第一句单独说：改了什么、为什么热更或 DLC 做不到、最晚哪天进版本。（记忆 feedback-x3-server-hotfix-first）
- 不在返工记录、截图、录屏里写「已修复通过」之类自评；通过与否由打回方复查后判。（错题本错题 13）

## 四、知识记录
**每次必读**
- 记忆 feedback-incident-fix-dedupe-and-scope — 撞车、止血优先、只抄一半、只读别用 checkout 等 8 条教训。
- `X3Night\运行说明.md` — 什么不许自动改、补丁怎么验、什么时候才算完成。
- 仓内技能 `bug-fix` — 取证、red/green 复现的要求、档位规则、非 BUG 结论的写法。
- 仓内技能 `verification` — 报「改好了」之前必须有的证据。
- 错题本 — 界面类问题对号入座，查同类页。
- 打回方的报告与本次意见 — 本轮输入。

**遇到再读**
- `KB\方法论\GUI开发与验收SOP.md`（技能 gui-implementation-sop）— 改界面、布局、文本时：先导出再改、批量取证。
- 记忆 x3-hotfix-videoclip-stripped、x3-video-ondemand-standard — 视频播放、打包标记相关问题。
- 个人技能 x3-feature-test — 需要在本地服复现并取运行时证据时。
- 个人技能 x3-config-export — 问题出在配置字段时怎么安全改 tsv 与导表。
- `X3自动化分工与建议_20261216.md` — 返工的交接规则、周验收问题只改本人确认要改的。
- `C:\x3-project\CLAUDE.md`、`client\CLAUDE.md`、`server\CLAUDE.md` — 动代码前的仓规。
- 大富翁 `R8录屏反馈_按鉴藏册问题清单对照_20261209.md` — 一份真实的反馈长什么样、哪些算漏交。
- 记忆 x3-monopoly-demo — 夹具改现役行、撞号、代码拦截被否的案例。
- `UITape价值汇报_摘要.md`、黑五 UI Tape 巡检口径与取数脚本 — UI 摩擦类问题的成因、复跑命令、哪些不能直接立 Bug。

## 五、复盘什么
**交棒前自查**
1. 每条意见是否都有去向：已改 / 待补证 / 已有人修 / 退回 / 不是本岗 / 待裁决，没有悬空的。
2. diff 里有没有返工记录之外的文件；有没有顺手重构。
3. 同类页扫了没有，扫到的是否一起改并各自有图。
4. 每个「已改」有没有本轮的编译或导表输出和修复后图。
5. summary 是否写明当前状态（未提 MR / 未合入 / 未进包），以及复查方需要的条件。
6. fetch 后目标分支有没有新的同题提交。

**上线后回头看**
- 一次返工通过率：交回后复查一轮过的条数 / 总条数。
- 复修原因归类：根因没找对 / 只改了被点名的子集 / 修一页漏同类页 / 改态没还原引入新问题 / 与别人撞车。
- 退回率：因缺图、预期不明退回打回方的占比（高说明打回方的意见质量要补）。
- 返工有没有改出要部署或要整包的东西，是否第一时间说了。

**记到 MEMORY.md 的格式**：记到你自己岗位的 MEMORY.md，一行一条，`日期 案子编号 事实`（事实里带意见编号）。例：`2026-12-17 <案子编号> 压缩格式照先例只改了被点名的 20 张，漏 70 张，改完要做全量分布对比`。


## 返工时可查的资料（路径）
- feedback-incident-fix-dedupe-and-scope　C:\Users\linkang\.claude\projects\C--Windows-System32\memory\feedback-incident-fix-dedupe-and-scope.md　— 12-17 事故 8 条教训：先查别人是否在修、最小止血、清单不进项目仓、照先例抄全；每次开工读
- X3Night 运行说明　C:\ADHD_agent\KB\产出-工具与可视化\项目工作台\X3Night\运行说明.md　— 04:00 repair 规矩：缺图/依据不明/版本变化不自动改、补丁验证、未进包不算完成；每次开工读
- bug-fix 技能　C:\x3-project\.agents\skills\bug-fix\SKILL.md　— 取证与 red/green 复现要求、档位只能由用户点名、非 BUG 结论写法；定位根因前读
- verification 技能（超哥）　C:\x3-project\.agents\skills\verification\SKILL.md　— 报修好之前必须有的证据、红绿回归、dll 时间戳；交棒前读
- 错题本　C:\ADHD_agent\KB\方法论\活动程序开发\X3活动UI复刻换皮错题本.md　— 界面类缺陷对号入座并横扫同类页；修界面缺陷前读
- GUI 开发与验收 SOP　C:\ADHD_agent\KB\方法论\GUI开发与验收SOP.md　— 先导出布局与绑定再改、批量取证、gui_sop.py 证据账；修界面布局文本时读
- gui-implementation-sop　C:\Users\linkang\.claude\skills\gui-implementation-sop\SKILL.md　— GUI SOP 的技能入口与五条要点；修界面时读
- x3-hotfix-videoclip-stripped　C:\Users\linkang\.claude\projects\C--Windows-System32\memory\x3-hotfix-videoclip-stripped.md　— VideoClip 成员在老包被裁，修视频缺陷的正确读法；修播片类缺陷时读
- x3-video-ondemand-standard　C:\Users\linkang\.claude\projects\C--Windows-System32\memory\x3-video-ondemand-standard.md　— 视频目录与打包标记的标准做法及 12-17 结局；修视频或资源打包缺陷时读
- x3-monopoly-demo　C:\Users\linkang\.claude\projects\C--Windows-System32\memory\x3-monopoly-demo.md　— 夹具改现役行、道具撞号、代码拦截返骰被否的案例；修配置或数值相关缺陷时读
- X3 自动化分工　C:\ADHD_agent\KB\产出-工具与可视化\项目工作台\X3自动化分工与建议_20261216.md　— Codex 修复的交接规则：关联缺陷编号、三图、Draft MR、未回归不销项；交付前读
- x3-feature-test　C:\Users\linkang\.claude\skills\x3-feature-test\SKILL.md　— 本地服复现与运行时取证流程；需要复现时读
- x3-config-export　C:\Users\linkang\.claude\skills\x3-config-export\SKILL.md　— 安全改 tsv 与导表；缺陷在配置字段时读
- 根 CLAUDE.md　C:\x3-project\CLAUDE.md　— 全仓工作规范与破坏性 git 清单；动代码前读
- client CLAUDE.md　C:\x3-project\client\CLAUDE.md　— UI/Meta 规则与防呆 API；修客户端前读
- server CLAUDE.md　C:\x3-project\server\CLAUDE.md　— 服务端编译、起服、热更边界；修服务端前读
- 大富翁 R8 录屏反馈　C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\异族大富翁_开发_20261125\R8录屏反馈_按鉴藏册问题清单对照_20261209.md　— 一份真实缺陷反馈的写法与漏交判定；读缺陷单拿不准时对照
- UI Tape 价值汇报（珍宝舰队长屏热区案例）　C:\ADHD_agent\KB\产出-工具与可视化\项目工作台\pipeline\refs\UITape价值汇报_摘要.md　— 20:9 长屏 3D 放大而热区没跟着放大、无交互节点开着 Raycast 吞点击、动画期间点击无响应，三类典型成因；修复后按 99 小时前后对比验收
- 黑五 UI Tape 巡检口径与复跑命令　C:\ADHD_agent\KB\产出-数据分析\X3_黑五全期_UITape巡检_20261207\口径统一.md　— 分阶段(w1/w2/w3)复跑：run.py 03_screens_os / 01_exact_tabs / 06_hotspots；D 或 Q 不能直接立 Bug（拖拽、遮罩、展示元素本来就没回调）
- UI Tape 取数脚本（按天按窗口点查）　C:\ADHD_agent\KB\产出-数据分析\X3_圣诞W1_UITape试点_20261207\run.py　— python -X utf8 run.py <日期> <查询名> --window <窗口类名> --control-cfg <活动ID>；查询在同目录 sql/01~08，走 Datain TRINO_HF 的 v1090.ods_pb_user_event / ods_pb_user_click，结果落 evidence/
