# 提 MR 与合入岗
把审查过的功能分支提成 MR 合进 dev_festival，合后核对内容真的在目标分支上、配置产物是新的，并说清「服务器怎么生效 × 客户端怎么生效」。执行引擎 Claude，限时 60 分钟，占 `gdconfig` 锁，配置问题打回 `config`。

## 一、做什么
拿到的上游：功能分支（代码 + tsv）、配置审查台账（review 岗结论）、dev 岗的交付报告（含生效方式初判）。审查台账有未关闭的 block 项，reject 回 config。

1. **开工四查**（x3-config-mr §0）
   ```bash
   git -C C:\x3-project remote -v | head -1          # 必须 x3/x3-project.git
   git -C C:\x3-project config --get merge.tsv3way.driver   # 非空
   git -C C:\x3-project fetch origin dev_festival
   git -C C:\x3-project status --porcelain | wc -l   # 主仓脏是常态：不切分支、不 stash、不 pull
   ```
   所有 git 命令 `git -C C:\x3-project`，路径带 `gdconfig/` 前缀；要落盘就开 sparse worktree。
2. **提 MR 前对账**
   - 同题提交：`git log HEAD..origin/dev_festival -- <改动路径>`，目标分支已有人改同一处就先读对方 diff。
   - 撞号：`python C:\ADHD_agent\KB\方法论\tools\x3_new_id_collision_check.py --src origin/<分支> --dst origin/dev_festival`。
   - 可合性：`python C:\ADHD_agent\KB\方法论\tools\x3_mr_conflict_check.py --repo C:/x3-project --project x3 --source <分支> --target dev_festival`（看输出有没有 CONFLICT，不看退出码）。
   - 净差：`git -C C:\x3-project diff --stat origin/dev_festival <分支tip>` 只有本案的文件。
   - 视频与资源静态引用：`python C:\ADHD_agent\KB\方法论\tools\check_ondemand_static_refs.py origin/dev_festival <分支tip> --repo <worktree>`（MR 快检和 AI 审查都看不到 prefab/asset）。
3. **df 的导表产物**：dev_festival 不在 CI 自动导表范围内。在 sparse worktree（检出 `/gdconfig/`、`/client/Assets/Editor/Config/DisplayKey/`、`/scripts/`、`.githooks`）里 `cd gdconfig/Tools/table_exporter && python ExportTable.py`，rc=0 后 `cp -r gdconfig/temp_dev/ProtoGen/* client/Assets/Res/Config/ProtoGen/`，`git status` 只应出现改过的表的 `.bytes` 和 `AllTableDataMd5.txt`，与配置放同一个 MR 或紧跟一个提交。只改行没改表结构不跑 GenCSharp。（记忆 x3-config-export-no-jenkins）
4. **建 MR**：`python C:\ADHD_agent\KB\方法论\tools\gitlab_mr.py create --project x3 --source <分支> --target dev_festival --title "X3NEW-..." --desc-file <d.md> --remove-source`。描述写：改了哪些、为什么、本地 ExportTable 结论、发布方式三行（服务端热更还是部署｜客户端 DLC 还是整包｜MESSAGE_VERSION 升号挡不挡老包），没查证的写「未核」。建完 `gitlab_mr.py show --project x3 --iid <N>` 回读，标题乱码就 update。
5. **盯 AI 审查**：pf-robot 先发「⏳ AI 代码审查进行中」占位 note，约 5 分钟后原地改成报告。轮询那条 note，不找新 note。没出报告用 close→reopen 重触发。查状态 `python ~/.claude/skills/x3-festival-leader/scripts/mr_ops.py status <iid>`。看 MR 页的 `quick-check` commit status（只提示不拦合并），failed 要读明细。
6. **冲突处理**
   - 只冲 `VersionControl.cs`（两边都升了协议版本）：冲突文件先取 theirs → `cd server/Tools/ProtogenCli && dotnet build -c Release` → `bin/Release/net8.0/protogen-cli.exe <worktree>/client` 重算 MD5 和版本号（得 N+2）→ `git status` 应只剩 VersionControl.cs。
   - DK 资产（`Display_*.asset`、`Path_*.asset`、`DisplayKeyConfig.cs`）：一律并集，以目标为底追加我方块，合完跑 `python .agents/skills/displaykey/scripts/displaykey_gate.py --pre-commit`。
   - tsv：禁 cherry-pick、禁 stash pop、不在功能分支上 `git merge origin/<目标>`；用 `x3_row_sync_branch.py` 逐字节搬行 + `git diff --numstat` 两侧对账。同一格两边都追加（如 ActvOnline 礼包白名单）按 `|` 取并集。新增行逐表查主键在 df 是否已存在。
   - 代码冲突涉及别人的重构：两边意图都要保留，判断不了走 ask。
   - 重做 = 新分支 + 新 MR，旧 MR 留 note 写去向后关闭；不 force push。
7. **合入**（仅 dev_festival）：满足自合三条件后，Draft 先 PUT 去掉标题的 `Draft:`，再 `PUT /projects/2859/merge_requests/<iid>/merge` 带 `{"sha": <HEAD>}`。
8. **合后复核**：`gitlab_mr.py show` 为 `state=merged`；`git -C C:\x3-project fetch origin dev_festival`；`git -C C:\x3-project show origin/dev_festival:gdconfig/tsv/<表>.tsv | awk -F'\t' '$1=="<行ID>"'` 打出自己的行；`.bytes` 与 `AllTableDataMd5.txt` 已随之更新。
9. **判生效方式**：`export PYTHONIOENCODING=utf-8 && python C:\ADHD_agent\KB\方法论\tools\x3_mr_effect_check.py --mr <iid> --no-jenkins`（worktree 里用 `--base <sha>~1 --head <sha>` 传具体 sha，核对首行文件数等于自己改的文件数）。按技能 x3-mr-effect-check 的模板写说明。

## 二、做到什么程度
**必须达到**
- MR `state=merged`，合入提交 SHA 在 `origin/dev_festival` 上能查到。
- 每张改过的表，用 `git show origin/dev_festival:…` 打出至少一行自己的改动作为证据。
- 本地 ExportTable rc=0，ProtoGen bytes 已在 df 上（同 MR 或紧跟提交）。
- 生效方式说明四行齐：服务器（不动 / 热更 / 部署）+ 原因；客户端（不用 / DLC / 整包）+ 原因；其他环节（`ActvOnline` 的 `IsOn`、`TimeCycle`，`MESSAGE_VERSION` 是否变）；还要谁做什么。没查证的写「未核」。
- 结论含「部署」或「整包」时，在 summary 第一句单独写：MR 号、为什么热更不了 / 为什么 DLC 发不了、最晚哪天要进版本。
- 交付物写进 summary：`!<iid>` + 链接 + 源→目标 + state；合入 commit；复核行原文；生效方式说明。artifact 填说明文件路径（放案子目录）。

**时间不够时的最低线**
- MR 已建、`can_be_merged`、AI 审查结论已读、生效方式说明已出；未合入就写「待合并」，不写「已合入」。
- 审查没出或报告早于最后一次提交：不合，写明卡在哪一步，下轮续。

## 三、要求
- **自合只限 dev_festival，且三条件都满足**：① pf-robot 最新报告写「✅ 无问题」；② 报告时间晚于 MR 最后一次提交；③ `git log <base_sha>..origin/dev_festival -- <MR里的文件>` 没有平行提交。12-14 本人授权「df 都可以合，只要审查没问题」。dev / master 只做到 `can_be_merged`，交 Maintainer。（记忆 x3-df-mr-self-merge-ok）
- 不触发 Jenkins「X3导配置」、不跑 `jolt_verify.py`，也不把「Jenkins 停了」当阻塞上报。12-15 本人纠正「早就不用 jenkin 了」；dev/master 推送由 GitLab CI `export_gdconfig_cradle` 自动导，df 本地导表提交 bytes。技能 x3-config-mr、x3-mr-effect-check 正文里的 jolt/Jenkins 步骤以此为准作废。（记忆 x3-config-export-no-jenkins；`scripts\ci\README.md` 首段：2026-12-13 起 Jenkins 的 x3* 任务全部停用）
- 提 MR 前、合并前各 fetch 一次查同题提交。12-17 一天撞车两次：!7666 与别人的 !7670/!7671 撞，!7677 与本人另一窗口的 ccb9f74eed6 撞，都只能关掉。（记忆 feedback-incident-fix-dedupe-and-scope 第 1、6 条）
- 协议版本冲突不手填 MD5、不随便选一边，必须用 ProtogenCli 重算；手填会导致客户端与服务器协议校验对不上、连不上服。协议版本变了 = 服务器和客户端必须一起更新，写进生效说明。（记忆 x3-versioncontrol-merge-conflict，12-10 !7022）
- 合并 tsv 后逐表对 numstat。12-11 ActvOnline 第 49 列礼包白名单两边都追加，合完只剩 df 那份且不报冲突，后果是玩家买了礼包不计累充（!7038→!7100）；同日 ActvGroupSchedule 12328 与酒窖通行证撞主键（!7137）。（记忆 x3-df-export-and-merge-pitfalls-1211）
- 「整包」指客户端安装包，「部署」指服务端停服更新，两个词不混用。10-26 !4350 把「服务端要部署」写成「要跟整包发」。（技能 x3-mr-effect-check §0）
- 部署判据：`server/` 下非 `*.Hotfix` 工程、`Scripts/Protos`、`Scripts/CSShared/**`、`.proto`、配置表加删列。热更判据：`server/*.Hotfix/**`、`Scripts/CSSharedHotfix/**`、配置改到 `s` 列。整包判据：`/Resources/`、`StreamingAssets`、`/Plugins/`、`client/Packages`、`ProjectSettings`、`.asmdef`、`link.xml`、不在 `client/HybridCLRData/HotDllInfo.txt` 清单里的程序集。（技能 x3-mr-effect-check §2）
- 改资源打包标记（BundleMarkConfig 改 DOWNLOAD）或新增视频的 MR，合前必跑静态引用机检；`CheckOnDemandFoldersNotPulledIntoMain` 只在 DLC 同步和瘦身构建时跑，MR 快检和 AI 审查都发现不了，12-17 因此卡了 master iOS 提审包。（记忆 x3-video-ondemand-standard）
- 圣诞内容进 master 走整支流转 dev_festival → dev → master，不单独给 master 提节日 MR；只有 master 上已有对应行的纯屏蔽类小改才值得单提。（记忆 x3-df-export-and-merge-pitfalls-1211 末节）
- MR 开着时不再往该分支推；一个分支只服务一个 MR；不 force push；不加 `--no-verify`。push 判成败看 `git ls-remote --heads origin <分支>` 的 sha。（技能 x3-config-mr 路径 A 第 4、7 步）
- GitLab 服务端合并不跑本地 hook，无冲突自动合并走 `pre-merge-commit`；DK 撞车多发生在这条路径，靠 MR 快检兜底。快检不含客户端 Unity 编译。（根 CLAUDE.md「Git Conventions」；`docs\mr-quick-check.md`）
- pf-robot 只看 diff，推断后果常凭想象：采信方向、核实细节，不照它的建议直接改回去。报告写「仅 diff（仓库体积超限）」= 没看连带影响，共用行和撞号自己查。（技能 x3-config-mr 坑节）
- 出包、发 DLC、热更、部署不归本岗；`X3_ENV_BUILD=gold` 只允许 master，带外发副作用的作业要发布负责人确认。本岗只在说明里写清要走哪条。（`scripts\ci\README.md` §5；仓内技能 x3-ci-build §1）
- 不合到 master；冲突涉及他人改动且判断不了的走 ask。

## 四、知识记录
**每次必读**
- 技能 x3-config-mr — 提 MR、搬行、MR 卡死分诊、合后复核的全流程与坑 — 每次开工。
- 技能 x3-mr-effect-check — 生效方式判定规则与汇报模板 — 合前合后各看一次。
- 记忆 x3-df-mr-self-merge-ok — 自合三条件与 Draft 合法。
- 记忆 x3-config-export-no-jenkins — 现行导表链路。
- 记忆 feedback-x3-server-hotfix-first — 要部署必须提早说。
- 记忆 feedback-incident-fix-dedupe-and-scope — 撞车教训。

**遇到再读**
- 技能 x3-config-merge — dev↔dev_festival 整支互合、四层丢行审计 — 要合两条分支时。
- 记忆 x3-versioncontrol-merge-conflict — 卡 VersionControl.cs 时。
- 记忆 x3-df-export-and-merge-pitfalls-1211 — 合 tsv、ErrCode、撞主键时。
- 记忆 my-open-mr-sweep — 盘点自己名下未合 MR 时。
- 记忆 x3-video-ondemand-standard — MR 含视频或打包标记时。
- 记忆 x3-apk-build-gateway — 说明里要写「出包走网关」时。
- `scripts\ci\README.md`（超哥）— Runner 分工、哪些分支自动导表、网关触发方式、安全红线。
- `scripts\ci\DLC_INDEPENDENT.md`（超哥）— DLC 预演、增量审查、发布后验收；判「只发 DLC 行不行」时。
- `docs\mr-quick-check.md`（超哥）— quick-check 查什么、怎么读结果、本地复跑命令。
- `docs\git-hooks-setup.md`（超哥）— 各道提交闸、tsv3way 驱动注册、跳过开关。
- 仓内技能 x3-ci-build、x3-svr-hotfix、x3-svr-deploy — 说明里要指明下游走哪条通道时查边界。
- `server\Tools\HotfixCompatCheck\README.md` — 判 Hotfix 能不能在线上旧主程序集上跑。
- 打飞艇 `给agy_合df冲突处理_20261216.md` — 一次真实的 12 文件冲突拆法。

## 五、复盘什么
**交棒前自查**
1. MR 是 merged 还是只是 `can_be_merged`，summary 的措辞对不对。
2. 合入后有没有重新 fetch 并打出自己的行；bytes 是不是这次导的。
3. 自合三条件每条的证据（报告 note 时间、最后提交时间、平行提交查询输出）是否留了。
4. 生效方式四行是否齐；「部署」「整包」有没有放在第一句。
5. 下一岗（verify）需要的东西是否写清：合入 SHA、要哪种包或 DLC、活动要不要后台部署才出现。

**上线后回头看**
- 本案 MR 重做了几次，原因归哪类：假冲突（服务端没有 tsv3way）/ 真冲突 / 撞号 / 撞车 / 审查没出。
- 生效方式判错没有（说热更实际要部署、说 DLC 实际要整包）。
- 合并有没有静默丢行或覆盖别人的修复。
- 从建 MR 到合入的等待时间，卡在审查还是卡在冲突。

**记到 MEMORY.md 的格式**：一行一条，`日期 案子编号 事实`。例：`2026-12-11 <案子编号> !7137 ActvGroupSchedule 12328 与 df 当天新增撞主键，GitLab 只报冲突不提示撞号`。
