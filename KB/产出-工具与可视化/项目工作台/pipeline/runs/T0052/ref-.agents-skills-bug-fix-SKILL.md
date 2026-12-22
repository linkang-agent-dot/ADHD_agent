---
name: bug-fix
description: X3 Unity 客户端 / C#(.NET 8) 服务端 / 双端共享代码 BUG 排查与修复入口（轻量纯提示词版：多维度内嵌 final 独立对抗审验、并发排查多 BUG、非程序安全护栏与外层多宿主 goal 必修正闭环；git 提交一律交用户）。用户要求修客户端、服务端或跨端 bug、定位报错根因、核实玩家反馈（含 QA 转述、异常现象）或批量修多个 bug 时使用。只看运行时状态 / 抓日志 / feval 不修代码转 `DebugUtils`；服务端已发、客户端没收到 Ntf 或状态没刷新时先走 `diagnostic-order-client-ntf` 的排查顺序。
---

# bug-fix — 轻量化 BUG 排查、安全修复与多维终审入口

> 唯一源码位于 `.agents/skills/bug-fix/`；`.claude/skills/bug-fix/SKILL.md` 由 `python -B .agents/scripts/manage_skill_entries.py` 生成。本技能流程取自上游 x21 版，路径、工具、命令已换成 X3 等价物。
>
> **X3 锚点**（从当前 Git 根执行）：Unity 工程根 `client/`（规则入口 `client/CLAUDE.md`、`.agents/rules/client/agents-entry.md`）；服务端 C#/.NET 8 在 `server/`（`server/CLAUDE.md`、`server/AGENTS.md`、`.agents/rules/server/`）；双端共享代码 `client/Assets/Scripts/CSShared`、`CSSharedHotfix` 经 symlink 被服务端编译（`.agents/rules/shared/csharp-shared.md`）；配置真源 `gdconfig/tsv/`（改 tsv 不改 xlsx，本地导表 `cd server && make cfg`，见 `gdconfig/CLAUDE.md` 与 `x3-config-edit`）；网络协议 `client/Assets/TFWConfig/Protobuf/*.proto`（改后 `cd server && make g`，生成的协议 `.cs` 禁止手改）。
>
> **Phase 1~3 不启动本机 Unity Editor / batchmode 跑复现**；Phase 4 交付后若需进游戏实测：可热更客户端代码走 `/unity-hotfix-bridge`，Editor / 真机运行时取证走 `DebugUtils`，本地起服走 `start-server`（实测仅验表现，不替代程序 Review MR）。
>
> **git 铁律（根 `CLAUDE.md` §6/§7）**：本技能**不执行任何 git 写操作**（add / commit / stash / switch / checkout / restore / reset / push 等）。下文凡「提交」「隔离」「切分支」均指**整理白名单 diff 与建议提交信息交用户自行执行**；需要隔离或丢弃改动时给用户选项，由用户决定并在终端执行。

## 一、二元分轨 × 2 维正交决策矩阵（免开局盘问）

开局先按**二元分轨**自动定轨（不盘问用户）：

- **轨道 A｜标准严谨轨（默认，100% 现行 `bug-fix + final`，质量零下滑）**：凡命中以下任一条件即**物理锁死轨道 A**——① 当前分支为 X3 版本主分支 / 发布 / 热修分支（分支名为 `dev` / `qa` / `master`，或名字中含 `release`、`hotfix`、`master`（不区分大小写；以 `git branch --show-current` 判定））或处理线上 / 热更 / 玩家反馈事故；② 单条常规或重点模块 BUG；③ 命中 🟡 中危或 🔴 高危红灯区；④ 拟判 WAD/非 BUG。
- **轨道 B｜日常批量快修轨（Batch Fast-Track）**：**必须同时满足** ① 位于**个人开发分支**（非上述任一版本分支）；② 批量修本地普通业务 BUG（通常 ≥4 条或用户显式要求批量快修）；③ 逐条分诊后，凡命中轨道 A 任一条件（红灯/中危/跨模块/重点模块/WAD/缺材料）**当场拎出隔离单列走轨道 A**，绝不混批；④ **前后端不混批**（`server/` 与 `client/` 各自独立微批；`CSShared`/`CSSharedHotfix` 属双端共享，一律按 🔴 走轨道 A）。

轨道 A 默认直入 `Standard`，禁止四选一盘问档位。「你改 / 修一下 / 当场定位并修正」仅表示任务范围，**严禁**触发 `Quick`。仅当用户显式要求「极速 / solo / 跳过复核 / 不走 final / 不用审查」时，须先输出 1 句强提醒并获二次确认（「跳过独立复核仅限研发自担风险，产出物理禁亮绿灯且不可直接提测，确认请回复『确认跳过复核』」）；**高危红灯区与服务端 `server/`（含双端共享代码）业务改动一律禁走 `Quick`**（且 `Quick` 永不豁免服务端单测与编译）。

| 风险灯（Phase 1 预判 + Phase 2 冻结前按实测 diff 反向升灯） | **Standard（轨道 A 唯一默认）** | **Quick（经二次确认跳过 final）** |
|---|---|---|
| **🟢 低危**（单域、生产改动 ≤3 文件且 ≤80 净行、非红线区、符合验证规则） | `final --mode lite --profile code-edit`（1 轮独立红队通审 5 维+折叠盲区/误报；遇 HIGH/CRIT 改码后新开 `standard` 双轮）→ `exit 0` 亮 **`🟢 可验效 + 进程序快审 MR`**（若 `client/` 仅持 `compile_or_probe` 凭证则 `max_delivery_tier=YELLOW_NEEDS_DEVICE_VERIFY`，即使 `exit 0` 也只按 🟡 待真机/热更验效） | 跳过 `final` → 顶栏强标 **`⛔ 🟡 未独立复核，禁止推送/提测`**（物理禁亮 🟢） |
| **🟢 批量低危（仅轨道 B，个人开发分支）**（每微批 ≤5 条普通低危且生产 ≤8 文件 / ≤200 净行、前后端不混） | 批尾统一自省反问 + **整微批 1 次 `final --mode lite --profile code-edit --repo-coupling watched_paths`**（必含 `SIMPLICITY` 最小改动/防过度设计核准）→ `exit 0` 亮 **`🟢 可验效 + 进程序快审 MR`** | 同上（服务端业务改码禁走 Quick） |
| **🟡 中危**（跨模块/公共接口/`UniTask` 或服务端 `async` 生命周期/生产改动 **4~5 文件或 >80 净行**/强外部 IO 无法离线单测/并发竞态未写并发测试/`gdconfig/tsv` 普通数值改动） | `final --mode standard --profile code-edit`（双轮正交 5 维 + Role B/C）→ 最高亮 **`🟡 须模块程序重点 Review`** | 同上（服务端业务改码禁走 Quick） |
| **🔴 高危红灯区**（充值支付/发奖扣费/道具资产/登录鉴权/凭据与敏感配置〔`.env`·`server/Resource/config/env/*.json`〕/网络协议 `.proto`/`CSShared`·`CSSharedHotfix` 双端共享/服务端并发状态机与 KVK/战斗与结算核心公式/非热更 AOT 目录〔以 `client/ProjectSettings/TFW Settings/Resources/HotUpdateConfig.asset` 的 `HotupdateAsmdefNames` 反向白名单动态解析 `.asmdef`/`.asmref`，配置缺失才回退 `authorize.json`；**`bug-fix` 工作流始终强制校验新老包 AOT 兼容**〕/配置表结构变更与跨表引用变更（普通数值改动按 🟡）/易撞号枚举〔根 `CLAUDE.md`「编号分配登记」〕/策划口径模糊/>5 生产文件重构/根因未确证/**来自 `review-harness` 且 `action_tier == "confirm_before_fix"`（或缺失 `action_tier` 的活跃项）或拟改文件命中 `.agents/skills/review-harness/project-profile.json` 的 `risk_zones`**（其中 `config_tables` 覆盖整个 `gdconfig/tsv/**`，按上一条口径解释：结构 / 跨表引用变更 🔴、普通数值改动 🟡）；完整路径清单见 [x3-verify-and-safety.md](references/x3-verify-and-safety.md) §二） | **默认硬停在 Phase 1 零改码**，交付《人话诊断与转程序单》（加粗提示「非程序请直接转交模块程序，勿解锁」）；收到二次确认（如「继续修」）后解锁，强制走 `standard` 双轮，产出**物理封顶 `🔴 高危已改·须模块程序必审 MR（禁快审/禁自推）`** | **禁走 Quick**（高危必双审） |
| **WAD 结案 / 降级 `PROVISIONAL`（exit `4`）** | 判 **WAD/非 BUG** 必过 1 轮 `final --profile rca --mode lite` 防廉价结案；无独立子代理降级 `PROVISIONAL` 锁死 **`⛔ 🟡 仅单人初审，禁止推送/提测，须程序核对 diff`**（禁亮 🟢） | WAD 标 `🟡 初步怀疑非 BUG（未独立复核）` |

## 二、防迷失 × 防越改越多（零状态机极简铁律）

1. **按需极简外置进度卡（防迷失）**：
   - **单条低危 BUG 免建 `CARD.md`**（直接以 `final` 账本为外置锚点）。
   - **多 BUG 批处理（轨道 A 单批上限 ≤3 条；轨道 B 每微批上限 ≤5 条且 ≤8 文件 / ≤200 净行）或跨回合返工时**，在 OS 临时目录落 **1 份纯 Markdown 卡片** `<TMP>/bugfix/<repo-hash>-<run-id>/CARD.md`（**严禁写进 git 工作区防 `WT_DRIFT`**；严禁新增 Python 状态机、JSON 模板、`--ack` 或 hook），单 BUG 仅记 5 栏：`现象原文 & 基线脏文件`、`根因锚点 & 姊妹出口`、`拟改白名单 & 分账预算`、`当前阶段 & 分支 & final session_id`、`跨会话 rework_count & 打回/needs_input 清单`。上下文压缩后首动作：重读 `CARD.md` + `git status --short` + `git diff --stat`。
2. **分账预算 + 原生 git 三闸门（防越改越多）**：
   - **分账预算**：生产代码（低危 ≤3 文件 / ≤80 净行）与测试代码（软阈值 ≤2 文件 / ≤150 行，合理表驱动边界或 stub 夹具可说明放宽，**不因此砍用例**，禁复制业务逻辑）分开核算；同源姊妹出口在预算内同修，**超预算强制记入 `defer` 拆后续单**，严禁顺手跨模块重构，用户中途要求「顺手改旁边」一律拒收并引导另开单。
   - **硬红线**：严禁为让单测编译过而擅改生产签名（C# `private→public`、新增 `InternalsVisibleTo`、只为测试抽接口 / 加测试钩子），严禁在测试工程里复制生产公式自测（X3 服务端测试应以 `Compile Include … Link` 或 `ProjectReference` 引真实生产文件）。
   - **三闸门**：① Phase 1→2 动笔前锁定拟改白名单；② 进 Phase 3 前必跑 `git diff --numstat` + `git status --porcelain`（只读），剥离白名单外无关改动/格式化（只用编辑工具回退本单自己写入的改动，`baseline_dirty` 不碰，不用任何 git 命令）并**按实测行数与路径强制反向升灯**（超低危界限即禁 `lite`）；③ 返工坚持 **「先减后加」**，禁止在失败补丁上叠分支，**同阻断项反复修 2 次未过或总改码返工 ≥2 次**立即熔断交人。

## 三、端到端 5 阶段并发流程

> 并发策略：**Phase 1 只读调研 100% 并发 + Phase 2~3 主工作区逐单串行写测审**（不建 sparse worktree，规避 LFS/钩子/删除后 `ledger.py` `repo_hash` 断链）。

1. **Phase 0｜分诊、定轨与脏工作区门禁**：
   - 识别输入（现象/截图/报错堆栈/Jira），按第一节定轨（轨道 A 多 BUG 拆为 ≤3 条建 `CARD.md`；轨道 B 仅个人开发分支、前后端分批、每微批 ≤5 条低危建 `CARD.md`，命中轨道 A 条件者当场拎出隔离单列）。
   - 改码前必查 `git status --porcelain`（只读；**绝不自动 `git stash`、切分支或丢弃改动**）：
     - **轨道 A**：主工作区脏时给固定 2 选一人话选项（仅出诊断单 / 等用户处理本地改动后再修）；当前在上述版本分支（判定见第一节轨道 A ①）时，改码前再给选项：① 用户自建 `fix/<bug-id>` 分支后再改；② 就地改工作区，交付时只给白名单 diff 与建议提交信息，由用户决定落在哪个分支。
     - **轨道 B（个人开发分支）**：记下 `baseline_dirty` 文件清单后就地微批修复（不硬停、不建 worktree、不逐单切分支）；若某 BUG 目标文件与 `baseline_dirty` **同文件、同 C# asmdef 或同服务端 `.csproj`**（存在混合编译假绿/假红，或 `.githooks/` 闸门把基线脏改动一并卷入），须单点询问用户先隔离或跳过，绝不盲混测。
2. **Phase 1｜只读全并发调研（零写冲突）**：
   - 多 BUG 间全并发 + 单 BUG 内按需 2~3 路只读子代理并发（AGY `research` / Claude `Explore` / Codex `explorer`），查明真实调用链 `file:line`、排除 1–2 个竞争假设（`alternatives_ruled_out`）、扫描同源姊妹出口、判定风险灯与验证分流；多 BUG 在此核对 `planned_files` 交集。服务端运行日志在 `server/<进程>/bin/Debug/net8.0/logs/`（见 `server/CLAUDE.md`）；Ntf 未达类先按 `diagnostic-order-client-ntf` 六步顺序排除。
   - 允许正当输出 `WAD`（走 `final --profile rca --mode lite`）或 `needs_input`（列最小补充材料清单）直接收口；命中 🔴 红灯区默认硬停出诊断单。
3. **Phase 2｜修复与灵活验证（零豁免编译/单测）**：
   - 按 [x3-verify-and-safety.md](references/x3-verify-and-safety.md) 三分流执行：**有明确堆栈不纠结先造 Red 复现用例**（但须过「栈顶非根因守卫」）；**服务端 `server/` 与双端共享代码业务修改必有真实单测覆盖**（`scripts/run_dotnet_test.py` 包装 `dotnet test`）；**客户端按客观分界灵活处理**（纯规则走 `qa/ClientRules.Tests`、已有 EditMode 测试必跑、无原生 icall 优先托管单测、强耦合 Unity 走调用链+`probe`/`compile`+红队走读+热更秒验；轨道 B 脏工作区客户端用 `fast_client_tests.py compile --repo . --exclude-paths <baseline_dirty>` 一次性校验本批多根前向闭包）。
   - 冻结前必跑 `git diff --numstat -- <本单或本微批白名单>` 核对预算并反向升灯（轨道 B 触及 ≤5 条 / ≤8 文件 / ≤200 净行即封批，单条超低危立刻拎出转轨道 A）；服务端改动跑 `cd server && dotnet build GameServer/GameServer.csproj`（改到 `MapServer`/`CenterServer` 时编对应 `.csproj`；有服在跑加 `-t:Compile`；**只认 `CS` 开头错误**，`MSB` 是构建流程问题；Linux 禁用 `server.sln` 编未提交工作区；**单项目 build 只验语法，改动生效一律走 `start-server`**，改 `CSSharedHotfix/**` 不手敲 build）；命中生成触发项必跑：`.proto` → `cd server && make g` + `python scripts/audit_proto_scope.py --strict-leaks`，配置表 → `cd server && make cfg`（导表前按 `x3-config-edit`「第 6 步：提醒导表」先征得用户同意），易撞号枚举 → 先到登记簿占号再 `python scripts/check_id_registry.py`（不带参数查工作区；加 `--base HEAD` 只报本次新增的重复）；清空临时探针（含 `client/Assets/Editor/__bugfix_tmp__/` 与仓内临时 JSON）。
4. **Phase 3｜统一内嵌 `final` 独立对抗审验（单向 DAG：`bug-fix → final`）**：
   - 严格按 [audit-dimensions.md](references/audit-dimensions.md) 显式调用 `python .agents/skills/final/scripts/ledger.py`（**必显式传 `--mode lite|standard`** 防省略回落 `deep` + `--profile code-edit` + `--scope-manifest .agents/skills/bug-fix/references/scope-manifest.json`；JSON 载荷走仓外 `$env:TEMP\bugfix-<id>-r<n>.json` UTF-8 文件或 pwsh 7+ `--in -`），严禁绕过。审验期间遵守**过程静默铁律**：仅向用户汇报 1 行人话进度，禁刷屏内部状态码/nonce/路径。
   - **轨道 A（逐单就地收口）**：默认 `--repo-coupling full_repo`，本单冻结态通过 `gate --strict-blockers --json`（`exit_code == 0`）→ 记入 `CARD.md` → 输出本单**白名单具体路径清单 + 建议提交信息**（格式由 `.githooks/commit-msg` 强制：`X3-<Jira号><描述>` 或 `X3NEW-<描述>`；全文不得含 `bugfix' into dev`），由用户自行 `git add <白名单具体路径>`（提醒勿用 `git add -A` / `git add .`）并提交。**gate 通过前**提醒用户不要 `git add` / `commit` / 切分支：`full_repo` 的工作区指纹含 `HEAD` 与暂存区 diff（`ledger.py` `get_working_tree_digest`），任一变化都会触发 `WT_DRIFT`。下一单须等用户提交前单，或用户明确同意前单留在工作区（此时前单路径记入 `baseline_dirty`，后单 `init` 改用 `--repo-coupling watched_paths --scope-paths <后单白名单>`）；绝不跨单重跑前单 `gate` 防 `WT_DRIFT`。
   - **轨道 B（微批统一反问 + 1 次最低档 `final` 收口）**：批尾先基于本微批白名单 `git diff -- <白名单文件>` 统一自省反问（改了啥 / 是否必要 / **是否最小改动、有无过度设计或顺手重构**），再**整微批统一跑 1 次 `final --mode lite --profile code-edit --repo-coupling watched_paths`**（必含 1 条 `category: "SIMPLICITY"` 最小改动/防过度设计核准命题；独立 L2 只读本批白名单 diff，不混读 `baseline_dirty`）。过 `gate --strict-blockers --json`（`exit_code == 0`）后，按单 BUG 分别给出「白名单 + 建议提交信息」（便于用户逐条提交与独立 `revert`；同微批两条改同一文件时建议合并为一个提交），或整微批给 1 份，交用户自行提交。**双轨全程均严禁 `git push` 或提 MR**。
5. **Phase 4｜防伪安全交付**：
   - 按 [x3-verify-and-safety.md](references/x3-verify-and-safety.md) 输出**《一页三层 BUG 修复安全放行单》**（前台零黑话，底部 `<details>` 折叠工程存根）；触及 `CSShared`/`CSSharedHotfix`、协议、配置表结构或跨模块时必须点明回归面（根 `CLAUDE.md` §2）。
   - **绿灯防伪硬契约**：`gate --strict-blockers --json` 同时校验 5 项 `_final_code_gates` 机械硬门禁并输出 `has_behavioral_test` 与 `max_delivery_tier`（X3 `server/**/*.cs` 改动缺少有效 `behavioral_test` 凭证时阻断；`client/` 仅持 `compile_or_probe` 凭证时 `max_delivery_tier` 封顶 `YELLOW_NEEDS_DEVICE_VERIFY`）。仅当 `exit_code == 0 && blocker_ids == [] && drift_detected == false && max_delivery_tier == "GREEN_ELIGIBLE"`（`has_behavioral_test == true` 或无须自动化行为测）方准许亮 `🟢`；`max_delivery_tier == "YELLOW_NEEDS_DEVICE_VERIFY"` 时交付单顶栏按 `🟡` 标示待真机/热更验效。`<details>` 必须附实跑产出的真实 `session_id`、`conclusion_hash`、`exit_code=0`、`max_delivery_tier`、独立子代理调用类型/ID、以及真实测试/验证凭证（服务端改动必带 `behavioral_test` 类型 `REC-*` 编号、`cmd` 与通过用例名摘要）；缺任一项严禁亮 `🟢`。

## 四、保证检出必修正：外层多宿主 `goal` 协议（兼容内嵌 `final`）

1. **单层外环铁律（严禁嵌套二层 `/goal`）**：`bug-fix` 独占唯一外层 `goal`（兼容 Claude Code `/goal`、Codex `create_goal`/`get_goal`、AGY 每轮末尾复核、pi `pi-goal-x` `/goal-direct`）；内嵌 `final` 仅作同步子步，**严禁拉起 `final` 的 `goal_handoff_cmd`**。
2. **唯一机械验收命令（零新增脚本，轨道 A 逐单 / 轨道 B 逐微批统一适用）**：无论是否开启外层 `/goal`，Phase 3→4 必实跑：
   ```bash
   python .agents/skills/final/scripts/ledger.py gate --session <sid> --strict-blockers --json
   ```
   **仅当 JSON 同时满足 `exit_code == 0 && blocker_ids == [] && drift_detected == false` 才准许该单进入 `FIXED_VERIFIED`**。**严禁**照抄 `final init` 产出的无 `--strict-blockers` 裸命令，**严禁**仅用 `--view decision` 找哨兵行，**严禁**匹配 stdout 中的 `[GOAL_GATE: CONVERGED_CLEAN]`（有阻断项时仍会打印）。
3. **7 类退出码强制路由**：
   - `0`（且 `blocker_ids == []`）→ `FIXED_VERIFIED`，就地记录回执并交付「白名单 + 建议提交信息」（不自行提交）；
   - `5`（锁定阻断缺陷）或 `10`（仍有 `OPEN` 质疑/未收敛）→ **禁止交付！** 非改码补证据同 session 续跑；需改码则自动回 Phase 2 逐条修正全部阻断项（遵守「先减后加」与 `rework_count` 上限）→ 另起新 `final` session 重审至 `exit 0`；
   - `3`（`AWAITING_APPROVAL`）→ 经宿主提问工具向用户汇报并获复后，执行 `python .agents/skills/final/scripts/ledger.py escalate --session <sid> --action approve|reject --user-decision "<用户回复摘要>"` 继续（禁停外层 `goal`，勿作停止哨兵）；
   - `2`（`HUMAN_REQUIRED`/超轮次）或 `4`（`PROVISIONAL` 无独立子代理）→ 记本单为 `LEGAL_HUMAN_STOP`；
   - `1`（`EXIT_ERROR`）→ 排错后重试。
4. **多 BUG「部分阻断不连坐」与唯一终止哨兵**：
   - **区分改码前/后停机**：① 改码前停机（红灯/缺材料/`WAD`）记入 `CARD.md` 该行并跳过改码，继续跑同批其余 BUG；② **改码后停机（熔断/`exit 2`/`exit 4`）严禁带脏工作区续跑下一单**，须给用户固定 3 选一并等回复：（a）用户自行把本单白名单改动提交到隔离分支（建议分支名 `wip/unverified-<bug-id>`，建议提交标题 `X3NEW-[UNVERIFIED-DO-NOT-MERGE] <描述>`）后切回 Phase 0 基线；（b）用户在终端自行丢弃本单改动（属根 `CLAUDE.md` §7 破坏性操作，Agent 只说明「要执行什么、会损失什么」）；（c）暂停同批后续单。用户处理完后再继续同批其余自治 BUG；
   - 仅当整批全部 BUG 均落入终态后，才输出外层 `goal` 终止尾行：全绿输出 `[BUGFIX_GATE: ALL_DONE | fixed=<N>]`，含人工移交项则先完整交付全部已修单再输出 `[BUGFIX_GATE: STOP_HUMAN | done=<ids> | human=<ids>]`。

## 五、参考文档（按需直读）

- 5 维无损质疑矩阵、`final` 精确命令序列与 `lite`/`standard` 编排：[references/audit-dimensions.md](references/audit-dimensions.md)
- 灵活验证三分流命令、X3 红黄绿护栏与路径清单、双改时序与一页三层放行单模板：[references/x3-verify-and-safety.md](references/x3-verify-and-safety.md)
- 5 维静态分区清单（供 `final init --scope-manifest` 直接复用）：[references/scope-manifest.json](references/scope-manifest.json)
- 脚本：`scripts/run_dotnet_test.py`（服务端 / 共享逻辑 / `qa/*` 测试的 `dotnet test` 防假绿包装）、`scripts/fast_client_tests.py`（客户端 EditMode 托管单测快速路径；`--help` 的 epilog 给出走不通时的替代命令，在 X3 给不出可信结论的完整情形见脚本头部 docstring「在 X3 给不出可信结论的情形」）