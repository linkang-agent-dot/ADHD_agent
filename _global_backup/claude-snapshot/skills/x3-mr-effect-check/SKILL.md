---
name: x3-mr-effect-check
description: X3 MR 合进去以后「怎么生效」的检查与说明：拆成服务器（热更 / 部署）和客户端（不用 / 发 DLC / 出整包）两头判，机检合入、导表构建、活动开关、协议版本号，最后用大白话告诉用户要做哪几步、谁来做。触发词：MR怎么生效、合了怎么生效、这个改动要热更还是部署、要不要发DLC、要不要出整包、要不要停服、合了为啥没生效、生效检查、上线要做什么、发布方式、热更能不能生效。边界：提 MR / 搬行走 x3-config-mr；判一段区间能不能只发 DLC 的整体审查（以线上母包为基线）走 reference_x3_dlc_eligibility 的工具；真正去部署 beta / 跑 GM 走 test-env-prepare-x3。
---

**服务器改动默认走热更（2026-12-17 用户定）**：目标是 99% 热更。判断结果是「要部署 / 停服」的，当场单独告诉用户：MR 号、为什么热更不了、最晚哪天进版本，让用户提前排服务器代码和版本，别拖到合并或封包时才说。


# X3 MR 生效检查（x3-mr-effect-check）

**起点**：一个 MR 已合（或即将合）。**终点**：给用户一份「服务器要做什么 × 客户端要做什么 × 现在到哪一步了」的说明，每条都有出处。

## 0. 框架（用户 2026-10-26 定的）

先拆两头，各自独立判：

| | 选项 | 什么时候 |
|---|---|---|
| **服务器** | 不动 | 只改了客户端的东西 |
| | **热更** | Hotfix 代码、配置数据（同步配置） |
| | **部署**（停服更新新版本） | 主程序代码、网络协议、配置表加删列 |
| **客户端** | 不用 | 只改了服务端的东西（含只给服务端用的配置列） |
| | **发 DLC** | 可热更的代码、`Res/**` 资源、客户端要读的配置列、多语言 |
| | **出整包** | AOT 程序集、`Resources`/`Plugins`/`Packages`/`ProjectSettings` 等 |

于是常见四种组合：**只要服务器热更**（纯服务端逻辑 / 只改服务端配置列）、**只要 DLC**（纯界面/资源）、**热更 + DLC**（多数配置改动）、**部署 + DLC**（改协议 / 加配置列）。服务器和客户端都要动时，两边同一次上线。

☠ 「整包」= 客户端安装包，「部署」= 服务端，两个词不能混用（10-26 我把「服务端要部署」说成「要跟整包发」，见 `feedback_release_impact_server_vs_client.md`）。

## 1. 跑工具

```bash
export PYTHONIOENCODING=utf-8
python C:\ADHD_agent\KB\方法论\tools\x3_mr_effect_check.py --mr <iid>
# 没有 MR 时：--base <sha> --head <sha> --target <分支>；不想查 Jenkins 加 --no-jenkins
```
输出：MR 状态与是否进了目标分支 → 服务器（部署/热更 + 原因 + 文件）→ 客户端（整包/DLC + 文件）→ 配置表逐张（改了哪些列、算服务端还是客户端）→ 一句话结论 → 其他生效环节（活动开关 / 协议版本号 / 导表构建）→ 工具查不了的。

## 2. 判定规则与出处（工具就按这个写，改规则先改这里再改工具）

**服务器**（出处：`server/MakeLink.py` 的 junction 表，2026-10-26 读）
- 部署：`server/` 下非 `*.Hotfix` 工程（GameServer / CenterServer / MapServer / ServerCommon / Libs）；以及链进主程序的客户端目录 `Scripts/Protos`（cspb）、`Scripts/CSShared/**`（含配置类 `CfgProtos`、`VersionControl.cs`）、`TFWCore/Script/Common`、`TFWConfig/FrameworkProtos`、`Packages/com.tfw.protobuf`；网络协议源 `TFWConfig/Protobuf/*.proto`；配置表加删列（会重新生成 `CfgProtos`）。
- 热更：`server/*.Hotfix/**`、`Scripts/CSSharedHotfix/**`（链进 Hotfix）；配置表改到 `s` 列（服务端读 `ProtoGen`，同步配置生效）。
- 不算：`server/Tests*`、`server/Tools/`。

**客户端**（出处：`reference_x3_dlc_eligibility.md`；工具复用 `x3_dlc_eligibility_check.classify()`）
- 热更程序集清单 = `client/HybridCLRData/HotDllInfo.txt`；`.cs` 往上找最近的 asmdef，不在清单 = AOT = 整包。
- 整包路径：`/Resources/`、`StreamingAssets`、`/Plugins/`、`client/Packages`、`ProjectSettings`、`.asmdef`、`link.xml`、原生库、BuildSettings 里 enabled=1 的场景。
- `client/Assets/Res/**` 打 AB → DLC；shader 也走 DLC 但要真机看变体。
- **配置**：tsv 首行每列标 `c` / `s` / `cs`。改到 `c` 列（或多语言表）→ 客户端要 DLC（线上客户端配置在 DLC 的 `x3.config.ab`，10-23 更正）；只改 `s` 列 → 只要服务器热更，不用 DLC。只改空标记列（备注）→ 两边都不用。

**其他环节**
- `ActvOnline` 改到的行：`IsOn=0` → 导表剔除整行，后台部署报「activity config not found」；`TimeCycle=0` → 不自动开，要 iGame / 后台部署才出现（`project_x3_alliance_mobilization` 10-21）。
- `MESSAGE_VERSION` 变了：看 `ServerSwitch.ENABLE_CHECK_MSG_VERSION`。10-26 查：默认 false、仓内无处打开 ⇒ 不挡老包；哪天被打开了，升号 = 老客户端全部登不上。
- 导表构建（改了 tsv 才查）：Jenkins `X3导配置` 里 branch=目标分支、时间晚于合并、console 有 `FLOW=new`、`HEAD is now at <sha>` 含本次合并、SUCCESS。dev/qa/master 合并会自动排；**dev_festival 没 webhook，要手动触发**（`x3-config-export` 的 `jolt_verify.py`）。

## 3. 分支 → 环境（2026-10-23 快照，会变，拿不准就 `deploy_beta.py --server N --query` 现查）

| 目标分支 | 生效到哪 |
|---|---|
| master | 线上（线上修复走 master）；beta 500 服 |
| qa | QA 环境；beta 320 服 |
| dev | beta 210 / 220 / 230 / 310 服 |
| dev_festival* / 功能分支 | beta 没有现成镜像，测试走本地服（`x3-local-server`）；要上 beta 用内网 kadmin workflow 1295 建镜像（分支名不能带 `/`），见 `reference_x3_kadmin_deploy.md` |

## 4. 工具查不了、要人跟的

- 线上服务器热更 / 部署由谁做、什么时候做：工具不知道，**问用户，别猜**。
  - 但**「热更做没做」能自己查**：logcli prod 看导表完成后的 `Reload Start: copyFiles=True` 批次 + `ReloadAllLoadedCfgByFilenames` 含不含本次表，步骤见 memory `reference_x3_beta_server_logs_logcli.md` 末条（11-06 !5129 实证）。
- DLC 什么时候出：出完用 `KB\方法论\tools\x3_dlc_has_fix.py --fix <本次 sha>` 核 DLC 号含不含本次提交；玩家要**重启游戏第二次启动**才吃到新 DLC。
- 改动本身对不对：真机 / 本地服验（`x3-feature-test`），这个 skill 只管「生效链路」。

## 5. 汇报模板（给用户，说人话）

```
这次改动上线要做两件事：
1. 服务器：<热更 / 部署 / 不用>。原因：<一句话，比如「改了协议，协议代码在主程序里，只推热更不行」>
2. 客户端：<发 DLC / 出整包 / 不用>。原因：<一句话>
<两边都要动时>两边要同一次上线，否则<后果>。
现在进度：合入 ✅/❌；导表 #N ✅/⏳；活动 <ID> 要后台部署才出现（如有）；版本号不挡老包（如有）。
还要人做的：<谁> <做什么>。
```
没查证的那一项写「未核」，不凭印象下结论。

## 坑

- `jolt_verify.py` 回「触发失败: 任务不存在: excel」= 根本没触发，它回落报的 lastBuild 是别人的；合并自动排的构建按上面判据直接在 Jenkins 找（10-26 实证）。
- ☠ `--base/--head` 写 `HEAD` 或分支名时，工具在**主仓 `C:\x3-project`** 里解析，不是在你所在的 worktree 里。11-13 实撞：结论变成别人 17 个文件的「部署×整包」。worktree 里一律传**具体 sha**（`--base <sha>~1 --head <sha>`），并核对首行「N 个文件」等于自己改的文件数。
- 工具在 Git Bash 里打 emoji 报 `gbk codec` = 没设 `PYTHONIOENCODING=utf-8`。
- 配置表数据行里有引号，别整份丢给 csv 解析；表头 6 行用 csv、数据行逐字节 split（工具已这么做）。
- 「配置改了线上没变」三个先查：导表构建有没有带上合并；客户端列改了有没有出 DLC；玩家 DLC 号含不含（`x3_player_dlc_history.py <uid>`）。

## 关联

- 上游：`x3-config-mr`（提 MR、合后复核）· `x3-config-export`（导表）
- 下游：`test-env-prepare-x3`（beta 部署 / GM）· `x3-local-server` · `x3-feature-test`
- memory：`feedback_release_impact_server_vs_client.md` · `reference_x3_dlc_eligibility.md` · `reference_x3_kadmin_deploy.md` · `workflow_x3_auto_jolt_export.md`
