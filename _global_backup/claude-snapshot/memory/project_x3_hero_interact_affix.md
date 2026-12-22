---
name: project_x3_hero_interact_affix
description: X3 女仆俱乐部专属互动「解锁层2/层3 加 +20% 属性」功能的设计裁决与落地要点
metadata:
  node_type: memory
  type: project
  originSessionId: 61958801-6c0f-48e6-bf3d-befc7df0a8db
  modified: 2026-11-10T07:23:13.032Z
---

**2026-09-03 起做**。规则：解锁一层专属互动 → 永久 **+20%（万分比 2000）全部攻击 + 全部防御**；层2 耳语与层3 亲昵各算一份（全解锁 +40%）。**层1 共饮不给属性**（用户拍板）。

## 决策记录（为什么这么做）

- **层1 不给属性 = 用户定的**。技术上它本来就等价于至尊皮属性：层1 解锁判定 `IsSkinCanUse(至尊皮)` 与皮肤属性生效判定 `heroExtraInfo.unlockSkins.Contains(...)` 走**同一个函数**（`HeroesData.GetHeroExtraInfo` 填 unlockSkins 时用的就是 `IsSkinCanUse`）⇒ 要给层1 属性只需改 `HeroSkin.PropNum`，零代码。**现方案不动至尊皮的 15000。**
- **数值放共享层常量不放配置列**：规则是每层统一 +20%、不按英雄/层区分；加列要过导表 schema-gate + 重生成 proto，收益为零。`HeroClubUtils.InteractLayerAffixVal` 在 `CSSharedHotfix` 内 ⇒ **改这个数走热更、不必发整包**。要按英雄区分再往 `HeroClubInteract` 表尾加列。
- **★三个 effectType 都加真属性，不抄皮肤那条 else 分支**：`GetHeroSkinAffixInfos`（`HeroUtils.Affix.cs:872`）在 Troop 口径下只把皮肤折成虚战力 `POWER_CAP_AFFIX_ID`、**打仗不生效**。但互动层是玩家花「万能互动信物」买的，"买了打仗不生效"会成客诉 ⇒ 新写的 `GetHeroInteractAffixInfos` 三个 effectType 都加。**这是与皮肤属性的有意分歧。**
- **攻防共用一个 `{0}` 占位符**是有意的（声明"两数必然相等"）；要拆成独立数值必须同时改 16 语文案为 `{0}`/`{1}` 再传两参。机审两次报这个，都是误报。

## ☠ 核心技术坑：属性聚合层拿不到 HeroClubData

`HeroUtils.GetHeroAffixInfos` 只吃 `HeroesData` + `HeroData`，而解锁位图的真相源是 `HeroClubData.heroInteractLayerUnlock`（`heroClub.proto:25`）⇒ **推导不出来**。解法：

1. `struct.proto` 的 `HeroExtraInfo` 加 `repeated int32 unlockInteractLayers = 3`
2. `GetHeroAffixInfos` 加**可选**参数 `heroExtraInfo`（不传走旧行为 ⇒ 其余调用点零改动）
3. 双端 `HeroMeta.GetHeroExtraInfo` 借 `HeroClubMeta` 填
4. **排行榜 `RankSlotItemExtraData.heroExtraInfo` 走同一个方法** ⇒ 别人看这英雄也算得出；漏了就是「他自己看 100 万、别人看他 98 万」
5. 客户端"看别人"走 `HeroEx.Client.GetAffixHeroExtraInfo()`（`otherHeroesData != null` 时用服务端下发的那份）

⚠️ **`HeroExtraInfo` 是每次现场构造的传输对象**，不是持久化字段 ⇒ 加字段不构成第二个真相源。

## 顺带修的漏洞

至尊皮是三层的共同前置，但原先**只卡在客户端**（`UIHeroClub.InteractLayer.IsSupremeFormUnlocked`），改包直发 `HeroClubUnlockLayerReq` 可绕过。层没属性时只是白看视频，**挂上属性后就是白拿数值** ⇒ 服务端补校验，判定抽到共享层 `HeroUtils.IsSupremeSkinUnlocked`，新增错误码 **1055010**。

## 信物 1230 供需（用户说先不管，但记着）

- 配了 1230 的英雄只有 **3 个**：1014 / 1017 / 1043（`HeroClubInteract` 56 行里就这 3 行）
- 已有两个兑换档（`ActvExchange` 行 134603/134703，店 1346/1347）：1 个信物 = **10,000 勋章(1227)**，各限购 3
- 但勋章全部产出 = 两条阶段奖阶梯（`62001-62007` / `62101-62107` 各 6,150）+ 开箱每次 1 个 ⇒ **实际只买得起 1 个**，第 2 个要再开约 7,700 次箱
- 需求 = 3 英雄 × 3 个 = **9 个** ⇒ 名义 6 / 实际 1 / 需求 9，**供给严重不足**，那两个兑换档目前等于装饰

## 属性展示的最终形态（2026-09-03 二轮改定，第一版已废）

**第一版做法（已废）**：自造 i18n key `TXT_HeroClub_LayerLock_AffixDesc` = 「解锁后永久获得 攻击力+{0}% 防御力+{0}%」，一行、一个参数喂两处 `{0}`。

**为什么废**：过 L1_game_ux 的 ux-checklist「用词是否一致及准确」时抓到 —— 游戏统一词条名是「**所有水手攻击 / 所有水手防御**」（`BuffTemplate` 220000/220010 的 `AffixFormat`），自造文案写「攻击力」，玩家在属性面板和这个浮层会看到同一个东西的两种叫法。

**最终形态**：走 X3 通用 affix 管线 `UIHelper.GetAffixInfo(affixId, val, true)`，词条名 / 数值格式（`+20.00%`）/ 数值绿色（`<color=#82b03d>` 在配置里）全部与游戏内其他属性展示同源，且天然 16 语。⇒ 自造那条 key 零引用后**已删**。通用做法已归口进 `KB\方法论\活动程序开发\X3客户端GUI知识.md` 的控件模式库。

**两处展示，一个原则（徽章=概览 / 浮层=详情）**：

| 位置 | 内容 | 为什么 |
|---|---|---|
| 按钮徽章 `Txt_Affix`（96x32 @ 57,-50） | 简写 `+20%`，未解锁半透明=预览 / 已解锁实色金=生效 | 96 宽放不下带词条名的整句；放按钮上不用点开就能横比三层 |
| 浮层属性框 `AffixBox`（480x64 @ 0,-10） | 两行 `所有水手攻击 +20.00%` / `所有水手防御 +20.00%` | 框体=克隆 `ItemRow` 拿它自带的深色胶囊 Image，零新资源、同浮层视觉一致 |

⚠️ 框体节点**必须开 `m_RichText`**，否则 `AffixFormat` 的 `<color>` 标签会显示成字面量。
⚠️ 加框腾空间：`ItemRow` -81→-96、`Btn_Obtain` -192→-200，装配脚本这一步做成幂等。
⚠️ 徽章 `+20%` 与浮层 `+20.00%` 格式不统一，是**有意取舍**（空间所限），已知可议。

## 🔴 2026-09-07 重大变更：属性取值已改成【配置表方案】，我最初的常量方案被取代

**接手先看这条，否则会照着过期的常量方案改。**

会话进行期间有人（另一会话/同事）把方案改造成了「按英雄按层配」：
`HeroClubInteract` 表新增 4 列 —— `WhisperAffixID` / `WhisperAffixVal` / `IntimateAffixID` / `IntimateAffixVal`，
并在英雄信息页加了「互动属性1/2 +X% (未激活/已激活)」的展示（`UIHeroInfo.Skin.cs`）。
**用户裁决：「可以按他的方案来改BUG」** ⇒ 配置表方案是现行方案，常量
`HeroClubUtils.InteractLayerAffixVal`(2000) **降级为旧配置的兜底值**，不再是主口径。

### ★ 单一取值口：`HeroUtils.GetInteractLayerAffix(heroData, layer, out affixId, out affixVal)`
一层给**一条**属性（不是攻防各一条）。口径 = 表内四列优先，缺列兜底
`ATK_PCT_ALL_AFFIX_ID + heroData.SoldierType` + 常量 2000。
**三处调用方必须全走它**，任一处自己拼就会对不上：
1. `HeroUtils.GetHeroInteractAffixInfos`（属性结算）
2. `UIHeroInfo.Skin`（英雄信息页「互动属性1/2」）
3. `UIHeroClub.InteractLayer.RefreshLayerAffixPreview`（女仆俱乐部未解锁浮层）

☠ **实际踩过**：浮层写死 `ATK_PCT_ALL`+`DEF_PCT_ALL` 显示「所有水手攻击/防御」两条，
而英雄信息页按配置出一条「斗士攻击」——同一份收益两个界面两种说法。抽单一口后修掉。

## ☠☠ 头号坑：晋升英雄 cfgID 必须归一到英雄组（否则「解锁了却显示未激活、属性也不生效」）

**2026-09-07 实际线上级 BUG**。凌霜有三个形态，`HeroGroup` 都是 `1043`：
`1043` 基础 / `10431` 一阶晋升 / `10432` 二阶晋升（柳柳同理：1014 / 10141 / 10142）。

| | 用的 key | 结果 |
|---|---|---|
| 解锁写入（`UIHeroClub.InteractLayer` → `ReqUnlockInteractLayer`） | `GetViewBaseHeroCfgID()` = **组号** | `heroInteractLayerUnlock[1043]` 置位 |
| 读取判定（`UIHeroInfo.Skin` / 属性聚合） | `heroData.cfgID` = **真实 ID** | `[10431]` 空 ⇒ 判为未解锁 |

`GetViewBaseHeroCfgID` 的注释早写明了陷阱（「交互配置按英雄组配；**注意好感/红点仍用真实 cfgID**」）
—— 两套口径并存，读那侧漏了归一。

**修法（已落地）**：新增 `HeroClubUtils.NormalizeInteractHeroCfgID(heroCfgID)`，套在**四个存读收口**：
①客户端 `HeroClubMeta.IsInteractLayerUnlocked` ②服务端同名方法
③服务端 `TryUnlockInteractLayer` 写入 key（幂等防御）④查 `HeroClubInteract` 配置处（两个界面 + 共享层）。
⚠️ 归一函数**取不到 CHero 配置时退回原值、绝不返回 0** —— `GetHeroGroupIDByCfgID` 失败返回 0，
把位图 key 变成 0 是新事故。

**推广判据**：任何「按英雄存的玩法数据」都要先问一句 —— **key 是组号还是真实 cfgID？**
位图/字典类数据尤其危险（读不到只是静默 false，不报错）。

## ⚠️ 2026-09-07 仓库状态（危险，未收口）

- **主仓 `C:\x3-project` 在别人的分支** `feature/flashsale-open-fill-qa-20260903`（限时抢购）
- **我的 worktree `C:\x3\wt-interact-affix` 已被清掉**（不是 git 仓了），但分支
  `feature/hero-interact-affix-20260903` 本地+远端都在（4 个 commit，MR !1936）
- **主仓工作区混着三部分、全部未提交**：①我 staged 的常量方案实现（9 文件/205 行 = MR !1936 那套）
  ②配置表方案改造（`HeroUtils.Affix` + `UIHeroInfo.Skin`，**不是我写的**）③我的归一化 BUG 修复
- 🔴 **风险**：谁在这分支 `git commit -a` 会把这堆一起提进抢购分支
- 备份：`KB\产出-交互原型\X3_女仆俱乐部专属互动\_未提交改动备份_20260907.patch`（301 行）
- ⏳ **待用户拍板**：A 三部分一起提到我的分支并更新 MR !1936 / B 只提归一化修复 / C 先不提

## 测试环境备忘（2026-09-07）
本地服 3080、玩家 29002。给测试号解锁至尊皮：
`python ~/x3_gm.py "!gm @29002 GMUnlockHeroSkin <皮肤ID>"`（`GMUnlockHeroSkin` 幂等，重复发 errCode=0）。
柳柳至尊皮 = **101402**（进阶自传说皮 101401，属性 220001/15000，战力 180000）；凌霜至尊皮 = 104303。
⚠️ 皮肤配置**本来就有**，不用新建 —— 要"加皮肤"通常是指给测试号解锁。

## 冷启动接管：改完怎么验（本轮实测的四步链路）

新 agent 接手改这个功能，验证顺序照抄这个，别自己摸：

| # | 验什么 | 怎么验 | 通过判据 |
|---|---|---|---|
| 1 | 服务端编译 | worktree 里先 `MakeLink` 建 20 条软链（`os.symlink` 要提权 ⇒ **用 junction**：`New-Item -ItemType Junction`），再 `dotnet build GameServer.Hotfix` | 0 错误。**没建软链会报 ~500 个错**，全是找不到基础类型，与你的改动无关 |
| 2 | proto 生成 | Editor 内 `ExecuteMenuItem "Framework/ProtoBuf/Generate ProtoBuf Script"`（18.8s，**不用 batchmode**） | `Protos/struct.cs` 里字段+Encode+Decode 全在。全量重生成会冒 80+ 个 M，`git diff --numstat` 一查只有目标文件真变，其余 CRLF 幻影 |
| 3 | 客户端编译 | `client.py recompile` | 只认**日志 delta** 里有没有新增 `error CS`（`hasErrors` 粘滞、`compilationTime` 长短都不是判据） |
| 4 | 界面真显示 | ①`eval "GameCommon.HeroClubUtils.InteractLayerAffixVal"` 取到 2000 = 代码已重载 ②`invoke LocalizationMgr.Get <key>` 取到文案 = bytes 有 key ③**关窗重开**界面 | 三条缺一个都看不到徽章 |

**☠ 本轮"没看到"踩的就是 ④**：i18n 只进了 gdconfig 的 tsv，客户端读 bytes ⇒ `Get` 返回空串 ⇒ `txt.text=""`；
加上 `InitInteractLayers` 的 `mInteractLayerBound` 一次性守卫让节点引用锁在旧 prefab。
详见 [[reference_x3_i18n_runtime_verify]] 末段（含「与客户端基线对齐取 bytes」和 `LocalizationMgr.Update` 热重载）。

**机审四次报问题**（详细裁决与通用规律见 [[workflow_x3_protected_branch_mr]] 末段）
**前三次全部核实后判为误报**（判前必查前提，别照着改）：
1. 「重复 Add 属性无限膨胀」→ `HeroesData.GetHeroExtraInfo` 三条 return 全是 `new`，天然幂等（仍加了 `Clear()` 当契约变更的防线）
2. 「攻防共用 `{0}`」→ 调用方只传一个参数，`Format("攻+{0}% 防+{0}%", 20)` 渲染正确；共用占位符是**有意声明"两数必然相等"**
3. 「tsv 列数不齐 → 数组越界/启动 Panic」（gdconfig !595）→ **运行时加载 bytes 不解析 tsv**，且导表已把短列补 0（产物核对 4 字段各 56 条、分布 `{0:55, 有值:1}`）。⚠️ 它还把「柳柳/赛米拉留空」当成漏配 —— 那是**设计意图**（走兜底）。越界证伪，但"显式补齐更规范"已采纳（`860a5f23`，全表补到 28 列，diff 纯 56/56 列数变化）

4. 「空 int 列 → FormatException / 启动崩溃」（gdconfig !595 第二轮）→ 误报。`ExcelReader.normalizeValue` 的 int 转换是**正则守卫**的（`re.fullmatch(r"[+-]?\d+", ...)`），空串进不了 `int()`；且导表已转 0；且**留空是工程惯例**（扫 80 张表：非序号 int 列留空 73 / 填 0 三）⇒ **不改**

⇒ 规律：**机审报的现象常常真，但归因常常错**。核实成本远低于照着改的代价 —— 四次里只要有一次照改，就会把设计意图当 BUG 修掉（本例填 0 会把「留空走兜底」写死）。

## 🟢 2026-09-07 已提 MR 到 qa（当前主线，看这两个）

| 顺序 | MR | 内容 |
|---|---|---|
| **① 先合** | gdconfig **!595** `feature/hero-interact-affix-qa-20260907` | `HeroClubInteract` 24→28 列 + 6 个 i18n key |
| **② 后合** | x3-project **!1984** 同名分支 | 完整功能 + 两个 BUG 修复 + UI（19 文件） |

**顺序不能反**：那 4 列在 qa 上不存在（幽灵列），配置不先合，代码 MR 合进去别人重生成 proto 就炸。
两个 MR 都 `can_be_merged`。

✅ **旧 MR 已关闭**（2026-09-07，用户确认「原来的可以删」）：x3-project **!1936** 与
gdconfig **!575**（→ dev_festival 的常量方案版）均已 `close`，关前都留了说明写清
"为什么被取代 + 替代 MR 号 + 合并顺序"，避免以后有人翻到旧 MR 照着做。
qa 那两个用 **close+reopen 重触发机审**（不新建 MR —— 新建会丢掉已有讨论和证伪回复）。

**提交时的取舍（接手要知道）**：只挑了本功能的文件 —— gdconfig 没带
`PostProcessData.py` / `ActvOnline*`（别人的周年庆在途），x3-project 没带
`MechaMeta.Skin.cs`（别人的 163 行）。服务端 `HeroMeta.cs` / `HeroMeta.API.cs` 是从
dev_festival 分支补导的（主仓从来没有过这两个文件的互动层改动），已验它们在 qa 与
dev_festival 同版本才落。

**qa 基线验证**：服务端 `dotnet build GameServer.Hotfix` = 0 错误（重建 16 条 junction +
补 protobuf-net）；配置 `ExportTable.py` exit=0 + 三签名齐 + 产物 56 行字段核对通过。
⏳ 两边都**未跑 Jenkins 导表**；i18n bytes 要等导表才到客户端。

⏳ **柳柳(1014) / 赛米拉(1017) 的 4 列没填值**，现在走兜底（兵种攻击 +20%）。
要配专属词缀只改配置表，代码不用动。

## 产出

- x3-project **MR !1936** `feature/hero-interact-affix-20260903`（→ dev_festival）
- gdconfig **MR !575** `feature/hero-interact-affix-i18n-20260903`（两个 i18n key × 16 语）
- 徽章装配 = Editor 菜单 `Tools/X3/Install HeroClub Interact Affix Badge`（`HeroClubInteractAffixBadgeTool`），幂等、按路径查找与基线无关
- ⚠️ **`UIHeroClub.prefab` 在 qa 与 dev_festival 差 2+/461-** ⇒ MR 只带脚本不带 prefab 改动，需在 dev_festival 基线的 Editor 上跑一次菜单项
- ⏳ 仍缺：Jenkins 导表、未进 Play 实机看过

相关：[[reference_x3_unity_mcp]]（本轮沉淀了 4 条 Editor/proto 新规律） [[reference_x3_cosmetic_attribute_chains]] [[project_x3_hero_skin_active_buff]] [[reference_x3_siren_dungeon]]

## ✅ 仓库状态：gdconfig 侧已合（2026-09-08 18:20 复查）

> **09-08 18:20 实测**：`origin/qa` 与 `origin/dev_festival` 的 `HeroClubInteract` **都已 28 列**，
> 4 个 `TXT_HeroClub_SkinInteractAffix_*` key 两边也齐 ⇒ gdconfig 侧 `!595`/`!615` **已合**。
> （`origin/dev` 仍 24 列 = 主干未同步，正常。）
> ⚠️ 17:40 那次查还是 24 列 —— **这类状态一小时内就会变，报「合没合」必须现查，别抄上文**。
> 核法：`git show <branch>:tsv/HeroClubInteract__HeroClubInteract.tsv | head -1 | awk -F'	' '{print NF}'`
>
> ☠ **合进来的代价**：`68d51746 Merge branch 'qa' into feature/hero-interact-affix-qa-20260907`
> 是**旧基线快照**（同批 `5052cf66` 自述「直推会丢 277 个 key」），合进 qa 时把别人后加的
> `TXT_Pack_Tag_130070/130071` **静默冲掉了**（已由 MR `!629` 修回）。
> ⇒ 机理与防法见 [[reference_x3_i18n_workflow]]「你加的 i18n key 会被别人旧基线分支的合并静默冲掉」段。

> ⚠️ **「已收口」指 MR 齐了，不等于已进分支**。实测 `origin/qa` 与 `origin/dev_festival` 的
> `tsv/HeroClubInteract__HeroClubInteract.tsv` **仍是 24 列**，28 列只在两个 feature 分支上
> （`origin/feature/hero-interact-affix-qa-20260907` = `860a5f23`、`-df-20260908`）。
> ⇒ **功能在 qa/df 上还是缺的，MR 得有人合**。核法：`git show <branch>:<表> | head -1 | awk -F'	' '{print NF}'`。
> （09-08 清 worktree 时实测发现；那两个 feature 分支在远端，本地 worktree 删掉不丢内容。）

配置表方案（4 列 + i18n）与客户端/服务端取值口，**qa 与 dev_festival 两侧都已有 MR，四个齐了**：

| 侧 | 仓库 | MR | 源分支 |
|---|---|---|---|
| qa | gdconfig | `!595` | `feature/hero-interact-affix-qa-20260907` |
| qa | x3-project | `!1984` | `feature/hero-interact-affix-qa-20260907` |
| **dev_festival** | gdconfig | **`!615`** | `feature/hero-interact-affix-df-20260908` |
| **dev_festival** | x3-project | **`!2037`** | `feature/hero-interact-affix-df-20260908` |

dev_festival 两侧都是从 qa 侧分支 **cherry-pick**（带 `-x` 溯源行），零冲突：
- gdconfig：`39b0ce26` + `860a5f23`
- x3-project：`f9d932c3e7c` + `b02dd2430d3` + `65e050d37b1`

**为什么必须两侧都提**：qa 与 dev_festival 是**双向分叉**，不能整支合。只提一侧＝预约回归重演
（见 `feedback_fix_regression_on_all_branches`）。

**为什么用 qa 侧那份做真源、不用主仓当时的脏改动**：主仓 `C:\x3\gdconfig` 工作区里有一份更早的草稿
（数据行只到 24 列），qa 侧 `860a5f23`「tsv 全表补齐到 28 列(机审建议)」是它的**超集**——
去掉行尾补位后逐字节相同。核法：`sed 's/\t*$//'` 归一化后 `diff -q`。

**配置侧数据现状**：只有 43 号（英雄 1043）填了值，耳语/亲昵各 `220003 / 2000`（万分比），其余行一律 `0`。
i18n 新增 4 key（`TXT_HeroClub_SkinInteractAffix_Active` / `_Inactive` / `_1` / `_2`）+ 改 `TXT_HeroClub_LayerLock_Desc`。

⚠️ **compat 闸对本改动的人工确认结论**（L2 AI 审挂了，见 `workflow_x3_protected_branch_mr`）：
L1 8 处命中里只有 `HeroClubUtils.IsInteractLayerAffixSource` / `HeroUtils.IsSupremeSkinUnlocked` 两处是本改动，
均为**新增判定函数、无既有分支改写**；唯一那条 `proto_breaking`（`mecha.proto`）是 dev_festival 既有内容、与本改动无关。
本改动对协议的唯一触碰是 `struct.proto` 加 1 个新 tag 字段，protobuf 向后兼容。

## 🔴 已知缺口（2026-09-08 19:5x 查出，上面「已收口」要按这条打折）

`TXT_HeroClub_LayerLock_Desc` 的**新文案没落地**，dev_festival 和 qa 上都还是旧值：

| | 值 |
|---|---|
| 应该是（`39b0ce26` 里改的） | `解锁后可播放互动剧情，并获取以下属性` |
| `origin/dev_festival` 实际 | `解锁后可播放该互动剧情` |
| `origin/qa` 实际 | `解锁后可播放该互动剧情` |

**怎么丢的（新故障形态，别再踩）**：我提的 `!615` 分支后来被加了一笔
「重建 i18n：以 origin/qa 为底只补 5 个 `TXT_HeroClub_*` key（原分支是旧基线快照，直推会丢 277 个 key）」。
那次重建**只补「新增 key」，对「既有 key 的修改」视而不见** ⇒ 4 个新 key 全保住（已核 4/4），
`LayerLock_Desc` 是改既有行、被 qa 基线的旧值盖回去了。

**后果**：层级解锁弹窗现在会渲染属性列表（互动属性1/2 + 已激活/未激活），
但说明文案还停在「只能播剧情」，没提属性 —— 不崩，纯文案与功能不匹配。

**修法（一行，df / qa 各一笔）**：
```bash
python C:/Users/linkang/.claude/skills/x3-config-export/scripts/tsv_edit.py \
  --repo <worktree> set --file tsv/i18n/Text__Text.tsv \
  --id TXT_HeroClub_LayerLock_Desc --col 3 \
  --old "解锁后可播放该互动剧情" --new "解锁后可播放互动剧情，并获取以下属性"
```
⚠️ 16 语都要跟着改（不只中文列），否则导表会报 `curParamCount != chineseParamCount` 之外的语种不一致；
本次原始改动是 16 语全改的，值可从 `git show 39b0ce26 -- tsv/i18n/Text__Text.tsv` 取回。

## ★ 2026-09-08 数值定档：耳语 20% / 亲昵 40%（用户拍板，两个角色同一套阶梯）

原来只有凌霜配了值，且耳语=亲昵=2000（20%/20%），柳柳/赛米拉四列留空走兜底（20%/20%）。
用户实机看到柳柳「互动属性1/2 都是 猎人攻击 +20%」，定调**应该是 20%/40%**，并拍板凌霜跟改。

| 英雄 | 耳语(25/26列) | 亲昵(27/28列) | 词条名 |
|---|---|---|---|
| 1014 柳柳 | `220001 / 2000` | `220001 / 4000` | 猎人攻击（=她皮肤 101402 的 220001，也=兜底兵种） |
| 1043 凌霜 | `220003 / 2000` 不动 | `2000` → **`4000`** | 斗士攻击 |
| 1017 赛米拉 | 仍留空走兜底 | 仍留空走兜底 | —— |

`220000/1/2/3` = 所有水手/猎人/射手/斗士 攻击（`Property__BuffTemplate`，`220010`=所有水手防御）。
**配 affixID 时取该英雄皮肤那条的同号**（柳柳皮肤 220001、凌霜 220003），与兜底
`ATK_PCT_ALL + SoldierType` 算出来的是同一条 ⇒ 显式配 = 兜底值，不会改变词条名。

**产出（qa / dev_festival 双侧各一份，双向分叉不能整支合）**：
gdconfig **!632**（→dev_festival，`feature/hero-interact-affix-2040-df-20260908`）/
**!633**（→qa，`feature/hero-interact-affix-2040-qa-20260908`）。
两份内容相同，还捎带了下面那条 DK 修复的配置侧一半。

## 🔴 同批修的另一个 BUG：周年福箱·柳柳「至尊」预览徽章串成凌霜图（根因＝DK 白名单，不是配置错）

**别按「配置填了凌霜 ID」去查** —— `ActvCrafting` 1519 的 `SupremeSkinID=101402`、
两条 DK_Video 全是 liuliu、`Item 5301411` 指向 `101402`，配置全对；
同一段代码里按 `101402` 判定「关掉凌霜专属金环」的分支**还生效了**（截图里金环确实没了）。

根因：徽章的 DK `DK_img_hero_supremeset_icon_skin_liuliu` **只被客户端 C# 硬编码引用**
（`UIActvCraftingFrostPreview.cs` 的 `LiuliuSupremeSetEntryIconDK`），
没有任何配置表引用 ⇒ 永远进不了 `tableResInfo.txt` 白名单 ⇒ 运行时返 `""` ⇒
`TFWImage` 保持上一张 sprite = 凌霜的图。凌霜那张能显示纯属**它被配成了道具 5304311 的图标**。
机理、定性命令、推广判据全部写进 [[workflow_x3_dk_registration]]「第五个坑」。

**修法**：`Item 5301411.DK_Icon`：`DK_Role_C_14_Skin02`（308x420 不透明英雄卡）
→ `DK_img_hero_supremeset_icon_skin_liuliu`（256 透明半身徽章，与凌霜同规格）。
配置侧并入 gdconfig !632/!633；客户端侧另补 Display_Item 注册（原先只写了 Path = 孤儿）
x3-project **!2064**（df）/ **!2065**（qa）。

**顺带核过、确认没问题的**：福箱奖励组 62211-62216（凌霜）与 62311-62316（柳柳）道具完全分离，
无交叉污染；`UIHeroSupremeSetPop`（预览弹窗）全配置驱动、零硬编码角色。

## 🔬 复现 cfgID 归一类 BUG 的造状态配方（2026-09-17，X3NEW-3504 线上单实操）

**线上单 X3NEW-3504**：玩家买了霍普金斯月影华裳 + 耳语/亲昵两信物（各 $49.99），
两信物均已扣费余额归零（reason=`player_hero_club_interact_unlock_cost`），
但属性面板斗士攻击只有 100%（=皮肤本体），互动的 30% 没发。

**霍普金斯同样有晋升形态**（`Hero__Hero.tsv`）：
```
cfgID=1034   HeroGroup=1034   兔女郎-VIP
cfgID=10341  HeroGroup=1034   兔女郎-一阶晋升
```
⇒ 与 09-07 凌霜/柳柳那次同一个坑的形态，**这是本坑第二次以不同英雄暴露**。

### 本地服 3080 造状态（三条 GM，实测全 errCode=0）
```bash
python ~/x3_gm.py "!gm @29002 GMAddHeroSpecial 10341"                    # 加晋升形态(GMAddHero 只会加基础形态)
python ~/x3_gm.py "!gm @29002 GMUnlockHeroSkin 103402"                   # 解锁月影华裳至尊皮(三层的共同前置)
python ~/x3_gm.py "!gm @29002 GMHeroClubSetInteractLayerUnlock 1034 0 1" # 两层解锁位图, layer=0=耳语+亲昵同设
```
- `GMAddHeroSpecial <cfgID>` 才能加**指定形态**；已有会返 `1014001 HeroAlreadyExists`（不是错误）。
- 位图 GM 返回 `mask 0 -> 12` = bit2(耳语)+bit3(亲昵) 都置位。

### ★ 这个 GM 的关键特性：**不做 cfgID 归一，直接拿传入值当 key**
`HeroClubMeta.Gm.cs` 里 `Data.heroInteractLayerUnlock[heroCfgID] = newMask` 是裸写，
而真实解锁路径 `TryUnlockInteractLayer` 才走归一。
⇒ **正好能精确控制位图落在组号还是真实 ID，做 A/B 对照**：
```bash
# A组(模拟线上): 位图挂组号, 读取侧若用真实ID 就查空
... GMHeroClubSetInteractLayerUnlock 1034  0 1
# B组(对照):     位图挂真实ID
... GMHeroClubSetInteractLayerUnlock 10341 0 1
... GMHeroClubSetInteractLayerUnlock 1034  0 0   # 清掉A组
```
**任何「按英雄存的位图/字典」类 BUG 都可以用这招二分**——先确定是不是 key 对不上，再往下查。

### 复现判据（本次实测）
属性面板「斗士攻击」明细里，**互动那一条整条不存在**（不是显示 0%）：
```
from Heroine 294.02% / Level 47.32% / Stars 86.40% / Infatuation 23.10%
from Skins 100.00%  ← 只有皮肤本体
from Gears 7.20%
```
⇒ 说明 `GetHeroInteractAffixInfos` 返回空集合，不是返回了 0 值。判"有没有生效"看**条目在不在**，别只看数字。

⚠️ 改完位图**必须关掉界面重开或重登**：客户端 `heroExtraInfo`/`unlockSkins` 是登录整包下发的副本，
GM 侧 `RefreshHeroNumericByCfgID` 只刷服务端缓存。

## 🔴 X3NEW-3504 结案：**不是属性没生效，是属性详情页缺来源条目**（2026-09-17）

线上单报「两信物已扣费，斗士攻击只有 100%，互动 30% 未生效」，报告人已排掉配置层和显示口径，
结论指向"代码没发属性"。**实测推翻：属性一直是生效的，只是详情页没列这一项。**

### ☠ 通用诊断手法：**总值减明细，差值就是被吞掉的那一项**
玩家截图里：
```
明细  Level 47.32 + Stars 86.40 + Infatuation 23.10 + Skins 100.00 + Gears 7.20 = 264.02
总值  from Heroine                                                              = 294.02
差值                                                                            =  30.00  ← 正好 耳语10%+亲昵20%
```
再用 GM 清掉位图复验：总值掉成 `139.00 = 等级39 + 皮肤100`，**差值随之消失** ⇒ 坐实 30% 本来就在总值里。
⇒ **凡「X 加成没生效」类单，先做这个减法**：差值等于疑似缺失项 = 值在、只是没展示（改 UI）；
差值为 0 = 真没算进去（改计算）。**两种修法完全不同，先分流再动手。**

### 属性详情页加一个来源要改「四处」（`UIHeroPower.cs` + `HeroUtils.Affix.cs`）
下次再加来源照抄，漏任一处的表现各不相同：

| # | 位置 | 漏了会怎样 |
|---|---|---|
| 1 | `UIHeroPower.SourceType` 枚举加成员 | 编译不过 |
| 2 | `mSourceDesc` 字典加 `{SourceType.X, "文案key"}` | 该行**文字空白** |
| 3 | `sShowSourceTypes` 列表加成员 | **整行不出现**（本单就是这个） |
| 4 | `GetAffixVal` 加 `case SourceType.X` 取值 | 该行显示 **0%** |
| 5 | i18n 新增该文案 key（16语，**每条必须含 `{0}`**） | 文字空白（`{0}` 用于拼属性名） |

本次落地：新增 `HeroUtils.GetInteractAffixVal`（与 `GetSkinAffixVal` 同族，内部调早就存在但没人从详情页调的
`GetHeroInteractAffixInfos`）+ 上述四处 + i18n `Text_HeroAttrInfo_HeroInteract`。
`Interact` 插在 `Skin` 之后（同源于外观/俱乐部）。客户端 recompile `hasErrors:false` 通过。

### 顺带查出的真遗漏（未修，建议单独提单）
`HeroUtils.Affix.cs` 的 `GetBuildAffixVal(..., HeroExtraInfo heroExtraInfo, ...)`
**收了 `heroExtraInfo` 参数却没传给内部的 `GetHeroAffixInfos`**
⇒ 按本功能设计「不传 heroExtraInfo 就走旧行为=不算互动层」，凡走这条链算出的值都漏互动加成。

### 已排除的两条（别再查）
- **cfgID 归一不是根因**：桥上实测 `NormalizeInteractHeroCfgID(10341)→1034` 正确，
  客户端 `HeroClubMeta.IsInteractLayerUnlocked`(cs:68) 确实调了它。09-07 的修复是好的。
- 扣费与位图置位**不是非原子**，两步都成功。

## ⏳ 未收口（2026-09-17 会话结束时状态，接手先看这条）

### 1. ✅ X3NEW-3504 的界面修复**已提交**（2026-09-17 收口）
- **客户端**：`53a7113` @ `x3-project` **dev_festival**（+25 行，2 文件）
  ☠ 提交时工作区有**别人的 121 个在途改动**（图集/贴图/ActivityMeta/social.cs…）
  ⇒ 用**路径限定 commit**（`git commit -F - -- <file1> <file2>`）只提自己的，
  提完 `git show --stat` 复核确实只有这两个文件。**绝不 `git add .`**。
- **i18n**：`Text_HeroAttrInfo_HeroInteract`（16 语）→ **MR !794 → dev_festival**

★ **i18n 特意跟着代码走 dev_festival，没提 dev**：`UIHeroPower.mSourceDesc` 映射到该 key，
代码在 dev_festival 而那边原本没这 key ⇒ 不同分支的话详情页那行**算得出数值但词条名空白**。
**推广判据：代码引用的新 i18n key，必须与代码进同一条分支线**，否则功能残缺且不报错。
（gdconfig `dev` 工作区里那份冗余副本已比对逐字节相同后丢弃）

⏳ **运行时仍未验证**：i18n 只在 MR 里、客户端读 bytes ⇒ 合入+导表前游戏内那行仍空白。

### 2. `GetBuildAffixVal` 参数没往下传（真遗漏，未修）
`HeroUtils.Affix.cs` 的 `GetBuildAffixVal(..., HeroExtraInfo heroExtraInfo, ...)`
**收了 `heroExtraInfo` 却没传给内部的 `GetHeroAffixInfos`** ⇒ 按本功能设计「不传就走旧行为=不算互动层」，
凡走这条链算出的值会漏互动加成。与 3504 不是同一个问题，建议单独提单。

### 3. 测试号现场（本地服 3080 / 玩家 29002）
已造好：霍普金斯基础 `1034` + 晋升形态 `10341`、月影华裳至尊皮 `103402`、
两层互动解锁位图挂在**组号 `1034`**（`mask=12`）。接手可直接复用，不用重造。

- 09-24 女仆俱乐部顶部「传说/至尊」页签加宽（194→420，同福箱 1ba1f65 做法）→ MR !2831 → qa；同控件在 `Role/UIHeroInfo.prefab` 仍 194 宽未改。配方见 KB GUI 知识「同款控件散落多个 prefab」。

## ☠ 2026-10-31 线上 BUG：至尊皮拥有了，吻/亲昵层还提示「集齐至尊套装后解锁」
- **现象**：玩家 2523272（服 2580）拥有夜玫瑰至尊 104203，手里有 4 个 1230，俱乐部「吻/亲昵」两层只显示标题和「集齐至尊套装后解锁」，没有解锁按钮。
- **根因**：新至尊皮加互动时，**英雄基准行（DressCfgID=0）的 `WhisperUnlockItem/IntimateUnlockItem` 没填**（夜玫瑰行 42、阿迪娜行 22 都是 0|0）。层 2/3 的信物双端都只读基准行：服务端 `GetLayerUnlockItem<=0` 直接回 ParamError，客户端 `GetLayerUnlockItemID==0` 就收起按钮，文案退化成「集齐…后解锁」。⇒ **这条文案不等于「至尊没解锁」**，先查基准行的信物列。
- 10-12 的 5cbccb331ea 只加了皮肤行 60/61（改层名），漏了基准行；同期哈妮 36 / 露娜 45 是补过的。
- **修**：两行都改成 1230|1230。df !4794 已合（627234a1f6a），master !4795 待 Maintainer 合。补偿：夜玫瑰至尊 20 人各 10 颗庆典弹珠 1214，mailId 4914199 待 iGame 放行；对外口径是「数据异常，5 天内修复」，不提配置（用户 10-31）。案子入口 `KB\产出-数据分析\X3_万圣_夜玫瑰至尊互动解锁补偿_20261031\_目录说明.md`。发布方式：服务端配置热更 + 客户端 DLC（客户端也读这张表决定按钮显不显示）。
- **防再犯**：新至尊/专属互动皮上线前，先查 `HeroClubInteract` 里该英雄 `DressCfgID=0` 那一行的 [22][23] 是否 >0。
- 同类扫描（10-31）：黑五的星璃 1044（至尊 104404）、艾琳娜 1047（至尊 104703）基准行也是 0|0。用户说「黑五的还没上线不用管」，**这次不改**；黑五封包前总检时再确认一下是否需要补信物。

## 🔴 11-10 现码核对（以此为准，上文「+20% 全部攻防 / 数值放常量」已过时）

`origin/dev_festival` 的 `HeroUtils.GetInteractLayerAffix`：一层只给**一条**属性，读英雄基准行 `HeroClubInteract` 第 24~27 列 Whisper/IntimateAffixID/Val（1014/1043 已配 220001/220003 = 2000/4000）；**列空 → 兜底 `ATK_PCT_ALL_AFFIX_ID + 兵种` × 2000**。☠ 表头写「0/空=不发放」与代码相反，配置关不掉；11-10 提案加 `AffixVal=-1` 显式关闭（阿米娜第 2 层用，待 leader 同意，见 KB 互动QTE `01_…接口方案` §4b）。

## ☠ 11 月至尊互动边框不贴边 ⇒ 俱乐部层视频上下漏（11-10 实证）
现役对齐＝`Root/Cg`（铺满+RectMask2D padding0）下 FirstFrame / VideoRoot（ScaleAndCrop）/ FrameOverlay 三层同尺寸铺满，**不漏靠的是边框图本身贴满画布四边**（夜玫瑰 104203 第 0 行 100% 不透明）。艾琳娜 104703 / 星璃 104404 的 `interact_frame_bg` 上下各空 ~45–50px 透明（bbox y 49–1549 / 43–1556）⇒ 上线后层1/2/3 视频都会从上下沿露出。当年 verify 报「贴边不通过」被当误报放过。验收边框必量 alpha 第 0 行/第 10 行不透明率，别只看内区透明率。证据：万圣录屏 review_r23 第 46s 夜玫瑰实机帧。
- 修法演进（11-10）：先「内框外整块填实心色」合入 df/df11（!5359/!5360，11-13 先用，俱乐部里像深色衬底）；但在预览小窗里月冠上方出现一条实心色块（用户判 BUG）。☠「只在花饰外轮廓内补缝」做不成（镂空缝把框外与中孔连通）。终版＝**回退原图 + 代码按离线内缩表把 VideoRoot 内缩到「四边 ≥99% 被花饰盖住」的矩形**（`x3_heroclub_frame_edge_check.py --table`，贴边边框内缩 0），随播放器/预览 MR 一起发。

## 层互动视频播放链路（11-10 摸底补）

`UIHeroClub.InteractLayer.cs`：点层 → `PlayInteractLayerVideo` → `LayerVideoPath` 先读 `HeroSkin.DK_Interact{Drink,Whisper,Intimate}Video`，空则拼 `RoleF{英雄}_{皮肤}_interact_{drink|whisper|intimate}_sbs.mp4` → 在 `Root/Cg/VideoRoot` 单支播完 → `OnInteractLayerVideoEnd` 关 Cg 回 idle。无分支/输入/字幕；播放器 `UIVideoPlayer` 支持音轨（播时暂停 BGM）。☠ 层按钮固定 `LAYER_COUNT=3` 全显示，没有「某皮只做 2 层」开关（阿米娜要 2 层，组件里补：无视频/时间轴且无首帧⇒隐藏）。非至尊皮进层互动走 `HasSkinOwnInteract`（先例月影华裳 103402）。11 月至尊 R5 原图已不在 KB，服装真源用 `_FINAL_可落库\派生三件\Role_F_47_Skin03 / Role_F_44_Skin04`；星璃原层3 开场缺立绘的星纱兜帽。改成 QTE+语音要新做通用状态机组件（11-10 leader 定由 Claude 窗口牵头，阿米娜 linkang-64 与 11 月两款至尊共用），见 `KB\产出-数值设计\X3_11月黑五节日\互动QTE_20261106\00_摸底_20261110.md`。

## 11-10 补充（钓鱼阿米娜耳语信物案）

- ☠**按英雄配「不给属性」要填 WhisperAffixVal=-1**：HeroClubInteract 的 WhisperAffixID/Val 留空时，代码兜底成 2000（+20%）；3c 在共享层加了「ID 空 + Val=-1 = 显式关闭」口径（随阿米娜组件 MR）。用户 11-10 定阿米娜第 2 层不给属性。
- **专属信物 = 某款皮肤层内容的钥匙**，不是通用道具：1246 描述「解锁爱莉希雅『秋林宁芙』的专属互动·耳语」。给新英雄卖信物前，先确认该皮肤真有那一层的互动内容，否则是「卖没有门的钥匙」。非至尊皮也能做层互动（先例：月影华裳 103402）。
- 解锁扣信物顺序：专属信物优先，不够才扣万能信物 1230（`HeroClubMeta.InteractLayer.cs`）。WhisperUnlockItem 列有 Item.ID 外键，道具行要先合入或同批合入。
- 阿米娜 = 英雄 1020，第 20 行；专属耳语信物 = 新道具 1249，钓鱼商店 850124 卖 5000 鱼币限 1（入口 `KB\产出-数值设计\X3_11月黑五节日\钓鱼优化_数值_20261105\收口_20261110\阿米娜耳语信物_商店档_1400\README.md`）。
