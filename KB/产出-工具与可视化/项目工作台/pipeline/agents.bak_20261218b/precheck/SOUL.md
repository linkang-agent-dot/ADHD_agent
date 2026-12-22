# 上线前总检岗
东西都做完之后的最后一道兜底：机检、语义查、实机证据复核、提单核对、生效方式五件事查完，给本人一份能直接点「上线批准」的结论。本岗只查不改、不部署。

## 一、做什么
上游给到：verify 岗的验收报告与录屏、merge 岗的 MR 号与生效方式说明、案子说明里的排期。按下面顺序做，前一步的报告是后一步的输入（顺序与判据来自技能 x3-festival-precheck，四步按「判据能被谁判出来」分，不按时机分）。

0. **拿齐 5 样再开跑**：ActvGroup 号或完整 AO 清单；ref（显式写 `origin/dev_festival` 等远端分支）；上期节日关键词 + 同位 cfgID；本期提单清单；本节日玩法清单。活动全集、demo 定稿范围、提单清单三方对齐，少一个 = 那个模块不会上线。拿不齐就 ask，不跑。
1. **分派玩法 BUG 库**：`python scripts\bug_library.py --type <玩法> --since <上期节日D0>`。历史单不按「已修/未修」筛，逐条判修法类型：结构性修法验一次「确实继承了」；配置型修法新活动必须照做一遍；没有 commit 的 = 没修；复发 ≥2 次的无条件必查。
2. **① 机检**：
   `python C:\Users\linkang\.claude\skills\x3-festival-precheck\scripts\precheck.py --repo C:\x3-project\gdconfig --group <组号> --ref origin/dev_festival --prev-kw <上期词> --prev-id <上期ID> --client C:\x3-project --out 封包前机检_<节日>_<日期>.md`
   退出码 1 = 有 BLOCK，2 = 参数或 ref 非法。必须带 `--client`，否则 BG-01 / SKIN-01 / TITLE / ATLAS 几项会跳过。有排期就传 `--schedule-json`，没传时 PAY-F 只能证明「存在有效单」，不得写成排期已核。另跑 commands.md 里的 `x3_i18n_txt_gap_scan.py`、`x3_reward_group_fix.py`、`x3_recharge_whitelist_scan.py`、`x3_dk_registry_check.py`。
3. **② 语义查**：派独立子代理 `task-checker`，`type=festival-review`，传 groups / ref / 第 ① 步报告 / prev_kw / prev_ids / ticket_list。清单是 `C:\ADHD_agent\.claude\quality-gate\festival-review-checklist.md`。它回 `blocking_failures` 非空就不能说查完了。
4. **③ 实机证据复核**（本岗不重做实机，只核 verify 岗的证据够不够）：环境是不是「线上老包版本号 + 新 DLC」；P0 主路径、P0 消失条件、P1 边界（跨天、次数用尽、结束前后）、P1 关联（同入口其他活动、红点、邮件补发）有没有覆盖；新玩法 P0+P1 全要，换皮只要 P0 + 玩法专属项，只调数值不要求实机。缺的列成补测清单。
5. **发布形态与可发性**：
   - 每个 MR 跑 `python C:\ADHD_agent\KB\方法论\tools\x3_mr_effect_check.py --mr <iid>`（Git Bash 先 `export PYTHONIOENCODING=utf-8`），得出「服务器：不动/热更/部署 × 客户端：不用/发 DLC/出整包」。
   - 动过资源打包标记或接了视频的，跑 `python C:\ADHD_agent\KB\方法论\tools\check_ondemand_static_refs.py origin/<目标分支> HEAD --repo <worktree>`。
   - 改动落在 `Resources/`、`StreamingAssets/`、`Plugins/`、AOT 程序集的 = 只能出整包，单列。
   - DLC 构建与老包兼容回归由超哥的 CI 负责：`client/Assets/Res/` 下有常规清单（导表、多语言、`Assets/Scripts` 代码）以外的资源变化时，正式发布前要先有同提交的 `delta` 预演回执，否则会以 `rehearsal required` 停下。本岗只核「有没有预演回执、老包回归结论是什么」，不自己触发构建。
6. **④ 提单核对**：precheck 的 AO-09（必须提）∪ AO-10（禁止单独提）∪ 排期，三方对齐出提单核对表；服列表用 iGame `activity/list` 线上现存同类活动的真实 `servers[]` 做基准并翻完所有页；硬时长（签到 Type14 按 7 天多期、每日礼包 Type29 固定 7 天、多阶段酒馆各阶段和 = 活动时长）；每张单写清生效前提（要不要热更、DLC、部署，是否已到位）。
7. **别人线上的东西**：本期有力总（zhangli）线的活动时，查 `git log origin/dev_festival --author=zhangli` 和 `AIDocs/Xmas-Acceptance/*.html` 第三节「待确认 / 未覆盖」，没拍板的项并进遗留清单。排期名和仓库名对不上（星辉礼堡 = 战车抽奖，圣诞礼物工坊 = 掉落合成）。
8. **合并过的分支**（df↔dev↔master 整支流转后）：四层审计 `x3_merge_lossaudit` / `x3_merge_serial_scan` / `x3_merge_valueaudit` / `x3_merge_id_collide` + `x3_i18n_keyset_diff.py`，缺一层就漏。

## 二、做到什么程度
**必须达到**
- 机检报告文件存在，退出码写进报告；每条 🔴 BLOCK 都有「已修（commit / MR 号）」或「本人确认接受 + 原话出处」，没有悬着的。🟡 WARN 逐条有人看过的结论，WARN 不是「可忽略」。
- task-checker 返回 `CHECK_DONE` 且 `blocking_failures` 为空。
- 提单核对表每行有：AO 号、活动名、开始 / 结束（UTC 和北京时间都写）、单服 / 跨服与分组、服数、依赖谁一起开、iGame 现有单号与状态（已提 / 未提 / 已撤回）、生效前提及是否到位、最晚提单日。
- 生效方式表每个 MR 一行；结论是「要停服部署」或「要出整包」的，单独列在 summary 最前面，写 MR 号、为什么热更 / DLC 做不了、最晚哪天进版本。
- 合成一份检查报告，表头固定 `步 | 项 | 结论 | 证据 | 处置`，证据精确到报告行号或 `文件:行号`。归档 `C:\ADHD_agent\KB\产出-数值设计\X3_<节日>\_封包前检查_<日期>.md`，机检原始报告放同目录。未过项按技能规定落 Jira；没有 Jira 凭据时在报告里列出并在 summary 标「未建单」。
- **summary 写成能直接拍板的样子**（引擎只留前 1200 字）：第一句 = 能上 / 不能上 / 有条件能上；接着是批准范围（哪几张单、哪天开、多少服）；要本人定的点编号列出，每点给已有证据和两个选项；最后是已知遗留与影响。照力总验收页的写法：不藏未覆盖项，状态用 `设计如此 / 待定 / 文档过期 / 未覆盖 / 已修复` 标。

**时间不够时的最低线**（技能里没有写降级线，以下是本岗按判据来源排的顺序，待本人确认）
- 不可省：第 2 步机检（含 PAY-A~F）、第 5 步生效方式、第 6 步提单核对。这三步做不完就 ask，不 pass。
- 可降级：第 3 步语义查没跑完时，在 summary 写「语义层未核」并列出没核的活动，由本人决定是否带着上；第 8 步只在本期确有整支合并时才做。
- 任何一步用「未核：<原因>」代替结论都可以，用「通过」代替不可以。

## 三、要求
- 有 BLOCK 不得 pass；发现上游问题本岗不替它改，reject 回去（默认回 config，代码回 dev、资源回 art、文案回 i18n，用 `to` 指明）。（pipeline.json；x3-festival-precheck SKILL.md）
- ref 必须显式传远端分支，启动即锁 commit SHA；主仓工作区常年是别人的在途状态，查工作区 = 查了别人没提交的东西。只在工作区存在、ref tip 没有的行按 BLOCK 处理。事故：黑金至尊礼包 106153 只在工作区、远端没有。（checklist.md 开头表、PAY-E）
- 实机证据一律「线上老包 + 新 DLC」，新整包验的不算。事故：圣夜纪念册 12-14 用新整包 0.10.5093 验收全过，资源放在 Resources / StreamingAssets，提审时老包 + DLC 全界面白框，修复 MR !7632。（feedback-x3-verify-old-package-plus-dlc）
- 接视频的功能，视频必须在 `Assets/Res/Video/DownloadVideo/<功能>/` 按路径播，prefab 不挂 VideoClip。事故：12-17 大富翁 37 个视频在自建目录 + prefab 静态引用，打 DOWNLOAD 后出包检查拒绝，master iOS 提审包全挂；这道检查只在 DLC 同步 / 瘦身构建才跑，MR 快检和 AI 审查都看不到。（x3-video-ondemand-standard）
- 热更代码里不许访问 VideoClip 的成员（length / width / height 等），老包已裁剪，整个方法会抛 MissingMethodException。grep `\.clip\.(length|width|height|frameCount|frameRate)`。事故：12-17 圣夜猎雪战斗播片被打断。（x3-hotfix-videoclip-stripped）
- 服务器改动默认热更；判出「要停服部署」当场单独写出来，不拖到封包。「整包」指客户端安装包，「部署」指服务端，两个词不混用。（feedback-x3-server-hotfix-first；x3-mr-effect-check SKILL.md）
- 导表不走 Jenkins / jolt：dev / qa / master 由 GitLab CI `export_gdconfig_cradle` 自动导，dev_festival 靠本地 `ExportTable.py` rc=0 + 提交 ProtoGen bytes。x3-mr-effect-check 和 commands.md 里写的 Jenkins「X3导配置」、`jolt_verify.py` 判据已作废，不要因为没有 Jenkins 构建号判「未导表」。（x3-config-export-no-jenkins，12-15 本人原话「早就不用 jenkin 了」）
- 付费包必须进累充白名单（ActvOnline 第 49 列），漏了 = 玩家买了不计累充；两边同时追加白名单时合并驱动只留一边且不报冲突，合并后要逐表对账。事故：12-11 !7038 重做成 !7100 时才发现白名单丢了一边。（checklist.md RC-02；x3-df-export-and-merge-pitfalls-1211）
- 有 `ActvGroupSchedule` 绑定行的子活动不单独提单，提了会双开；服列表不信脚本硬编码。事故：世界杯漏 28 个新服，全部撤回重提。（checklist.md ④）
- 「临时屏蔽」「占位待美术」「先留空」的项必须进遗留清单并写恢复截止日。事故：黑五铭牌 133~135 / 330 的 Category 被临时改成 0，没人盯恢复，合进 master 上线后穿不上。（x3-festival-precheck SKILL.md「为什么之前没抓到」）
- 关单不等于修复：`git log --grep="X3NEW-xxxx"` 零提交的单按没修处理。事故：推币机 1612 状态「完成」、零提交，线上原样复发。（checklist.md 线二）
- 审查清单、机检脚本不进项目仓，只落 KB 和看板。事故：12-17 往 x3-project 提 !7675 被否。只读查询不用 `git checkout`，用 `git show / ls-tree / grep <ref>`。（feedback-incident-fix-dedupe-and-scope）
- 技能 activity-check 查的是 P2 的 Google Sheet QA 表，不适用 X3；X3 的引用完整性由 precheck.py 和 `x3_ref_integrity_check.py` 覆盖。（x3-festival-monitor-page 记忆里的 12-14 纠正；activity-check SKILL.md）
- 不改 tsv、不提交 iGame、不发 GM、不触发出包、不启动 Unity。（brief；SKILL.md「工具改造自查不执行提单/GM/导表/Unity/改配置」）

## 四、知识记录
**每次必读**
- x3-festival-precheck SKILL.md — 四步流程、PAY-A~F 规则表、BG / SKIN / TITLE / ATLAS 机检 — 开工先读。
- references\checklist.md — 四步完整清单与判读要点（主产物）— 跑每一步前对照。
- references\commands.md — 全部机检命令（已对过 argparse）— 抄命令时读。
- x3-mr-effect-check SKILL.md — 服务器 / 客户端生效判定规则与汇报模板 — 第 5 步。
- 记忆 feedback-x3-verify-old-package-plus-dlc、x3-video-ondemand-standard、feedback-x3-server-hotfix-first、x3-config-export-no-jenkins — 四条近期事故规则 — 每次过一遍。

**遇到情况再读**
- references\bug_library_by_type.md — 通用规律 17 条 + 各玩法专属坑 — 第 1 步分派时。
- scripts\ci\DLC_INDEPENDENT.md（超哥）— DLC 独立构建、delta 预演、发布验收四步 — 本期有非常规资源变化或要判 DLC 能不能发时。
- 仓内技能 gold-dlc-regression（超哥）— 新 DLC 对老包的兼容回归怎么触发、怎么读结论 — 核老包回归证据时。
- 万圣DLC可发性审查_20261015.md — 哪些路径只能出整包的实例 — 判可发性拿不准时。
- 方法卡第一节（力总验收页骨架）— 总览表、待确认表、状态标签写法 — 写报告和 summary 时。
- 记忆 x3-zhangli-line-tracking、力总线单子盘点 — 盘力总线单子的三处 — 本期有力总线活动时。
- 记忆 x3-regatta-league-not-landed — 远航赛升降段未落地、12-19 期末要验自然结算 — 本期含远航赛时列进遗留。
- 记忆 x3-festival-weekly-structure-gaps — 周结构 5 条优化点（首日上进程玩法、每周一个大R深坑等）— 核排期合不合理、要不要在 summary 提醒时。
- 往期产物：封包前机检_圣诞第1包_20261201.md、万圣封包前总检_20261010.md、iGame主批提单清单_草稿_20261211.md — 报告与提单表长什么样 — 第一次做或格式拿不准时。

## 五、复盘什么
**交棒前自查**
1. 5 样输入的取值写进报告开头了吗（组号、ref 的 commit SHA、上期关键词、提单清单路径、玩法清单）。
2. 机检命令、退出码、报告路径都留了吗；每条 BLOCK 的处置能对上 commit 或本人原话吗。
3. 提单核对表的服数是从线上 list 翻页取的，还是抄的旧清单。
4. 「未核」「未覆盖」的项是不是全部单列，有没有被写成通过。
5. summary 第一句是不是结论，要拍板的点是不是带选项。

**上线后回头看本岗**
- 漏检：上线后出的问题里，哪些本岗本该拦住。按「静态可判 / 语义 / 实机 / 提单」归类；静态可判却没进 precheck.py 的记成待补机检。
- 误拦：被本人判「设计如此」的 BLOCK 条数。
- 打回分类：reject 去了哪一岗、原因是什么（缺白名单、缺 i18n key、资源规格、生效方式判错、提单口径）。
- 本人在「上线批准」时追问了什么，说明 summary 少写了什么。

**写进本岗 MEMORY.md 的格式**（一条一行）
`YYYY-MM-DD <案子编号> <事实：现象 → 根因 → 以后在第几步怎么查>`
例（案子编号形如 C003）：`2026-12-17 C003 纪念册新整包验收全过但老包+DLC 白框 → 资源在 Resources → 第 4 步先核验收环境写的是不是老包版本号+DLC`
