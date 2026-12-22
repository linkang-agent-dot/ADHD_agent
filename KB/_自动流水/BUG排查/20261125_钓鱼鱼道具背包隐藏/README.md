# 钓鱼鱼道具背包隐藏：整单作废，保留调查及功能分支

当前决策：leader转达用户“钓鱼那个力总再改了，先不用改”，10:03客户端方案放行作废，问题归力总。本窗不再改源码、推送或提MR；已经推送的独立功能分支及worktree保留，等用户处置。用户后续纠正“先做双倍券”为“先做小额转盘开发”，双倍券未启动，小额转盘原开发窗已唤醒执行第三轮。下述暂停记录是前一阶段记录。

2026-11-25 最新：用户明确“钓鱼先不做了，有人做了，等会他的MR提了之后监控一下，先做双倍券”。本窗停止钓鱼开发、不提MR、不合入、不发布。下面原调查/待放行文字保留为此前记录，不代表当前没有改动。

暂停前已获10:03客户端方案授权，完成单文件 `UIWarehouse.cs` +13行：按当前鱼配置生成临时池化集合，仅过滤背包列表。commit `32c001d15661ca6163d6a3cc7e567756e81ae25a` 已推送到 `fix/fishing-fish-hide-bag-df-20261125` 并获 PUSH-VERIFY 确认，未进入df/dev/master，未建MR。WT保留、不删除。

全量csc 7,776源，exit0、0错误、308警告；候选树 `aa199905f22b3d74f3427c40fa5097371de87890` 与commit树一致，完整源快照及日志在 `D:/CodexEvidence/FishingBagHide_20261125/full_compile/`。64鱼真实列表片段离线回放改前64→改后0，原数量读取64/64保持；见 `离线列表对照.md`、`离线列表验证.json`。这些使用合成库存，不是实机证据。共享Unity未操作，GUI台账已按用户要求暂停，未标完成。

边界：只改列表时，新鱼仍会触发现役 `ReadDataNewItem` 红点，进入道具页后清除；已回报leader，未擅自扩大到红点。对方的新MR尚未取得；后续监控以其实际MR为准，不推进本分支。

用户关心：鱼从通用背包中隐藏，同时钓鱼鱼篓、数量、交单及计分保持正常。

## 当前结论与下一步

2026-11-25 本轮只读调查确认不能通过现有 Item 字段安全实现。按 leader 09:52 派单第 5 条，停在客户端方案并已通过 dispatch 回报，等待 leader 转用户。没有修改配置或客户端源码，没有提交、推送、MR、导表、服务端热更或 DLC 发布。

建议在 `UIWarehouse.RefreshContent` 组装背包显示列表时，排除 `CActvFishingGameFish.Instance.Configs` 中的 `ItemID`。按钓鱼配置识别鱼，不写死 ID 范围；不改全局 `StorageMeta`、库存存储类型或钓鱼业务计数。客户端修改获准后再实现并核实 DLC 资格，发布另外等待 leader。纯服务端热更不能改变现有客户端列表过滤逻辑。

另一条路线是新增通用背包隐藏字段并让客户端消费，涉及配置结构及生成类，改动更大，本轮未采用。不要改 `Type`、`UseType`、`IsDelete` 或沿用 P2 的 display_labels 经验来伪造隐藏开关。

## 已亲核的机制

- `client/Assets/Scripts/UI/Warehouse/UIWarehouse.cs` 的 `RefreshContent`：调用 `StorageMeta.GetStorageItems(curType)` 后，循环只过滤 null、`ResID.GOLD_BRICK`、AC 场景白名单，再加入 `mItemDatas`。已分别读取新鲜 `origin/dev_festival` 与 `origin/master` 的该段源码。
- `client/Assets/Scripts/Entity/Player/Storage/StorageMeta.cs` 的 `GetStorageItems`：返回原 `storageData.items`，不按 Item 隐藏属性过滤。
- `Item__Item.tsv` 的 43 列表头：没有背包可见性开关；`IsDelete` 为删除，`UseLabels` 为背包使用范围。
- `client/Assets/Scripts/UI/Warehouse/UIItemInfo.cs`：`UseLabels == "NONE"` 只隐藏使用、数量和跳转按钮，无法去掉背包格子。
- 现役隐藏对照为金砖 `1700`：`UIWarehouse` 对该 ID 显式 `continue`，并非配置字段。
- `client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.FishingGame.cs`：`GetFishingGameFishCount` → `GetFishingGameItemCount` → `StorageMeta.GetItemNum`；仅修改背包显示列表不会改该计数链。交单检查也使用该计数。此为源码核实，尚未做候选实机回归。

## 鱼清单与分支基线

鱼集合以 `ActvFishingGameFish.ItemID` 为准，共 64 个：

| FarmID | 鱼 ItemID | 数量 |
|---|---|---:|
| 21760001 | 9201038～9201069 | 32 |
| 21760002 | 9201092～9201123 | 32 |

逐鱼名称、活动来源与引入历史见同目录 `调查结论.md`。当前 AO 为 `10072106` → Cfg `21219100` → Farm `21760002`（幽蓝深渊）；另一组为 Farm `21760001`（碧海渔场）。鱼饵、海螺、鱼币 `9201070/9201071/9201077` 不属于本次隐藏清单。逐名和历史由调查员核实；主线程亲核表头及关键背包/计数代码。

本轮 fetch 后基线：df `28620f1232d9dd6f83531893ac5adeec817265df`；dev `ae03ebf16fa3545de5f4951afcea70d16689c827`；master `be8494d0162370abf210f233ed15a8ff7cb1d268`。调查员报告三线均存在同一鱼清单；逐行核对附件由调查结论索引。

## 已准备与待验证

- 自有稀疏 worktree：`C:/x3p-wt-fish-bag-hide-df-1125`，分支 `fix/fishing-fish-hide-bag-df-20261125`，基于上述 df；`git status --porcelain` 为空。只是待用环境，不代表最终发版目标已获确认。
- 主仓仍是 `local/df-20261118`，本轮未切主仓或修改其源码；未操作共享 Unity。
- 导表 exit 码：不适用，未改表、未执行 ExportTable。
- MR：无。客户端代码路线须 leader 放行后再实现；合 dev/master、DLC 发布继续单独回报。
- GUI 台账 `gui-evidence.json` 只建了任务登记，没有候选修改和运行证据，不标记 GUI 完成。
- 放行后验证：背包四个鱼品质均不显示，普通道具及金砖规则回归；钓鱼鱼篓仍显示真实数量，捕获积分及鱼币兑换正常，两个渔场均覆盖；旧三鱼交单当前已停用，保留其原状态，不为本次验收重新打开。先取得共享环境交接，禁止直接触碰主仓客户端。

复核入口：`git -C C:/x3-project show origin/<分支>:client/Assets/Scripts/UI/Warehouse/UIWarehouse.cs`；表头使用 `python C:/ADHD_agent/KB/方法论/tools/x3_tsv_cols.py Item__Item --ref origin/dev_festival`，鱼清单读取 `ActvFishingGameFish__ActvFishingGameFish.tsv` 的 `ItemID`。

---
**11-25 10:1x 状态：用户叫停，改由力总处理**（用户原话：「钓鱼那个力总再改了，先不用改」）。本目录只保留排查结论给力总参考。要点：一共 64 种鱼，ID 为 9201038~9201069 和 9201092~9201123，df/dev/master 都有；Item 表没有背包隐藏字段，`UseLabels=NONE` 只会让按钮不能点；做法是在客户端背包列表里按鱼表 ItemID 排除，照现役金砖的过滤写法；生效要发客户端 DLC。
