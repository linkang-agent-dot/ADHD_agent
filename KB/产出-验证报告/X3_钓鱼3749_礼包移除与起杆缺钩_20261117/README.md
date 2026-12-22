# 钓鱼：三个礼包与起杆线尾缺失诊断

最新状态：11-17 15:33 leader 已批准移除三礼包，已与命中反馈合入 **Draft MR !5756 / 66c5526c928**，离线全量编译0错、官方导表exit0，Unity实机待排期。交付入口为同级 `X3_钓鱼3749_小游戏命中反馈_20261117/IMPLEMENTATION.md`。**15:34用户已定补浮漂并加实体钩，ReturnIdle单段候选见美术案 `鱼竿鱼线修正_20261116/CANDIDATE_浮漂实体钩_20261117/README.md`，待认可后单独MR；工程媒体尚未替换。** 下文为定位依据，不表示运行验收已通过。

## 1. 三个目标礼包及建议

目标三连包组是 `4903082 / 4903083 / 4903084`。建议保留 Pack、奖励和累充计分行，只从本期钓鱼活动的展示来源及鱼饵获取途径列表摘掉它们。

| Pack.ID | Pack.Price → PackPrice.Dollar（美分） | Pack.Content → Reward.RewardID | 奖励（ItemID: 数量） | BuyCount |
| --- | --- | --- | --- | --- |
| 4903082 | 111 → 1999 | 82062245 | 1002:10000、2022:100、9201070:100 | 1 |
| 4903083 | 116 → 4999 | 82062246 | 1002:25000、2022:250、9201070:250 | 1 |
| 4903084 | 115 → 9999 | 82062247 | 1002:50000、2022:500、9201070:500 | 1 |

Reward 实际行 ID 分别为 `82190034–82190036 / 82190037–82190039 / 82190040–82190042`。价格、数量、限购与用户截图相符。

**辨别限制**：常规包 `4903079` 的 $19.99、三件奖励和限购1，与 `4903082` 相同；单看第一张卡片不能唯一反查 ID。后两档无助力道具且限购1，对应 `4903083/84`，结合三连包组判定拟移除 `4903082/83/84`。实机验收必须核 row 的 cfgID，不能凭“又看到 $19.99 卡片”判定没生效，也不额外删除 `4903079`。

### 展示引用链（已追到界面）

`ActvOnline[10072106].ContentID=21219100 / GroupId=178`
→ `ActvOnline[10072106].ActivityBoundPacks` 包含三包
→ `FishingGameNavigation.ShowBaitPacks(activityId)` 只取该字段中 `4903076..4903084`，用 `GetFishingGameGift()` 对应本期礼包实例
→ `UIHeroExchangePackData.packIDs / giftIDs`
→ `UIHeroExchangePack.RefreshView()` 按传入列表展示、`PackItem` 使用真实实例下单。

`PackType=16` 是 `GiftConst.PACK_TYPE_ACTIVITY`（活动礼包），不是 PackTypeInfo 的行 ID。当前配置全表反查未发现 PackTypeInfo.Content 引用这三个 ID；不应该修改一个臆造的 PackTypeInfo[16]。

另一个入口为：`Item[9201070].ObtainID` 包含 `282215` → `ItemObtain[282215].Value` 包含三包 → `UIHelper.ItemObtain.cs` 的 `GIFT_PACK` 跳转调用 `FishingGameNavigation.ShowBaitPack()`。

### 外部引用与拟改的两处

已对分析基线所有 `gdconfig/tsv` 做数字边界精确反查；原始结果见 `pack-trace.json`。

| 表 | 行／字段 | 现状与建议 |
| --- | --- | --- |
| ActvOnline | 10072106 / ActivityBoundPacks | 只移除 4903082、4903083、4903084，23个绑定变20个 |
| ItemObtain | 282215 / Value | 只移除同三包，8个来源变5个；避免获取途径继续推荐它们 |
| Pack | 4903082/83/84 全行 | 保留，不删行、不改 IsOn、不改内容或限购 |
| ActvUnionRechargeBargainScore | 25/26/27 / PackId | 实际引用三包；GroupId=2，ScorePerUnit=5000/12500/25000，现金／网页／金砖发货均计分；保留，兼容已发货与在途购买 |
| Reward / PackPrice / Text | 上述奖励、价格、文案行 | 保留 |

未发现别的 ActvOnline、任务、邮件或礼包前置链直接引用这三个 PackID。Text 里的相同数字是对应文案 Key，并非另一个入口。

**保留证据**：候选列表差集严格等于三包；另外20个绑定保持原顺序。鱼饵界面保留 `4903077/78/79/80/81` 五包；成就包、鱼竿链、存钱罐不在本次移除范围。完整 before/after ID 列表见 `pack-trace.json` 的 `proposed_activity_bound_list`。这是配置模拟，尚不等于实机已验证。

## 2. 起杆缺钩：已找到视频中段线尾缺失

目前要区分两个视觉物体：

1. **实体弯钩**：抽查旧资源与当前资源，线尾没有清晰可辨的弯钩；场景鱼竿、鱼线、浮漂主要烤在 MP4 里。当前场景链路不加载独立鱼钩，也不存在打开一个隐藏“鱼钩节点”就能补齐的证据。
2. **随线的橙色浮漂／线尾物体**：新版相对旧版出现明确中段缺失，符合“起杆少了东西”的观感。不能据此说用户一定把浮漂称为鱼钩；先把可证实差异交 leader 对照。

### 前后版本实图证据

| 片段／帧（24fps） | 旧版：1831434388c | 腿形新版：a7615031f77 |
| --- | --- | --- |
| EnterReel f30（1.25s） | 水面鱼线末端有橙色浮漂 | 中段竿身压低，线尾看不到橙色浮漂，首帧仍有 |
| ReturnIdle f30（1.25s） | 水面鱼线末端有橙色浮漂 | 中段只有线／水纹，看不到浮漂；f60 又出现 |
| CatchHold f0 / f15 / f30 | 起杆后抽查帧没有清晰弯钩 | 对应抽查帧同样没有清晰弯钩；不是今天才由压码率消除 |

看 `video-history/` 中对应 `*-line-detail.png`；每张是同一资源的首／中／末原视频抽帧。720p片段的细节为1:1裁片；1080p旧循环与 V7 图仅为统一尺寸的对照，不宣称其裁片是1:1。

**与 !5701 的区分**：`2cd8a062d27` 只重压 EnterReel / ReturnIdle，原／压后均61帧、24fps、2.541667s。直接比原始 `before-compression-*` 与 `df-compressed-*` 抽帧，旧浮漂仍在；今天腿形候选的中段内容变化来自重新生成的视频，不是码率门禁关掉节点。

源码证据：

- `UIActivityFishGame.cs / ResolveFishingLook()` 选 EnterReel、循环 DK；`CatchFlow.cs` 显式播放 CatchHold、ReturnIdle。
- `Auto_UIActivityFishGame.cs` 的 `mHookItem` 绑定 `SafeArea/Content2/Progress/bait`，它是小游戏摆针图标，不是场景线尾鱼钩。
- `RefreshMain()` 的 `mFishContent.SetActive(mFishing && !entering)` 在入场和结算期间隐藏玩法组，blame 归于11-13 `5f2a122b15a`；这是既有状态规则，不是腿形媒体或 !5701 新改的节点开关。
- `SurfEffect.cs` 在 Indigo 关闭旧 P2 叠加水花，blame 为11-16 `1831434388c`；四种资源为水纹／水花，不负责加载鱼钩。不能把旧叠加水花全打开当作补钩。
- `FishingGameCatchPresentation` 只建立 `CaughtFishFlight` 等收获表现，没有独立鱼钩加载逻辑。

### 建议修法（待批准）

优先修媒体，保留已经认可的腿形、短竿、时长、帧数、首尾衔接：

- 先修 EnterReel / ReturnIdle 的中段线尾连续性，确保浮漂／线尾物体不会无故消失后又出现。
- 若用户明确要可见实体鱼钩，则补出水后线尾的小钩，重点在 CatchHold 与相接返回段；先交单段候选再整合，不把钩画成水下也始终可见。
- 不通过提前显示小游戏摆针、恢复旧 P2 水花来“补钩”；它们与场景钩不是同一物体。
- 本轮未生成或替换任何视频。预计媒体文件按 leader 选定的目标确定，meta／DK 无需变更；发布为客户端 DLC。

## 后续门禁和归属

leader 认可改法后：最新 df 独立 WT；配置官方 ExportTable exit0；如动 C# 则离线全量编译0错；再按 fd → e3 → 本窗口排共享 Unity，核每张礼包的真实cfgID，并录完整起杆／收获／返回。新 MR 不混入 !5751 或命中反馈。

分析基线：`204434ae3efe9147969810363bc156bace1c8e45`。工作目录 `E:\X3FishingPackHookDiag_20261117`；实际配置现位于主代码仓 `gdconfig/tsv`，此次从 Git 基线读取，不使用共享工作区的未提交配置。未切主仓分支、未改主仓资源。
