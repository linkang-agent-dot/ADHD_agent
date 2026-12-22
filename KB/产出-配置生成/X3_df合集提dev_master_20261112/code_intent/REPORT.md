# df 合集非 TSV 代码融合判断

主代理需要的是：在固定目标 tip 上保留已有修复，只加授权 MR 的增量，并提前暴露会阻断编译或影响发布的依赖。

## 结论与执行顺序

- 四个 `diverged` 手写代码文件均为正交改动，用各 MR 自己的 base→merge 做三方融合，`git merge-file -p` 全部 exit 0；不应整文件覆盖成 df 当前版本。
- master：先 !5441，再 !5478；!5350→!5327 也按源顺序。!5450、!5451、!5465、!5471、!5466 按 source_mrs 的合入顺序搬即可。!5194 与 !5327 是同一个 merge `f6c7136`，只搬一次。
- dev：授权合集省略 !5441，但 !5478 **确实依赖** `HeroClubInteractFrameInset`，固定 dev tip 没有此类。现有 opened !5443 有完整同名类及配套边框调整；建议依赖 !5443 先合，待实际 tip 更新后再生成合集。不得把“无文本冲突”报告成“独立可编译”。
- !5456 仅限时抢购阶段奖代码/Prefab，!5467 仅两支装饰视频，!5472 仅四张大富翁背景。按指定源 MR 清单窄查，!5478 的新增调用没有依赖它们的符号；dev 不需要为解除本次编译缺类而附带这三项。
- 不整文件搬 `VersionControl.cs` 的源生成物；必须按目标快照用官方协议生成器补齐必要MESSAGE两项，保各目标TABLE/MIN。主代理已完成官方生成与幂等回执，2670→2671的条件拒登影响见同任务`protocol_release_impact.md`。此目录四处融合候选不含VersionControl，不能据此省略官方生成结果。

## 四处融合意图

|文件|必须保留的目标修复|授权源增量|判定|
|---|---|---|---|
|`ActivityMeta.cs`|删掉 `TRIGGER_TYPE_DONATE` 红点特判（原约1334行）|87礼包壳 `UIOverride` 支持 `ActvDirectWindowTab.Resolve`，钓鱼图鉴/排行页签直达（原约1853行）|正交；候选两者都保留|
|`StorageMeta.Item.cs`|背景补偿用 `HeroChatMeta.BgDef`；扣券前拦未知背景，避免吞券|永久船皮配置第三参数时，重复道具按钻石数补偿|正交；不得覆盖回旧 `HeroChatBgConst.Get` 或删除扣券前保护|
|`Tools.cs`|WebGL构建 padded sprite 清单、Multiple模式单图例外|QTE目录 AudioClip/TextAsset 裸路径资源登记|正交；两个位置分别保留|
|`UIHeroClub.InteractLayer.cs`|dev固定tip尚未含 !5441，不把缺失状态误认为目标主动撤回；master先落授权 !5441 内缩逻辑|开始新视频先StopLayerQte、有时间轴走QTE；切档/关层清QTE|源 !5478 本身不改内缩段，三方融合无冲突；dev缺的是新增Popup所需类，不是这三处调用|

`ShipMeta.IsHavePermanentSkin` 在固定目标 `server/GameServer.Hotfix/PlayerMeta/Ship/ShipMeta.cs:1148` 已存在；Storage增量这处调用不新增缺方法问题。

## 候选文件与校验方式

`candidate_manifest.json` 是完整机器清单，含固定目标、源base/merge、原仓相对路径、候选绝对路径、SHA256、前置条件。

- `candidates/master/`：可供主代理在先搬 !5441 的 master 工作分支应用四文件。
- `candidates/dev/`：严格只搬授权dev五MR的四文件；**本组合仍缺类、不能独立交付**。
- `candidates/dev_after_5443/`：仅 InteractLayer，取 existing !5443 的完整该文件，再三方叠 !5478；其 SHA256 与 master 对应候选相同。!5443 的类/元文件/两张边框资源须通过 !5443 整体合入，不能只复制这一文件解除依赖。
- `evidence/<branch>_<key>/`：`base.cs` / `source.cs` / `target.cs`，以及 `base_to_source.diff`、`base_to_target.diff`、`target_to_candidate.diff`。master InteractLayer的`target.cs`已含先落的!5441；`evidence/master_5441/`保留其先行三方输入。
- `build_candidates.py` 可复跑：只 `git show/diff` 固定对象，写本分析目录，没有 repo WT/index/ref 写入，没有 Unity 操作、commit/push。

|候选|SHA256|
|---|---|
|dev/master ActivityMeta|`82024054e06953a008fcf08be98392f2b6c21b6340783432af4966bfb71e3a03`|
|dev/master StorageMeta.Item|`20a681146d6cac25703be1e0be4d30adc1f8ee7f1c3f2c35d42a681553d2d43f`|
|dev/master Tools|`ca671d3718af080ac2d3e3725898885e19a104053d12fe293606a20120f565ce`|
|dev InteractLayer，未合5443|`ad7b0cf145bdf6068ea1ecd74af46412185a4236d2a006ed49b4041f88c4f494`|
|master / dev_after5443 InteractLayer|`20a52b9ba616aab00d28465a0a2db88ab31144eae1723a4e4e3f3a93d2732c2f`|

## !5478 固定快照遗留与后续提交

授权源仅截至 `0ec9b18a501fba45e87899f78e3f9a5360f2950b`，没有向候选混入后续提交。

1. `HeroClubQtePreviewPopup.cs` 在319/453/487/517行使用 `HeroClubInteractFrameInset.Apply/Get/Has`。existing !5443 的类提供这些接口，足以解除已确认的此项编译缺类。
2. 固定快照已加 `AssetBundleCollect.HeroClubQte.cs`、主收集入口、Tools路径登记和BundleMark的DOWNLOAD目录GUID；目录meta GUID为`30850b1d7b484c5bb677268588bb8c3f`，与BundleMark一致。但旧 `BundleConfig.asset` 没有该QTE目录登记。**不能只据旧清单缺条目断言现役收集必失败**，新collect已显式接住AudioClip/TextAsset；反过来也不能把本地直读成功等同打包成功。需要打包负责人确认当前实际管线，并做一次真包清单验证；本次不补旧规则、不改功能。
3. 固定快照的 `OnLayerQteVideoEnd` 将player置空并留下audio/Tick，直到下一次起播或关界面才清。窄查历史发现后续 `15de94d284e00b241102d50ed7914a97dcbbe578`（11-12 16:50）已给 `HeroClubQteAudio.IsFadingOut` 与 `ReleaseLayerQteAfterFade`，配乐淡完清节点/注销帧驱动；本地`origin/dev_festival`及`fix/heroclub-qte-tick-release-df-20261112`包含它。它超出授权快照，**未搬**。MR编号/远端最新状态本子任务未查询，避免擅自扩大合集。
4. `FrameUpdateRegistry.UnregisterUpdate(object listener)` 是按listener注销，底层调用`m_UpdateController.RemoveAction(listener)`；本轮只确认接口与后续修复，不据此额外改宿主的其他更新行为。

## 发布影响（静态可判与未验证边界）

- !5327不仅改`GameServer.Hotfix`：新增持久DataModel字段 `fishCoinRemainderBp`，新增协议状态 `targetHitFishIds`，并扩`CActvFishingGameRodCfg`字段。`server/MakeLink.py`明确把`CSShared/Game`、`CSShared/Common`、`Protos`挂进非Hotfix `GameServer`，Common/Protos亦供MapServer/CenterServer。因此本合集不能按“只有Hotfix DLL可热更”上线；按完整服务端构建与相应进程部署/重启计划处理，并让发布负责人确认Game/Map/Center具体重启范围。单独Storage船皮补偿落Hotfix，但不能代表整单可纯热更。
- 有客户端C#、UI资源、视频、音频、配置协议和打包收集代码；至少需要客户端代码/资源交付（项目通常随DLC），仅导表/服务端热更不足。是否当前客户端热更体系允许所有这些改动直接DLC发布，要结合现网客户端基线、程序集/AOT约束与真实打包结果确认，本次静态只读不宣称“已进DLC/可直接发”。
- 新增协议是向后可跳过的字段，但“旧客户端看不见新字段”不等于钓鱼改目标鱼、奖励结算等跨端业务兼容，需配套客户端/服务端发布计划和功能回归。
- 本轮验证是固定对象差异、依赖符号、三方融合exit0与候选SHA；未编译、未导表、未运行Unity、未打包、未部署，不构成运行通过。

## 主对话下一步

1. master按授权源顺序搬，四处使用manifest对应候选，应用后核SHA/目标修复留存，再执行本单规定的本地导表与编译。
2. dev等待 !5443 前置处理的业务决定；该项有独立opened MR，不在子任务里擅自合入或改变授权范围。实际前置合入后重算tip与候选。
3. 发布说明列出服务端非Hotfix改动、客户端资源真包未验、!5478快照的后续Tick修复未纳入；不夹带后续功能修复。
