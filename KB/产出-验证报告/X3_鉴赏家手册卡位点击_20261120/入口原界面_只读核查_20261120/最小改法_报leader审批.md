# 海域藏品 → 原界面：最小改法送审

受众关心：批准后具体改什么、是否带入手册17行，以及影响范围。

**用户已定方向，不再等用户确认。现报 leader 审批下述最小实施范围，批准后才写游戏源码。**

## 推荐实施范围

恢复链路：**玩家信息 → 海域藏品 → 原普通册主书架 `UICardBookEntrance` → 原章节详情 `UICardBook` → 原卡片详情 `UIFirstGetCard`。**

海域藏品默认按现有普通入口规则选册：有普通册时选普通册，当前配置对应1081001；不会因本地上次选了节日册1081002，或新册排序优先，就在点击海域藏品后自动跳到节日专属UI。

这是恢复普通入口的最小方案：**保留1081002/AO106113的独立节日入口与黑金功能，不把1081002硬装进旧普通界面，不移除活动页签。**玩家在切册列表里主动选节日册仍按已有逻辑去节日专属界面；该行为与海域藏品的默认进入分开。此处写清预期供 leader 一次审批，不再交回用户重选方向。

## 只改2个C#文件，复用已有选册规则

行号基于已冻结 master `217f1a49f6b9` / df `c9f29fb577bb`；实施时按目标分支最新源重新定位。

|文件位置|拟改内容|原因|
|---|---|---|
|`client/Assets/Scripts/UI/CardBook/UICardBookEntrance.cs:450–475`|保留现有 `ResolveAutoBookId` 的事件抑制与 `GetCardBookIdAuto()` 调用；将后半段“普通册优先、无普通册时原样回退”抽成可复用的静态纯筛选方法，例如 `ResolveOrdinaryEntryBookId(int autoBookId)`，原方法改调它|不复制第二套排序/节日判据；无参任务GO入口行为不变；不触碰51ee的显示/大奖预览修复|
|`client/Assets/Scripts/UI/Player/UIPlayerInfo.cs:421`|将 `curBookId` 取值改为上述筛选方法包裹 `CardMgr.Instance.GetCardBookIdAuto()` 的结果|当前缺口就在这里：自动结果当成显式节日册传给Entrance，绕过既有过滤|
|同一 `UIPlayerInfo.cs:422–445`|保持显式传最终 `curBookId`，原新册提示继续使用同一个最终ID，无需另改提示分支|避免“显示普通册、提示却按节日册已打开”不一致；提示仍只提供主动切册，不自动打开节日UI|

拟议核心差异：

```csharp
// UIPlayerInfo.OnBtnCardBookTrigger：同一个最终册号驱动窗口和新册提示
int curBookId = UICardBookEntrance.ResolveOrdinaryEntryBookId(
    CardMgr.Instance.GetCardBookIdAuto());

// UICardBookEntrance.ResolveAutoBookId：原try/finally抑制事件保持
return ResolveOrdinaryEntryBookId(auto);

// 新静态方法只搬已有过滤，不改策略/配置/全局当前选册
public static int ResolveOrdinaryEntryBookId(int autoBookId) { /* 原462–474行 */ }
```

仅剩节日册且确无普通册时，保留原有回退到节日册的兜底；不新增空页/报错/强制册号设计。当前普通册1081001永久开放；正常配置下海域入口会落到旧普通主书架。若后续要连“主动切节日册/无普通册兜底”都禁用，应作为明确增量，而不在本次静默扩改。

不改 `CardMgr.GetCardBookIdAuto` 全局实现、不硬编码1081001、不回退整条51ee、不改 `UICardBookFestival` / `FestivalAlbumNavigation` / `UICardBookDailyPack` / AO106113配置。这样不会重引入51ee已记录的“旧界面加载节日美术导致黑字/标题不兼容”，也不改变黑金资格购买入口。

## 手册17行：本方案不并

原详情 `UICardBook` 使用自己的卡位实例，静态引用与手册不同：

- 双支 `UICardBook.prefab:4505` 的 `MiniGameCardItem` 为 `6640459219809065762`，`TriggerListener` 指向 `3875999334782191121`，非0。
- 对应监听组件在`:4531`，与卡位组件属于同一GameObject，脚本确为 `EventTriggerListener`；双支prefab字节SHA一致。
- `UICardBook.cs:177–179`给该卡位组件刷新数据；`MiniGameCardItem.cs`原生Start注册点击后打开 `UIFirstGetCard`。静态证据见 [原详情卡位绑定静态核实.json](原详情卡位绑定静态核实.json)。

因此，**修手册自身嵌套实例的17行不服务于这条恢复后的旧流程，建议不并入本次修复，!5944 / !5941继续Draft。**本轮没有共享Unity新鲜实测，不能把“引用正确”写成“原界面已走通”；审批实施后，在旧流程实机验首格、其他格、翻页通过，即按此不并。若旧详情实测另有问题，只针对旧详情的新根因修，不照搬手册补丁。

独立节日入口仍可进手册，因此手册原点击缺陷本身没有被此次入口修复消除；它继续作为已知、暂停处理的问题，不宣称全局都修好。master此前被他人合入的!5940旧3行不靠整并!5944处理；若 leader 要清理，可将撤旧3行独立审批，不捎带17行。

## 批准后的验证与提交

1. 自有稀疏WT，分别针对master/df当前目标做上述小改；双支离线编译留日志，不触发远端构建。
2. 创建本轮独立GUI验收记录，先登记真实路由/绑定排查。共享Unity仍归B，等leader安排交接；本次方案审批不等同于允许改共享主仓C#或重编。
3. 批量实机验证：预先选择节日册后从海域藏品进入仍落旧普通主书架；从旧主书架点章进 `UICardBook`；首格/其他格打开正确详情；翻章、返回、无参任务GO、新册提示、主动切册；AO106113手点页签/日历入口、HUD组宿主各按原行为。测试只验证浏览/跳转，不发送许愿、不支付或领奖。
4. 旧流程新鲜实测通过后，提交两分支最小修复MR，原手册两MR保持Draft。未获Unity交接时只报“已改/编译通过、实机待交接”，不把文档/静态绑定当实机通过。

本轮实际只新增静态绑定证据与本方案文档，没有写游戏代码、占Unity、编译、提交或推送。完整a/b/c与截图沿用 [核查报告](核查报告.md)。
