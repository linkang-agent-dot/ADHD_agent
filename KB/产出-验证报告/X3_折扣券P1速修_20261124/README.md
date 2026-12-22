# 折扣券 P1 速修 · 实机验证（2026-11-24）

> 最新状态（11-25）：master !6177已合；106服已完成今日16:51热更，线上MD5→提交和客户端DLC仍待确证。见 [发布核查_20261125](发布核查_20261125.md)。下文Draft状态为11-24历史。


接手人关心：改了什么、为什么、在哪验过、MR 在哪、还剩什么。

## 改动（为什么这么改）
| # | 问题 | 改法 | 文件 |
|---|---|---|---|
| 1 | 已付款折扣单到账时券已不在（并发同券 / 期末回收后到账 / 转现金后券被占）→ 1010042 拒发，钱收了不发货 | 有 paidOrderID 且配了 Allowance：照发、不扣券、不返券、钉钉告警带订单号；超发路径同口径（Warn，测试约定该路径不打钉钉）；未付款/未配 Allowance 仍拒 | server `GiftMeta.cs` HandleGiftReward / DeliverPaidOrderOverLimit |
| 2 | 团购计分期上面那单每 5 秒重试、吃新券 | 根因同 1：`IsUnionRechargeBargainEffectScope` 下 rewardErr≠0 抛异常；1 修后不再报错 | 同上 |
| 3 | 金砖不足弹窗下单用首次点击传入的价位/useDiscount，弹窗内改选后显示≠实扣 | 取弹窗购买按钮当前 useDiscount+realPackPrice；转现金用券重新占本地券 `HoldClientDiscountItem` | client `UIGoldBrickShortageDialog.cs`、`GiftMeta.cs` |

被否方案：缺券时拒发并退款（平台不会自动退款，人工成本高）；缺券记欠账扣回（要新存储字段→要部署，速修不做）。

## MR（均 Draft、can_be_merged，合并由用户定）
- master !6177 · dev !6178 · dev_festival !6179（同一提交，分支各编一次）
- 生效：服务端 Hotfix 热更 + 客户端 DLC；无协议/配置改动

## 实机证据（本地服 3080 + 共享 Unity，测试号 32693，`server_cases/`、`shots/`）
- 修前 baseline_missing：delivered=False，日志 `discount item 1278 is not enough` + `paid order not fully delivered errCode=1010042`
- 修后 fixed_missing：delivered=True、券 0→0、链档 0→1、钉钉告警行
- fixed_withcoupon：扣券 1 + CouponRebate 返券；fixed_overlimit_missing2：超发照发 + Warn
- 弹窗：`1_dialog_coupon_on.png`($3.99) → 取消用券后下单 `SdkBuyProduct 105` / BuyGiftReq useDiscount=false 无扣券；反向 `3_reverse_dialog_off.png`($9.99) → 改用券后 `SdkBuyProduct 106` / useDiscount=true / ReduceItem 1278 + 返券 / 本地 hold 1278
- 还原：Hotfix 三件套 SHA 回原（加载代码指纹=0）、源码 SHA 一致、主仓 status 24 条不变、Unity 编回原代码；金砖 9842043、1278=20、购买模式 1 已复原。测试号链式礼包 3791100/101/107/102、207104/106 已被买掉（不可逆，测试号）

## 遗留
- ⚠️ 实机发现：金砖不足弹窗里「使用折扣券」勾选行不显示（只剩价格按钮），玩家在弹窗里只能经二次确认框改选；未修。
- 相关测试 2 条在原分支即失败（PlayerInitiatedBuy_StillRejectedByLimit、PrepareAndCancelPaths…），与本改动无关。
- 排查报告其余 P2/P3 见 `KB/_自动流水/BUG排查/20261124_折扣券类双倍券BUG排查/README.md`。
- 临时 WT `C:\x3wt\discount-p1-master`（当前在 fix/discount-coupon-p1-dev）与 `C:\x3wt\p1_verify` 备份保留，未经确认不删。
