## 问题
公会远航赛（AO 109401）比赛结束后的展示期（ActvEndShowTime 内），从活动中心「Tavern Events」页签进去，排行区一直显示「No players ranked」。

## 原因
- AO 109401 配了 `RankID=2094`（联盟榜），所以 `MainRankID>0`。
- 活动中心取页签界面时调用 `ActivityMeta.GetActivityUIType(id, checkActvEndShowTime:true)`。展示期内，只有 **UIOverride 配出来的类型**实现了 `IActvEndShowSelfHandled` 才保留自己的面板，否则一律换成通用的 `UIActvEndShowMain`。
- 远航赛没配 UIOverride，它的主面板 `UIActvGuildRegatta` 来自 `ActivityGuildRegattaCondition.GetActivityUIType()`，所以被换掉了。
- 通用窗 `UIActvEndShow.Show` 调 `ReqPullRankList(2094, 活动实例ID, …)`，把活动实例 ID 当榜 ID。远航赛的榜 ID 是组号 groupId（公会榜）/ 盟内 personalRankId（个人榜）（见 `UIActvGuildRegattaRank`），所以拉回来永远是空榜。
- 主城 HUD 入口走 `TryOpenStandaloneActivityWnd`，不经过这个分流，所以那边正常。

## 改动（2 个文件，+11/−1）
1. `UIActvGuildRegatta` 实现 `IActvEndShowSelfHandled`。它的展示期处理本来就做好了：`EnterEndedMode` 只留本期功勋嵌入页，藏掉航道 / 去做任务 / 页签；倒计时走 `SetActivityBaseInfo`；节点奖励服务端展示期本来就允许领（`allowEndShow`）。
2. `ActivityMeta.GetActivityUIType` 展示期分流：在原来的 UIOverride 判断之后加一条，没配 UIOverride 时，本类型主面板实现了这个接口也认。
   - 原有唯一实现者 `UIActvTurtleWeek` 走 UIOverride，不受影响。
   - 其他没实现接口的活动行为不变，依旧 opt-in。

## 验证
- 离线 Roslyn 编译 GameMainLogic：改前改后报错逐条一致（master 基线本身有 185 个预编 dll 不同步的旧错），两个改动文件 0 错。两个文件分别注入假错（含 `ActivityMeta.cs` 方法体内）都能被报出。
- **未做**：Unity 真编译、实机在展示期打开活动中心远航赛页签。共享 Editor 当前被占用，合并前需要实机验一遍。

## 发布方式
- 服务端：不涉及
- 客户端：DLC（两个文件都在 GameMainLogic 热更程序集，没有改 prefab / 协议）
- MESSAGE_VERSION：不涉及
