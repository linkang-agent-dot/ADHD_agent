# MR !6177 复审

用户关心：Draft 是否真实生效，这次折扣券速修是否还有应先修的回归。

审查提交：18b7b266f93724773b4a294c91cbae9e0c99305d；目标 master。只读审查，没有改业务源码、发 MR 评论、撤 Draft、合并或部署。

## Draft

本轮两次读取 GitLab REST API：title 以 Draft: 开头，draft=true、work_in_progress=true、detailed_merge_status=draft_status、has_conflicts=false。草稿真实生效。历史单 WIP: 标题但 draft=false 的问题本轮没有复现。自动审查 note 907843 确实已执行，但只看 diff；不能代替调用链审查。

## P2：赠送月卡的购买上下文丢失，新的价位回读会启用本应禁止的折扣券

定位：[UIGoldBrickShortageDialog.cs:135–138](https://git.tap4fun.com/x3/x3-project/-/blob/18b7b266f93724773b4a294c91cbae9e0c99305d/client/Assets/Scripts/UI/Gift/UIGoldBrickShortageDialog.cs#L135)。

触发条件：赠送月卡 30001、付款人持有月卡券 999998、金砖不足后在弹窗中转现金。原始 Data.ExtraInfo 保留 beGiftPlayerID>0、useDiscount=false、价位107；弹窗 OnShown 的普通 Show(Data.GiftID) 没有把受赠人交给按钮（第69–80行），按钮 Refresh 按受赠人0判定可以用券，产生 useDiscount=true、realPackPrice=105。

本 MR 新增 ResolveCurrentPurchase 第135–138行把按钮这两个字段覆盖进原始赠送请求，受赠人仍非0，因此转现金请求变成了“赠送 + 用券”。第141行还会占券。父版直接使用 Data.PackPriceId/Data.ExtraInfo，不会发生此次字段覆盖。

依据：客户端 GiftMeta.CheckCanUseDiscount 第1522–1524行明确禁止赠送用券；UIBtnPurchase.Refresh 第321–329行依赖 ExtraInfo.beGiftPlayerID；服务端 CheckCanBuyGift 第1820–1826行也有同一禁令，但现金入口 BuyGiftInCashMode→DoPlatformPay→SDK 发货并不调用它，HandleGiftReward 第3027–3052行会扣券，然后第3066–3076行进入赠送发货。master 配置的30001：Gift=1、Allowance=100、Price=107；Allowance100对应券999998与折后价105。

建议：弹窗初始化按钮时保留完整购买上下文，至少为赠送路径使用 ShowDonatePack；读取/覆盖用券状态前按原始 beGiftPlayerID 验证，避免把自己的购买资格套到赠送请求。

## 验证和边界

从该提交原样抽取 ResolveCurrentPurchase 方法体，用 PowerShell Add-Type 编译执行依赖隔离探针，见 resolver_probe.cs、probe_source.json、probe_result.txt。自购用券和自购原价两个控制例符合预期；赠送例实际输出 price=105/useDiscount=True/recipient=12345/hold=True，违反赠送不用券规则。探针执行的是实际方法体，UI输入由上述源码推导；没有在Unity中打开赠送入口、没有真实SDK支付、没有线上订单验证。

已展开客户端弹窗/按钮/现金支付、服务端支付回调/正常与超限发货/赠送发货链路。MR描述已列出的勾选行不显示、价位绑定与积分安全等遗留保持原边界，本次没有修复。服务端已付款缺券照发属于本MR明确选定的业务策略。

## 接管

先修赠送上下文回归，再补一条“赠送月卡→金砖不足→现金”回归。保持Draft，合并由用户决定。本轮只确认上述参数回归，不宣称游戏全链路已复现或已修。
