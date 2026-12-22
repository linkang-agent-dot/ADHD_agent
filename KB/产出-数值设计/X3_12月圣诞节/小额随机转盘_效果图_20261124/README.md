# X3 圣诞「小额随机转盘」客户端效果图与还原说明

> **受众关心**：① Leader 审视觉/玩法结构是否符合 X3 现役风格与圣诞主题；② Codex 按图还原客户端 UI/prefab/动效所需控件路径、色值字号与交互状态；③ 后续实机截图验收的逐项对照标准。  
> **数值与玩法真源**：`C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\加搬_异族大富翁_小额随机转盘_20261119\02_小额随机转盘_源现状摸底.md`（P2 `21127377` / `UIActivitySmallRandomPackageRecordModule`）。  
> **出图口径（v4 低视角透视对齐 + 圣诞礼盒一体框 + 大奖凸出红金舞台）**：9:16 竖屏 `1080×1920`；参照 P2 `EasterRandom`（`fhj_xelb_bg02.png` 低视角宽扁五分格圆盘底座 + 立放单格亮灯结构），本版完成三项关键打磨：① **相机视角与透视关系严密对齐**——将转盘背景由陡峭俯拍降至约 18°–20° 低平视宽扁椭圆盘，5 座 0° 正视圣诞礼盒立架全部按**底座足点（`y_base`）实打实踩在对应扇区平面上**（后排踩后扇区向上伸入柔和虚化圣诞树背景、中排踩左右扇区、前中大奖踩在红丝绒舞台平面），配双层贴地环境光遮蔽阴影与随景深递进的 2.5D 透视比例（`144 → 170 → 214px`）；② **道具与礼盒 UI 一体化**——0° 正视圣诞礼盒 UI 槽位框直接居中内嵌透明底真道具图标（`Item.DK_Icon`），零双层套框；③ **大奖扇区舞台凸出**——前中 `×100` 扇区升级为凸出式红丝绒金花纹 VIP 舞台（跑马灯泡 + 五星金饰 + 向上金色聚光），完整露在大奖礼盒底座下方。全部原生 UI 控件/按钮/道具图标/圣诞顶底栏复用 X3 仓内真实资源；转盘底图与两套礼盒框均由 **GRFal Gemini（禁 GPT）** 生成纯无字资产，全部中文与数字后期叠加 X3 运行时真字（`AlibabaPuHuiTi-3-55-Regular` / `P2Burbank`）。

---

## 一、交付目录

- 预览单文件（图片全部 base64 内嵌，可离线直接打开）：[`效果图预览.html`](效果图预览.html)
- 6 张 1080×1920 效果图（`frames/`）：
  1. [`frames/01_主界面_待购态.png`](frames/01_主界面_待购态.png) — 主界面（5 养成页签 + 五格弧形奖池 + 6 档养成礼包 + X3 现役购买钮 + 圣诞包装）
  2. [`frames/02a_五格跑灯_跑动中.png`](frames/02a_五格跑灯_跑动中.png) — 购买后五格跑灯（跑动中，光晕拖尾扫过第 3 格 `×10`，底部锁态防连点）
  3. [`frames/02b_五格跑灯_停格高亮.png`](frames/02b_五格跑灯_停格高亮.png) — 购买后五格跑灯（减速停格高亮，命中高倍率 `×50`，放射星芒 + 绿勾 + 累计跳涨）
  4. [`frames/03_结果弹窗_获得展示.png`](frames/03_结果弹窗_获得展示.png) — 领奖结果弹窗（区分随机暴击奖励与固定奖励 + 合计提示 + X3 原生绿确认键）
  5. [`frames/04_结果记录面板.png`](frames/04_结果记录面板.png) — 结果记录面板（X3 原生羊皮纸弹窗 + 跨页签筛选 + 按活动实例永久记录）
  6. [`frames/05_全部买完_已售罄态.png`](frames/05_全部买完_已售罄态.png) — 全部买完 / 已售罄态（6/6 档均显已购与实得数，底部切置灰「已售罄」，点任意档可回看历史命中格）
- 过程稿与脚本：`D:\KB_录屏过程稿\产出-数值设计\X3_12月圣诞节\小额随机转盘_效果图_20261124\`（含 GRFal Gemini 原图 `grfal_raw\`、裁片核对 `crops_check\`、合成脚本 `build_mockups.py`）。

---

## 二、P2 → X3 五类养成页签映射表

严格照 P2 `21127377` 五类养成结构与六档价位（`$1.99 / $4.99 / $9.99 / $14.99 / $19.99 / $24.99`，每档限购 1，新开 `$24.99` 档），道具 ID、名称、DK 与图标均核自 X3 `gdconfig/tsv/Item__Item.tsv` + `Text__Text.tsv` + `Path_*.asset`：

| 页签序号 | P2 原页签 & 源道具 | X3 对应页签 | X3 现役主材料（ID + 名称） | 品质框 / DK_Icon（实盘 PNG） | 六档固定主材料（$1.99→$24.99） | 随机倍率 & 概率（照源表，不自创） | 备注 / 待数值终拍 |
|---:|---|---|---|---|---|---|---|
| **Tab 0** | 英雄<br>`11116304` 万能英雄碎片-橙色 | **英雄** | **`52003` 万能传奇信物** | `DK_Bg_CM_Item4`（金）<br>`DK_Icon_Yingxiaong_Suipianbai4`<br>`Role/HeroToken/Img_Hero_Token_gold.png` | `1 / 2 / 4 / 6 / 8 / 10` | `×1 / ×5 / ×10 / ×50 / ×100`<br>`95% / 2.99% / 1.5% / 0.5% / 0.01%` | 1:1 同语义直映；官方道具表 5000 钻/个 |
| **Tab 1** | 收藏品<br>`11116604` 收藏品-橙色升星道具 | **船只改造** | **`55101` 神秘金属** | `DK_Bg_CM_Item4`（金）<br>`DK_icon_global_ship_alloy`<br>`ShipModification/ShipSkillIcon/icon_global_ship_alloy.png` | `5 / 12 / 24 / 36 / 48 / 60` | 同上（`×1~×100`） | X3 无 P2 展览馆收藏品线，映射至高需求船只改造升星核心（与 `4302` 同源）；最终单价缩放待数值复核 |
| **Tab 2** | 机甲<br>`11118501` 机能核心 | **海妖** | **`220005` 远古觉醒宝石** | `DK_Bg_CM_Item4`（金）<br>`DK_Img_Siren_AwakenKey`<br>`ItemIcons/Img_Siren_AwakenKey.png` | `3 / 7 / 14 / 21 / 28 / 35` | 同上（`×1~×100`） | X3 配置 `Mecha__*` 即海妖线；备选 `4800003` 海妖蜜露 |
| **Tab 3** | 军备<br>`11117069` 军备图纸 (`soldier_arms`) | **士兵装备** | **`1127` 金海银元** | `DK_Bg_CM_Item4`（金）<br>`DK_icon_global_SilverDollar`<br>`ActvGvG/icon_global_SilverDollar.png` | `2 / 5 / 10 / 15 / 20 / 25` | 同上（`×1~×100`） | X3 `SoldierEquipLevel` 唯一升级消耗货币；备选 `19003` 传奇技能书（若侧重通用英雄技能） |
| **Tab 4** | 战装<br>`11117423` 纳米材料 | **英雄装备** | **`165905` 英雄装备材料袋** | `DK_Bg_CM_Item2`（蓝）<br>`DK_icon_global_HeroEquipment`<br>`ItemIconsHigh/icon_global_HeroEquipment.png` | `8 / 18 / 36 / 54 / 72 / 90` | **`×1 / ×2 / ×3 / ×4 / ×5`**<br>**`20% / 40% / 30% / 7% / 3%`** | 对应 `HeroEquipLevel` 四色强化石自选袋；**保留源表独立 1~5 倍概率分布** |

> **说明**：各档主材料绝对数量在最终落地配置前，需由数值按 X3 对应道具单价做最终守恒核定；本效果图与表格严格保留 P2 摸底真源倍率与基数，不自行编造附赠钻石数量或其他道具。

---

## 三、逐图还原说明（给 Codex 客户端还原 & 验收对照）

### 共用画布与规范基准
- **画布尺寸**：`1080 × 1920`（UGUI `CanvasScaler` Match Width `1080×1920`），运行在 `UIActvMainPanel.prefab`（`Assets/Res/UI/Prefab/Activity/UIActvMainPanel.prefab`）的 `Panel/Pages` 全屏子页内，**必须预留顶栏安全区 `top: 114px` 与底栏安全区 `bottom: 214px`**（遵循 `X3客户端GUI知识.md` §2087，防止购买键被底栏压住）。
- **字体规范**：中文运行时为 `AlibabaPuHuiTi`（`Res/TextMesh Pro/Fonts/AlibabaPuHuiTi-3-55-Regular.ttf`），数字/倍率/价格使用 `P2Burbank.ttf`。所有按钮 `TFWText` 需保证 `m_VerticalOverflow: 1`（Overflow）或框高 ≥ 字号×1.4 + 勾 BestFit（`Min >= 20`），防真机换字体垂直截断。
- **活动主 prefab（新建）**：建议命名为 `Assets/Res/UI/Prefab/Activity/UIActvSmallRandomPack.prefab`（可克隆 `UIActvSchedulePack.prefab` 保留根 Canvas 与标准 `Root/Animation/Top` 结构后改造）。

---

### 图 ①：`01_主界面_待购态.png`

| 区块 | 位置（1080×1920） | 对应 X3 现役 Prefab / 控件 / 资源路径 | 字号 / 颜色 / 间距要点 |
|---|---|---|---|
| 顶部节日条 | `y: 0–114` | 宿主 `UIActvMainPanel.prefab` → `Panel/Top`；背景图 `Spirits/ActivityImg_Download/img_Activity_Christmas_bg_1.png` | 标题「圣诞狂欢」42pt 金渐变 `#FFF8D7→#F5C869`，3px 深棕描边 `#2D1206`；右接公共钻石栏 |
| 活动标准 `Top` | `y: 118–288` | 复用 `UIActvSchedulePack.prefab` / `UIActvCircusGacha.prefab` 根级 `Root/Animation/Top`（`txt_title` / `Time` / `txt_desc` / `btn_info`）+ `img_gift_bg_4.png` + `img_gift_time.png` | 标题「圣诞幸运转盘」56pt `UIGradient` `#FFFACD→#F2AC26` + 4px `#321404` 描边；倒计时 26pt `#FFE896`；说明 25pt `#FCF6E8` 限 1–2 行 |
| 右上功能钮组 | `x: 894–1050, y: 126–262` | `!` 规则钮 → `UIHelper.ShowActivityRuleInfo` (`UIRuleDesc.prefab`)；`%` 概率钮 → `Spirits/Activity/img_cm_anniu_Probability.png`（弹窗复用 `UIActvLuckyWheelProb.prefab`）；`结果记录` 圆钮 → `Sprite/Common/Feature/common_icon_Record.png`（点击开图 ④） | `!` 与 `%` 为 `60×60` 竖排间距 `14px`；`结果记录` 圆底 `78×78`，下挂 21pt `#FFECB2` 标签 |
| 5 养成页签栏 | `x: 26–1054, y: 298–370` | 通用 `TabGroupController`（结构同 `UIActvSchedulePack` `TabCtr` / `UISlotMachine` 胶囊页签）；选中态九宫格 `Spirits/CommonNew/img_cm_anniu1_gold.png` | 5 等分 `198×72`，间距 `9px`；内含 `44×44` 对应主材料图标 + 22–25pt 标题（选中深棕 `#3A1A04`，未选米白 `#E8D8BA` 配 `#221610` 半透底） |
| 累计获得条 | `x: 300–780, y: 386–440` | 复用 P2 `GetNum/Item` + `GetNum/Num` 语义；X3 侧用圆角胶囊 `480×54` | 提示 25pt `#F8EAC8` + `40×40` 图标 + 金数字 32pt `#FFE060`（实时汇总当前页签所有已购档「固定+随机」总和） |
| 五格圣诞拆礼转盘 | `x: 30–1050, y: 408–1052` | 对应 P2 `AutoSizeBG/Cont1..Cont5`；底盘为约 18°–20° **低视角宽扁五分格圣诞转盘**（**前中为凸出式红丝绒金纹 + 跑马灯泡五星 VIP 舞台**，其余 4 格为深胡桃木扇区）；每格用 **0° 正视圣诞礼盒 UI 槽位框**按**底座足点 `y_base` 落地锚定**，直接承载透明底真道具图标（**不叠第二层 `ItemSmall` 品质方框**） | **极简去噪版（v5）**：转盘正上方留一句轻量金字引导 **`— 随机获取其中之一 —`**（`y:422`，无厚重红条）；盘面**不展示概率数字**（统一收口至右上 `%` 概率按钮），**不展示 `×1/×5/×10/×50` 倍率标**；仅前中 VIP 格挂 **`大奖`** 标（命中/回看态在对应格挂 **`命中`** / **`已中`** + 绿勾）；5 格足点 `(220,774,w168)` `(370,650,w144)` `(710,650,w144)` `(860,774,w168)` `(540,860,w212)` 配贴地 AO 阴影 |
| 6 档圣诞礼盒羊皮纸区 | `x: 18–1062, y: 1046–1488` | 原生航海罗盘羊皮纸 `img_cm_bg_tanchu.png`（无冗余标题栏）；内含 `3列×2行` 6 档卡（`img_Assemble_bg_ditu1.png`，`298×172`，严格内缩在 `x:79–1001, y:1088–1446` 内零超框） | **清晰三态对比**：价位 `$1.99`~`$24.99` 顶条居中；**当前选中**（亮卡 + 红顶条 + 5px 发光金框 `#FFC02A` + 外金光晕）；**已购未选**（轻压暗 `0.80` + 高亮原生绿勾 `img_cm_icon_gou` + `共得 xN`）；**锁定**（深压暗 `0.58` + 右上高亮锁图标 `Common_icon_IconBox2_lock.png`） |
| 现役购买按钮组 | `y: 1492–1688` | **必须复用** `Prefab/Button/UIBtnPurchase.prefab`（`img_cm_anniu1_gold.png` + `img_gift_bg_integral.png` + `icon_global_integral.png`） | 严格照 X3 现役三段式：上「剩余购买次数:1」27pt `#FFF8E2` → 中黄按钮 `372×92`（内白字深棕描边 46pt `$4.99`）→ 下压米色积分胶囊 `224×54`（`价格×10`，`$1.99→20`、`$4.99→50`…`$24.99→250`） |
| 底部节日导航 | `y: 1700–1920` | 宿主 `UIActvMainPanel.prefab` → `Panel/Bottom` + `TitleList`；圣诞木条 `img_Activity_Christmas_bg_2.png`，图标复用 `img_Activity_Christmas_icon_1.png` 等 | 保持宿主原生组件，本页面不改写全局底栏 |

---

### 图 ②a & ②b：`02a_五格跑灯_跑动中.png` + `02b_五格跑灯_停格高亮.png`

| 阶段 | 视觉表现 | 对应控件与参数 | 动效时长与曲线（供 Codex 精确实现） |
|---|---|---|---|
| **防连点遮罩** | 全屏透明拦截层（禁止切页/重复下单），底部按钮切 `img_cm_anniu_gray.png`「开奖中...」 | 全屏 `EmptyRaycastGraphic` 遮罩（同 `UIActvCrafting` `Sp_Mask`）；可选支持点击 `DOComplete()` 快进停格 | 支付回调 `IAPPayNtf` 返回且拉到服务端结果记录后立即开启，直到领奖弹窗关闭后解除 |
| **跑灯跑动中（02a）** | 当前亮格**整座圣诞礼盒托座**外沿亮起暖金轮廓光（对照 P2 `fhj_xelb_wupin02→01` 亮灯切图）+ 放大 `1.12×` + 道具叠 `img_heros_skill_xuanzhong.png` 金光环；前 1–2 格留余晖拖尾；其余礼盒压暗至 `0.62` | 每格 `HolderNormal` / `HolderLight` 双图切换（或叠加外发光图）+ `DOTween` 缩放 `1.0→1.12`；路径 `Cont1→Cont2→Cont3→Cont4→Cont5→Cont1` 顺时针循环 | **严格沿用 P2 抛物线加减速**：圈数 `round = Random.Range(2, 5)`（2~4 圈），总步数 `step = 5 * round + targetIndex + 1`，单步权重 `w(j) = 32 * (j/step - 0.5)^2 + 1`，总时长约 **`2.4s ~ 3.2s`**（慢启 → 极速巡航 → 明显减速逼近目标格）；每跳一格播短促拨片音效 |
| **停格高亮（02b）** | 目标礼盒（例：第 4 格 `×50`）整盒放大 `1.15×` + 轮廓强金光 + 放射金星芒 + 顶部胶囊变红金 **`命中 ×50`** + 右上绿圆白勾；其余 4 格礼盒压暗至 `0.58`；顶部累计获得数翻滚跳涨（`x6 → x108`）；底部展示「拆出高倍率圣诞礼盒 ×50！」横幅 | 高倍率（`×10 / ×50 / ×100`；英雄装备档为 `×4 / ×5`）触发额外放射光效与礼盒弹跳震动；普通倍率（`×1 / ×5`）播标准金环脉冲 | 停格定帧展示 **`0.8s`**（普通倍率 `0.6s`，高倍率 `×50/×100` 延长至 `1.0s` 强化爽感），随后自动弹出图 ③ 领奖弹窗 |

---

### 图 ③：`03_结果弹窗_获得展示.png`（直接复用通用 `UIItemReceive.prefab`，不做定制）

| 区块 | 对应 X3 现役 Prefab / 控件 | 视觉与数值要点 |
|---|---|---|
| 通用领奖弹窗 | **直接调用现役** `Assets/Res/UI/Prefab/Public/UIItemReceive.prefab`（`Auto_UIItemReceive.cs`，零新增定制 prefab） | 通用暗色半透横带 + 原生金字「恭喜获得」+ 标准 `ItemSmall` 横排展示本次下发道具（固定 `x2` 与转盘 `x100`，或按服务端合包显示 `x102`）+ 现役绿「确认」钮（`img_cm_anniu3_geen.png`）与点空白关闭 |

---

### 图 ④：`04_结果记录面板.png`

| 区块 | 对应 X3 现役 Prefab / 控件 | 视觉与数据要点 |
|---|---|---|
| 弹窗外框与关闭键 | 复用 `Assets/Res/UI/Prefab/Activity/UIActvWinRecord.prefab` + `UIRewardRocard.prefab` 羊皮纸弹窗结构（样式对齐 `UISlotMachineRules` 概率页）；右上关闭键**必须使用** `Spirits/Common/Shared/img_cm_zhizuo_guanbianniu.png`（`76×76`） | 窗口 `1012×1540` 居中，标题牌「结果记录」42pt `#3E220C` |
| 分类筛选条 | 6 项横向筛选（`全部 / 英雄 / 船只改造 / 海妖 / 士兵装备 / 英雄装备`），选中态用 `img_cm_anniu1_gold.png` | 支持跨页签总览或单页签查看；顶部汇总条显示 `本期累计购买：N / 30 档` 与最高命中倍率 |
| 记录行列表 | 直接对齐现役 `UIActvWinRecord.prefab` + `UIRewardRocard.prefab`（`LoopVerticalScrollRect` 行高 `160px`，底图 `img_ledger_bg_taizhangliebiao.png`）：**左侧纯文字**（时间 + `页签 · 价格` + 道具名），**右侧横向 `ItemSmall` 奖励槽**（分列「固定」与「转盘」实得数量，右侧**不放任何伪装按钮角标**） | **数据由服务端按活动实例永久存档**（切页/重登不丢，不可用 `GiftMeta` 离线内存缓存替代），按购买时间倒序排列 |

---

### 图 ⑤：`05_全部买完_已售罄态.png`

| 变化点 | 对应控件状态 | 交互规则 |
|---|---|---|
| 6 档礼包区 | 6 张卡全部呈「已购」态（绿「已购」+ 绿圆白勾 + 实得总数 `已获 x6 / x102 / x8 / x36 / x16 / x110`），顶部汇总 `已购 6/6 档 · 本页售罄` | 玩家点击任意已购卡片，均可在上方五格区高亮回看该档历史命中的倍率格（如图中选中第 6 档 `$24.99`，高亮回显 `已中 ×10`） |
| 累计获得条 | 自动汇总该页签全部 6 档实得总量（图中 `6+102+8+36+16+110 = x278`） | 切换其他尚未买满的养成页签，底部购买按钮立即恢复为该页签当前可购档的黄色 `UIBtnPurchase` |
| 底部按钮区 | 隐藏 `UIBtnPurchase` 价格钮与积分胶囊，切为置灰不可点按钮 `Spirits/CommonNew/img_cm_anniu_gray.png`「已售罄」+ 引导文案「英雄页签 6 档已全部购完 · 可切换其他养成页签」 | 禁用点击响应，避免拉起无效支付请求 |

---

## 四、素材来源标注与「待出 / 待拍」清单

### 素材来源台账
- **真机原样 / 仓内真资源（v6 全量原生化）**：
  - 圣诞顶/底栏与底部圣诞树导航切页：`img_Activity_Christmas_bg_1.png`、`img_Activity_Christmas_bg_2.png`、`img_Activity_Christmas_btn_2.png`（红树未选）、`img_Activity_Christmas_btn_3.png`（绿树选中）、`img_Activity_Christmas_icon_1.png`、`img_Activity_ice_Christmas_icon_2..5.png`、`img_Activity_Christmas_box_1/2.png`
  - 通用页签/横幅/底板/卡片/勾选：`img_cm_anniu_fenye1.png` / `img_cm_anniu_fenye2.png`（5 类养成页签 & 记录筛选）、`img_cm_biaoti.png`（累计获得条 & 停格提示）、`img_cm_biaoti_red.png`（`大奖` / `命中` / `已中` 棱角红丝带）、`img_cm_icon_gou.png`（原生绿圆白勾）、`img_cm_bg_tanchu.png`（航海罗盘角羊皮纸大底板）、`img_cm_bg_2.png`（深木顶条）、`img_Assemble_bg_ditu1.png`（木头顶+羊皮纸档位卡）、`img_ledger_bg_taizhangliebiao.png`（记录行底板）、`img_cm_anniu3_red.png` / `img_cm_anniu3_orange.png`（红/橙缎面角标）、`img_cm_bg_icon_touxiangkuang2.png`（记录圆钮底）、`img_cm_bg_ziyuan.png`（顶部钻石条）、`img_TXDS_bg_2.png`（金渐隐分割线）
  - 购买钮/弹窗键：`img_cm_anniu1_gold.png`、`img_cm_anniu1_geen.png` / `img_cm_anniu3_geen.png`、`img_cm_anniu_gray.png`、`img_cm_zhizuo_guanbianniu.png`、`img_gift_bg_integral.png`、`icon_global_integral.png`、`img_gift_bg_4.png`、`img_gift_time.png`、`img_cm_anniu_Probability.png`、`common_icon_Record.png`、`Common_icon_IconBox2_lock.png`
  - 道具框与 5 类养成主材料图标：`img_cm_bg_iconkuang_gold.png`、`img_cm_bg_iconkuang_red.png`、`img_cm_bg_blue.png`、`Img_Hero_Token_gold.png`、`icon_global_ship_alloy.png`、`Img_Siren_AwakenKey.png`、`icon_global_SilverDollar.png`、`icon_global_HeroEquipment.png`、`icon_global_gem.png`
  - 跑灯亮环：`img_heros_skill_xuanzhong.png`；原生 `!`/`%` 钮与羊皮纸弹窗顶条裁自黑五老虎机 1080×1920 实机图。
- **GRFal Gemini 生成（无字资产，后期叠真字，v4 正式选用）**：
  - 低视角五分格圣诞 VIP 舞台转盘底图：`D:\KB_录屏过程稿\产出-数值设计\X3_12月圣诞节\小额随机转盘_效果图_20261124\grfal_v4\xmas_lowangle_reangle_1.png`（约 18°–20° 低视角宽扁圆盘 + 上方开阔暖金圣诞树虚化景深 + 前中凸出式红丝绒金纹/跑马灯泡/五星围栏 VIP 舞台）
  - 普通格 0° 正视圣诞礼盒 UI 槽位框（真透明 RGBA，直接内嵌 `Item.DK_Icon`）：`grfal_v3\xmas_box_frame_normal_v3_2.png`（内腔归一化坐标 `0.153..0.846 × 0.266..0.863`）
  - 大奖格（`×100` / 领奖弹窗）豪华红金圣诞礼盒 UI 槽位框（真透明 RGBA，直接内嵌 `Item.DK_Icon`）：`grfal_v3\xmas_box_frame_grand_v3_1.png`（内腔归一化坐标 `0.180..0.818 × 0.308..0.772`）
  - （档位卡头部的闭盖/开盖迷你圣诞礼盒直接复用 X3 仓内现役 `img_Activity_Christmas_box_1.png` / `img_Activity_Christmas_box_2.png`）

### 待出 / 待拍清单（缺项明列，不脑补）
1. **美术待出（若走正式上线包装）**：
   - **3 张活动核心新图入库（DK）**：① 低视角五分格圣诞 VIP 舞台转盘全屏背景（可直接基于本次 `xmas_lowangle_reangle_1.png` 精修入库 `DK_img_Activity_Christmas_smallwheel_bg`）；② 单格普通圣诞礼盒 UI 槽位框常态/亮灯双态切图（基于 `xmas_box_frame_normal_v3_2.png`，程序按 `y_base` 落地锚定并直接把 `Item.DK_Icon` 塞入内腔，不叠加 `ItemSmall` 外框）；③ 前中大奖红金圣诞礼盒 UI 槽位框常态/亮灯双态切图（基于 `xmas_box_frame_grand_v3_1.png`）。
   - 活动底栏入口图标（效果图暂借现役 `img_Activity_Christmas_icon_1.png` 圣诞树宝箱；如需独立转盘造型入口图需补出 `124×136` 透明底）。
   - 跑灯高倍率（`×50 / ×100`）停格粒子特效与拨片/中奖音效（X3 侧音效事件名待 Codex 查现役转盘/老虎机音频表）。
2. **数值与运营待拍**：
   - **Tab 1 / Tab 3 最终养成道具拍板**：Tab 1（船只改造 `55101 神秘金属`）、Tab 3（士兵装备 `1127 金海银元` vs 备选 `19003 传奇技能书`）以及各页签六档固定基数是否按 X3 道具单价二次缩放。
   - **各档固定附赠物**：P2 模板除主材料外含常规钻石/VIP 附赠，本图不编造未定钻石数，落地配置时由数值补齐并按 `ItemSmall` 横排挂入档位卡。
   - **`$24.99` 新价位 SKU**：X3 现役 `Pack__PackPrice.tsv` 无 `$24.99`，需运营在 TGS / iOS / GP 建 SKU 并过审；若 12-02 封包前 iOS 未过审，按已定降级预案先隐藏第 6 档（UI 网格自适应 5 档或灰显暂未开放）。
3. **程序待核（Codex 落地时核实）**：
   - 服务端是否校验「必须按序购买前档」（P2 客户端有锁，服务端前置校验需显式确认）。
   - 新活动独立结果记录协议与重开活动实例隔离（按 `02_小额随机转盘_源现状摸底.md` 边界落实）。

---

## 五、设计评审拍板记录（v1 → v7 终版，供 Leader 审核 & Codex 防踩坑）

> 本版（FINAL）已由用户逐项审阅确认，Codex 开发与后续验收以此为准：

| 模块 | 最终拍板方案（FINAL） | 被否决方案 & 原因 |
|---|---|---|
| **转盘透视与大奖区** | 约 18°–20° 低平视宽扁五分格圣诞转盘（对齐 P2 `fhj_xelb_bg02`）；前中大奖格为凸出式红丝绒金纹 + 跑马灯泡 + 五星围栏 VIP 舞台，5 格按底座足点 `y_base` 实踩盘面 | 否决 50° 陡坡俯拍圆盘（与平视礼盒透视割裂）；否决平面卡片弧排（缺少拆圣诞礼物仪式感） |
| **单格礼盒与 ICON 结合** | 0° 正视圣诞礼盒 UI 槽位框，直接将透明底 `Item.DK_Icon` 居中嵌入内凹方腔 + 右下数量 | 否决斜 3D 礼盒外硬贴 `ItemSmall`（双层套框、透视冲突） |
| **转盘信息密度** | 上方仅留轻量金线引导「随机获取其中之一」，盘面仅前中大奖标 `img_cm_biaoti_red`「大奖」（停格/回看挂「命中/已中」+ `img_cm_icon_gou`） | 否决盘面直显 5 个概率数字（已收口至右上 `%` 按钮）、否决显示 `×1/×5/×10/×50` 倍率标、否决盘顶红长条 |
| **6 档礼包羊皮纸区** | 纯原生 `img_cm_bg_tanchu` 无标题栏 + 严格内缩 3×2 `img_Assemble_bg_ditu1` 卡片（零超框）；价格居中；选中=亮金双层框+外光晕+红顶；已购=轻压暗 `0.80`+绿勾；锁定=深压暗 `0.58`+右上原生锁 | 否决顶木标题栏、否决卡片右上「已购/限购1」、否决锁定卡写「前置解锁」（信息重复） |
| **图 ③ 恭喜获得弹窗** | 直接复用 X3 通用 `Public/UIItemReceive.prefab`，不做定制弹窗 | 否决专属圣诞礼盒领奖弹窗（零必要定制成本） |
| **图 ④ 结果记录面板** | 1:1 对齐现役 `UIActvWinRecord.prefab` + `UIRewardRocard.prefab`（左纯文字、右横向 `ItemSmall` 分列固定与转盘） | 否决右侧橙/红按钮状角标（游戏内无此展示，易误认为可点按钮） |
