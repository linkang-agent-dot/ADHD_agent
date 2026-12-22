---
name: feedback-release-impact-server-vs-client
description: "X3 改动的发布方式必须拆成服务端(Hotfix/部署重启)和客户端(DLC/整包)两项分别查证再写，禁止笼统说\"要整包\""
metadata:
  node_type: memory
  type: feedback
  originSessionId: 94396315-f644-4c89-a44b-3a73b0d44e46
  modified: 2026-10-26T07:01:47.359Z
---

报「这次改动怎么发」时，服务端和客户端分开判，各自查证后再写进 MR 描述 / 汇报：

| 维度 | 选项 | 判据 |
|---|---|---|
| 服务端 | 推 Hotfix 就够 / 要部署新版本重启 | 改动只在 `*.Hotfix` 工程 = Hotfix；动了网络协议（cspb 在主程序）或非 Hotfix 工程 = 部署重启 |
| 客户端 | 发 DLC 就够 / 要出整包 | 跑 `KB\方法论\tools\x3_dlc_eligibility_check.py --base <线上母包sha>`，规则见 [[reference-x3-dlc-eligibility]] |
| 老包兼容 | MESSAGE_VERSION 升号会不会挡老包 | `ServerBoot.cs` 的 msgVer 比对受 `ENABLE_CHECK_MSG_VERSION` 控制（10-26 查：默认 false，仓内无处打开） |

**Why:** 2026-10-26 远航赛个人榜改协议，我拿本地服笔记「协议在主程序要整服重编重启」套线上，写成「要跟整包发」进了 MR !4350 描述，合并时还是错的；用户追问「整包和部署是两个事」才查 DLC 规则，实际=服务端部署重启+客户端发 DLC。「整包」=客户端安装包，「部署」=服务端，两个词不能混用。

**How to apply:** 直接调 skill `x3-mr-effect-check`（工具 `x3_mr_effect_check.py --mr N` 自动按下表判）。 改动涉及协议 / 客户端代码 / 服务端主程序时，提 MR 前把上表三行写进描述；没查证的那一行写「未核」，不凭印象下结论。关联 [[project_x3_alliance_mobilization]]。


**☠ 服务端「能不能热更」先看改动落在哪个程序集（2026-10-28 节日集卡册实证）**：`server/GameServer/CSSharedGame` 是 junction → `client/Assets/Scripts/CSShared/Game`（含 DataModel），编进 **GameServer 主程序**；只有 `CSSharedHotfix/**` 和 `GameServer.Hotfix/**` 进 Hotfix dll。⇒ 给 `CSShared/Game/DataModel/*Data.cs` 加字段 / 改 `CSShared/Common/Cfg/CfgProtos`（配置表加列）= 服务端只能停服整编，单推 Hotfix 会缺字段。客户端侧 CSShared 在 GameMainLogic（HybridCLR 热更程序集）里，可走 DLC。判据：`(Get-Item server\GameServer\CSSharedGame -Force).Target`。

## 2026-10-29 补：客户端和服务端读同一张配置时，先 DLC 后热更
- 线上客户端配置在 DLC 的 x3.config.ab 里，服务端靠配置热更，两边生效时刻不同。改「客户端会显示出来」的数值（如远航赛任务格 (+N%) 加成）时：先热更服务端 = 显示 > 实得（玩家觉得被坑，❌）；先发 DLC = 实得 ≥ 显示（可接受）；最好同时。
- master 配置 MR 合并后，任何人为别的需求做的线上配置热更都会顺带把它带上 ⇒ 这类 MR 临近打 DLC 再合，或合后提醒热更负责人。打 DLC 前用 `x3_dlc_has_fix.py --fix <合并提交>` 确认已包含。实例：远航赛去活跃度加成 master !4612。

## 2026-11-02 补：改排行榜门槛（RankCfg）= 游戏服、Center、客户端 DLC 三处各自生效
- 万圣弹珠榜 !4774（6c51b914ab0，10-30）：本服榜 2033 由游戏服判，10-30 19:16 游戏服热更含 RankCfg.bytes 就生效；**跨服榜 2032 由 Center 判**，Center 没热更也没重启 ⇒ 玩家 171400 分仍「未上榜」（门槛实际还是旧的 250000）。客户端显示走 DLC（4704 起含），玩家母包回退时又显示回旧门槛。
- 判法（logcli prod，单次跨度 <25h）：游戏服 `{env="prod",type="app/v1",module="PlayService",serverid="<服>"} |~ "ReloadAllLoadedCfgByFilenames"` 看文件列表里有没有 RankCfg.bytes；Center `{env="prod",type="app/v1",module="CenterService"} |~ "Reload Start|ReinitCrossRankCondition"` 没有输出 = 没热更（☠别搜裸 ID「2032」，会匹配一堆 playerId/计数）。客户端用 `x3_dlc_has_fix.py --fix <提交>` + `x3_player_dlc_history.py <uid>`。
- 热更 Center 前提醒：会顺带 master 上所有未上线的配置；调低门槛后，之前被拒的玩家要再上报一次分数才进榜。验证：GM `GMReinitCrossRankCondition <rankType>` 看 minVal。
- ☠`x3_player_dlc_history.py` 不能用 `python -I` 跑（requests 装在用户 site-packages，-I 会报 No module named 'requests'）。
- 11-07 万圣弹珠结算：跨服榜 2032 结算时已按 15 万门槛（Center 后来吃到了）；但**本服榜 2033 整榜漏发**=代码漏洞（跨服镜像 CheckCanHaveRank 不认 Marble），非配置/热更问题。结论档=`KB\_自动流水\BUG排查\X3_万圣弹珠本服榜2033漏发_20261107.md`
