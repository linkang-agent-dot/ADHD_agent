# X3 链式礼包真实重拍简报

## 目标

把 `origin/master` 的付费链式礼包改为真实 ChainPack 状态截图；同一条 ChainPack 的不同付费档位合并在一张专用界面里，免费独立礼包不纳入审核页。

## 真源与范围

- Pack：`origin/master:tsv/Pack__Pack.tsv`
- ChainPack：`origin/master:tsv/Pack__ChainPack.tsv`
- master SHA：`a23ab472cd25f82f24eff6bcd8d0e5b15de04659`
- 正式范围：`ChainPack.IsOn=1` 且至少含一个 `Pack.IsOn=1` 的付费 `PackType=11` 礼包。
- 免费口径：`Price` 与 `GemPrice` 同时为空。
- 当前清单：165 条 ChainPack；mode 0/1/2/3/4/5/6/7/8 均覆盖。

## 真实触发链

1. 对 ChainPack 的首档 Pack 执行服务端 `gmopengiftntf <firstPackID>`。
2. 客户端必须存在真实 `GiftInfo`，且 `GiftInfo.ChainCfgID == ChainPack.ID`。
3. 使用该 `GiftInfo` 进入 `UIHelper.PushPopupPackCommon` 的真实 mode 路由。
4. 等待界面及异步资产稳定后截取 1080×1920 原图，再生成 WebP 审核图。

## 单图通过条件

- GM 指令已发送，真实礼包实例存在。
- `ChainCfgID` 与目标 ChainPack ID 一致。
- 展示窗口与 mode 路由一致：
  - 0 `UIChainPack`
  - 1 `UIRecharge`
  - 2 `UIMechaStaircasePack`
  - 3 `UIMultiTierPack`
  - 4 `UITieredPack`
  - 5 `UICombinationPack`
  - 6 `UIStepChainPack`
  - 7 `UIMemoryCardTierPack`
  - 8 `UIChainPackFullScreen`
- 截图不是 `UIPackCommonPop` 通用假弹窗。
- 背景、角色/皮肤、档位奖励、价格与按钮均完成加载；不存在明显空白资源位。
- PNG 文件存在且尺寸为 1080×1920，落盘稳定后才转 WebP。

## 失败处理

- 不覆盖旧候选图；失败项写入进度文件并保留原图。
- 不通过修改 `GiftInfo.cfgID` 伪造礼包状态。
- inactive ChainPack 或无法创建真实实例的 PackType=11 行单列为未映射项，不混入已通过截图。
