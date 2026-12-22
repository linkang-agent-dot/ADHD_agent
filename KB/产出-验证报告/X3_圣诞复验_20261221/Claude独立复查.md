# Claude Code 独立复查记录

复查范围为圣诞客户端 !7913 和 !7914。第一轮提供两份差异与 dev 源码快照，第二轮补入 master 特有收集器，第三轮使用修订后代码与差异。没有向 Claude 提供真实移动端构建产物。

## 交叉核实
- 原 master 清单未命中外观配置会阻塞。旧版复现 1 项错误，改为目录标记后清单通过，但出现 3 条跨目录动画静态引用，迁移后两边均 0 项。没有新增豁免或跳过守卫。
- 两条分支的 AddPopupGuard 定义均在 GameMainLogic 编译清单。CheckHasItem 已拥有英雄皮肤返回错误码，EffectDurationConfig.guid 是字符串。视频获取使用 AttachExternalCancellation，预览 Release 清空 mPreviewWait。下载超时与解码超时分别计时。
- 保留实机检查项：旧包首次下载时默认船与新船切换、立绘特效、抽奖迟回包重试和断线重连、构建清单与真实增量。没有因审查意见调整服务器或奖励业务。
- 再合 DF 时处理生成器输出旧动画目录与同 GUID 冲突，详见共享文档。

## 第1轮原评语（按当轮证据，未核项以交叉核实为准）

核对范围：两份 diff 的业务改动相同（只有上下文行号和 AssetBundleCollect.cs 的基线 index 不同），所以下面的结论两边都适用。源码快照只有 dev 版本，master 最终源码我没有逐行看。

## 一、新增 7 行按需入口
指 PackageSlimOnDemand 新增的 5 行加 NativeUiOnDemand 新增的 2 个 mask，静态核对下来没发现会阻塞构建的问题。
- **路径都对**：7 个文件都在 dev.files 和 master.files 里（第 22、42-46、70-72、135 行），而且都以 `Assets/Res/` 开头，`Context.cs:830-846` 的校验能过。PackageSlim 列表和 Native/HeroSkin 列表互不重叠，不会触发 `Context.cs:843`/`732-734` 的"重复"异常。
- **不会被拉进 Main**：`UIPayGachaRerun.prefab` 只引用 5 张图（slimrefs 14-18 行）。三个 Fx 是通过 EffectDisplay 的字符串 DK 挂上去的（`dev.diff:2884`），不是对象引用。两个 mask 在 slimrefs 里没有任何引用方，所以 `CheckPackageSlimOnDemandAssets` / `CheckNativeUiOnDemandAssets`（`AssetBundleCollect.cs:207-243`、`178-199`）静态推断能通过。
- **待构建验证（中）**：`EffectDurationConfig.asset` 引用了这三个 Fx（slimrefs 1-3 行）。如果是字符串 GUID 或路径键，没有问题；如果是对象引用，会被提升进 Main，构建直接报错。运行时按 AssetPath 查（`EffectDisplay.cs:351`），推测是前者。建议跑一次带 `-nativeUiOnDemand` 的 gold 收集确认。
- **私有依赖不在守卫范围内（低-中）**：船的 `Unit/Animation/Xmas26HolyNightShip_anim.asset` 不在船目录下。检查只校验入口本身，依赖如果被目录规则收进 Main 不会报错。建议看构建报告里这条依赖和 1.2MB 的 .anim 实际归哪个包。
- **低**：`Xmas26HolyNightShip_fxring.png` 没有任何材质引用（slim 37 行），是孤儿文件，建议删掉。
- **需真机验证**：这是第一个按需加载的世界地图船模（列表 236 行，之前没有同类）。要确认首次看到这款皮肤时，模型下载中的占位或回退显示正常。

## 二、大富翁视频
- 移除 VideoClip 是安全的：老 prefab 里多出的 `Clips` 字段会被忽略，新代码只走 Url。
- 等待改为有界：`MonsterMonopolyVideoStage.cs:255-270` 最多等 15 秒，取消时只取消自己的等待，共享的提取任务继续跑（`MediaPlaybackUrlResolver.cs:193`）。这比原来可能无限等待要好。
- **低**：超时直接返回 false，不打日志，也不再回退到 CDN 流播，弱网首播时这一段视频会被静默跳过。建议加一条 Warn。
- **低**：`Assets/Res/Video/MonsterMonopoly` 改成一个视频一个包（`AssetBundleCollect.cs:427`），已经缓存的旧目录包会失效，玩家需要重新下载。这不会导致加载失败。另外这个目录是否真的标了 DOWNLOAD，靠 BundleMarkConfig 的 GUID 无法静态确认。

## 三、典藏返场
- **中，需确认**：`TFWExtension.WndMgrEx.AddPopupGuard`（`UIPayGachaRerun.cs:310`）不在快照里。如果它在 AOT 主包里而不是热更 DLL 里，旧安装包打开这个界面会抛 MissingMethodException。请确认它的所在程序集。
- **中**：新卡窗的暂存开关 `sHoldNewMemorialCard` 是静态的（`UIHelper.MemorialCard.cs`）。界面如果在 OnHidden 没执行的情况下被销毁（断线清 UI、DOTween.KillAll 导致 15 秒兜底没触发），之后整局都不会再弹新卡窗。建议在登出或重连时复位。
- **低-中**：跳过动画时仍然会执行 `PlayStopShow`（`dev.diff:1706`），光柱、爆点、音效和震屏都会出现，跟"跳过"的预期不一致。
- **低-中**：立绘先把缩放设成 0（`dev.diff:1497`）。如果 Spine 一直下载失败，`FrameGrandRoleAsync` 会每帧轮询直到界面关闭，大奖窗一直是空的。需要在按需包未下载的条件下真机验证。
- **待核**：`CheckHasItem(...)==Success` 被当作"未拥有"（`UIPayGachaRerun.cs:1413`）。如果实际语义相反，大奖会被从通用获得窗里剔掉且不会弹专属窗，奖品提示就漏了。
- **待构建核**：转盘 prefab 新引用了 `CardBookFestival/festival_sunburst_white.png`（`dev.diff:2620`），这条边不在 slimrefs 里。如果该目录是按需的，会被提升进 Main，MainPromotionGate 会拦截。

**结论**：静态核对没有发现必然的高风险回归。合并前建议完成三件事：确认 AddPopupGuard 在哪个程序集；实跑一次 gold 收集，核对 EffectDurationConfig 和 sunburst 两条引用边；真机验证船模和立绘的首次下载。

## 第2轮原评语（按当轮证据，未核项以交叉核实为准）

**结论：原方案在 master 上阻塞；修订方案从已给代码看不出阻塞，但还有几项要实测。**

**原方案**
- **阻塞（master）**：`master-NativeAppearanceLayout.cs:41` 会把 SHIP_ROOT 下的减包路径收进 slimModels。CollectShips 只按 ShipSkin 和 UnitConfigTroop 建模型，而当前没有投放行，船皮不会进 mModels，于是触发 `throw "减包外观不可按需分包…未匹配外观配置"`，打包失败。
- **dev**：`Create()` 不接收减包路径，不会抛这个异常。但没有提供 dev 的 Context 和校验代码，无法确认能过。

**修订方案**
- 船皮移出 PackageSlim 后，slimModels 为空。master 在非 fullLayout 时返回 null，船皮走 BundleMarkConfig 的 DOWNLOAD（`Context.cs:634`），会按目录分包。没看到阻塞。
- **隐藏风险**
  1. **包名对不上**：`GetDirectoryBundleName` 的 middle 以 `_` 开头，下划线位置取决于 prefix 和 source。需要从产物确认包名逐字等于 `…ship_xmas26holynight__ondemand.ab`，否则 IsSplitShipPrefab 识别不到。
  2. **校验覆盖缩小**：船皮不再受 `CheckPackageSlimOnDemandAssets` 守护，只剩 IsDeclaredOnDemand 一层。
  3. **后续补投放行**：以后补了 ShipSkin 行，fullLayout 构建（beta 开发包或 `-nativeAppearanceOnDemand`）会让 NativeAppearances 接管，`Stats.cs:1071` 会跳过它，包名变成 `x3.appearance_`。两套识别路径要分别验。
- **还要验**
  1. guid 在 keys 和 values 中是否一致，子目录有无更近的标记覆盖。
  2. prefab 依赖的材质、贴图落在哪个包。
  3. 两条分支、Android 和 iOS 的 bundle 清单。
  4. 弱网下载失败时能否回退到默认船。

**视频等待**
- **Preview**：mDeadline 在请求时就开始计时，与注释"URL 就绪后才计时"不符。超时后 Release 必须清空 mPreviewWait，否则每帧都会重复 Release。
- **Stage**：`wait.Cancel()` 取消的是传给 Resolver 的令牌，是否会波及共享解包取决于 Resolver 实现，需核实。超时后的回退路径没有给出代码。首次按需下载 15 秒可能不够。

**抽奖**
- **重复下单**：超时后 mDrawing 复位，迟到的回包仍会演出。此时按钮已放开，玩家可能再次下单，需要验证并发时 KillSpin、mPendingEndowItems 覆盖和服务端幂等。
- **大奖只剩飘字**：跳过动画时纯道具奖励只弹飘字，中大奖也不再弹获得窗，需要策划确认，同时验证长文本截断。
- **101711 内缩删除**：需对比视频边框，确认没有视觉回归。

## 第3轮原评语（按当轮证据，未核项以交叉核实为准）

**结论：仅凭所给代码和 diff，两条分支都看不出可确定的打包阻塞。以下均为代码推断，不是构建结果。**

**32d813029f2**
- 船皮已移出 PackageSlim 列表，不再进入 slimModels，`Create` 末尾的抛错分支不会因它触发。
- 若列表里仍有别的船或城，layout 会非空，但 mModels 只保留 slim 项，本船走 `folder.Source`。
- 由此推得包名为 `x3.unit_worldmap_ship_ship_xmas26holynight__ondemand.ab`。

**7d3f5ce3256**
- `Create` 无减包校验，原触发点已消除。
- 但在 beta+development 或 `-nativeAppearanceOnDemand` 下，若 ShipSkin 表含此皮，`AddShip` 后 `GetSource` 可能改成 appearance 源，导致包名不匹配 `IsSplitShipPrefab`。`GetSource` 和第二个 troop 循环的源码未给出，需要确认。

**两条分支都还需验证**
1. b58f… 是否就是 `Ship_Xmas26HolyNight` 目录 meta 的 GUID，markType 1 是否等于 DOWNLOAD，DOWNLOAD 的 `GetSource` 是否返回 "OnDemand"。
2. `GroupBySameTopFolder` 会把 Anim 子目录并入船目录包还是单独成包。
3. 源 DF 和动画索引若按字符串路径引用旧 Animation 路径，运行时会加载失败。
4. 场景或常驻资源是否依赖该预制体或动画。
5. 实际出包、清单包名，以及真机按需加载。
