---
tags: [kind/reference, proj/X3, topic/工具链]
updated: 2026-09-23
---

# X3 工程仓 skill 与 AIDocs 盘点（2026-09-23）

> **基线**：`C:\x3-project` 的 `origin/dev_festival@63a4575e51d`（2026-09-22）。本地 HEAD `5b7d8d170f2` 落后 314 个提交，所以一律用 `git show origin/dev_festival:<路径>` 读，不读工作区（本地缺 `memory-snapshot-analyzer`，`gdconfig/.claude/skills` 下还有 4 个未跟踪的老仓残留目录）。
> **范围**：8 个 skill 目录（`.claude` `.agents` `.codex` `client/.claude` `client/.codex` `client/.cursor` `gdconfig/.claude` `gdconfig/.codex`）+ `AIDocs/` + `client/AIDocs/`。只读，没有任何 git 写操作。
> **怎么判「新」**：skill 以前没系统盘过，全部入表，「最后更新」= `git log -1 --format=%ad origin/dev_festival -- <目录>`。AIDocs 用 `git log --since=2026-08-04` 圈出有改动的目录，再去掉已在 `memory/reference_x3_aidocs_index.md` 里写过的内容。
> **读法**：第一节按用途查 skill，第二节按玩法查 AIDocs，第三节是可以直接执行的建议。所有路径都相对 `C:\x3-project\`。

---

## ★ 优先级裁定（2026-09-23 用户过目后，冷启动只看这段就够）

**仓内 skill 真有货的 8 个**（有脚本或补了我们的空，其余多是纯流程文档、和我们已有能力重叠，可不看）：
1. `query-config-table` + `local-config-crud`（`config_repo.py` 一条命令查/改表 + 6 人维护的 `KNOWLEDGE.md` 字段陷阱库）
2. `displaykey`（四档门禁，多查 objPath 存活 + guid 悬空，**替代**我们三个 DK 脚本）
3. `online-bi-dashboard`（ground-truth 中间层 → 渲染 → 自动审计三件套，回归报告缺的一层）
4. `x3-characters`（55 英雄 + 53 NPC 的 ID 换算与 DK 对照）
5. `x3-numeric-dashboard`（数值定档评审网页范式，接在 x3-numerical-design 后）
6. `x3-ab-test`（AB 礼包三态分组与分组表字段，配 AB 前必读）
7. `x3-image-promptdesign`（叙事单图 prompt 设计法，CG/立绘用）
8. `backup-db` + `start-server`（拉线上某服库到本地并起服，复现问题用；test-env skill 没覆盖）
`config-analyzer` 想法好但 107 文件+多进程编排太重，等要给整批表出校验脚本再碰。
**2026-09-23 用户拍板：1~5 已装成家目录薄包装 `~/.claude/skills/x3-repo-{config-query,displaykey,bi-dashboard,characters,numeric-dashboard}/SKILL.md`**——正文只指向仓内真源 + 绝对路径调用 + 我们的铁律叠加，不复制内容（仓更新自动跟上）；6 / 8 不装按需读；7 `x3-image-promptdesign` 用户先看参考再定。☠ 包装依赖本地 `C:\x3-project` checkout，落后远端时脚本读的是旧数据，查线上真源仍走 `git show origin/<b>:...`。
**第二套仓 `skills/x3/agent_skill`（§四）整体一般**：规则层已全部回写到我们 memory（TT=6 周锚 / col35 / 双轨刷表作废 / 搬运两道闸门），剩下只有前任交接 KB 的事实材料，按需按文件读，不装。

## 一、skill 全表

### 0. 目录结构（先看这个，否则会重复统计）

| 目录 | 数量 | 和别的目录的关系 |
|---|---|---|
| `.claude/skills` | 57 | **主目录**，Claude Code 在仓根起会话时自动加载 |
| `.codex/skills` | 26 | 24 个和 `.claude` 同名：**10 个内容完全相同**（datain-skill / fetch-wiki / firebase-crashlytics / grafana-query / igame-skill / mcp-tgs / profiler-analyzer / query-db / skill-creator / using-git-worktrees，tree hash 一致）；其余 14 个**多是 05 月的旧分叉**，以 `.claude` 为准。例外 `local-config-crud`：codex 版 09-20 更新，**且自带真正的 helper 脚本 `scripts/config_repo.py`**，`.claude` 那份 SKILL.md 调用的就是它。只在 codex 有：`debugger`（等于 systematic-debugging）、`restore-db`（已被 backup-db 覆盖） |
| `.agents/skills` | 3 | bi-rmd-report / html-deployer / x3-media 的 07 月旧副本，**不用看** |
| `client/.claude/skills` | 6 | 客户端专属。**要在 `C:\x3-project\client` 目录下起会话才加载** |
| `client/.codex` · `client/.cursor` | 各 1 | 都是 profiler-analyzer，和根目录那份完全相同 |
| `gdconfig/.claude` · `.codex` | 各 1 | config-analyzer（两份相同）。2026-09-18 起 gdconfig 已并入主仓，成为普通目录 |

⇒ 去重后共 **66 个 skill**；其中 **32 个在最近 30 天（08-24 之后）有更新**。
⚠️ **2026-09-18 起 gdconfig 已并入 x3-project，是主仓里的普通目录，不再是 submodule**（来源：`.claude/skills/local-config-crud/SKILL.md`、`.claude/rules/config-and-proto.md`，提交 `3aedf9101df`）。配置跟代码分支走，改动作为主仓普通文件提交后走 MR；老仓 `x3/gdconfig` 的 dev 分支已冻结（`push_access_level=0`）。

### A 组 · 对数值策划直接有用

| skill | 目录 | 最后更新 | 一句话用途 | 什么时候用 | 入口 | 和我们已有能力的关系 |
|---|---|---|---|---|---|---|
| **query-config-table** | .claude(+.codex) | 09-21 | 只读查 gdconfig tsv：列表名、看表结构、按条件查、跨表搜关键词 | 查 ID、字段含义、某个 DK 被哪些表引用 | `python .codex/skills/local-config-crud/scripts/config_repo.py list / schema <表> / query <表> --where ID=x --include-row / search "<词>"` | **和我们的 `tsv_logical_rows.py` + 手写 grep 重叠，它更顺手**：多 sheet 工作簿自动合并、输出 JSON。附带一份 `KNOWLEDGE.md`，是 6 人维护的表名/ID 分布/字段陷阱库，值得读 |
| **local-config-crud** | .claude / **.codex（有脚本）** | 09-20 | tsv 行级增删改（默认 dry-run，加 `--apply` 才写）、新建表、本地导表 | 批量改行、建新表 | 同上脚本：`add-row / update-row / delete-row --sheet X --where ... --set ...`、`create-table`、`export` | **和 x3-config-export 的「安全改 tsv」重叠**。它的 dry-run 更好用；但导表要显式传 `--tableprotogen-root`（默认路径 `G:\F\tableprotogen` 是某位开发的本机路径） |
| **x3-config-edit** | .claude | 09-18 | 查表和改表的 6 步流程：读→改 tsv→自检→总结→提交→问是否导表 | 程序日常改配置 | 纯流程文档，附 `config_mapping.md`（表→模块→主键→外键）、`reward_and_item.md`、`config_primer.md`（第一次读某张表的 5 步） | 流程**和 x3-config-export 重叠**。**`config_mapping.md` 值得借**：「核心被引用表」清单可以直接当配置改动前的引用检查单 |
| **config-analyzer** | gdconfig/.claude | 09-18 | 逐表分析字段、业务引用和跨表依赖，生成 Markdown 文档；再基于文档生成 Python validator 校验 tsv，含 6 步审计闭环 | 想给某批表做「字段文档 + 自动校验」；看哪些表改得最频繁（`tsv_change_stats.py`） | `python <skill>/scripts/config_store.py show / init` → `task_splitter.py classify`，由 simple-harness 编排；推荐 `unified` 模式 | **新能力**。我们的 `x3-festival-precheck` 是节日维度的机检，它是按表维度的 validator 生成器，**两者互补**。偏重（107 个文件，依赖 simple-harness 起多个 CLI 子进程） |
| **x3-numeric-dashboard** | .claude | 09-20 | 任何数值定档场景都产出单文件交互 HTML，同时面向产品/数值/策划/运营/数据 5 类读者 | 给数值方案出评审稿（皮肤定价、养成曲线、Gacha 概率、BP 奖励线） | 纯规范，无脚本；按 8 类场景模板选（`references/scenarios.md`），样例 `assets/hopkins-example-reference.md` | **和我们的 `x3-numerical-design` 分工不同**：我们的定「给多少」（ROI），它负责「怎么呈现给评审」。可以直接串在我们后面用 |
| **online-bi-dashboard** | .claude | 09-17 | 用线上 BI/Datain 埋点数据做运营分析的 HTML 报告（AB、付费漏斗、Whale 分层、LTV） | 回归报告、AB 实验分析 | `assets/template-compute.py → template-generator.py → template-audit.py`（先算 ground-truth，再渲染，最后审计） | **和我们的数据分析三件套部分重叠**。它的 33 条铁则 + ground-truth 中间层 + 自动审计值得借进回归报告流程 |
| **x3-fullstack-design** | .claude | 09-03 | 全栈策划案：Generate 模式（从 PRD 出 AIDocs 全栈骨架 + xlsx 骨架 + HTML 演示）/ Review 模式（5 道 Gate、100 分制审查） | 新玩法立项写全栈文档；审别人的策划案 | 纯规范，`references/generate/*` 共 16 份分工种规范 | **和我们的策划案模板（W:x3_festival_design_doc）重叠**。它的 Review 5 道 Gate 可以借来当策划案自审表 |
| **brainstorm** | .claude | 09-17 | 需求和设计的头脑风暴；深度模式分 6 阶段，**含「数值场景适配」一节** | 新玩法、新系统脑暴 | 纯规范 | 和我们的 `brainstorming` 同源，仓内版加了游戏设计和数值两块 |
| **x3-characters** | .claude | 08-06 | 55 名英雄 + 53 名 NPC 的身份、ID 串法（Role↔Hero 严格差 1000）、立绘/Spine/语音 DK 的对照入口 | 写剧情、生角色图、查英雄 ID | 纯索引，指向 `AIDocs/characters/` | **新能力**，我们没有。做皮肤、CG、英雄养成都能用 |
| **x3-siren / x3-siren-dungeon** | .claude | 08-19 / 09-21 | 海妖双端架构地图 / 海妖地牢（臣服度、抚慰打压、CG 图鉴、数值口径 v6.5） | 碰海妖或海妖地牢的任何配置 | 纯索引 | x3-siren-dungeon 已被 R:x3_siren_dungeon 引用；**x3-siren 我们还没收录**（转盘 106002、破冰 ChainPack 605/650、成就礼包 101~103 的锚点都在里面） |
| **coin-pusher** | .claude | 09-14 | 推币机双端架构 + 配置表 + 操作铁律 | 推币机换皮、调数值 | 纯索引，指向 `AIDocs/coin-pusher/` | 和我们的 R:x3_coinpusher_config 互补（我们偏配置，它偏代码） |
| **x3-ab-test** | .claude | 09-18 | AB 接入：三态分组、`ABTestSplit` 表字段、`PackFirstTier` | 礼包/活动做 AB | 纯规范 | **新能力**。配 AB 礼包前必读 |
| **x3-image-promptdesign** | .claude | 08-13 | 叙事单图的画面设计：构图、造型、多人关系；产出「画面方案 + prompt 段落 + 负面词」 | CG、立绘、主视觉写 prompt 前 | 纯规范，对应 `AIDocs/Art-Direction/` | **和我们的 F:cg_narrative_engine_diversity 相通**，比我们系统。万圣皮肤 CG 可以直接套 |
| **x3-romance-writing** | .claude | 08-11 | 情感关系向文案：台词池、关系弧、三档选项、CG 台本 | 海妖地牢、女仆俱乐部互动台词 | 纯规范；**没点名时要先问用户要不要走它** | **新能力** |
| **x3-dev-igame**（含 4 个子 skill） | .claude | 08-06 | igame-activity-deploy / igame-gm-send / igame-player-info-query / igame-player-udid | 部署活动、发 GM、查玩家 | 各子目录 `scripts/*.py` | **我们家目录已装同名 4 个，两边已分叉**（SKILL.md 相差 58~195 行）。不用重复装 |

### B 组 · 程序侧工具（策划偶尔借用）

| skill | 目录 | 最后更新 | 一句话用途 | 何时用 | 入口 | 与我们关系 |
|---|---|---|---|---|---|---|
| **bug-fix** | .claude | 08-06 | 修 BUG 的八步流程；先取运行时证据，结论分 BUG / 非 BUG / 无法确认 | 贴 Jira 链接修 BUG | 纯流程 | 已收录，见 R:x3_bugfix_skill |
| **DebugUtils** | .claude(+codex 旧) | 09-21 | Unity Editor 和真机的运行时调试：client.py、telnet、日志采集、热更 | 看运行时状态、推 DLL | `scripts/bootstrap.py` → `preflight_check.py` → `client.py` | 我们已经在用（R:x3_unity_mcp / unity_bridge） |
| **start-server** | .claude | 09-15 | 本地起服、关服、清库，优先用 `server/Makefile` 的 target | 本机跑服 | `/start-server <sid> [centerid]` | 和我们的 R:x3_local_server_launch_repair 重叠，**它是官方口径** |
| **backup-db** | .claude | 08-12 | 从 oops 平台备份 prod/beta/gold 库，恢复到本地 dev，可链式调 start-server 起服 | 复现线上问题要拉某个服的库 | `node scripts/backup_db.js --serverId X [--and-start-server]` | 已在 R:x3_bugfix_skill 提过；**test-env-prepare-x3 没覆盖这一块** |
| **query-db** | .claude | 04-16 | 用自然语言查 MongoDB | 查某个玩家的存档字段 | mongoexport | 和 test-env-prepare-x3 的 Mongo 查询重叠 |
| **displaykey** | .claude | 09-20 | DK 新增、迁移、合并、排错；统一闸门分四档 | 加 DK、合并碰到 Display/Path 资产、打 AB 包前 | `python scripts/displaykey_gate.py --pre-save / --pre-commit / --pre-build / --feature-done` | **和我们的 `x3_dk_audit.py / x3_dk_registry_check.py / x3_dk_register.py` 重叠，它更全**（含 objPath 存活、guid 悬空检查） |
| **git-smart-merge** | .claude | 09-18 | 客户端仓合并 + gdconfig tsv 冲突的锚点驱动 5 步流程，生成 HTML 审计报告 | 分支互合 | `scripts/git_smart_merge.py` | 和我们的 W:x3_merge_conflict_audit、`x3_skill_merge.md` 重叠。三方口径要统一，见建议 7 |
| **html-to-ugui** | .claude | 08-24 | 把 HTML UX 稿通过 UnityMCP 落成 UGUI prefab，出交付报告 | 原型转界面 | `scripts/measure_html.py → gen_batch.py → verify_prefab.py → report_html.py` | 已在挖孔案用过（dig-keys `UI-Report.html` 就是它生成的） |
| **beautify-html-ux** | .claude | 07-16 | 用 GRFal 把 UX 稿里 CSS 画的占位换成真美术 | 原型出图 | 纯流程 | 和我们 KB `方法论/交互原型素材化_工作流.md` 重叠 |
| **ui-prefab-headless** | client/.claude | 09-22 | 按先例契约无头造 UI prefab；`check_prefab_diff.py` 检查落盘副作用 | 造界面、查 prefab 多改 | `scripts/check_prefab_diff.py` | 程序侧 |
| **fx-prefab-headless** | client/.claude | 09-16 | AI 生成 UI/场景特效：fx-config JSON → 网页预览 → 导入 Unity | 做特效 | `scripts/preview_build.py` 等 | 新能力，程序和美术侧 |
| **prefab-icon-render** | client/.claude | 08-31 | 按 prefab 模型本体打光渲染出透明图标，不做任何再创作 | 家具、建筑图标要和模型一致 | Unity 菜单工具 | **解决「AI 改图把造型改跑了」的正解**，周年家具类图标可用 |
| **cardbook** | client/.claude | 05-29 | 集卡册架构地图 | 集卡册 | 纯索引 | 程序侧 |
| **x3-sound-effect** | .claude | 08-19 | 音效从生成到在游戏里响起来的整条链路（AudioList + DK 白名单 `copy_numeric_files.py`） | 加音效 | `scripts/export_audiolist.sh` | 新能力 |
| **x3-video-ui / x3-siren-dungeon-video** | .claude | 09-08 / 08-28 | 视频播放 API 规范 / 海妖地牢视频资产清单、命名和规格 | 皮肤视频接入 | 后者 `scripts/pipeline.py` | 和 P:x3_hero_skin_video 相关 |
| **x2-to-x3-migration** | .claude | 09-20 | X2→X3 代码、Prefab、功能模块的迁移检查；Phase 4 强制跑工具 | 搬运功能 | `bash Tools/x2-to-x3-migration/scripts/run_phase4_tools.sh <feature> <Name>` | 程序侧；我们的搬运案最后都会走到这一步 |
| **x3-features-index / x3-frameworks-index / client-ui-common-rules** | .claude | 08-21 / 08-19 / 08-24 | AIDocs 三大索引：业务域 / 通用架构 35+ 篇 / UI 规则 13 份 | 找文档 | 纯索引 | **比我们的 R:x3_aidocs_index 更权威、更新更勤** |
| **startdesign / reverse-design / review / refractor / verification / simple-harness** | .claude | 09-04~09-18 | 需求→spec→实现→测试流水线 / 从代码反推设计 / C# 代码审查 / 重构 / 完成前验证 / 多 CLI 长任务编排 | 程序开发 | 各自 `scripts/*.py` | 程序侧。simple-harness 是 config-analyzer、review、startdesign 的底座 |
| **alliance-ipo-feature / diagnostic-order-client-ntf / xcharts-feature / unity-package-creator** | .claude / client | 08-06~08-19 | 联盟 IPO 规范 / 「客户端没收到 Ntf」六步排查 / XCharts / UPM 包 | 对应场景 | 纯规范 | 程序侧 |
| **profiler-analyzer / memory-snapshot-analyzer / firebase-crashlytics** | .claude | 05-13 / 09-03 / 07-09 | 性能 .data / 内存 .snap / 崩溃分析 | 性能、崩溃 | 各自 `scripts/` | 程序侧 |

### C 组 · 基建 / 杂项

| skill | 目录 | 最后更新 | 用途 | 与我们关系 |
|---|---|---|---|---|
| datain-skill / datain-dashboard-skill | .claude(+codex) | 05-25 / 08-11 | Datain 查询 / 看板建改 | datain-skill **我们已装，但两边分叉**；dashboard 版是**新能力**（`scripts/dashboard.py / chart.py`），做回归报告时可以直接建 Datain 看板 |
| grafana-query | .claude | 05-21 | 查 beta/gold 的 Loki 日志 | 新能力（查线上日志的证据） |
| igame-skill / open-server / mcp-tgs / pay2-refund | .claude | 05~06 | iGame 平台 / 远程开服 / TGS 平台 / 真实退款 | igame-skill 已装（有分叉）；pay2-refund 是**真实退款，别乱用** |
| html-deployer / bi-rmd-report / spritesheet / skill-creator / using-git-worktrees / fetch-wiki | .claude | 04~09 | 发布内网 demo / RMarkdown 报告 / 视频转精灵图 / 写 skill / worktree / 读 Confluence | html-deployer 和 skill-creator 已装（有分叉）；fetch-wiki 是新能力 |
| x3-media / x3-translation-automatic | .claude | 09-18 | 媒体生成 / i18n | **我们家目录各有一份，已分叉**（x3-media 我们 709 行、仓内 468 行；翻译 487 行对 381 行）。**我们以家目录那份为准**，见 R:x3_media_skill_location |

---

## 二、AIDocs 新增和大改的模块

> 已在 memory 写过、这次**不重复写**的：UI_Reskin_Guide、common-rules 总述、Siren 文档树（08-24 那节）、coin-pusher、card-book、bp-fund 等 08-04 之前的模块。
> 标 ★ 的模块和我们在进行中的案子直接相关。「四段」= overview / configs / protocols / ui。

### ★ Abyss-Treasure 深渊探宝（`AIDocs/Abyss-Treasure/`，59 个文件，zengcheng11，08-26 起）
- **玩法**：海妖战力的变现出口。2D 竖屏、点哪打哪的炮塔玩法，下潜深度 10000 米 = 500 关，艇上有 4 个建筑（炮塔、工坊、仓库、耐压舱）。**已落地**，走独立 GameState `GSAbyss`。
- **四段齐全**，另有数值（06）、经济与工坊（08）、GM（10）、防作弊（12）、BI（26）、红点（27）、断言审计（16）、UI 美术 13 篇、测试用例（99）。
- **配置表**：`Abyss__` 共 15 张（AbyssLevel / AbyssSpecies / AbyssSpawn / AbyssTurret(+Level) / AbyssHull / AbyssWorkshop / AbyssWarehouse / AbyssHangup / AbyssDepthLayer / AbyssCatchStock / AbyssConst / AbyssItem / AbyssSirenTrait / AbyssTerrain），另外挂 Pack、Shop、Rank、Reward、ItemObtain、Idle__*。
- **值得借**：`06-Numeric-Design.md` §4.4「成本曲线不能自己定公比，必须锚定收入曲线」、§5.4「价值密度 val/hp 是唯一通用的平衡标尺」。**海底探秘换皮做数值时可以直接套这套方法。**

### ★ dig-keys 挖孔（`AIDocs/dig-keys/`，200 个文件，**含我们自己推的 6 个提交** + zhouyaoxu + zhangli）
- **玩法**：P2 NewDigKey 搬运，ActvType 85。四段不按标准分，改为 迁移缺口（01）/ 客户端启动（02）/ 功能补全（03）/ 子窗口（04）/ 跨服 Fray（05）/ **数值映射 P2→X3（06，v0.7）**，另有 180 张图素的资源包和竖屏 demo。
- **06 §5.3（09-15 重写）**：能量铲 `8501001` 的单价以 dev_festival 的实际配置为准；锄头已让号 `5304002→8501001`；旧的「$1.00/颗」推算作废（与我们记的「有效单铲 $0.1257」口径一致）。
- **README 里已定的设计决策**：工具按挖掘次数窗口概率投放；奖励关用负数 level；Level 编号四类混在一张表里，**校验不能加 Level>0**；3 张限定纪念卡按序列解锁。
- **用法**：和 P:x3_digkeys_porting 互为镜像，程序看这份，我们看自己的主题文件。

### ★ actv-marble 庆典弹弹乐（`AIDocs/actv-marble/X3-Marble-Handoff.html`，zhangli，08-07~08-20）
- 只有一份单页交接文档：交付状态、核心逻辑、**P2 对账：哪些功能没做**、待办、铁律与坑。其余 47 个文件是图。四段都没有。
- 和 R:x3_marble_gacha 对照看，特别是「P2 对账：没做的功能」一节。

### ★ alliance 联盟系统（`AIDocs/alliance/`，65 个文件，06-24 起，近期仍有更新）
- **四段齐全**（客户端和服务端总览、协议、配置、桥接、红点、BI、GM、错误码、事件、i18n）＋ 联盟陷阱（12/13）。`UnionMeta` 拆成 22 个 partial 的分片地图很有用。
- `mobilization/`（联盟总动员 UI 交互稿、竞品页、路线页）是**我们 09-22 自己推的**；`baoshangui/`（宝山龟档位设计、滑动窗口方案、竞品调研，gongrui）是新的。
- **配置表**：CUnionDonate / CUnionGiftCfg / CUnionChestCfg / CUnionTrap / CTrapReward / CUnionPirate(+Task) / CUnionResearchCfg 等。
- **值得借**：联盟总动员要找「联盟积分和捐献从哪走、红点怎么挂」时，先读 03-configs 和 06-redpoint。

### ★ siren-skin 海妖皮肤（`AIDocs/siren-skin/`，81 个文件，zhangli，07-30~09-16）
- **定位**：给海妖做一级皮肤系统，底座仿 HeroSkin 另建，不复用 CSkin；属性两组（穿戴生效 `AffixInfos` + 拥有即生效 `InnateAffixInfos`）。README 标注「设计阶段」，但 client/AIDocs/tiamat-special-inspect 显示提亚马特·紫夜迷航已经接进 UI。
- **文档形式**：设计稿 html 14 章 + 可交互 UX 原型 + **`siren-skin-numeric-report.md` 数值报告（09-10）**：两条属性通道（士兵 2000/2001 对海妖 6001/6002）、海妖战力公式、声望口径、**和英雄皮肤的横向对比**、按档位反推表。
- **值得借**：皮肤品质分层、至尊升级要定属性档位时，直接参考 §6 横比和 §8 档位反推。

### ★ hero/supreme-skin-demo 至尊皮肤 demo（`AIDocs/hero/supreme-skin-demo/`，**我们 13 个提交** + zhangli 3 个）
- 9 月英雄品质三功能 demo：福箱视频切换 + 两个跳转入口，至尊套装弹窗复用 `UIHeroSupremeSetPop`。程序接手的唯一入口是 `IMPLEMENTATION_HANDOFF.md`；`supreme-skin-demo-final.html` 是图片内嵌的验收版。
- 同期 `AIDocs/Hero-Skin-Advance/`（zhangli，08-13~08-26）是「英雄皮肤进阶：传说→至尊」的实现记录（三个入口、一个核心、配置改动、服务端、客户端、出图管线、运行时验证、提交记录）。**和 P:x3_anniversary_skin_presentation 的「至尊升级」直接相关**。

### Mecha-Driver 海妖装备「缚饰」（`AIDocs/Mecha-Driver/`，20 个文件，08-19~09-09）+ Mecha-Driver-Actv 开放期框架活动（11 个文件，liuweiwei，09-15~09-20）
- **玩法**：P2 机甲驾驶员搬运成海妖驾驶员子养成（50 级 5 星、技能觉醒 10 级、3 个槽位加攻防血 buff、独立战力 12141014）。**核心目标只有养成线**，活动、成就、远征都不做。
- 按 F1~F10 拆成功能卡，覆盖基座配置、服务端、客户端、i18n、包装审计、**16 数值落地差异**、**19 上线配置审计**。配置表 `Mecha__MechaDriver*` 共 7 张 + ChainPack + BuffTemplate。
- Actv 部分（X3NEW-3430）：09-14 策划决策变更后，需开发项从 5 项降到 3 项（A3 船长私藏、D3、D4）。`03-Handoff-To-GD.md` 是「给策划的缺项清单」。**`FunctionType` 枚举由 FunctionUnlock 表导表生成，加枚举 = 配置表加一行，程序不用动。**
- **值得借**：16 号文档「数值文档 vs 迁移资产」的差异表写法；以及「升星」其实是「觉醒」的笔误，这种术语订正要写进文档。

### Fishing 钓鱼（`AIDocs/Fishing/`，22 个文件，08-21）
- **四段齐全** + 7 份 UI 文档 + GM/测试 + BI + **19-Numeric-And-Design-Core（设计内核与数值骨架、调数值盯哪几个数、心理学手法清单）**。
- ☠ **命名分裂**：同一玩法有 Fishing / Idle / Hangup / Fish 四套名字，**14 张配置表里 13 张叫 `Idle__*`**，按 fish 搜必漏。另外 `PowerCap` 指的是「声望」，不是「战力上限」。
- 配置表：Idle__IdleLevel / IdleFish / IdleReward / IdleWeapon(+Level)、ActvIdle__*、StarFish__StarFishBuyPrice。

### GvG（`AIDocs/GvG/`，6 个文件，08-11~08-17）
- ActvType 53：6 盟一组、5 轮单循环、左中右三路、旗帜→积分→星数段位。状态完全由时间推导（`GvGUtils.GetActivityGvGStates`）。
- **四段齐全**。配置表 `ActvGvG__` 共 8 张（GVGBase / GVGRoundTime / GvGRankBase/Reward/Stage / GvGLuckyWheel(+Reward) / GvGFlagShipLevel）。做跨服活动测试、排期时读。

### Date-Travel 与她同游（`AIDocs/Date-Travel/`，08-10）
- ActvType 74。每卡 6 个地点，票价 5/10/20/50/100，懒抽命中档位。☠ **展示概率（20/40/60/80% 然后必中）和真实概率（前 3 次 0%，第 4 次 1%，第 5 次约 99%）不一致**，这是既有设计，改动要先过策划和合规。**做概率公示、处理客诉时必看**（同类问题见 R:x3_lucky_box_crafting 的 Product 客诉）。

### ship-skill 船只技能拓展（`AIDocs/ship-skill/`，09-01，X3NEW-3132）
- 技能分橙和红两档（橙满级 20→30、红 40）；常规船 2 个技能位、传奇船 3 个；红橙共用碎片，分解时无损返还。配置表 `ShipPartsModification__ShipSkill*` 共 5 张。`04-handoff-planner.md` 是写给策划的交接。

### memorial-card-preview 纪念卡预览窗（`client/AIDocs/memorial-card-preview/` 08-13~14 + `AIDocs/memorial-card-preview-flow/` **我们 09-22 推的**）
- **配置驱动**：`ActvVoyage.MemorialCardPreviewID` 填卡 ID 就显示入口，填 0 或资源缺失就隐藏；卡侧填 `MemorialCard.PreviewFace2ResourcePath / PreviewDynamic2AssetPath`（字段名是历史遗留，实际填 1 级第一卡面）。已在 2803/2805~2807 使用。**以后航海大富翁换卡只改配置，不改代码。**

### 小模块一句话（按需翻）
| 模块 | 一句话 | 对策划 |
|---|---|---|
| `Union-Robot/`（08-05~07） | 新服造 NPC 假联盟占位，机器人走 FastLogin + 真人协议建盟，开服 5 天内有效；配置表 `RobotUnion__RobotUnion` | 新服体验 |
| `AnnivDecoVisit/`（08-28） | 二周年垂钓装饰 + 典藏拜访礼包的 DK 与美术交付，**「骨与皮」写法是换皮清单范本** | 周年庆块 A/B |
| `furniture-fishing-deco/` `furniture-skin-2026-anniversary/` `pirate-skin-2026/` | 三份单页配置报告 html（zhangli） | 周年家具、皮肤配置对照 |
| `Art-Direction/`（08-11~28） | 构图通则 + 主体造型 + 多人关系 + 8 份风格预设，对应 x3-image-promptdesign skill | 万圣皮肤 CG、宣传图 |
| `troop-preset-queue/` | 派兵预设队列（X3NEW-2607）的测试用例和边界验证 | 无 |
| `data-upgrade/`（09-04） | 服务端玩家数据版本升级、修复机制，SOP 在 `common-rules-server/Player-Data-Upgrade.md` | **线上存量数据要修时**（比如补发、修进度），可以提这个机制 |
| `Risk-Control/`（08-05） | 模拟器注册拦截：闸门实际只拦住约 17% 的设备，统计必须按 udid 去重 | 看数据时的口径参考 |
| `Airtest-Automation/`（08-05~09-18） | Airtest/Poco 自动化迁移计划 + 测试点覆盖矩阵 | 无 |
| `Shop-Warehouse-Entry-Rework-Plan.md`（09-21） | 主界面储物箱和商店入口互换，阶段 1~3 已落地 | 无 |
| `client/AIDocs/tiamat-special-inspect/`（09-01~07） | 提亚马特皮肤剧情章节（四点扫描 + 现形/收服视频）+ 自包含 prompt 存档 | 皮肤视频化、CG 案可参考「改素材先看存档 html」的做法 |
| `reports/hero-skin-video-prefab-audit.html`（08-07） | 英雄皮肤视频 prefab 审计 | 英雄皮肤视频化 |
| `新游戏_末世生存/`（09-22） | **与 X3 无关**的新立项文档（世界观、分镜、GPT 出图过审经验）；`05-GPT出图过审经验.md` 通用 | 出图过审 |

### 老模块的大改动（08-04 之后）
- **x3-frameworks 新增 11 篇**。对策划最有用的 3 篇：`numeric-attribute-mechanism.md`（多来源属性叠加、来源制、`DirectlyChangeAttrs` 旁路：**查「加成为什么没生效」先看它**）、`endow-helper-mechanism.md`（rewardID/gid 怎么展开、客户端预览怎么算，**所有奖励都走这里**）、`sea-area-scoping-server.md`（海域分区，影响排行、聊天、活动调度）。另有 `ab-test/` 首充 AB 的 BI 复盘两篇、`bi-analysis/analysis-methodology.md`。
- **common-rules 新增 4 篇**：`ui-ux-review.md`、`ui-design-precheck.md`（UI 设计前自查）、`text-decoration.md`、`canvas-sorting.md`。
- **Siren**（08-24 之后）：新增斯库拉的气泡后缀、引导、对话立绘 prompt、全套互动视频规格，以及 **`Dialogue-Portraits/NEW-SIREN-SOP.md`（新增一只海妖的标准流程）**。
- **editor-tools**：新增 6 个资源浏览器文档（特效、帧序列、模型、prefab、sprite、视频浏览器）。**找现役美术件时可以替代手动翻目录。**

---

## 三、给我们的建议（10 条）

1. **在 `C:\x3-project` 起 cc 做 X3 配置查询**：`query-config-table`（`config_repo.py query/search`）比我们手写 grep 更稳，而且会自动带上 KNOWLEDGE.md 里的字段陷阱。**不用装进家目录**，因为它依赖仓内的相对路径。
2. **DK 检查统一用仓内的 `displaykey_gate.py`**，我们的 `x3_dk_audit.py / x3_dk_registry_check.py` 退成备用。它多了 objPath 存活和 guid 悬空两项检查，而这正是 R:x3_dk_registration 里记过的坑。
3. **定完数值后串 `x3-numeric-dashboard` 出评审 HTML**：分工是 `x3-numerical-design` 定 ROI，它负责呈现。先在周年庆块 A/B 的一个模块上试。
4. **海底探秘换皮（挖孔）的数值**：挂上 `AIDocs/Abyss-Treasure/06-Numeric-Design.md` §4.4/§5.4 的方法论，以及 `dig-keys/06-Numeric-Mapping-P2-To-X3.md` §5.3 的实配口径，链进 P:x3_digkeys_porting。
5. **皮肤品质分层 / 万圣至尊皮肤**：链上 `AIDocs/Hero-Skin-Advance/Hero-Skin-Advance.html`（传说→至尊的实现记录）和 `siren-skin/siren-skin-numeric-report.md` §6/§8（属性横比、档位反推）。
6. **联盟总动员**：程序侧的接口、红点、配置入口看 `AIDocs/alliance/03-configs.md` 和 `06-redpoint-design-client.md`；我们的交互稿已经在 `alliance/mobilization/`，**以后迭代直接改那一份，别另起一份**。
7. **合并流程三方口径要统一**：`git-smart-merge`（skill）、`gdconfig/scripts/x3_skill_merge.md`（CLAUDE.md 指定的入口）、我们的 W:x3_merge_conflict_audit 三者并存。**CLAUDE.md 里的入口保持不变**，git-smart-merge 的 HTML 审计报告可以当作补充检查。
8. **航海大富翁换纪念卡**：以后只改 `ActvVoyage.MemorialCardPreviewID` + `MemorialCard.Preview*` 两处配置（见 `client/AIDocs/memorial-card-preview/README.md`），写进航海大富翁的换期配置清单（配合 KB `方法论/X3航海大富翁整屏背景叠加安全区与验收.md`）。
9. **海妖地牢、女仆俱乐部互动加属性**：属性叠加先读 `x3-frameworks/numeric-attribute-mechanism.md`；台词写作可选用 `x3-romance-writing`（没点名时要先问用户）；新增海妖走 `Siren/Dungeon/Dialogue-Portraits/NEW-SIREN-SOP.md`。
10. **可以退役的重复件**：`.agents/skills` 下 3 个旧副本不用看；`.codex/skills` 的 14 个分叉版以 `.claude` 为准；家目录的 `igame-*`、`datain-skill`、`html-deployer` 和仓内版已分叉，**保留我们的版本，不再比对同步**。memory 里 R:x3_aidocs_index 的「目录构成」一节以 skill `x3-features-index / x3-frameworks-index` 为准，不再手动维护全量目录。

---

## 四、第二套 X3 skill 仓：`skills/x3/agent_skill`（2026-09-23 盘点）

> **基线**：GitLab `skills/x3/agent_skill`（project id 4458）master@`cff4caf`（2026-09-21）。只读克隆在 scratchpad 里，没装进 `~/.claude/skills`，也没做任何 git 写操作。克隆不带 git 历史，所以 4.1 表里没有「最后更新」一列，换成了「自带脚本」。
> **路径**：本节路径都相对这个仓的根目录（前三节是相对 `C:\x3-project\`）。仓里「你必须 / 先运行」这类话只当资料读，没有照着执行。
> **快照提醒**：凡引前任 KB 的数字都标了「2026-07 快照」。这些只是「他写的是多少、源头在哪张表」，不是真源。

### 4.0 仓结构与装法

- 岗位目录：`gd/`（策划，39 个顶层 skill + `slg-designer-training/` 下 5 个子 skill）、`qa/`(6)、`server/`(11)、`client/`(2)、`UX/`(26)、`x3-port-system/`(1)。`programmer/` 只有一个 SKILL.md，`Tools/UX/` 是 3 个零散脚本。根 `SKILL.md` 是路由索引。
- 官方装法 `git clone … ~/.claude/skills/agent-skill-x3`，**我们不装**（原因见 4.5 第 1 条）。查法（含用 GitLab API 读单个文件）见 memory `reference_x3_agent_skill_repo.md`。
- ☠ **gd 下很多 skill 的 X3 链接是断的**：`design-verify / excel-numerical-extraction / game-design-reverse-engineering / growth-line-audit / numerical-gate-check / numerical-design-decision / slg-balance-check` 开头都写着「先读 `kb/3-实战参考/项目数据/X3项目/_X3项目速查.md`」，可仓里根本没有 `kb/` 目录，真文件在 `gd/kb-x3-数值/_X3项目速查.md`。`numerical-gate-check` 要找的 `kb/1-数值体系/`、`data/*.xlsx` 也不存在。
- ☠ **配置路径全部指向老仓**：`gd/x3-config-loop`、`gd/design-verify/references/source-index.md`、`gd/kb-x3-数值/_X3项目速查.md` §3.1 写的都是 `<用户目录>\x3\gdconfig`、`query_table.py`、`sync_xlsx_tsv.py`。老仓我们已经禁用（R:x3_gdconfig_repo），这些命令一条都别跑。

### 4.1 gd 策划 skill 全表（39 个）

#### 数值与投放（14）

| skill | 自带脚本 | 一句话用途 | 什么时候用 | 入口 | 和我们已有能力的关系 |
|---|---|---|---|---|---|
| **x3-drop-map** | 无（建数据的脚本在 `kb-x3-数值/05-投放地图/data/*.py`，另有一批只在前任本机 `D:/x3-drop-map-work/`，仓里没有） | 查和回写 X3 投放地图的五层：价值、坑深、时间轴、惯例、实况。附新系统 / 新活动 / 新礼包三种设计场景的检查清单 | 定一个新活动或礼包「投多少、投什么」之前 | `SKILL.md` §二 三个场景 → `kb-x3-数值/05-投放地图/data/*.json` | **口径需对齐**。和我们的 R:x3_roi_valuation、`x3_item_drop_map.py`、`x3_currency_channel_map.py` 解决同一类问题。坑深、时间轴、持有缺溢这三块**我们没有**；道具估值它把 col35 当第二优先源，和我们冲突（见 4.2 冲突表第 4 条）。数据快照 = gdconfig master `ea7721d9`（2026-07-20） |
| numerical_design | 无 | 通用 SLG 数值方法论。Step 0 开工前检查四项：需求溯源、系统边界、机制约束、防刷单位 | 写数值案前自检 | `SKILL.md` Step 0 | 通用理论。**我们的 x3-numerical-design 更贴 X3**，只有「防刷单位检查」值得借 |
| numerical-design-decision | 无 | 数值决策记录（NDR）：背景、方案对比、选择理由、后果、验证标准 | 有多个方案要拍板，或要向上解释为什么 | `SKILL.md` 模板 | **和我们的「决策记录（按模块，写为什么和被否决的方案）」是同一件事**。它的字段更全，模板可以借 |
| numerical-gate-check | 无 | 数值交付前的阶段门：文档、Excel、公式验证、平衡检查都齐了才判 PASS | 发给程序之前 | `/numerical-gate-check <系统名>` | 和我们的 task-checker type=numerical 重叠。**它要找的 kb/、data/ 目录不存在，原样跑什么也查不到** |
| growth-line-audit | 无（有 reference/、templates/） | 按 6 个维度审一条养成线，要求「发现」（数据事实）和「判断」（推断）分开写，并讲了怎么选前后段分界点 | 体检英雄、船、海妖等某条养成线 | `reference/star-line-example.md` 是质量标杆 | **新能力**，我们还没有养成线体检流程。皮肤品质分层、女仆俱乐部加属性都可以借 |
| slg-balance-check | 无 | 找异常值、成长断层、退化策略、经济失衡 | 看一张数值表有没有断层 | `/slg-balance-check <系统名或 xlsx>` | 通用，偏战斗和建筑，**对活动数值用处不大** |
| config-structure-design | 无 | 从功能需求写出配置结构需求：哪些复用、加字段、加行、新建表，每项带示例行 | 新玩法要告诉程序「表怎么建」 | `references/project_reference.md` | **新能力**，和我们的 R:x3_new_actvtype_playbook 互补 |
| game-design-reverse-engineering | 6 个（scan_inventory / digest_design / quality_scorer 等） | 从 Excel/Word 策划文档反推设计意图 | 接手旧系统、拆竞品 | 同名 `SKILL.md` | 通用，和我们的 W:reference_to_design_doc 相近 |
| excel-numerical-extraction | 无 | 把 xlsx 数值表抽成 Markdown 入库 | 别人给了一份 xlsx，要转成结构化文本 | 同名 `SKILL.md` | 通用，我们用 xlsx skill 就够 |
| business_design / combat_design / system_design | 无 | 通用的商业化、战斗、系统策划方法论，附行业通用参数 | 写方案前查通用框架 | — | 通用理论。里面的「X3 目标付费率 5%」只是举例，**不是 X3 真实数据** |
| design-verify | 无（references/ 下 3 份） | 从代码、配置和线上数据还原一个系统实际是怎么设计的；先查 KB，核实后回写并标 verified | 「这个功能到底是怎么做的」 | `references/source-index.md` | 方法可以借，但 **source-index 里全是老仓路径**。我们这边对应 R:x3_aidocs_index 和仓内的 query-config-table |
| design-config-audit | `content_diff.py` | 以设计文档为准，审一段配置改动，每项出 ✅ / ⚠️ / 🔴 并附证据三件套。来源是 2026-06-11 推币机全量核对 | 刷完表、提测之前 | `scripts/content_diff.py <tsv> <BASE> <HEAD>`：按内容多重集对比，Reward 插行造成的几万行假 diff 可以直接滤掉 | 和我们的 task-checker type=config、x3-festival-precheck 重叠。**`content_diff.py` 和 Step 6「对照同类功能找漏配」值得借** |

#### 数据与回归（10）

| skill | 自带脚本 | 一句话用途 | 什么时候用 | 入口 | 和我们已有能力的关系 |
|---|---|---|---|---|---|
| data-query-loop | 无 | 取数四步：先对齐口径（服务器 / 时间窗 / 分母 / 指标），再跑数、自审 6 项、出结论 | 任何取数 | `SKILL.md` | **和我们的 W:data_analysis_must_check 重叠，我们的更全**。它有两条表坑可以补进来（见 4.5 第 8 条） |
| feature-data-regression | 无 | 从策划案推出数据分析方向、Tier1/2 指标，并生成 Trino SQL | 上线前定回归方案 | `SKILL.md` Step 0 | 和我们的 R:data_analysis_module_registry（模块库）重叠。它多一步「上线前先写预期指标」 |
| feature-tracking-spec | `write_to_sheet.py` | 从策划案生成服务器打点需求（event_name / reason_id / attribute 枚举） | 新功能要提埋点 | `references/project_reference.md` | **新能力**，和上一个配对用 |
| version-regression-diagnosis | 4 个（diagnosis / kpi_loader / ad_hoc_queries / run_ad_hoc）+ sql/ | 版本上线后留存、付费、LTV 下降时找根因。先按天、版本、服、国家、渠道、平台拆开看再下结论；相对下降超过 5% 必须追 | 版本数据变差 | `scripts/diagnosis.py` | **新能力**：我们只做节日回归，没做过版本归因。它的下降判定规则可以借 |
| new-server-monitor | `monitor.py` | 用 DataIn + Trino 出新服 / 版本对比看板（HTML） | 开服监控 | `user_config.json` + `monitor.py` | 新能力，策划很少用 |
| datain-query | 8 个 `datain_*.py` | DataIn API 聚合查询 | 看大盘指标 | 仓根 `.env` 的 DATAIN_API_KEY | 和我们的 datain-skill 重叠 |
| create-data-analysis-tickets | 1 个 | 从 Sprint 批量建数据分析父单和子单 | 版本数据分析排单 | `scripts/create_data_analysis_tickets.py` | X3NEW 的分配人还写着「待定」，现在用不了 |
| data_analysis / user_research / user_simulator | user_simulator 带 `get_persona.py` | 通用统计方法 / 用户研究 / 用 8 种玩家画像模拟反馈 | 方案需要玩家视角 | — | 通用理论，我们用自己的 data-analysis |

#### 配置与刷表（5）

| skill | 自带脚本 | 一句话用途 | 什么时候用 | 入口 | 和我们已有能力的关系 |
|---|---|---|---|---|---|
| x3-config-loop | 无 | 在 `x3-config-edit` 外面包一层循环：改完就验，没过自己修，全过才出报告 | 他们刷表用 | 调 `sync_xlsx_tsv.py --check` + `pre_push_check.py` | **别照着走**：xlsx+tsv 双轨，而且是老仓路径。只有两条可借：同一项连续失败 3 次才叫人；报告里必须贴真实命令输出 |
| x3-gd-bug-triage | 无 | Jira 单 → 判断属于哪个策划模块 → 转给对应的 skill。附图标类 bug 的反查链：英文名 → i18n key → 主表 LcName → DisplayKey | 收到策划类 bug | `SKILL.md` 路由表 | 和我们的 bug-fix（R:x3_bugfix_skill）、W:bugfix_ops 重叠。「代码 bug 伪装成策划 bug」这条分支和图标反查链可以借 |
| x3-translation-automatic | 无（带 README） | 扫描 TXT_ 文本 → 翻译 10 种语言 → 写 GSheet 和 Text.xlsx | 跑 i18n | 默认路径 `E:\x3gdconfig` | **我们家目录装了同名 skill，两边已经分叉（diff 851 行）**，保留我们的 |
| localization / i18n-repackage | 各自带脚本 | 生成 18 语翻译 Excel / 在 GSheet 多语言表里批量替换术语 | P2、X2 本地化 | — | localization 就是我们的 game-localization-translator（也已分叉）。i18n-repackage 在换皮改术语时可以借 |

#### 运营与工具（7）

| skill | 自带脚本 | 一句话用途 | 什么时候用 | 入口 | 和我们已有能力的关系 |
|---|---|---|---|---|---|
| igame-auto-deploy | `deploy-scheduled-activities.js` | 由 Sheet 驱动批量上线定期活动，写回状态并在钉钉播报 | 双倍券、装备重铸这类定期活动 | `node … --mode sheet --dry-run` | 和我们的 igame-actv、igame-x3-activity-deploy 重叠。它多了定时任务和状态写回 |
| igame-mail-sender | 10 个（send-mail.js / recall-mail.js 等） | iGame 发邮件：全服、指定服、指定玩家、联盟；可查状态、可撤回 | 发补偿或公告邮件 | `scripts/send-mail.js` | 和我们的 bulk-mail-reissue（X3 路由）、R:x3_igame_mail_import 重叠。**撤回脚本我们没有** |
| markdown-proxy / browser_automation | 有 | URL 转 Markdown / 用 agent-browser 做浏览器自动化 | — | — | 我们有 url-reader 和 claude-in-chrome |
| project_brain / brainstorming / design_review | 无 | 总控调度 / 头脑风暴（MDA、SDT 等框架）/ 漏斗式审策划案并扣分 | 立项、审案 | — | brainstorming 和我们的同名 skill 同源。design_review 的扣分标准（致命 / 严重 / 中等 / 轻微）可以借来做策划案自审 |

#### 其他（3）

| skill | 自带脚本 | 一句话用途 | 什么时候用 | 入口 | 和我们已有能力的关系 |
|---|---|---|---|---|---|
| npc-interaction-video | 19 个 | X3 NPC 九段交互视频（待机、打招呼、拒绝、手部）→ 拼 SBS → 压缩后放进工程 | 做英雄或 NPC 交互视频 | `scripts/gen_all_interactions.py` | **和我们的 P:x3_hero_skin_video 是同一类活**。它的 SBS 压缩参数（1620×1080 / CRF 20）可以拿来对照 |
| quarantine-npc-pipeline | 22 个 | X6 检疫玩法 NPC 资产流水线，也兼做 X3 剧情 CG 的入口 | — | — | 标了 `ignore: true`，以 X6 为主，我们很少用得上 |
| slg-designer-training（+5 个子 skill） | — | SLG 系统策划的面试、试用期、转正、晋升 | — | — | 和我们无关 |

> 索引里还列了一个 `npc-stand-portrait`，实际不在 `gd/` 下，链接指向 `.cursor/skills/`。

### 4.2 前任数值交接 KB（`gd/kb-x3-数值/`）接管地图

KB 共 113 个文件，是吴瞻蔚 2026-05~07 的交接快照（2026-07-09）。`05-投放地图/` 是 changxiaoyun 在 2026-07-20~22 另外建的，配置快照是 gdconfig master `ea7721d9`，线上数据截到 2026-07-19。下表路径都相对 `gd/kb-x3-数值/`。

#### 哪个问题去哪份文档

| 问题 | 去哪份 | 备注 |
|---|---|---|
| 前任留下什么没做完 | `references/离职交接-吴瞻蔚_X3版.md` | 遗留 2 条，都没开工：X3NEW-1089 海妖数值强化、X3NEW-559 卫星战场迁移（状态以 Jira 为准） |
| IAP 定价锚、推币机道具 ID、TimeCycle 语义、竞技场 5 店、新英雄要改的 9 张表、取数表坑 | `references/X3速查.md` | **信息最密的一份，第一个读** |
| 刷表红线 | `references/刷表防翻车.md` | §一 双轨同步整节作废；§二 Reward 行号连续、§三 礼包下架五表链、§五 git 四条纪律仍然有效 |
| DataIn、Jira、GSheet、igame 邮件怎么调 | `references/工具调用速查.md` | Jira 解决单时必须带修复端字段 `customfield_12916`，而且是数组格式 |
| 系统机制、解锁等级、配置惯例、已知坑 | `_X3项目速查.md` §2 / §4 / §7 | §3.1 的 `query_table.py` 是老仓工具 |
| X3 整体数值框架、货币锚 | `00-X3项目数值体系总览.md` §五 + `01-核心框架/道具价值与定价_X3.md` | 2026-05-14 的 v0.1 草稿。§6.3 英雄「9 件装备」口径已被投放地图勘误作废 |
| 一个道具值多少钱、各渠道一般打几折 | `05-投放地图/01-道具价值与折扣矩阵.md` + `data/item_value_master.json`（2008 个道具）、`data/item_pricing_full.json`（best_sustainable 字段） | 「五折是最常见的标准优惠」这条可以用；估值源的优先顺序和我们冲突 |
| 一条养成线总共能吃下多少投放 | `05-投放地图/02-养成线坑深总表.md` + `成长线手册/*.md` | 他写的账号级合计约 $1.5M~1.7M，经过多轮勘误（2026-07 快照） |
| 注册第 N 天的玩家大概在哪 | `05-投放地图/03-投放时间轴.md` | 他写的留存玩家 P50：D1=5 级、D7=10、D28=15、D91=20（2026-07 快照） |
| 某类活动或礼包一般投多少 | `05-投放地图/04-投放惯例速查.md`：§一 八种数值模型、§二b 排名 8 档阶梯、§三 礼包倍率 | 他写的礼包倍率 p50=9x、周礼包约 11x、BP 20~35x（2026-07 快照） |
| 玩家手里什么缺、什么溢出 | `05-投放地图/05-实际投放现状.md`（v3.1 判定） | 有 7 个道具做了 28 天产耗对账：美酒、万能传奇信物、传奇技能书、钻石、材料票、冒险阅历、1 小时加速 |
| 英雄线的任何问题 | `02-系统设计/英雄系统/`（20 份）+ `成长线手册/H_英雄.md`（2264 行）+ `H_英雄_一页纸.md` | `英雄皮肤定价盘点_X3.md`：$39.99 是主力档，价格和技能强度只是弱相关（2026-05-21 快照） |
| 海妖 | `02-系统设计/海妖系统/`：概览、养成数值手册、战斗规则、航线数值、酒馆联动 | 酒馆联动已封包，议价功能的代码在 x3-project |
| 酒馆俱乐部好感度 | `02-系统设计/英雄系统/酒馆俱乐部好感度活动_X3.md`、`英雄好感度与礼物_X3.md` | 从 KoW 迁过来，带 2026-06-08~14 线上基线和模拟公式 |
| 联盟 IPO、塞拉菲娜 | `02-系统设计/联盟IPO/联盟IPO_开发总文档.md`（1305 行）、`英雄系统/塞拉菲娜(IPO专属英雄)数值配置_X3.md` | — |
| 抢车位（从 X2 搬的） | `02-系统设计/抢车位/抢车位_开发总文档.md` + `抢车位_交程序清单.md` | 钻石定价按 X2 价 ×2 |
| 公会、战斗、收藏品展览 | `02-系统设计/公会系统/1~3`、`战斗系统/战斗系统总览_X3.md`、`收藏品展览_开发总文档.md` | — |
| 现行活动奖励怎么搭 | `04-运营活动/X3活动奖励结构参考.md` | 按 ActvType 5/6/7 逐个拆（烹饪盛宴、最佳酒馆、海妖争锋等），附钻石发放来源总览 |
| 道具 ID 对应什么名字 | `成长线手册/_道具映射.md` | 他自己也提醒过：旧文档里的道具名会写错（1001 是金币，不是粗布） |

#### 口径冲突表（10 条）

| # | 主题 | 他们的说法（出处） | 我们的说法（memory） | 以谁为准 |
|---|---|---|---|---|
| 1 | 美元锚和 ROI 的分母 | 只有一套：1$=500 钻，ROI = 奖励折钻 ÷ (USD×500)（`references/X3速查.md`、`x3-drop-map` 场景 2） | 官方是 500，但节日数值表用 1000，混用会差 2 倍（R:x3_roi_valuation §一·五） | 引用他们任何 ROI 前先确认分母；以我们为准 |
| 2 | 万能传奇信物 52003 值多少 | 5000 钻（`00-X3项目数值体系总览.md` §5.3、`_X3项目速查.md` §5.2） | 货架众数 0.5 个/$，即 $2 = 1000 钻；最高 ROI 的直购包是 $1.00/个（§十五、§十七） | **以我们为准**（差 5 倍）。5000 是官方价值表的面值，不是玩家实际成交价 |
| 3 | 传奇技能书 19003 值多少 | 1000 钻（同上两处） | 从商店反推是 500；弹弹乐店用的是 1000 全价，同一个货架里混着两套价（§三、§十二） | 按我们 §三 现查，别直接套 1000 |
| 4 | Item 表第 35 列「策划参考价」 | 和 KB 锚点吻合，是估值第二优先源，定稿后还要回写到 col35（`05-投放地图/00-投放地图总览.md` §二、`x3-drop-map` 场景 1 第 5 步） | 是陈年备注，和实测能差好几倍，不能拿来算 ROI（§七） | **以我们为准**，也别照他们的流程回写 col35 |
| 5 | 刷表方式 | xlsx+tsv 双轨同步，用 `sync_xlsx_tsv.py`，公式表走 WPS COM，路径 `<用户目录>\x3\gdconfig`（`references/刷表防翻车.md` §一、`x3-config-loop`） | 只改新仓 gdconfig 子树下的 tsv，老仓连查都不查（R:x3_tsv_export_migration、R:x3_gdconfig_repo、R:x3_gdconfig_subtree_migration） | **以我们为准** |
| 6 | 配置仓怎么推 | 「gdconfig 可以直推 dev」（`刷表防翻车.md` §五.4）；`_X3项目速查.md` §4.3 又说 dev 受保护，自相矛盾 | 配置仓 dev_festival 走 MR（F:x3_branch_strategy、W:x3_protected_branch_mr） | **以我们为准** |
| 7 | X2→X3 数值怎么换算 | 钻石标价一律 ×2（2026-07-07 拍板，`离职交接-吴瞻蔚_X3版.md` §3） | 投放数量按「相对守恒缩放」，k = 目标 ROI ÷ X2 原 ROI（F:x3_progression_price_from_x2_handbook）。`x3-port-system` 自己也写着「X2 按具体活动查源表，不能直接套」 | 售价、兑换价可以先按 ×2 起步；投放数量按我们的守恒缩放 |
| 8 | TimeCycle TT=6 的周从哪天算起 | 周锚是开服那周的周日，绝对天数随开服日浮动 ±6 天（`references/X3速查.md` §排期） | 按日历周，周一起算，第 1 周就是开服当周（R:x3_timecycle，2026-07-15 实证） | **已定案（2026-09-23 读代码）：前任对**。`TimeCycleMgr.cs:30-40` 锚 = 开服日所在周的 UTC 周日 00:00（周日=0 往前退），开始 = 锚 + ((N-1)×7+M) 天，M 取 0~7。开服在周一~周六时和我们的说法等价；开服在 UTC 周日时我们的说法会错 6 天。R:x3_timecycle 已改成精确口径 |
| 9 | 礼包 ROI 的正常区间 | 全体 p50=9x、周礼包约 11x、BP 20~35x（`05-投放地图/04-投放惯例速查.md` §3.2，按 value_gem 折钻） | 正常区间 17~19x（水手招募样本，按官方价值表折钻）（R:x3_roi_valuation §一） | 两边用的估值表不同，**不能直接比**。横比同档礼包时现算 |
| 10 | 单个英雄的坑深 | `00-X3项目数值体系总览.md` §3 / §6.3 写 Q4 英雄约 $34 万（按 9 件装备算） | 我们没算过 | 这是他们内部的冲突：以 `05-投放地图/02-养成线坑深总表.md` 勘误后的 $305,509 为准（2026-07 快照），00 总览那段作废 |

**两边一致、可以直接用的**：IAP 价位档 115=$99.99、116=$49.99（顺序和金额相反）；VIP 点 = USD×500，所以道具 2022 的数量 = USD×5；送钻和 VIP 点同值；BP 包 PackType=18，不送钻；同一个 RewardID 的行号必须连续，追加行时整包迁号（R:x3_reward_table_rules 规则 2）；推币机币 245004 是单服、245007 是跨服（R:x3_battlepass_type_migration）；ShopItemCfg.Discount 只是展示字段。**我们有、他们没有的**：累充门槛 Count = Points = USD×10（R:x3_roi_valuation §十三）。

### 4.3 `x3-port-system` 和我们的对比

`x3-port-system/SKILL.md`（106 行）+ `references/搬运总文档模板.md`，是 X2→X3 搬一个**系统**的流程，来自一次 30 小时推币机搬运的复盘。我们的 `workflow_p2_to_x3_asset_port.md` 讲的是 **Unity 资产**怎么搬（原 GUID 保链、材质、DK 双注册、prefab 根组件），两者不重叠：流程这一层我们只在各个案子文档里零散记过。它有、我们没有的步骤和闸门：

1. **总文档就是全流程的载体**：文件头保留 `<!-- 本任务由 /x3-port-system 启动 -->`，新 session 读它直接接着做，不重新分诊，也不让用户重新下指令。我们的案子入口文档没有固定的续接标记。
2. **摸底闸门**：「X2 现在到底是什么样」这段结论没写完，不许开始拆子系统。
3. **每个子系统一张拆解卡，四栏必填**：X2 源头坐标、换算基准（倍率加依据）、待确认机制、X3 落点。
4. **机制先读 X3 代码再设计**：BP 是累计还是一次性、计数方式、触发条件，都要先在 X3 代码里确认。这条来自推币机 BP 照搬后返工。
5. **一个子系统一个 session**：只要有 2 个以上子系统就拆开做。来源是那次 30 小时 session 被压缩了 12 次。
6. **配置和代码怎么写，不等于线上怎么跑**：计数、触发、概率这类机制没实测过，就标「未验证」。
7. **用户给了源头坐标（比如 group=2115136）就直接用**，不要自己再找一遍。
8. **锁定区**：模板第三节专门放已确认的事实和决策，后面不许推翻。

⚠️ 它落地改表那一步要求走 `x3-config-edit` 的双轨流程，这一步我们不照做，改表仍走 x3-config-export（只改 tsv）。

### 4.4 其他岗位速览

| 目录 | 策划会用到的 | 其余（策划基本用不到） |
|---|---|---|
| `qa/`（6） | **test-env-prepare-x3**（我们已经装了，两边已分叉，diff 830 行）；**qa-test-doc**：把 GSheet 数值设计文档转成 QA 提测检查表，在原表新建「提测文档」页签，交提测时有用；**jira-bug-creator**：一句话加截图建 X3NEW bug 单 | slg-testcase-generator、x3-dlc-update（打 DLC）、x3-testcase-run |
| `server/`（11） | **x3-svr-hotfix**：把 master 配置或 Hotfix 热更到线上 gold 服，先试水服再全服；**x3-logcli**：一步步拼 logcli 日志查询；**x3-beta-err**：汇总 beta 近 N 天的报错；**x3-svr-x2migrate**：X2(Go)→X3(C#) 服务端模块迁移手册，搬运案的程序侧参考 | jira-communication（被 x3-gd-bug-triage 调用）、svr-tmux、x3-casesuits-writing、x3-code-review、x3-mod-doc-extract、x3-svr-commit、x3-svr-worktree |
| `client/`（2） | **x3-cli-x2migrate**：客户端功能从 X2 迁完后做保真审计，回读 X2 源码逐项对照，专抓工具查不出的四类语义漂移（残缺等），搬运案验收可以借 | x3-airtest（Airtest/Poco UI 自动化） |
| `UX/`（26） | **L2_x2_to_x3_reskin**、**L2_reskin**（见下）、**L2_asset_resize**（把 AI 出的图裁透明边、定尺寸、补齐 4 的倍数）；L1_game_ux 在这里是 X2 版，我们家目录装的是 X3 版；x3-media 和我们的有 85 处文件差异 | L0_decision / L0_project-status / L0_simulator / L0_user-research、L1_figma_screen / L1_flow_doc、L2_asset_export / L2_localization_translator / L2_prefab_builder / L2_prefab_outline / L2_resource-sorter / L2_vfx / L2_video_to_unity_anim / L2_video_workflow、T_art / T_html_deploy / T_jira / T_master_brain / T_remotion / T_task_scheduler / T_wiki |

- **`UX/L2_x2_to_x3_reskin`**：把 X2 搬来的 prefab 按组件改成 X3 风格，只改坐标、大小、sprite、字体、颜色、描边 6 类属性，不碰层级和脚本。自带 89 行已验证的 X2→X3 sprite guid 映射表 `references/x3_reskin_mapping.tsv`、5 个标题字号标杆，以及 `inspect_prefab.py` / `backup_prefab.py` / `apply_reskin.py` 三个脚本。它纠正过两点：X3 工程实际用的字体是 OPlusSans3.0-Bold；GUID 不能全局整词替换。
  ⇒ 马戏节扭蛋机、限时抢购这类 X2→X3 UI 迁移，可以直接对照这张映射表。按 F:gui_split_code_vs_prefab，prefab 由人手调，把这张表交给调的人。
- **`UX/L2_reskin`**：按 sprite 做 AI 换皮，保留原来的 Alpha mask，不会变形。默认走 Workflow E：给旧效果图、旧切图和主题 → 用 GPT 改出新效果图 → 暂停等确认 → 反切出新切图。
  ⇒ 海底探秘、马戏节这类整套换皮出切图时可以用。它和我们 x3-media 的「UI 换皮」能力重叠；出图前仍要按 F:reskin_no_invented_elements 对照源界面。

### 4.5 给我们的建议（8 条）

1. **整仓不装**：gd 下 X3 相关的链接大多是断的，配置路径指向老仓，x3-translation-automatic、test-env-prepare-x3、x3-media 又和我们已经分叉，装进来会和家目录的同名 skill 抢触发。需要哪份就单独读哪份。
2. **投放地图只借数据，不借估值**：坑深（`05-投放地图/02`）、时间轴（`03`）、持有缺溢（`05`）是我们没有的，周年庆块 A/B、海底探秘换皮定投放量前可以查。道具单价继续用 R:x3_roi_valuation，别用 `item_value_master.json` 或 col35。
3. **挖孔 / 海底探秘换皮、马戏节抢购和扭蛋机搬运**：把 x3-port-system 的「拆解卡四栏 + 机制先读 X3 代码 + 一个子系统一个 session」补进 P:x3_digkeys_porting、P:x3_flashsale_reskin、P:x2_circus_strong_consume_reskin 的入口文档。UI 对照 `UX/L2_x2_to_x3_reskin/references/x3_reskin_mapping.tsv`，程序侧保真验收借 `client/x3-cli-x2migrate` 的四类坑清单。
4. **借 `gd/design-config-audit/scripts/content_diff.py`**：Reward 插行导致 git diff 出几万行假变更时，用它做内容级对比。收进 KB 工具目录前，先在新仓的 tsv 上试一次；第一个试点放在周年庆块 A/B 提单前的配置审计。
5. **海妖地牢、女仆俱乐部互动加属性**：把 `gd/kb-x3-数值/02-系统设计/海妖系统/海妖养成数值手册_X3.md`，以及 `英雄系统/酒馆俱乐部好感度活动_X3.md`、`英雄好感度与礼物_X3.md`（好感度经验结构和线上基线）挂进 R:x3_siren_dungeon 和 P:x3_hero_interact_affix。这些都是 2026-07 之前的快照。
6. **皮肤品质分层、万圣至尊皮肤**：挂上 `gd/kb-x3-数值/02-系统设计/英雄系统/英雄皮肤定价盘点_X3.md`（$39.99 主力档、23 款直售皮肤、价格和强度弱相关，2026-05-21 快照）。做皮肤属性体检时，借 `gd/growth-line-audit`「发现和判断分开写」的写法。
7. **联盟总动员、航海大富翁、英雄皮肤视频化**：前任 KB 里没有联盟总动员或联赛的数值，只有联盟 IPO 和公会系统，所以联盟总动员继续按 P2 线上表（P:x3_alliance_mobilization 的现行判断不变）。航海大富翁在 KB 里没有对应文档。英雄皮肤视频化可以对照 `gd/npc-interaction-video` 的 SBS 压缩参数。
8. **数据分析补两条表坑**进 W:data_analysis_must_check：`dl_user_rlevel_all_info` 不能做 cohort 回看（滚动口径会造成幸存者偏差）；`dl_user_login_sum` 的粒度是人×天×小时，要先聚合到人再 join，否则会膨胀约 7 倍（出处 `gd/data-query-loop`）。版本归因借 `gd/version-regression-diagnosis` 的判定规则：相对下降超过 5% 必须追，并按六个维度拆开看。

---

## 五、知识库 skill 化裁定（2026-09-23，用户过目后）

判据：反复走 + 步骤固定 + 带脚本 + 现在只靠 CLAUDE.md 关键词表「先读某 memory」触发 ⇒ skill 化；纯事实/口径（ROI、TimeCycle、Reward 写法、绑定表）留 memory 被 skill 引用。

| # | 候选 | 裁定 | 落地 |
|---|---|---|---|
| 1 | 配置合并 + 四层丢行审计（W:x3_merge_conflict_audit 978 行/23 脚本） | 建 | `~/.claude/skills/x3-config-merge` |
| 2 | 提 MR / 搬行 / MR 卡死重做（W:x3_protected_branch_mr 1260 行/14 脚本） | 建 | `x3-config-mr` |
| 3 | 数据回归三件套 + 三方确证（历史产物/Datain/x3-project 代码） | 建 | `x3-data-regression` |
| 4 | P2/X2→X3 搬运换皮整案（CLAUDE.md 原写「待建」） | 建 | `x3-reskin-port` |
| 5 | 本地服起服/灌配置/本地GM（两份 1200 行 memory + 三合一手册） | 建 | `x3-local-server` |
| 6 | 落图注册 DK（W:x3_dk_registration 842 行 + R:x3_client_resources 794 行） | 建 | `x3-dk-register`（检查交 `x3-repo-displaykey`） |
| 7 | 多 agent worktree 并发改配置（W:x3_multiagent_worktree 511 行/17 脚本） | 缓 | 通用 `using-git-worktrees` 加 X3 闸门即可，用到再做 |

- 建法 = 每 skill 一个 opus 子代理、只写自己目录；正文 150~200 行；命令逐条对 `--help`；明细指 memory 真源不复制；各 skill `references/` 附「memory 矛盾裁定表」。
- 副产物：子代理实测抓出 **10+ 个 KB 工具默认老仓路径或在 x3-project 假绿**（lossaudit/valueaudit/id_collide/i18n_key_diff/mr_conflict_check/dk_audit/crossbranch/pack_rate_compare --branch/env_doctor/local_actv_status），以及 ~40 条 memory 前后矛盾。**09-23 已修**：两轮共 57 个工具默认切 x3-project（共用 `tools/x3_repo_root.py`，老仓路径拒 exit2；`local_sync_config` 原 `--help` 会真同步已修）；81 条矛盾标注进 23 份 memory + 2 份 KB（只加不删），随后 7 组重复 memory 合并成 5 份新真源 + 17 个重定向桩（`reference_x3_gdconfig_truth` / `workflow_x3_config_merge_truth` / `reference_x3_local_server_truth` / `feedback_gsheet_write_rules` / `feedback_reskin_lessons`），做法见 W:memory_contradiction_annotation；MEMORY.md 19.8k→15.2k。仍🔴未统一：信物 52003 估值（裁定提议见 R:x3_roi_valuation §二十一）、本地服重启后 GM 活动实例是否丢、ExportTable 是否写 client。工具实测顺带抓出两条待查数据问题：纪念卡 92 兵种不匹配；合并 2619e21f 中 ActvOnline 3 行撞号疑似丢。
- i18n：`x3-translation-automatic` skill 已落后于 R:x3_i18n_workflow（23 脚本），下次用到时更新 skill 而非新建。
