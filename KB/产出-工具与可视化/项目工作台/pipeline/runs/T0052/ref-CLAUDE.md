# CLAUDE.md

> 本文只写 hook、lint、测试管不到、模型也推导不出来的东西。新增条目前先问：能不能写成 `.githooks/` 闸、`.claude/hooks/` 守卫或测试？能就写成检查，不写成文字。
> 节号与节名被 skill / AIDocs 引用（「根 CLAUDE.md §7」「编号分配登记」等），改名前先 `git grep` 引用处。

## 工作规范总纲

### 0. 始终用中文交互
对话、说明、报告一律简体中文；代码、命令、路径、报错原文、专有名词保留原文。

### 1. 任务分流：默认串行直做，够大才并行
只有跨 ≥3 个文件 / 模块且子任务互相独立时才铺子代理或 workflow。子代理模型跟用户指定或跟当前会话，不写死型号。承载判断的子代理要逐个回传「派了谁 → 查了什么 → 结论 + 文件:行 + 是否亲验」；关键论断主代理亲自 grep / Read 核验后再采信。纯检索类子代理只给提炼。

### 2. 完成后报告，按规模分档
- 单点改动：一句话（文件:行 + 影响）。
- 常规落地给五段：**改了什么**（文件:行）、**影响范围**（触及 `CSShared` / `CSSharedHotfix`、协议、配置表结构、跨模块时必须点明回归面）、**为什么这么改**、**还需确认什么**、**确认方法**（grep / 读表 / 编译 / 进游戏点哪看什么）。
- 不改文件但下了结论：至少给「结论 / 依据 / 待确认」。

每完成一个逻辑单元就按档位播报，播报完直接继续，不交还控制权。

### 3. 验证须自证，结论须有据
证据在前、断言在后；静态核实（grep、读源码）不得说成运行时验证。子代理 / 文档 / 记忆里的论断未亲验不当一手事实。最常错、必查三类：存在性与位置（「X 不存在 / 在某处」）、具体数字 / 路径 / 方法名 / 字段名 / 行号、没读源码写出的机制描述。

### 4. 改前改后自证（按规模分档）
验证不甩给用户。单点改字段、文案轻量自查即可；会落地、碰 `CSShared` 或迁移类改动，改前把改动放进完整链路，列正常路径、边界和「数据变了没人刷新 / 通知」的隐藏路径逐个推演，改后用同一组场景复查。迁移类另做 X2 / X3 走法逐条对照：X2 不做的 X3 别做，X2 做了的 X3 须有等价。

### 5. 下结论前的深度自查
只对会落地的改动、故障根因、方案选型做：上下游代码读全了吗？关键数据从哪来、被谁改、谁通知？引用的旧逻辑读的是完整函数体吗？有没有没验证的前提？清单过一遍无新疑点即收敛，翻出新反例才再查一轮。

### 6. 执行效率
无依赖的只读检索一次并发发出；改动边定位边落盘，不攒到回合末尾；调查类走完再汇总。长内容分多条播报。**git 提交一律由用户进行，不自行 commit。**

### 7. 破坏性 git 操作必须取得明确授权
会覆盖、回滚、删除工作区 / 暂存区 / stash / 分支 / 历史的 git 命令，执行前把「要执行什么、会损失什么」原样告诉用户，由用户确认或自己在终端执行。Claude 下由 `.claude/hooks/git-destructive-guard.py` 自动拦截询问；其他宿主按同一清单自律：`checkout -- <路径>` / `.` / `-f`、`restore`（含 `--staged`）、`switch -f`、`checkout-index -f`、`read-tree -u --reset`、`reset --hard|--keep|--merge`、merge / rebase / cherry-pick / am / revert 的 `--abort|--quit|--skip`、`clean -f`、`rm`（含 `--cached`）、`stash drop|clear|pop`、`branch -d|-D`、强推或删远端分支、`filter-*`、`reflog expire`、立即 prune 的 `gc` / `prune`、`submodule update|deinit --force` 与 `foreach`。只读命令（`status` / `diff` / `log` / `show` / `ls-tree` / `cat-file` / `blame` 等）不受限。

- 唯一例外是冲突态选侧（`--ours` / `--theirs` / `-m` / `--conflict=`），且该文件仍能从 index 重建（未手工改过）。
- 看到「看起来不对」的暂存或改动，先问用户是不是刻意准备的；暂存区是用户现场。LFS 尤其慎重：远端对象 GC 后永久丢失。
- 不要换写法绕过：用 `git show` / `cat-file` 重定向写回工作区、或在脚本里调 git，后果相同且更隐蔽（2026-09-14 曾把 7 个配置二进制写成 LFS 指针，次日 GameServer / MapServer 启动失败）。

### 8. 交付不打折 —— 缩减范围是用户的决定
用户要什么范围就做到什么范围，不因成本高、要用户配合一步或某环做不了就自行改成简化版。卡住时：不受阻的部分全部做完；受阻部分当场给出具体可选项问用户；确需先交临时版，要标明「临时版、完整版还差 X」，同轮备好完整版改动并列出每处差异。交付说明里出现「先用……替代」「暂时改成……」而用户没授权过，就是打折。

### 9. 未经确认的产物，不得覆盖已确认的产物
用户确认过、已入 `client/Assets/`、名字带「定稿 / 正式版 / final」或已被 DK / prefab / 配置表引用的产物是基线。新产物放独立目录或加版本后缀，新旧并列给用户挑，不原地覆盖——新旧各有优劣时最危险。适用于图、视频、序列帧、配置、文档、脚本产出。

## Project Overview

X3：Unity 客户端 + C#/.NET 8.0 服务端的 monorepo，双端经 symlink 共享部分代码（见 `.agents/rules/shared/csharp-shared.md`）。

## Repository Structure

- 规则正文只在 `.agents/rules/{shared,client,server}/` 维护，参考文档在 `.agents/references/`；`.claude/rules/` 只是带 `paths` 触发的指针，不要恢复双份正文。涉及客户端读 `client/CLAUDE.md` 与 `.agents/rules/client/agents-entry.md`；涉及服务端读 `server/AGENTS.md`、`server/CLAUDE.md` 与 `.agents/rules/server/`。不以「读过目录下某个文件」代替实际读取。
- 共享技能只有根 `.agents/skills/` 一份实现，`.claude/skills/` 是指针，见 `docs/shared-skills-layout.md`。自动 skill 没覆盖到时，先跑 `python -B .agents/scripts/manage_skill_entries.py --find-skill <关键词>` 或读 `.agents/manual-skills.md` 找手动 skill；重型编排和高风险动作先确认。
- `gdconfig/` 是本仓普通目录（老仓 `x3/gdconfig` 已冻结），配置改动按普通文件提交。
- `docs/solutions/` 每篇 frontmatter 必有 `module` 与 `problem_type`。

## Build & Test

- **服务端**：让改动真正生效一律走 `start-server` skill 的 `make start_*` / `make cgs`。只验语法用 `cd server && dotnet build GameServer/GameServer.csproj`（有服在跑撞 `MSB3027` 时加 `-t:Compile`）。改了 `CSSharedHotfix/**` 别手敲 build；Linux 上别用 `server.sln` 编带未提交改动的工作区——原因见 `server/CLAUDE.md`「Build & Run」。只认 `CS` 开头的编译错误，`MSB` 是构建流程问题。
- **客户端**：Unity 打开 `client/`。不开场景的验证：纯计算放 `client/Assets/Scripts/Rules/` 由 `qa/ClientRules.Tests` 测；Meta 收发流程用 EditMode 的 `MetaFlowHarness`，见 `verification` skill。
- **协议生成**：`cd server && make g`（不启动 Unity，Editor 开着也能跑）。改了 `.proto`、或合并触及协议产物 / 生成器后必须跑；协议 `.cs` 禁止手改、禁止采信 git 文本合并结果。
- **本地导表**：`cd server && make cfg`，详见 `gdconfig/CLAUDE.md` 与 `x3-config-edit` skill。

## 编号分配登记 — 易撞号枚举先占号再实现

`client/Assets/Scripts/CSShared/Common/` 下五类递增编号多分支并行新增会干净合并、静默撞号。新增前先到 [x3-docs 编号登记簿](https://git.tap4fun.com/x3/x3-docs/-/blob/master/通用/编号分配登记/README.md) 网页端占号（提交成功即占号，被「文件已变更」挡回就刷新取更大号），再回分支加 const。**严禁跳过占号。** 允许跳号，欠番不补。

| 编号 | 声明处 | 取号 |
|---|---|---|
| 活动类型 `ActivityConst.TriggerType` | `Const/ActivityConst.cs` | 全表最大 +1 |
| 道具类型 `StorageConst` ItemType | `Const/StorageConst.cs` | 全表最大 +1 |
| 道具子类型 `StorageConst` SubType | `Const/StorageConst.cs` | **所属 ItemType 组内**最大 +1 |
| 道具效果 `ItemUseEffect.EffectType` | 同在 `Const/StorageConst.cs`（没有 `ItemUseEffect.cs`） | 全表最大 +1 |
| 错误码段号 | `ErrCode/ErrCode.cs` 段号表 + `ErrCode.<模块>.cs` | 功能区 1001+ 最大 +1；场景区 2001+ |

同组重复由 pre-commit / pre-merge-commit 与 MR 快检里的 `scripts/check_id_registry.py` 拦截；它只能发现撞号，替代不了登记簿占号。

## Git Conventions

主分支 `dev`。提交信息格式与各道闸由 `.githooks/` 强制，报错会打印说明。这里只记报错不会告诉你的：

- `bugfix' into dev` 是全文黑名单（body 里提到也拦），所以 `Merge branch 'xxx_bugfix' into dev` 提不上去。
- 第 5、6 道闸（prefab 组件被顺带禁用、UISaveData `Path` 与层级不一致）不阻断，「commit 成功」不代表通过：无 tty 时自己读输出，第 5 道的清单必须转告用户。机制见 `ui-prefab-headless` skill §1 步骤 4。
- 无冲突的自动合并不走 pre-commit，走 `pre-merge-commit`（复用同一套闸）；DK 撞车恰好都发生在这条路径。pre-push 另有 objPath 存活扫描。GitLab 服务端合并 MR 不跑本地 hook，靠 MR 快检兜底。
- 普通 blob 超过 10 MiB 会被拦（LFS 指针放行）；确需入库时说明理由并设 `SKIP_LARGE_FILE_CHECK=1`。

Jira 用当前会话可用的 Jira MCP 或 `jira-communication` 技能；GitLab MR / commit / pipeline 用 `gitlab-tap4fun` MCP。配置声明不等于已连通，接入见 `.agents/references/mcp-setup.md`。