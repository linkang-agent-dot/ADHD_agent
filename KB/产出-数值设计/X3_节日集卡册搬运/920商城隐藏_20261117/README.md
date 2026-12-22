# 920 感恩鉴赏每日礼包：商城隐藏（线上玩家 2452423 一键购买错位）

**根因**：PackTypeInfo 2081001（MallType=9）把 920 放进了商城连锁页签。UIRecharge 对 mode5 统一打开通用三列 UICombinationPack，该界面每列大格数按 3735 写死（第 1 列 1 格、第 2 列 2 格）。920 三档有 2/3/3 个道具，放不下的被挤进无框小格。第 2、3 档图标发银，是旧布局把「前一档没买的后档」置灰了，金条被置灰后看着像银色，货币本身相同。内部验收走的是集卡册入口 UICardBookDailyPack，没走商城。
证据：玩家 DLC 4766→4793 递增无回退；UITape 11-16 20:28 显示 win=UICombinationPack、from=UIRecharge、res 4784。

**改法（用户定 A）**：PackTypeInfo 2081001 IsOn 1→0，照万圣 2020011 的隐藏法，保留行。MR !5716（df）。
**被否方案**：B（商城页签跳到 UICardBookDailyPack）；C（UICombinationPack 对平行链不置灰）。C 列为后续项：3735 线上也在用这个界面，有回归风险。
**发布**：服务端配置热更；客户端发 DLC（IsOn 为 cs 列）。

**实机（共享 Unity，32693，叠 PackTypeInfo.bytes 后已逐字节还原）**
- `1_shop_chain_after.png`：商城共 16 个页签，没有 920。连锁页签 124001 / 2009601 正常（相片墙首展礼包）。
- `2_cardbook_daily_after.png`：集卡册入口三档全尺寸带框，三个购买按钮都可点（未实际购买）。
- 还原回执：git status 原始字节与基线一致（sha 5ecba1c1，120 条），PackTypeInfo.bytes 回到 d4a0d91a，HEAD 42cf8fcaf8e，Unity 不在 Play、编译 0 错。

**master 同步（11-17）**：MR !5731（feature/920-hide-shop-master-20261117 → master，defcbf0ec48，基于 origin/master 232b7d88e48），用 row_sync 搬行。本地 ExportTable exit 0、0 error，日志 `D:\X3Worktrees\_920_master_export.log`。发布方式：服务器配置热更 × 客户端 DLC（server 代码不读 PackTypeInfo）。待 Maintainer 合。
