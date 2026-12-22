---
name: reference-x3-aidocs-index
description: X3 工程自带的 AIDocs 文档库（按模块的实现案例 + UI 换皮规范 + 通用规则）——查 X3 怎么做过某功能/界面先来这里
metadata: 
  node_type: memory
  type: reference
  originSessionId: 0213ed64-c73a-4cb3-b21e-bc2c661dfd3d
  modified: 2026-08-04T10:57:59.706Z
---

# X3 AIDocs 文档库：`C:\x3-project\AIDocs\`

X3 工程仓自带的**按模块实现文档库**，查"X3 之前怎么做过这个"的第一站（比翻代码快）。

## 目录构成（30+ 模块）
> ⚠️ 2026-09-23 起本节**不再手维护全量目录**：以仓内 skill `x3-features-index`（业务域）/ `x3-frameworks-index`（通用架构 35+ 篇）/ `client-ui-common-rules`（UI 规则 13 份）为准，它们更新更勤。本节只留 08-04 快照供对照。
按玩法/系统分目录，多数含 `00-overview.md` / `01-configs.md` / `02-protocols.md` / `xx-ui-*.md` 三段式：
`alliance-ipo`（含 12~25 共 10+ 份 UI 设计文档，UI 文档最全的模块）· `coin-pusher` · `card-book` · `bp-fund` · `BP改三挡` · `lucky-drop` · `slg-meteor-war` · `circus-festival` · `马戏节Gacha` · `Siren` · `hero` · `home` · `rank` · `chat` · `mail` · `vip` / `vip-gift-overlay` · `shop-pay` · `storage-and-item` · `guide` · `return-player` · `cross-cycle-activity` · `camera` · `sfx` · `characters` · `main-menu-bubble` · `editor-tools` · `x3-frameworks` · `X2_to_X3_Migration`（迁移工具登记表在这）· `_templates`。

## ★两个高价值入口
1. **`ux\UI_Reskin_Guide.md`** —— UI 换皮/视觉规范权威。核心铁律：
   - **X3 正式美术资源只在 `Assets/Res/UI/Spirits/`**（`Spirits/CommonNew` 142 张 / `Spirits/Common` / `Spirits/Activity`…）；**`Assets/Res/UI/NewSprite/` 下是 X2 迁移残留，必须换掉**（白名单 4 个例外：Common_Button_GraphicBg / Common_Btn_2_unavailable / Common_Decorate_button1 / Common_WhiteImg_TickMark）。
   - 🔴 **判据是 sprite 的 `unity_assets_path`，不是 GUID 在不在**——X2 残留图连 .meta 一起搬过来，GUID 真实存在、索引能命中，但不是 X3 正式资源（推币机案首轮就这么放行了 5 张被打回）。
   - 换皮只准改 5 类属性：sprite / 颜色 / 字体 / 尺寸 / 坐标；不碰层级、组件增删、脚本引用、OnClick、动画。
   - **换底板后必须重核 RectTransform 四要素**（SizeDelta/AnchorMin-Max/AnchoredPos/Pivot），禁止沿用 X2 原值（X2 是纯色九宫格凑合值，换 X3 完整比例底板会变形/缩成一块/露黑边）。
   - 界面三分类（判定看根节点结构不看名字）：**popup**=有全屏 mask+中央底板+右上 X `img_cm_zhizuo_guanbianniu`(104×104)+标题底板 660×88 ／ **fullscreen**=占满屏无 mask+返回钮 `img_cm_anniu_return`(184×136) ／ **panel**=被别的 prefab 引用不独立打开。
   - 字体：X3 prefab 内一律 **Arial 内置**（guid `0000000000000000e000000000000000`），运行时由字体系统替换；X2 的 OPlusSans/金属字 Material 不写。
   - 验收：`backup → apply → qa_reskin → preview 截图肉眼看`，**数据对 ≠ 视觉对**。
   - 配套 skill `L2_x2_to_x3_reskin`（含 x3_style_baseline.md / x3_reskin_mapping.tsv / x3_full_sprite_index.csv；本机未定位到，按需在 skill 目录找）。
2. **`common-rules\`** —— 跨模块通用规则：`popup.md` / `top-resource.md` / `redpoint.md` / `displaykey.md` / `localization.md` / `marquee.md` / `grey-helper.md` / `uimain-leftpart.md` / `event.md` + `activity\` 子目录；另有 `common-rules-config\` 与 `common-rules-server\` 两个兄弟目录。

## ★★ 判「哪个界面能当 X3 视觉基准」的实操方法（2026-08-04 挖孔 demo 实机保真实证）
规范说"正式资源在 `Spirits/`"，但**光看规范不知道该抄哪个界面**。可量化判据：
```
建 guid→(Spirits|NewSprite) 索引（扫 Assets/Res/UI/{Spirits,NewSprite} 的 *.png.meta）
→ 对每个 Prefab/Activity/*.prefab 统计两类占比
→ Spirits 占比 100% = X3 原生（可当基准）；占比低 = X2 搬来没换皮（不可当基准）
```
实测结果：**20+ 个活动界面 100% Spirits**（UIActvLuckyWheel / CumRecharge / SchedulePack / BattlePassFund / HeroChampionRoad / DailyRank / WishingPool / DiamondRebate …）；而 **UIActvCircusGacha 仅 9.1%、FlashSale 15.6%、LaborGacha 60%**——这三个正是我们从 X2 搬来的，**拿它们当视觉基准=抄了 X2 皮**。
**6 个原生界面共用的活动标准件**（引用统计）：`Pack/img_gift_bg_4`（条目底，6/6 都用）· `CommonNew/img_cm_anniu_guize`（规则钮，7/7 都用；⚠️它本身长得就是**黄底黑感叹号方块**，不是问号）· `WorldTend/img_TXDS_jindutiao1`(亮黄绿**填充**)/`jindutiao2`(深棕**槽**) · `WorldTend/img_TXDS_icon_gou`(勾) · `Route/img_route_icon_lock`(锁) · `Activity/img_Activity_schedule_btn_1/_2`(tab 选中/未选)。
**⚠️ 三个易误判件（实测澄清）**：`Pack/img_gift_time` 是**金色时钟 ICON 不是倒计时底板**；`Activity/img_ui_turntable_bg3/bg7` 是**棕色圆环/地图针装饰件，不是活动大底**；`CommonNew/img_cm_bg_tanchukuang2` 是**米色三角箭头不是弹窗框**。⇒ **选图必须开图看/量像素，名字骗人**（规范也警告过）。
**⚠️ 换皮的必然连带＝文字配色**：X3 有米色羊皮纸系（`Ledger/` 台账皮）也有深棕活动系；从"深底浅字"原型换到米底会被迫把字改深棕，换回深底又要改回浅色。**字色重排要写进换皮工序，不是可选项**。（`Ledger/` 不是"全家禁用"——`img_ledger_bg_ditu1` 确有 2 个原生活动在用；准确判据仍是"这张图在不在原生界面用图清单里"。）

## 用法
做 X3 界面/换皮/新功能前：① 先看有没有同类模块目录（有就照抄它的 configs/protocols/ui 三段式）② UI 视觉一律先过 `ux\UI_Reskin_Guide.md` ③ 九宫格拉伸参数读 sprite 同名 `.png.meta` 的 `spriteBorder{x左,y下,z右,w上}`（转 CSS `border-image-slice` 要换成 上右下左）。
关联 [[reference_x3_client_new_ui_workflow]] · [[workflow_p2_to_x3_asset_port]]


## 海妖(Siren)权威文档树（2026-08-24 发现）
`AIDocs/Siren/`（分支 dev_541_Siren / dev_x3_2200_VerificationSiren，未必在 dev/dev_festival）：00-Overview（三套名铁律 Mecha/siren·Kraken/海妖+四海妖速览含斯库拉40011004 D90）/ 01-02 双端架构 / 03-Configs / 04-Protocols / 06-Entrances-And-Touchpoints-Client（入口·弹窗·礼包路由·邮件·剧情全清单）/ 08-Siren-Tracking / Dungeon/ / Profiles/ 单海妖档案。查海妖实现先读这套，别自己重挖。⚠️「机甲」仅代码代号，严禁进玩家文案与生图 prompt。


## 2026-09-23 增量（基线 origin/dev_festival@63a4575e51d；详情见 KB `C:\ADHD_agent\KB\方法论\X3工程仓_skill与AIDocs盘点_20260923.md` 第二节）
- `Abyss-Treasure/` 深渊探宝（已落地，Abyss__ 15 表）→ 06-Numeric-Design §4.4「成本曲线锚定收入曲线」/§5.4「val/hp 价值密度」可直接借给海底探秘换皮数值
- `dig-keys/` 挖孔（含我们推的）→ 06-Numeric-Mapping §5.3 能量铲 8501001 以实际配置为准；校验不能加 Level>0；跟 P:x3_digkeys_porting 对照看
- `actv-marble/X3-Marble-Handoff.html` 弹弹乐交接 →「P2 对账：没做的功能」一节，跟 R:x3_marble_gacha 对照
- `alliance/` 联盟四段全 + `mobilization/`（我们的总动员交互稿，以后迭代改这一份）+ `baoshangui/` 宝山龟档位方案 → 总动员找配置/红点入口先看 03/06
- `siren-skin/` 海妖皮肤 → `siren-skin-numeric-report.md` §6 横比英雄皮肤、§8 档位反推，皮肤品质分层可用
- `hero/supreme-skin-demo/`（我们推的）+ `Hero-Skin-Advance/`（传说→至尊实现记录）→ 至尊升级案直接相关
- `Mecha-Driver/` + `Mecha-Driver-Actv/` 海妖装备「缚饰」养成 + 开放期框架（X3NEW-3430）→ 16 号「数值文档 vs 迁移资产」差异表范式；FunctionType 枚举 = FunctionUnlock 表加一行
- `Fishing/` 钓鱼 → ☠ 表名全叫 `Idle__*`，按 fish 搜必漏；PowerCap=声望；19 号是数值内核
- `GvG/`（ActvType 53，ActvGvG__ 8 表）· `Date-Travel/`（ActvType 74，☠ 展示概率≠真实概率）· `ship-skill/`（橙红技能+多槽位）
- `client/AIDocs/memorial-card-preview/` → 航海大富翁换纪念卡只改 `ActvVoyage.MemorialCardPreviewID` + `MemorialCard.Preview*`，不改代码
- `x3-frameworks/` 新增 `numeric-attribute-mechanism.md`（「加成没生效」先看）· `endow-helper-mechanism.md`（gid 展开/预览）· `sea-area-scoping-server.md`
- `Siren/Dungeon/Dialogue-Portraits/NEW-SIREN-SOP.md` 新增海妖标准流程；`Art-Direction/` 构图通则（对应 skill x3-image-promptdesign）
- 小模块（Union-Robot / AnnivDecoVisit / data-upgrade / Risk-Control / 新游戏_末世生存(与X3无关) 等）一句话见 KB
- 🔁 **全量目录以仓内 skill `x3-features-index` / `x3-frameworks-index` 为准**，本文件不再手动维护全量目录
