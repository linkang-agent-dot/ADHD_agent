# 圣诞打飞艇 NIKKE 版 Stage 1 交付报告

**已推送独立分支并创建 [Draft MR !7210](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7210)。** 服务端、客户端运行程序集和 Editor 生成器均离线编译通过。活动默认关闭。16 段原视频符合 1620×1920 SBS 技术规格，但超出仓库移动端视频门槛，因此原片和视频 DK 留在本地叠加包。

- Worktree：[xmas-cannon-nikke-df-20261212](E:/X3Worktrees/xmas-cannon-nikke-df-20261212)
- 分支 `feature/xmas-cannon-nikke-df-20261212` → `dev_festival`
- 提交 `6d499f10fac85c31e6499169c4d4615b188b17ab`，落地圣诞炮击 Stage 1 客户端、服务端与默认关闭配置
- 远端分支、MR head 与本地提交 SHA 一致。GitLab API 返回 `draft=True`、`target_branch=dev_festival`，主线仍指向开工时的 `a2f2a056784`。Worktree 干净。

## 模块进度

| 模块 | 状态 | 交付范围 |
|---|---|---|
| 服务端协议 | 已完成 | 批量开火、状态查询、齐射、换装和飞艇状态推送。服务端截断超速批次、校验弱点版本，并用请求序号防止重复扣弹。 |
| 服务端玩法 | 部分 | 本服共享血量、击沉串行结算、撤离与刷新、改造舰、每发掉落、幸运池、弱点五击换位、连击、齐射扣能源、炮手经验与自动升阶已接入。日榜和总榜接入本服 Rank，日榜按日清分。活动结束或离线玩家的奖品补发、重启恢复和正式发奖流程待补。 |
| 配置 | 部分 | 新增 `ActvCannon`、`ActvCannonTarget` 和 Reward、Item、Pack、Rank、Text 占位行。`Enabled=0`、活动 `IsOn=0`、三档礼包 `IsOn=0`，无开放排期。榜奖档位、特权发货接线和其余语种待补。 |
| 客户端 | 部分 | 已写入起身播完才开火、双缓冲 0.1 秒淡化、人物遮挡、冷发射和空中点火、奖励栏、连击、齐射、幸运值、升级横幅、排行与换装。船体命中采用近似判定。自动炮击、主动购买、完整套装确认表现和美术还原留待后续。 |
| 资源与 prefab | 部分 | 分支含 8 张新图及复用的能源图标，共 9 个已校验 DK。16 段视频与对应 DK 保存在本地。已交付 JSON 和 Editor 一键生成器，prefab 生成及实机验收属于 Stage 2。 |

## 离线验证

| 验证 | 命令与结果 |
|---|---|
| 服务端 | `dotnet build server/GameServer.Hotfix/GameServer.Hotfix.csproj -v q -p:NuGetAudit=false` → exit 0，`2776 个警告`、`0 个错误`。[日志](E:/CodexTemp/xmas_cannon_stage1/server-build.log) |
| 客户端与 Editor | `python -X utf8 E:/CodexTemp/xmas_cannon_stage1/offline_compile.py` → `GameMainLogic sources=8014 exit=0 errors=0`、`GameMainLogic.Editor sources=330 exit=0 errors=0`。使用异族大富翁的 Roslyn 离线方式，补齐了分支锁定的 TGS SDK 6.12.8 和相关程序集。[结果](E:/CodexTemp/xmas_cannon_stage1/client-compile.json) |
| 协议与导表 | `dotnet run --project server/Tools/ProtogenCli/ProtogenCli.csproj -v q -- <worktree>/client` → `协议生成完成`。在导表目录运行 `python -X utf8 ExportTable.py` → exit 0，`protoc 编译成功`、`generate localization bytes success.`。回读分支二进制确认 `Enabled=0`，活动 `10072513` 未导出。Stage 2 本地开启副本也已导表并回读通过。[分支日志](E:/CodexTemp/xmas_cannon_stage1/export-branch.log) · [本地开启副本日志](E:/CodexTemp/xmas_cannon_stage1/export-stage2-overlay.log) |
| DisplayKey | `python -X utf8 .agents/skills/displaykey/scripts/displaykey_gate.py --pre-build --ref HEAD` → exit 0，`BLOCKING: 0`，有 3 项既有告警。分支新增的 9 个 DK 均核对了 GUID、路径和导表白名单。[日志](E:/CodexTemp/xmas_cannon_stage1/dk-pre-build.log) |
| 视频 | `ffprobe` 确认 16 段为 H.264、1620×1920、无音轨。首帧抽检确认右列上半有遮罩、下半近黑。原片合计 26,186,178 字节，每帧 12,240 宏块，高于仓库上限 8,192，其中 6 段还超出码率门槛。[原片与 DK 叠加包](E:/CodexTemp/xmas_cannon_stage1/stage2-local/video-original-overlay) |

## 新分配的 ID

| 类型 | 编号 |
|---|---|
| 活动 | `ActvType 513`，`ActvOnline 10072513`，`ActvCannon 51301`，`ActvCannonTarget 513001` |
| 道具 | `9820091` 冰晶炮弹，`9820092` 齐射能源，`9820093` 金色雪花。复用 `1119` 圣诞糖果。 |
| 奖励、礼包、排行 | Reward 组 `5130001–5130006`、`5130011–5130013`，Reward 行 `5130101–5130112`，礼包 `251301–251303`，每日榜 `105130`，总榜 `105131` |
| 协议 | `StateReq/Ack` `3034280690/3033988685`，`FireReq/Ack` `3886547227/3886255222`，`SalvoReq/Ack` `1052480632/1052188627`，`EquipReq/Ack` `4125852663/4125560658`，`TargetNtf` `125609454` |
| 协议数据 | `CannonWeakPoint` `2906120611`，`CannonTargetState` `982686599`，`CannonPlayerState` `2104655443`，`CannonShot` `2276116151`，`CannonShotResult` `3391229536`，`ActivityCannonData` `1552941018`，`ActivityItem.cannonData` 字段号 `87` |

以上编号已对拉取的 `origin/dev_festival` 和 `origin/dev` 查重。`ActvType 513` 在 Draft 中占位，正式登记待办。

## 待数值定稿

- 飞艇基础血量、存续时长、击沉和撤离后的耐久变化、改造舰倍率，以及每发伤害和套装加成。
- 免费炮弹和补给产消、每发掉落权重、十发补给、击沉与撤离参与奖、尾刀奖和幸运池投放。
- 三档特权的价格、炮弹和能源数量、等级及自动炮击权益。当前 `$9.99`、`$19.99`、`$49.99` 均为关闭的价格占位。
- 日榜和总榜的分段奖励、分数门槛、皮肤与航迹期限、铭牌和邮件模板。

## 需拍板与 Stage 2 交接

- **视频规格。** 原片保持 1620×1920。需要确定移动端发行版的分辨率、帧率和码率，再将视频与 16 个 DK 正式入库。分支视频字段留空，Stage 2 本地导表副本仍带完整视频字段。
- **多人幸运池。** 当前骨架按每艘最多一位赢家实现，以参与者最高幸运值控制当艘触发率，再按幸运值加权选人。多人开奖和离线到账口径待确认。
- **Stage 2 叠加。** 按 [客户端文件清单](E:/CodexTemp/xmas_cannon_stage1/stage2-client-files.txt) 和 [服务端及配置清单](E:/CodexTemp/xmas_cannon_stage1/stage2-server-config-files.txt) 叠加源码、Shader、图片和注册文件，再叠加 [视频原片与注册](E:/CodexTemp/xmas_cannon_stage1/stage2-local/video-original-overlay)。在 Editor 的 `Tools → Xmas Cannon → Build Window` 生成 prefab。独立本地服可用 [开启副本 ProtoGen](E:/CodexTemp/xmas_cannon_stage1/stage2-local/export/ProtoGen) 中的活动 `10072513`，测试道具为 `9820091` 和 `9820092`。

【进度】线：圣诞打飞艇 NIKKE 版 Stage 1｜完成：双端离线编译、导表和 DK 检查通过，Draft MR 已推送并核验｜产物：https://git.tap4fun.com/x3/x3-project/-/merge_requests/7210｜等你：移动端视频规格、多人开奖口径与 Stage 2 派单