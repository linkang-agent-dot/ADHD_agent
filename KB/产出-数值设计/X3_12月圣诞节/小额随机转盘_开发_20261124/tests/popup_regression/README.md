# 转盘弹窗与Hub刷新离线回归

运行：`dotnet run --project PopupRegression.csproj -c Release`。链接自有WT内生产`WndMgr.Push.cs`，非Unity替代品。

Guard.cs与HostPredicates.cs是13:11本次生产方法/表达式的冻结提取；先比对E盘regression-results.json中的源SHA，代码变化后须重新提取，不能拿旧测试证明新源码。21项覆盖旧队列复现、转盘期间101108排队、离开补弹一次、普通礼包场景及自动刷新保留条件；不验证Unity动画或真实支付。原生生命周期/图像仍须新档期。
