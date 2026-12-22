# MR 生效检查    249ce08c39c..2e99c69f7f7 → dev_festival（48 个文件）

- 目标分支对应环境：节日/功能分支：beta 没有现成镜像，测试走本地服；要上 beta 用内网 kadmin workflow 1295 建镜像（分支名不能带 /）

## 服务器
**要部署（停服更新新版本），只推 Hotfix 不够**：
- 链进服务端主程序的共享代码：`client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/CardGallaryBook.cs`
- 链进服务端主程序的共享代码：`client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/CardGallaryGroup.cs`
- 链进服务端主程序的共享代码：`client/Assets/Scripts/CSShared/Game/CardBookPrestigeProtocol.cs`
- 链进服务端主程序的共享代码：`client/Assets/Scripts/CSShared/Game/CardBookPrestigeProtocol.cs.meta`
- 链进服务端主程序的共享代码：`client/Assets/Scripts/CSShared/Game/CardBookPrestigeState.cs`
- 链进服务端主程序的共享代码：`client/Assets/Scripts/CSShared/Game/CardBookPrestigeState.cs.meta`
- 链进服务端主程序的共享代码：`client/Assets/Scripts/CSShared/Game/CfgExtension/CCardGallaryBookPrestigeCfgEx.cs`
- 链进服务端主程序的共享代码：`client/Assets/Scripts/CSShared/Game/CfgExtension/CCardGallaryBookPrestigeCfgEx.cs.meta`
- 链进服务端主程序的共享代码：`client/Assets/Scripts/CSShared/Game/DataModel/ShopCardGalleryData.cs`
- 配置表加/删列（CfgProtos 类在 CSShared，编进主程序）：`gdconfig/tsv/CardGallaryBook__CardGallaryBook.tsv`
- 配置表加/删列（CfgProtos 类在 CSShared，编进主程序）：`gdconfig/tsv/CardGallaryGroup__CardGallaryGroup.tsv`
（部署时一并带上的热更内容）：
- Hotfix 工程：`server/GameServer.Hotfix/PlayerMeta/ShopCardGallery/ShopCardGalleryMeta.Msg.cs`
- Hotfix 工程：`server/GameServer.Hotfix/PlayerMeta/ShopCardGallery/ShopCardGalleryMeta.Notify.cs`
- Hotfix 工程：`server/GameServer.Hotfix/PlayerMeta/ShopCardGallery/ShopCardGalleryMeta.Prestige.cs`
- Hotfix 工程：`server/GameServer.Hotfix/PlayerMeta/ShopCardGallery/ShopCardGalleryMeta.PrestigePeriod.cs`
- Hotfix 工程：`server/GameServer.Hotfix/PlayerMeta/ShopCardGallery/ShopCardGalleryMeta.cs`
- 改到服务端列 → 同步配置：`gdconfig/tsv/CardGallaryBook__CardGallaryBook.tsv`
- 改到服务端列 → 同步配置：`gdconfig/tsv/CardGallaryGroup__CardGallaryGroup.tsv`
- 改到服务端列 → 同步配置：`gdconfig/tsv/Reward__Reward.tsv`

## 客户端
**发 DLC**：
- ✅ 资源·DLC（22 个）：`client/Assets/Res/Config/Proto/CardGallaryBook.proto`、`client/Assets/Res/Config/Proto/CardGallaryGroup.proto`、`client/Assets/Res/Config/ProtoGen/AllTableDataMd5.txt`、`client/Assets/Res/Config/ProtoGen/CardGallaryBook.bytes` …
- ✅ 代码·热更（12 个）：`client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/CardGallaryBook.cs`、`client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/CardGallaryGroup.cs`、`client/Assets/Scripts/CSShared/Game/CardBookPrestigeProtocol.cs`、`client/Assets/Scripts/CSShared/Game/CardBookPrestigeState.cs` …
- 配置改到客户端列（线上客户端配置在 DLC 的 x3.config.ab）：`CardGallaryBook__CardGallaryBook.tsv`、`CardGallaryGroup__CardGallaryGroup.tsv`、`Reward__Reward.tsv`、`Text__Text.tsv`

配置表逐张（列标记 c=客户端 / s=服务端）：
- `CardGallaryBook__CardGallaryBook.tsv`：服务端+客户端；改 2 行；列 PrestigeBookRewards, PrestigeMaxRounds, PrestigeOpen；⚠️加删列
- `CardGallaryGroup__CardGallaryGroup.tsv`：服务端+客户端；改 22 行；列 RewardsFollow, RewardsFollowExtra；⚠️加删列
- `Reward__Reward.tsv`：服务端+客户端；改 11 行；列 DisplayOrder, DropPara, DropType, ID, ItemID, ItemType, MinNum, RewardID, 列1, 列2
- `Text__Text.tsv`：客户端；改 41 行；列 多语言

**结论：服务器 部署 × 客户端 DLC**（两边要同一次上线）

## 其他生效环节
- 导表构建：合并后再查

## 工具查不了、要人跟的
- 服务器部署什么时候做、谁做（节日/功能分支：beta 没有现成镜像，测试走本地服；要上 beta 用内网 kadmin workflow 1295 建镜像（分支名不能带 /））
- DLC 什么时候出；出完用 x3_dlc_has_fix.py 确认 DLC 号含本次提交
- 真机/本地服验一遍改动本身
