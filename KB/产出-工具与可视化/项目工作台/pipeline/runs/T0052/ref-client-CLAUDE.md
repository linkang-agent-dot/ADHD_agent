# CLAUDE.md

## 项目

Unity 2022.3.x LTS / **C# 9.0**，HybridCLR 热更新，UniTask 异步，TFW Resources (Addressable/SBP)，URP，Spine，Animancer，Odin Inspector。

编码规范唯一正文位于仓库根 [`.agents/rules/client/agents-entry.md`](../.agents/rules/client/agents-entry.md) 及其五档规则。Codex 从 [AGENTS.md](AGENTS.md) 读取；Claude/Cursor 的原生规则目录只留发现薄入口，无软链或初始化步骤。业务规则统一以本文件为准；根 [CLAUDE.md](../CLAUDE.md) 全仓规范继续适用。

## 配置表与 Git Hooks

gdconfig 的仓库形态 / tsv 权威性 / 查改配置的 skill 入口 → [`.agents/rules/shared/config-and-proto.md`](../.agents/rules/shared/config-and-proto.md) §「策划配置表仓库」；tsv 字段级硬约束 → [`.agents/references/config-tsv-constraints.md`](../.agents/references/config-tsv-constraints.md)；pre-commit 各道闸 → 根 [`CLAUDE.md`](../CLAUDE.md) §「Git Conventions」与 [`docs/git-hooks-setup.md`](../docs/git-hooks-setup.md) §「Commit safety」（gdconfig 的 unstage 指针 / 未提交即拦截两道闸已随 subtree 内嵌删除）。**本节只留客户端侧特有的部分**（同一件事写三份必漂移）。

- **hooks 自动补装**：首次 clone 后在仓库根跑一次 `python scripts/setup-git-hooks.py`；Unity Editor 启动时 `Assets/TFWCore/Editor/GitControl.cs` 也会调同一套 setup 自动补装，完成 `core.hooksPath=.githooks`、tsv merge driver 注册等（完整动作见 [`docs/git-hooks-setup.md`](../docs/git-hooks-setup.md)）
- **`git xstash` 已删除**（`6d61471a424`）：gdconfig 已是普通目录，submodule init 与 `git xstash` 别名随之删除，普通 `git stash` 即覆盖配置改动。本机若还残留 `alias.xstash`（指向已删的 `scripts/gdconfig-stash`），执行 `git config --local --unset alias.xstash`
- **本地导表**：`config_repo.py export --apply` 走本地 tableprotogen 工具仓（`git@git.tap4fun.com:x3/tableprotogen.git`）。路径由 `--tableprotogen-root` 指定，**默认值硬编码在 `config_repo.py` 的 `DEFAULT_TABLEPROTOGEN_ROOT`，是某开发者的本机路径 —— 换机器必须显式传参**（查当前默认值：`Select-String -Path .agents/skills/local-config-crud/scripts/config_repo.py -Pattern DEFAULT_TABLEPROTOGEN_ROOT`）。产物自动镜像同步到 `server/Resource/Assets/Res/Config/ProtoGen`；旧入口 `client/Tools/pull_conf.py` 仅作兼容 wrapper 保留
- **产物 symlink**：`server/MakeLink.py`（client → server），首次 clone 后手动跑一次；CI/CD 由构建脚本统一处理
- 详细 hooks 行为：[`docs/git-hooks-setup.md`](../docs/git-hooks-setup.md)

## 常用命令

- 编辑器工具：Unity 顶部菜单 **Tools**
- GM 窗口：`Ctrl+G`
- 代码格式化：ReSharper

## 架构

```
表现层  UI / 渲染 / 动画 / 音频        ← 只做展示与输入
逻辑层  Meta / 功能模块 / 红点系统      ← 校验与写数据
框架层  TFWCore / 配置 / 网络 / 资源
引擎层  Unity / HybridCLR / 第三方 SDK
```

`CSShared*` 系列：服务端与客户端共用代码（限 C# 9.0），权威定义见工程根 [`.agents/rules/shared/csharp-shared.md`](../.agents/rules/shared/csharp-shared.md)（独立于客户端五档规则）。

## Client Common Rules（写 UI / 业务代码前必读）

客户端横切多模块的强约束集合在 [`AIDocs/common-rules/`](../AIDocs/common-rules/)，**统一入口是 `client-ui-common-rules` skill**（含触发词表与按场景跳转 —— 按需读 1~2 篇，别整目录通读）。

触发时机——命中以下任一场景，先查该 skill 再动手：

- 弹窗 / 界面调度：`WndMgr` 任意 API、`UIBase`/`UIPart`/`UIWidget` 生命周期、`UILayer` 层级、`PopupConfig` 优先级；UI 报 NRE 或 console 见 `Failed to load ui`（`OnLoad` 异常被静默吞）
- 红点（`RedPointType` / `RedPointManager` / 已读策略）、事件系统（`EventMgr.I` / `TEventType`）、跑马灯（`MarqueeMgr`）
- 顶部资源条（`UITopResource`）、主界面 LeftPart 双区域占位机制、置灰组件选型（`AutoGreyHelper` / `UIHelper.SetGray` / `ButtonGreyHelper`）
- 本地化、DisplayKey 新增 / 迁移（DK 另有专用 `displaykey` skill）

与 [共享五档](../.agents/rules/client/agents-entry.md) 的分工：**五档管编码规范**（命名 / 语法 / 性能），**本节管框架接入约束** —— 接错了不报编译错，而是静默不生效或运行时崩。

## 客户端专属 skill（仓库根 `../.agents/skills/`）

以下客户端技能已经统一到仓库根 `.agents/skills/`，从根目录或 client 启动均使用同一实现。命中下表场景时先读对应规范；Unity 工程路径仍以 client 为基准。

| skill | 什么时候用 |
|---|---|
| [`ui-prefab-headless`](../.agents/skills/ui-prefab-headless/SKILL.md) | 造 UI prefab / 按效果图做界面 / 还原设计稿 / 给 prefab 补页签·按钮·状态节点 / 锚定适配审查。接触 `_WSGen` / `WSGenBuilder` / `CombGenBuild` 脚手架，或撞 CS0246 找不到业务类型、recompile 假成功、domain reload `WinError 10061` 时，查它的 §4 错误表。**§4 另沉淀了动效选型判据**（目标值运行时算 → DOTween；固定演出 → `AnimationClip` + `Animation` 组件调 `PlayByName` 扩展方法，定义在 `Assets/Scripts/Extension/AnimationExtensions.cs`，`namespace TFW`）与预览页自测规程 |
| [`fx-prefab-headless`](../.agents/skills/fx-prefab-headless/SKILL.md) | **做特效必用 —— UI 特效与场景特效都覆盖**（`space:"scene"` 走 `Prefabs/Scene/`、无 UIParticle、由 `EffectManager.CreateEffect` 放世界坐标，见其 §3.1；⛔ 别再按「只支持 UI」绕路）。需求 → 4 份机制不同的 fx-config JSON → 用工程真实贴图合成 HTML 预览（**面板里能调该配置用到的每个参数**，见其 §3.2）→ 定帧自评（≤3 轮）→ 选定版走 `FxBuilder` 出 prefab + 材质 + DK 登记。接触 `ParticleSystem` / `UIParticle` / `EffectDisplay` / `Res/Effect/Prefabs/{UI,Scene}/` / `FxBuilder` 时先读。**禁止 CLI 直改特效 prefab YAML** |

这些客户端工具与跨端/流程技能共同维护在仓库根 `../.agents/skills/`；不再保留 client 下的独立技能目录。跨技能引用以规范实现目录解析。

命令示例如使用 `.agents/skills/`、`server/`、`scripts/` 或 `docs/` 路径，均从当前仓库根执行；`Assets/` 路径相对 Unity 工程 `client/`。Markdown 链接相对本文件解析。

## UI 规则

基类 `UIBase` / `UIBase<T>`（`T : UIData, new()`），位于 `Assets/TFWCore/Script/UIBase/`。

- 打开/关闭/查询：`WndMgr.Show` / `Hide` / `Get`；关自己用 `CloseSelf()`，禁止绕过 WndMgr
- 生命周期：`OnLoad`（绑定、列表与 Part 注册 `AddPartLazy`/`AddPartImmediately`，仅一次）→ `OnShown`（刷新）→ `OnHidden`（清理，勿访问已清空 Data）；`OnDestroyed` 勿再访问 GameObject/Data。
- 事件：`RegisterEvent` 里 `EventMgr.I.RegisterEvent(..., this)`；`UnregisterEvent` 里 `EventMgr.I.UnregisterEvent(this)`
- 子界面：`ShowSub<TSub>(...)` 或 `ShowSub(..., mountTransform, ...)`；Part 在 OnLoad 注册，用 `ShowPart` / `HidePart` / `GetPart`，继承 `UIPart`。
- Widget：禁止直接 `new`，在 OnLoad 通过当前 UI/Part/Widget 的 `WidgetContainer` 创建（`AddSingle<T>(go)` / `AddList<T>(...)` / `AddDictionary<TKey, TWidget>(...)`）；循环列表项为 Widget 类型时把 `WidgetContainer` 传入 `Create<T>(..., WidgetContainer)`，由容器统一管理 Hide/Destroy。
- 路径/Layer/Label 由 `[UIDescribe(assetPath, layer, label)]` 描述，多由 Gen 生成于 `Auto_*.cs`；常用 label：Stack、FullScreen、SyncLoad。
- 数据：`WndMgr.Show<T>(data)` 传入，仅显示期访问 `Data`；`ShowCheck(T data)` 内使用参数，禁止读 `Data`。无入参可用 `UIBase`，或 `UIBase<T>` 且 `IsInputDataRequired => false`。
- UI 只做展示与输入，逻辑下沉；事件成对注册/注销；关自己先 `CloseSelf()` 再 Show 其他，禁止绕过 WndMgr 直接 new 或持有 UI 实例。
- **改显示层调用前先看实例覆写、改后每个点各自截图**：替换 `UIPlayerAvatar.Show*` / `SetFrame` / `SetSprite` / DK 切换这类调用，先 grep 该界面 prefab 对该节点的 `m_Modifications`（sprite / m_IsActive 常被实例层覆写），并渲一次改前现状；把修法扩到别的调用点时逐点重做，截不了图的点不改、只在报告里列为「疑似同类、未验证」。实证：2026-09-15 `UIActvWonderMain` 海皇空位照抄 `Show(EmptyCustomData)`，把 prefab 覆写的金环与关掉的 Icon 一并抹掉，界面变灰人像
- **自己画购买按钮的界面必须接礼包曝光**：通用购买按钮 `UIBtnPurchase` 会自动记 `pack_view.seen`；界面不用它、自己直接调 `GiftMeta.ReqBuyGift` 下单的，要在把购买入口摆出来的地方调一行 `PackViewTracer.Seen(packID, nameof(界面类), ...)`（一键全购用 `SeenBuyAll`；`packID` 是 Pack 表 cfgID，状态传 buyable / locked / gray / soldout）。漏接不报错、购买照常，只是运营侧算不出这个礼包的「看到→买」，线上要等下单自检 `pack_view.missing` 的 `top` 字段报出来才发现。写法参考 `UIActvKvkSupply` / `UIFishPiggyBank`，字段说明见 `Assets/Scripts/UI/Recharge/PackViewTracer.cs` 类注释

## Meta 规则

继承 `PlayerMetaBase<TData>`，标注 `[Name(MetaName.XXX)]`；跨模块用 `GetMeta<T>()`。

在共享规则（工程根 [`.agents/rules/shared/csharp-shared.md`](../.agents/rules/shared/csharp-shared.md)）基础上，客户端 Meta 额外规则：

- 生命周期：`OnPostInit` 注册事件、完成依赖初始化；`OnDestroy` 必须 `UnregisterEvent(this)` 再 `base`。跨模块用 RegisterEvent 收通知，表现层用 `FireEvent(TEventType.XXX, args)` 通知。
- 收包：`[MsgHandler]` 私有方法（`OnXxxNtf` / `OnXxxAck`），先判 `ack.errCode`，再写 Data → `FireEvent`
- 发包：`Check*` 返回 `ErrorCode`，通过后 `SendGameMsg(msg)`
- 错误码文案：`MessageMgrEx.GetErrorCodeLocalization`，不硬编码；校验顺序为存在性 → 业务开关 → 数量/消耗，弹窗由调用方决定。
- 配置：按 ID 用 `C表名.I(id)` 并判空；常量/全局表用 `CConstCfg.Instance` / 表 Instance，不长期缓存配置，逻辑以配置为准。
- 数据集中经 `Data` 访问并在 MsgHandler 维护，不长期暴露给 UI；UI 通过 `G.Player.GetMeta<XxxMeta>()` 调公开方法，只读不写，红点/列表由 Meta 提供。Meta 不依赖 UI，仅 MsgHandler 内可按现有业务 `WndMgr.Push`。
- 结构：`#region Public`（Check*/Get*/Buy*）、`#region Msg`（[MsgHandler]）；私有方法与 `mXxx` 字段置底

## 黄金样板与防呆 API（AI 写新代码先抄样板）

新增模块或界面时，**优先照抄下列经过验证的精简标杆文件**，禁止模仿动辄数千行的历史巨类（如 `UITradeHarborMain.cs`）：

| 类型 | 标杆文件 | 说明 |
|---|---|---|
| `UIBase` 界面 | [`Assets/Scripts/UI/UIJinhaiTierPack.cs`](Assets/Scripts/UI/UIJinhaiTierPack.cs) | `OnLoad` / `OnShown` / `OnHidden` / `RegisterEvent` 成对管理、事件驱动刷新、逻辑下沉到 Widget/Meta |
| `PlayerMetaBase` | [`Assets/Scripts/Entity/Player/ExploreMeta.cs`](Assets/Scripts/Entity/Player/ExploreMeta.cs) | `OnPostInit` / `OnDestroy` 事件成对注退订、`Check*` 返回 `ErrorCode`、`[MsgHandler]` 先判 errCode 再写 Data |
| 纯规则 `Rules/` | [`Assets/Scripts/Rules/VisitRewardClaimPolicy.cs`](Assets/Scripts/Rules/VisitRewardClaimPolicy.cs) | 零 Unity/G/配置依赖，配套 NUnit 测试 [`qa/ClientRules.Tests/VisitRewardClaimPolicyTests.cs`](../qa/ClientRules.Tests/VisitRewardClaimPolicyTests.cs) |

优先使用以下防呆扩展 API（均已存在且不触碰 `TFWCore` AOT 层）：

- **安全获取/挂载组件**：`go.CheckAddComponent<T>()`（`Assets/TFWCore/Script/Utils/Common.cs`），**严禁**写 `GetComponent<T>() ?? AddComponent<T>()`
- **Tween 生命周期托管**：`tween.LinkToDisable(go)`（`WndMgr` 池化界面隐藏即杀）或 `tween.LinkTo(go)`（`Assets/Scripts/Extension/ClientGuardExtensions.cs`）

---

# Karpathy Guidelines

降低 LLM 常见编码错误的行为准则，源自 [Andrej Karpathy 的观察](https://x.com/karpathy/status/2015883857489522876)。**偏向谨慎而非速度；琐碎任务可酌情。**

原 §2 / §3 / §4 已上移至根 `.agents/rules/shared/`，此处**只留指针不留副本** —— 同一条规则维护两份就是漂移产地：

| 原条目 | 现在住哪 |
|---|---|
| §2 Simplicity First（最小实现、不做投机） | 根 `.agents/rules/shared/editing-discipline.md` |
| §3 Surgical Changes（只动必须动的、孤儿只清自己引入的） | 根 `.agents/rules/shared/editing-discipline.md`（四节逐条对应） |
| §4 Goal-Driven Execution（可验证目标前置） | 根 `.agents/rules/shared/design-decisions.md` §「可验证目标前置」 |

工作流程 / 验证类规则（任务分流、报告分档、改前改后自证、深度自查、子代理核验）同样在根 `CLAUDE.md`「工作规范总纲」，全仓（client + server）通用。

## 1. Think Before Coding
**别假设、别藏困惑、摆出权衡。** 实现前：显式说明假设，不确定就问；有多种解读就摆出来不要默默选一种；有更简单方案就说；不清楚就停下来点名困惑点再问。

> 仅 §1 保留原文 —— 它管的是**需求歧义**（有多种解读，猜错则整个工作白做）。根 [`.agents/rules/shared/design-decisions.md`](../.agents/rules/shared/design-decisions.md) §「充分上下文决策」管的是**实现路径选择**（有多种做法，猜错改回来即可）—— 两者触发条件不同，不可互相替代。
>
> ⚠️ **豁免只写在根侧**：「trivial 单路径改动（改字段名、改配置值、修拼写错误等）不适用此条」。§1 没有这句 —— 别据 §1 对琐碎任务也停下来问。