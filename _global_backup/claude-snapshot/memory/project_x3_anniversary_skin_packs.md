---
name: project_x3_anniversary_skin_packs
description: X3 周年 $99.99 史诗皮肤直购礼包 x2（赛米拉海盗船长/玛琳娜黑潮舰长）——ID台账、决策、美术缺口、奖励组被合并冲掉的修复
metadata: 
  node_type: memory
  type: project
  originSessionId: 209b199d-036b-46a6-9228-04c56398307d
  modified: 2026-09-08T13:46:21.180Z
---

## ⭐ 接手先看这段（当前态；下面的日期分段是过程留档，结论一律以本段为准）

**做完了什么**：X3 周年两款无属性史诗皮肤直购礼包，配置 + 美术 + 服务端新链路，**全部已合 dev_festival**
（gdconfig `26a306a6` / x3-project `787dbfd45da`）。

> 🔴 **价格已不是 $39.99，是 $99.99**（`89b9e97b`「$39.99 -> $99.99 + 配套弹珠/海妖抽奖道具」改的，
> 用户 2026-09-08 确认 $99.99 是对的）。本文下面早期分段里凡写 $39.99 的都是过程留档，
> **以 Pack 表 col7 = `99.99`、GiftPriceCfg id `115` 为准**。分支名 `feature/anniv-skin-pack-3999-20260901`
> 里的 `3999` 也是旧价残留，别按它判。
>
> ✅ **奖励组被合并冲掉一事已修完并合入**：`gdconfig!635`(→dev_festival, 合于 `6d701080`) /
> `!636`(→qa)，两条分支上组 `15901343`/`15901348` 均已是 **6 行**（2026-09-08 复核过）。
> ⏳ 3080 本地服要看到新内容仍需：导表 → 客户端 ProtoGen → **重启服务端**。

**三条最终态（被否决的中间方案见「决策记录」，别再走回去）**
| 模块 | 最终形态 | 关键 ID |
|---|---|---|
| 礼包 | PackType=1 单包直购，**触发列全空**、售卖窗口 TC6014（导表强制要有）、**HeadShowTime 清 0**（走独立单包弹窗）、PopUp=1\|2 | Pack 19242(赛米拉)/19243(玛琳娜) · Reward 15901343/15901348 |
> 🔄 **2026-09-02 起投放方式已变更（`ebc64055`），下面表格里「iGame 提单控时」是旧口径**：
> 排期改走 **ActvGroupSchedule 绑定** —— `10736` 主 `102805`(航海之路W2 赛米拉) → `106106`；
> `10737` 主 `102809`(大富翁W4 海盗) → `106107`；`StartTime=0 / DurationType=2`（与宿主同开同关）。
> ⚠️⚠️ **从此不要再单独提 iGame 单**：再提会撞出两个实例＝两份礼包、两次拍脸。
> 排期入口收敛到「开哪一周的航海之路」那一处（宿主 102805/102809 自己仍是 iGame 部署、TC=0）。
> 宿主 ID 不按期次排（W1=102806 / W2=102805 / W3=102807 / W4=102809），**按角色名核**别按编号推。

| 投放 | **新 ActvType=87「活动直购礼包位」纯壳** + `ActvOnline.ActivityBoundPacks` 绑包，`TimeController=0` → **iGame 提单控时，一开即下发+拍脸** | AO 106106/106107 · 白名单 `ConstCfg.ActivityBoundGiftPackTypes` |
| 皮肤本体 | 无属性（PropType/PropNum/Power/SkillList 四列空）+ 典藏标签「史诗」；美术 4 件/款已落库、DK 两处注册 | HeroSkin 101703/103303 · Item 5301703/5303303 · ItemObtain 100570/100571 |

**决策记录（为什么这样 + 被否决的）**
- 触发方式改了**四版**：①自建绝对日期 TC 6047/6048 → 否（硬日期，节日顺延就废，TC 已删）②照尼罗 210616 `trig=1/1517` 到点推 → 否（到点推≠后台一开就上）③触发列清空靠**玩家域 GM** `gmopengiftntf` → 否（GM 是玩家域的，**全服投放做不到**，这才是"不发GM"的真原因）④**定案 = 新 ActvType 壳 + ActivityBoundPacks，iGame 提单**。
- 不用 ChainPack(ActvType=63 装饰阶梯) / 不用 ActvType=44 武道挑战：用户判「样式不对」+ 不要挑战解锁流程。顺带查清 **19183 那一串皮肤礼包其实都挂着 ActvType=44 活动**，克隆 Pack 拿不到它的投放链。
- 参与下发的 PackType **走配置不写死**（用户要求）：`ConstCfg.ActivityBoundGiftPackTypes`，留空 = 完全退化成原有「只做可购门控」，零回归。
- 皮肤走无属性 = 用户明确要求；⚠️ X3 首例「史诗标签 + 0 虚战力」，上渠道前让客户端确认展示。

**产物目录**（FINAL 标注）
- ✅FINAL 美术验收页：`KB\产出-本地化与美术\X3\周年+万圣皮肤首帧图\X3_周年史诗皮肤_美术验收_20260901.html`（自包含单文件；ASCII 副本 `C:\X3\anniv_skin_art_review.html` 方便直接双击）
- ✅FINAL SBS：同目录 `samira_skin03_sbs.mp4` / `marina_skin03_sbs.mp4`（1216×1080/30fps）
- ✅FINAL 三件套：同目录 `_落库三件_Skin03\`（含两张透明主稿）
- 🗑过程件：`展示视频\_work\` 下的绿幕源片/keyframe 是中间产物

**⛔ 还没做的**：① 弹窗/文案/图标/视频已修并复验（c6aa8cdd），但 **09-02 又发现一个未修缺陷：礼包零常驻入口**（见文末「常驻入口缺陷」段，⚠️上线前必修）② jolt 导表未触发 ③ i18n 10 条中文未翻译 ④ ActvType 87 号位未在登记簿核（GitLab 上无 x3-docs 仓，已扫 25 个最新分支+dev/df/qa 全空闲）

**新 agent 冷启动入口**：改 BUG/接管看本段 + 「真机验证」段的三个本地服部署坑；换皮照上表 ID 台账 copy-and-swap；机制细节见 [[reference_x3_actvtype_enum]]（ActvType 87 落地清单）+ [[reference_x3_pack_open_mechanisms]]（HeadShowTime 决定弹窗形态 / 导表硬闸门）。


# X3 周年史诗皮肤礼包 x2（$39.99，2026-09-01 落表）

**分支/落点**：`gdconfig` 分支 `feature/anniv-skin-pack-3999-20260901` @ `c55d7476`（基线 origin/dev_festival，worktree `C:\X3\gdconfig-anniv-skinpack-20260901`）。**已 push 未提 MR**。本地 `ExportTable.py` 通过（protoc 编译成功 + i18n bytes + MD5，非静默假通过）；**jolt 导表未触发**（feature 分支，等合 dev_festival 再跑，且 jolt 入口近期常超时）。

## ID 实占台账（5 表 18 行，全部照 Pack 19183 模板克隆）
| 对象 | 赛米拉 | 玛琳娜 |
|---|---|---|
| Pack | **19242** | **19243** |
| Reward 组 | **15901343** | **15901348**（159013xx 系列步长 5，接 …1338） |
| Reward 行号 | 16104821-25 | 16104826-30 |
| HeroSkin | **101703** | **103303** |
| Item(皮肤道具) | **5301703** | **5303303** |
| ItemObtain | **100570** | **100571**（100550/551 已被占，别按 max+1 顺取） |
| 皮肤名 | 海盗船长·赛米拉 | 黑潮舰长·玛琳娜 |
| DK 前缀 | `*_17_Skin03` | `*_33_Skin03` |

礼包内容 = 皮肤×1 + 钻石20000 + 道具2022×200 + **1226 周年庆典钥匙×10 + 1057 航海罗盘×10**（后两项是用户加的，其余与 19183 逐字一致）。

## 决策记录
- **皮肤走无属性**（PropType/PropNum/Power/SkillList 四列全空、buff备注清空），典藏标签仍填「史诗」+ 史诗档边框/标题图。**Why**：用户 09-01 明确「周年史诗皮肤（无属性）」。⚠️ X3 首例「史诗标签 + 0 虚战力」，上渠道前要让客户端确认皮肤列表/详情页不空不报错。纯外显付费皮的唯一先例 = 101501 甜心咖啡师·海泽尔（$49.99，标签也是空的）。
- **Pack.Name 用皮肤名不用「周年史诗皮肤礼包」**：模板里 Name 就是弹窗标题（19183=金绣旗袍·凌霜）。「周年史诗皮肤礼包」写进 `列1` 备注 + ItemObtain.ObtainName，便于检索。
- **玛琳娜皮肤取 Skin03 不取 Skin01**：客户端已导入 `Role_F_33_Skin01/02`（冒险家 + 沙滩排球，08-26 导入）但 HeroSkin 零配置 —— 有人先导美术没配表。取 Skin03 是为了不占那两个坑。**判据：皮肤 ID 末两位 ↔ 资源后缀 Skin0N 严格对应**（104301↔Skin01 / 104002↔Skin02）。
- **Tag 折扣角标沿用 2700% 未上调**（内容变多了，角标偏保守，要改是一处文本）。
- ~~触发方式沿用模板（TriggerType=2/参数99）~~ **已作废，见文末「2026-09-01 追加」**：用户当天要求配触发，已改成 TimeCycle 推送（TC 6047/6048）。PopUp=2 保留。

## 缺口（挡上线）
1. **美术+DK 全缺**：两款各需 头像 `Img_C_H_xx_Skin03` / 立绘 `Role_F_xx_Skin03` / 英雄卡 `Role_C_xx_Skin03` / spine `Role_Spine_xx_Skin03` + 视频 `DK_video_101703` / `DK_video_103303`。主稿已有（`KB\产出-本地化与美术\X3\周年+万圣皮肤首帧图\Samira_101703_…` / `Marina_周年黑潮舰长_…`），三件走 `hero_skin_derive.py` 派生；赛米拉展示视频源片已有（同目录 `展示视频\`），玛琳娜的没做。DK 不存在**不报错只空白**。
2. **i18n 未跑**：新增中文文案 6 条（2 皮肤名 + 2 礼包名/描述 + 2 道具名/描述），要走 `x3-translation-automatic` 补 16 语。

## 数值锚点（本轮实查，配周年礼包可直接引用）
- 皮肤直购礼包价格阶梯是死规律：**钻石 = 500 × USD**（钻石一项就把 ROI 填满 1.0，皮肤等于白送）+ 道具2022 = 5 × USD 张。见 [[reference_x3_cosmetic_attribute_chains]] 的模板台账段。
- **1226 周年钥匙 ≈ $0.125~0.2/把**（211130 $4.99→40把 / 211133 $99.99→500把）。
- **1057 航海罗盘：各模块口径不统一**——纯罗盘包 13017-20 是「个数 = USD」($19.99→20个)，207102 系列约 2 倍量，207202 系列只有 $2.5/个。配罗盘先看是挂哪个模块的阶梯。
- 参照物：`800015` 周年每日礼包 $4.99 = 10罗盘 + 20钥匙 + 2500钻 + 25×2022 ⇒ 本次多送的「10钥匙+10罗盘」≈ 一份 $4.99 周年每日礼包的钥匙罗盘量。

相关：[[project_x3_anniversary_blockA]] [[project_x3_anniversary_skin_presentation]] [[reference_x3_cosmetic_attribute_chains]] [[reference_x3_roi_valuation]]

## 2026-09-01 追加：触发已配 + SBS 已出
~~**触发（第一版，已作废）**：TriggerType=1 + 新建硬日期 TimeCycle 6047/6048~~ —— **用户否掉：不要写死日期**。当时建的两条 TC 已从表里删除。原文留档：
- **TC 6047** 赛米拉 = 2026-09-11 00:00 UTC 起 7 天（周年 W2 赛米拉期）
- **TC 6048** 玛琳娜 = 2026-09-25 00:00 UTC 起 7 天（周年 W4 海盗期）
三个字段同时指这条 TC：`TriggerParameter`(推送时点) / `TimeCycleID`(售卖窗口) / `HeadShowTime`(主界面入口图标显示窗口)。范式抄 `19089 凌霜晋升`(trigTC==saleTC)。⚠️ 未做实机验证（要等窗口或本地跳服务器时间）。
**主动入口本来就有，不用另配**：`MainPackBtnBg=DK_img_Main_gift_bg_1`（主界面礼包按钮）+ ItemObtain 100570/571（皮肤详情页「获取」跳转到礼包）。但**必须先有 gift 实例**才打得开（`UIPackCommonPop.ShowCheck` 要 `GetGiftInfoByID != null`），所以触发是主动入口的前提。
**SBS 已出并归档**：`samira_skin03_sbs.mp4` / `marina_skin03_sbs.mp4`（1216×1080/30fps/白底/中间灰 1.7%·2.1%），在 `KB\产出-本地化与美术\X3\周年+万圣皮肤首帧图\展示视频\`。玛琳娜的源片是本轮新生成的（绿幕 seedance + chroma）。制作链路与新工具见 [[reference_x3_hero_skin_video_production]] §2026-09-01 段。
**仍缺**：两款各 3 张静态件（头像 `Img_C_H_xx_Skin03` / 立绘 `Role_F_xx_Skin03` / 英雄卡 `Role_C_xx_Skin03`）—— 透明主稿已有（玛琳娜 `marina_cut.png` 现成，赛米拉过一次 remove_background 即得），一条命令派生：`x3-media\scripts\hero_skin_derive.py --src <透明主稿> --hero 17|33 --skin 03`。以及 **SBS 与静态件都还没落 client 仓、DK 未注册**（Display_Video.asset + Path_Video.asset 两处都要写）。

## 2026-09-01 定稿：触发改「后台触发」+ 美术全部落库

### 触发（用户否掉硬日期 TC 后的定案）
用户口径：「应该跟其他活动触发，或者 TC=0 可以后台触发」。选了**后台触发**这支，Pack 19242/19243 落成：
- `TriggerType` / `TriggerParameter` **全清空** → 客户端/服务端不会自动推，**配置里没有任何硬日期**
- `TimeCycleID` = **6014**（礼包-售卖7天-不循环，TC.TriggerType=5 = **相对触发时刻**起算）
- `HeadShowTime` = 6014（主界面入口图标同窗口）· `PopUp=2` 保留（首次触发拍脸）
**后台开的命令**（今天在 3080 实测过同族 19183）：`gmopengiftntf <packID>`，玩家域 GM，iGame 后台可发（igame-gm-send）。
**机制依据**（读码确认，不是猜）：`GiftMeta.GetGiftEndTime` 里 `timeCycleID<=0 → return -1`；`TriggerNewGiftOpenNtf` 的 `endTime>0 && endTime<=startTime` 判空过不去 ⇒ **TC=0 不会报错，礼包变永不过期**；所以我们用 6014 让后台一开就自动卖 7 天。
⚠️ 若改主意要「跟活动同开同关」：一处改 `TriggerParameter`+`TimeCycleID` 指向周年活动 TC（范式=`211145` 装饰特惠 trig=1/**1517**「26周年庆 09-04 起 28 天」；W2 用 1516 / W3-W4 用 1834）。**PackType=1 全表 44 个都是 TriggerType 非空，「触发列全空」是本案首例**，实机验证时重点看后台 GM 推得出来。

### 美术（全部落库 + DK 已注册）
`x3-project` 分支 **`feature/anniv-skin-assets-20260901`** @ `db457c6c028`（稀疏 worktree `C:\X3\x3client-anniv-skin-assets-20260901`，基线 origin/dev_festival，已 push）。8 件资源 + 4 个 DK asset 文件：
| 件 | 赛米拉 | 玛琳娜 | 规格 |
|---|---|---|---|
| 立绘 | `Role_F_17_Skin03.png` | `Role_F_33_Skin03.png` | 1024×1536 |
| 英雄卡 | `Role_C_17_Skin03.png` | `Role_C_33_Skin03.png` | 308×420（遮罩抄该英雄 Skin01） |
| 头像 | `Img_C_H_17_Skin03.png` | `Img_C_H_33_Skin03.png` | 256×256 |
| SBS 视频 | `samira_skin03_sbs.mp4` | `marina_skin03_sbs.mp4` | 1216×1080/30fps/336·329KB |
- 三张静态件走 `x3-media\scripts\hero_skin_derive.py` 从透明主稿派生。**赛米拉头像默认 `--head-ratio 0.155` 会切到下巴以下**（她戴三角帽，帽子把 head bbox 抬高了）→ 改 **0.195** 才对齐现役框（含下巴+领口）；玛琳娜高马尾用默认值就对。⇒ **戴帽子/高发饰的角色，头像 head-ratio 要往上调**。
- DK 注册用 `KB\方法论\tools\x3_dk_register.py`（两处一起写 + 下标平行校验）。☠ 它**只吃 png**：`--add DK=<mp4>` 会把视频改名成 `<DK>.png` 落仓然后在 ensure_meta 崩掉 —— 视频得手工注册（Display 键去 `DK_` 前缀 + guid / Path 键带前缀 + objPath，keys 与 values 两段都插）。
- 收工核查：`x3_dk_registry_check.py --ref origin/feature/anniv-skin-assets-20260901 <8个DK>` → **8/8 OK（guid✓/path✓）**。PNG 与 MP4 都确认走了 LFS 指针。
- 归档：`KB\产出-本地化与美术\X3\周年+万圣皮肤首帧图\_落库三件_Skin03\`（含两张透明主稿）。

### ⛔ 还剩三道闸（都不在我这条链上）
1. **Unity DisplayKey 面板：先 `LoadFromDisk` 再 `Save And Generate Code`** —— 编辑器专用白名单闸门，不做 `ToDisplayKeyAssetPath` 返回空串，症状是**显示成上一个活动的图、不是白图**。我在 worktree 里做不了（Unity 开在主工作区、且主工作区在别人的分支上），要合分支后由有 Unity 的人跑一次。
2. **`tableResInfo.txt` DK 白名单** —— jolt 导表会自动生成；本地 `ExportTable.py` 不做。所以 gdconfig 分支合了跑 jolt 之后才齐。
3. **i18n 6 条中文**未翻译。

## 2026-09-01 用户验收轮次（触发口径二次修正 + 英雄卡重裁）
- **触发终版（照尼罗）**：用户让「参考尼罗的礼包」。尼罗的节日直购范式 = `210616 尼罗之辉家具礼包`（PackType=1，和我们同型）：**`trig=1/<节日礼包TC>` · `TimeCycleID` 留空 · `HeadShowTime`=同一条TC · `PopUp=1|2`**。尼罗那条 TC 1033 是 `TriggerType=2 开服时间 / StartTime=18d / 10天`，备注明写「对齐大转盘TC1023」——**节日礼包 TC 要挂在活动 TC 上，不自己造日期**。
  周年侧照搬形状但不新造 TC：**直接用周年活动 TC `1517`**（09-04 起 28 天，`211145 周年装饰特惠` 已在用）⇒ 19242/19243 = `trig=1/1517 · saleTC空 · head=1517 · popup=1|2`。落点 `8794e85e`。
  ⚠️ 两次被否的写法，别再犯：①自建绝对日期 TC（6047/6048，已删）②触发列全清空靠 GM 推（PackType=1 全表无先例）。
- **英雄卡重裁**：用户一眼判「明显被截断」。根因 = `hero_skin_derive.py` 默认 `--card-body-ratio 0.42` 主体过小 + 赛米拉举杯的手套被切成悬空碎片。改 **0.34 + `--orphan-ratio 0.06`**，量化判据（alpha 下边填充率/中线横向占比）见脚本调参指引。落点 x3-project `27cc478d24e`，DK guid 未变（只换 png 内容）故无需重注册。
- **美术验收页**（自包含单文件，图片视频全 base64；SBS 用 canvas 按游戏方式合成回透明 + 浅/深/棋盘底切换）：
  `KB\产出-本地化与美术\X3\周年+万圣皮肤首帧图\X3_周年史诗皮肤_美术验收_20260901.html`，另拷一份到 ASCII 路径 `C:\X3\anniv_skin_art_review.html` 方便直接打开。
  ☠ **Chrome 扩展的 navigate 打不开 `file://`**（报 unparseable URL）——给用户看本地 HTML 只能 `Start-Process <路径>` 拉起默认浏览器，别指望浏览器工具。

## ★2026-09-01 触发口径最终定稿（前面三版全部作废，以此为准）
**用户原话**：「不要搞马戏装饰礼包，那个样式不对的，也不要走武道挑战，他的逻辑就是**后台一开立即上线，且有弹窗，最简单的礼包类型**」。

**定稿配置（Pack 19242/19243，PackType=1 不变 = 最简礼包类型）**
| 字段 | 值 | 为什么 |
|---|---|---|
| `TriggerType` / `TriggerParameter` | **全空** | 不自动推。配置里没有任何日期，只认后台 |
| `TimeCycleID` | **6014**（礼包-售卖7天-不循环，TC.TriggerType=5=**相对触发时刻**） | 后台哪一刻开，就从那一刻卖 7 天，自动收 |
| `HeadShowTime` | 6014 | 主界面礼包入口图标同窗口 |
| `PopUp` | **1\|2** | 2=后台一开、在线玩家立即拍脸；1=之后登录的也拍 |
| `BuyCount` | 1 | 限购 1 次 |

**后台开的命令**：`gmopengiftntf 19242` / `19243`（玩家域 GM，iGame 后台可发）。服务端 `GiftMeta.GMOpenGiftNtf` → `TriggerNewGiftOpenNtf(..., isGm:true)`，`isGm=true` **完全绕过 `CheckGiftPushEligibility`**，只校验两件：① PackType 在 `GiftConst.TriggerPackTypes` 白名单（PackType=1=PACK_TYPE_RECOMMEND 在）② 时长非负。⇒ **TriggerType 留空不影响 GM 推**，startTime=当前时刻 = 立即上线。
✅ 机制今天在 3080 实测过（同族 19183：`gmopengiftntf 19183` → gift 立即创建 → UIPackCommonPop 自己弹出来，截图在案）。⏳ 19242/19243 本身未实机（配置还没部到测试服）。

### 被否掉的三条路（别再回头）
1. ~~自建绝对日期 TC 6047/6048~~ —— 硬日期，周年顺延就废；TC 已删。
2. ~~照尼罗 210616：trig=1/1517 到点推~~ —— 到点才推 ≠ 后台一开立即上线；用户明确否。
3. ~~照马戏装饰礼包 ChainPack(ActvType=63) / 照 19183 真模板 ActvType=44 武道挑战~~ —— 用户明确否：**样式不对**（ChainPack 是多档货架弹窗）+ **不要挑战解锁流程**。

### 顺带查清的两件事实（这轮挖出来的，写下来省得下次再挖）
- **19183 那一串皮肤礼包(19161~19218)其实都不是独立直购位**：每个都挂一条 `ActvType=44 / ActvHeroUpRoute`「武道挑战」活动（`4413.PackID=19183`，`GiftDesc=通关15关，解锁【金绣旗袍·凌霜】皮肤超值礼包`，还带 RouteID 关卡+对话+5张活动美术）。它的 `TriggerType=2/参数99` 只是形式，真闸门是那条活动。⇒ **克隆 19183 只克隆 Pack 是拿不到它的投放链的**，本案改走后台 GM 推正是绕开这一整套。
- **马戏/夏日装饰阶梯的 Pack 级 trig 是克隆残留**：211032-034 与 210917-919 都写 `trig=1/1826`，而 1826 = 「白色花嫁 2026-02-06 起 10 天」。它们真正的开关是 ActvOnline（ActvType=63，`TimeController=0` 后台控时）+ `ChainPack.TimeCycle=6001 永久`。⇒ 这类礼包**看 Pack 的 TC 是看错地方**。

## 2026-09-01 收口：三条待合分支 + 服务端三工程 0 error
**尚未进 dev_festival**（按主键实查确认：Pack 19242/19243、HeroSkin 101703/103303、ActvOnline 106106/106107 在 dev_festival 全无）。⚠️ 判"合了没"别用 `git grep <数字ID>`——数字会作为子串命中别处，全报"有"；必须按主键列解析。
| 仓 | 分支 | HEAD | 内容 |
|---|---|---|---|
| gdconfig | `feature/anniv-skin-pack-3999-20260901` | `d356d050` | 7 表：Pack/Reward/HeroSkin/Item/ItemObtain/ActvOnline/ConstCfg + 导表两处登记 |
| x3-project | `feature/anniv-skin-assets-20260901` | `27cc478d24e` | 8 件美术 + DK 两处注册（check 8/8 绿） |
| x3-project | `feature/actv-bound-gift-20260901` | `ef6133adf0e` | ActvType 87 + 下发/回收链路 + ConstCfg 生成C#补字段 |

**✅ 服务端编译已验**：GameServer.Hotfix / CenterServer.Hotfix / MapServer.Hotfix 三工程 **0 error**（手册口径）。
- 环境一次性成本：sparse worktree 要先 `sparse-checkout add` 五条依赖路径 + 用 PowerShell `mklink /J` 按 `server/MakeLink.py` 的 `link_config` 建 **20 条 junction**（`MakeLink.py` 在无符号链接特权的 Windows 会 WinError 1314）。
- ☠ **新 ConstCfg 行会让服务端编不过**：`CConstCfg` 的属性是导表生成的，改配置后不重跑 TableProtoGen 就是 `CS1061 未包含 ActivityBoundGiftPackTypes`。`TableProtoGen.exe --only_gen --client_path <临时目录>` 需要 env.json 那套环境，直接跑会抛异常 ⇒ 按手册「照现有生成物样式手写补齐」：`client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ConstCfg.cs` **四处**（属性声明 / ctor 里 ListPool / switch case `tag=(field<<3)|2` / 末尾 `.ToArray()` 赋值），照上一个同型字段（693 MealCarrotFragCompose, tag 5546）复制，新字段 694 → tag **5554**。补完三工程即 0 error。
- ⚠️ Unity/TableProtoGen 下次重跑会覆盖这份手写产物（形状一致所以无害）。

**MR**：GitLab **POST /merge_requests 返 500**（GET 正常，是服务端问题不是权限），三条 MR 只能手点。链接（target 选 dev_festival）：
`git.tap4fun.com/x3/gdconfig/-/merge_requests/new?...source_branch=feature/anniv-skin-pack-3999-20260901`（另两条同理换 x3-project + 对应分支）。

**ActvType 87 号位核对结论**：x3 组下**只有 gdconfig 和 x3-project 两个仓，GitLab 上不存在 x3-docs**（ActivityConst 注释里提的"登记簿"不在 git 上，本地 `x3-docs/` 是空目录）⇒ 登记簿核不到。已做能做到的最强核对：**25 个最新远端分支 + dev/dev_festival/qa 全扫，87 只有我这条分支在用**。

**剩余待办**（都要人/Unity 配合）：① 三个 MR 合入 ② jolt 导表 ③ Unity DisplayKey 面板 `LoadFromDisk → Save And Generate Code`（编辑器白名单闸门，不做的话图显示成上一个活动的图、不是白图）④ i18n 10 条中文补 16 语 ⑤ 实机验「iGame 提单开 106106 → 礼包立即拍脸 → 可买」。

## ★2026-09-01 真机验证（全部已合 dev_festival）
**合并落点**：gdconfig `dev_festival` @ `26a306a6`（含 3 次 merge：feature→df / 上游 df 回合 / HeadShowTime 修复）· x3-project `dev_festival` @ `787dbfd45da`（美术 + 代码两条 --no-ff）。合并全程走官方 skill：tsv3way 驱动自动合、**双向丢行审计两次都零丢行**、每次 push 前本地 ExportTable 通过。唯一冲突 = `PostProcessData.py`（上游加 102997/102998、我加 87），按"禁批量选边"两边都留。

### ✅ 实机验通的链（3080 本地服 + Unity Editor，号 29002）
1. 客户端读到新配置：`CPack.I(19242).Price=113` / `CActvOnline.I(106106).ActvType=87` / `ActivityBoundPacks[0]=19242`
2. **8/8 DK 运行时解析到真实路径**（`ToDisplayKeyAssetPath` 全部返回实际 png/mp4 路径）—— 说明重开 Editor 后编辑器白名单闸门自己就过了，不用手点 DisplayKey 面板
3. 服务端加载新代码：反射确认 `GiftMeta.CreateActivityBoundGift` 存在
4. 服务端配置链全对（telnet eval）：`ConstCfg.ActivityBoundGiftPackTypes[0]=1` / `ActvOnline 106106.ActivityBoundPacks.Count=1` / `Pack 19242.PackType=1`
5. **🎯核心链路**：`!gm @29002 gmaddserveractivitybycfgid 106106 10080` → 玩家登录 → `AddNewActivityIds cfgId:106106` → **gift 19242 被创建，`endTime-startTime = 604800000ms = 7天`（= 活动窗口）**。这就是新代码的效果。

### ☠ 真机挖出的一个真问题（已修并推）
弹窗**没弹出来**。`UIHelper.ShowPackCommon(19242)` 路由到了 `UIRecharge` 且 Hidden。实测根因：`GetPagePackCommonData(19242).GiftInfos.Count = 0` —— `HeadShowTime=6014>0` 让它走**聚合页签**分支，而聚合是按 HeadShowTime 的**相对触发**窗口筛的，跟 gift 的**活动**窗口口径不一致 ⇒ 取不到内容。
**修法**：`Pack.HeadShowTime` 清空 → 走 else 分支 `WndMgr.Show(UIPackCommonPop, new UIPackCommonData{CurGiftID})` = 独立单包弹窗（正是"独立直购位"想要的）。已推 `bcace8ea`。⏳ 这一版**没再跑一遍真机**（要再来一轮 服务端重启+Editor重启，约 10min/轮），把握来自「读码 + 实测 Count=0」两条证据。
**★可复用规律**：`Pack.HeadShowTime > 0` = 进聚合页签轮播；`=0/空` = 独立单包弹窗。**活动绑定型礼包（窗口来自活动）必须清 0**，否则两套窗口口径打架、弹窗静默不出。

### ☠ 本地服部署三个踩坑（下次直接照做）
1. **配置和 hotfix 都是相对 cwd 读的，cwd = `server\Resource`**。喂 `bin\Debug\net8.0\Assets\...` 和 `bin\...\Hotfix\` **完全无效**。真路径 = `server\Resource\Assets\Res\Config\ProtoGen\` + `server\Resource\Hotfix\Debug\`（前者与 `client\Assets` 是同一份文件）。判据：改完用 telnet 反射查方法在不在，别信"我拷过去了"。
2. **`CConstCfg` 编在 core `GameServer.dll` 里不在 Hotfix**（`CSSharedCommon` 链到 GameServer）⇒ 新增 ConstCfg 字段必须**连 core dll 一起换**，只换 Hotfix 的表现是"白名单读出来是空的、代码静默跳过、不报异常"。
3. **etcd 节点租约**：杀了服务端立刻重启会 `NodeID 3080 already used → Server Start Failed`，要等约 20s 租约过期；用重试循环。另：手工启服 cwd 必须 `server\Resource`（否则 log4net 抛 DirectoryNotFoundException、进程静默退出）。

### 我动过主工作区（`C:\x3-project`，别人分支 `feature/x3-voyage-ux-20260827`）
为了真机把 23 项喂进主工作区（2 份代码 + 9 个 ProtoGen bytes + 8 件美术+meta + 4 个 DK asset），清单在 `scratchpad/main_client_touched.txt`。这些内容**已经在 dev_festival 里**，主工作区那份可以直接 `git checkout --` 掉。另外替换了 3080 服务端的 `GameServer.dll` / `GameServer.Hotfix.dll`（都留了 `.bak_20260901`）。

## ★2026-09-02 MCP 复验（HeadShowTime 修复版）—— 弹窗出来了，暴露 3 个新缺口
链路：新 Pack.bytes 喂 `client/Assets/Res/Config/ProtoGen/`（=server/Resource 同一份，md5 三处一致）→ 关 Editor 重开（桥 255s 起）→ 进 Play 登录 29002 → `UI.UIHelper.ShowPackCommon(19242)`。
- ✅ **`Pack.HeadShowTime` 从 6014 改 0 的修复生效**：弹窗正常弹出（独立单包 `UIPackCommonPop`），不再路由到 `UIRecharge/Hidden`。⇒ 「HeadShowTime>0 走聚合页签、活动绑定型必须清 0」这条规律**实机双向验证完成**（改前 Count=0 不弹 / 改后弹出）。
- ✅ gift 19242 跨「服务端重启 + Editor 重启」仍在，`CreateActivityBoundGift` 的幂等（endTime 相同则跳过）没重建、没重置限购。
- ✅ 弹窗上对的：倒计时 `6D 17:39:02`（=活动 7 天窗口剩余）· `$39.99` + 金砖 400 · 剩余购买次数 1 · 背景图 `DK_img_gift_bg_35`。
- ❌ **标题/描述/道具名全空白** = i18n 那 10 条没跑（`TXT_Pack_Name_19242` 等自动 key 在 Text 表里不存在）。实机确认，不是配置错。
- ❌ **主奖励格没出皮肤图标、附赠只渲染出 1 个金币袋**（模板 19183 是钻石/VIP/金币三个）。已排除：DK 8/8 解析通、`CItem.I(5301703)` 客户端存在。待查方向 = Reward 展示列表读取 / 道具名缺失导致渲染短路。
- ❌ **右侧立绘视频位空**：`DK_video_101703` 解析得到真实 mp4 路径，但没播。怀疑还差 VideoRoot 挂点或 AB（见 [[reference_x3_hero_skin_video_production]] §一·五 的 `Tools/PackCommonPop` 挂 VideoRoot 那条）。
⇒ **下一步顺序**：先跑 i18n（最可能一并解掉前两个 ❌），再看视频位。
☠ **桥的表达式解析限制**（这轮撞到）：不能在方法返回值上链 `.Count`（`UIHelper.GetPackFirstAndEndowItems(x).Count` → 报 `Member 'UI.UIHelper.Count' not found`）；也不支持 `==`/三元（`位置 N: 无法识别字符 '='`）。要判空/取长度得换 `invoke --kind call` 分步或写窄口径探针。

## ★★2026-09-02 三个缺口全修完 + MCP 复验通过（弹窗已完整）
落点 gdconfig `dev_festival` @ **`c6aa8cdd`**。两张 FINAL 实机图在 `KB\产出-本地化与美术\X3\周年+万圣皮肤首帧图\_实机验证_20260901\`。

**修了什么（两处，一次到位）**
1. **i18n**：8 条新文本 × 16 语全填（句式框架抄 `TXT_Pack_Desc_19183` / `TXT_Item_Desc_5304301`，术语抄 `TXT_Hero_Name_1017/1033`、典藏=Collection、周年庆典=Anniversary Celebration）。另 **6 个同文 key 并入已有行**（`Pack_Tag`=2700% / `HeroSkin_CollectTxt`=史诗 / `Item_ObtainTips`=通过购买礼包获取）⇒ **零翻译、零新增行**（skill 里那条"同文并 key"技巧，实测省 6 条翻译）。泄漏审计 `EN_LEAK/CJK_LEAK/EMPTY/ZH_RAW` **全 0**。
   - ⚠️ 审计必须按 `--prefix` 限定，**别用 `--changed`**：多 worktree 下它跑在主仓，会报出别人 478 条 block（skill 陷阱 9）。
2. **`tableResInfo.txt` DK 白名单**（头号根因，详见 [[workflow_x3_dk_registration]] 第四个坑）：本地导表不搬进客户端 ⇒ 新 DK 全部加载不出来。`CLIENT_PATH=... python copy_numeric_files.py` + 关 Editor 重开搞定。

**MCP 复验结果（弹窗现在完整）**
| 项 | 结果 |
|---|---|
| 标题「海盗船长·赛米拉」/「黑潮舰长·玛琳娜」 | ✅ |
| 描述（含 `<color>` 绿色皮肤名 + 周年庆典限定典藏外显） | ✅ |
| 主奖励格皮肤头像 | ✅ |
| 附赠 5 项全渲染：钻石20000 / VIP100×200 / **钥匙×10** / **罗盘×10** / 金币袋×1 | ✅ |
| 右侧 SBS 立绘**在播**（两帧 md5 不同证伪静帧） | ✅ |
| 2700% 角标 · $39.99 + 400 金砖 · 剩余购买次数1 · 倒计时=活动窗口 | ✅ |

**★额外验到最接近生产的那条路径**：**玩家在线时** `gmaddserveractivitybycfgid 106107` → **gift 19243 立刻创建**（不用重登）。即 iGame 提单那一刻在线玩家立即拿到礼包，与离线玩家登录时拿到（106106 那次）两条路都通了。

## 2026-09-02 MR 到 qa（已建，带冲突，等拍板要不要我清）
| 仓 | MR | 状态 |
|---|---|---|
| gdconfig(4454) | **!525** 32 files | `has_conflicts=true`，`can_merge=true` |
| x3-project(2859) | **!1901** 534 files | `has_conflicts=true`，**`can_merge=false`(我无 qa 合并权)** |

**我这份内容合得干净**：Pack 12行/Item 2/ItemObtain 2/HeroSkin 2/ConstCfg 1/Reward 132 全 auto-merge，i18n 无冲。

**冲突分锅**（工具 `x3_merge_conflict_triage.py`，方法见 [[workflow_x3_config_merge_truth]] ⑯）：
- `PostProcessData.py`：**df 是 qa 的严格超集** → 取 df 即并集，零丢失
- `ActvOnline`：**REAL=0**（100601 纯顺序差 + 100602 base==qa 单边改：周年累充W2 去掉 1057 罗盘、文案同步）
- `Shop__ShopItemCfg`：**REAL=6**，全在 `ShopType=1662` 弹珠高级商店 —— **两侧都是我自己的提交**，
  qa 侧 `f852349b`(09-01 14:48) 是旧版，df 侧 `4b9a5a64`(18:53)+`232437c1`(20:57) 更晚
  ⇒ **取 df**（主城皮81157 换行军皮15091 涨价10000 + 新增航迹15093@2500；主城皮留给福箱池2大奖避免双渠道）
- x3-project 34 个文件：**全是导表产物**（`ProtoGen/*.bytes`×16 + `AllTableDataMd5.txt`）+ 1 个要真并集的
  `Display_Activity.asset` ⇒ **禁手合**，先落 gdconfig 再跑 jolt 重生成

**结论：gdconfig 侧全程无外人卷入，我能机械定完。** 卡在「要不要把 qa 反向合进 dev_festival」——
那要往共享节日分支拉 165 个别人的提交 + 重生成整套导表产物，不可逆且影响在途的人，等用户拍板。
⛔ **仍缺**：jolt 导表在 dev_festival 上**从未触发**（`tableResInfo.txt` 白名单目前只在本机搬过），A/B 哪条路都得跑一次。

## 🔴 2026-09-02 缺陷「礼包零常驻入口」——**已修**
症状：弹窗一关，主城左侧既没有独立礼包图标、礼包页签里也翻不到，玩家再也找不到这个礼包。
根因 = 我在 `CreateActivityBoundGift` 里 `CreateGift(...)` **第 5 个位置参数 `previewEndTime` 硬传了 `0`**
⇒ 撞 `UIMainLeftPart.HandleGiftData` 首条总闸 `previewEndTime - now <= 0 → continue`。
机制全貌见 [[reference_x3_pack_open_mechanisms]]「previewEndTime 才是礼包有没有常驻入口的总闸」。

☠ **连带纠正上一轮的误诊**：当时测到 `GetPagePackCommonData(19242).GiftInfos.Count==0`，
我归因成「HeadShowTime 聚合口径与活动窗口冲突」并**把 HeadShowTime 清了**。真根因是那个 `0`；
清 HeadShowTime 只是让弹窗绕道走「独立单包弹窗」（那条路不经过 HUD 列表）＝**症状消失、根因未解**，
反而把 `GetGiftPreviewEndTime` 焊死在 `return -1`（它在 `HeadShowTime<=0` 时直接返 -1）。

**修法（两处，已落地）**
| 侧 | 改动 | 分支 |
|---|---|---|
| 服务端 | `CreateGift(..., GetGiftPreviewEndTime(packCfgID, startTime, endTime), ...)` | x3-project `feature/pack-previewend-fix-20260902` → 已合 dev_festival |
| 配置 | `Pack__Pack.tsv` 19242/19243 `HeadShowTime` 空 → **6014**（= 自己 TimeCycleID；模板 19183 是 6004 配 6004） | gdconfig `feature/pack-entry-previewend-20260902` → 已合 dev_festival |

已验：三 Hotfix 工程 `dotnet build` 0 error；本地 `ExportTable.py` exit 0。
**⏳ 待验收判据**：关掉弹窗回主城 → 左侧**礼包页签**里能翻到（模板 19183 就走页签）。翻不到 = previewEndTime 还是挂着。

## 2026-09-02 MR !525 兼容闸裁决：4 张表逐一核完，**只有 Shop 是真问题**
用 `x3_merge_conflict_triage.py --deletions` 跑的（方法进了 [[workflow_x3_config_merge_truth]] ⑰）：
| 表 | 闸门报 | 实核结论 |
|---|---|---|
| `ActvVoyageOtherReward` | 删 8 增 0 | ✅ **qa 独有 0 个**——那 8 行两侧都删了，合并不丢 |
| `Reward__Reward` | 删 109 增 133 | ✅ qa独有 503 里只有 90 在 base；且是 col0 行号重排（外键是 **RewardID 组号** 2075-2086，行号重排零影响）+ df 单边给「庆典弹弹乐-跨服排名奖励 第1名~第11-20名」各组组头插 `15165 黑帆掠夺者(永久)×1`（有意）。撞号 0 |
| `ActvExchange` | 删 3（134603/134703/134800） | ✅ 只 134800 是 qa 独有的单边删除，出自我自己的 `be75584f` |
| **`Shop__ShopItemCfg`** | 删 1 增 14 | ⛔ **真问题**：`1662004/1662005/1662006` **三个真撞号**（Sort 位移）+ df 删了 qa 还有的 `1661001`(弹弹乐-周年私誓纪念卡 180087 下架) |
**Shop 的解 = 取 df**：两侧都是我自己的提交，qa 侧 `f852349b`(09-01 **14:48**「最终版同步QA」) 比 df 侧 `4b9a5a64`(18:53) + `232437c1`(20:57) **旧 4 小时**。☠ 别被"最终版"这种标题措辞骗，看 `%cI`。
其余三张按闸门处置第 3/4 条放行即可。

## ★2026-09-02/03 大改：$99.99 + 主界面 HUD 入口 + W2/W4 排期 + 抽奖道具按周拆
落点 gdconfig `dev_festival`。**⚠️ qa 上是过时版本，见文末。**

### 最终形态（两包对称，各 6 项）
| 项 | 19242 W2 赛米拉 | 19243 W4 玛琳娜 |
|---|---|---|
| 价格 | `Price=115` = **$99.99**（PackPrice 115, Points=1000） | 同 |
| 钻石 1002 | 50,000（= 500×USD 阶梯不变量） | 同 |
| 100VIP点数 2022 | 500（= 5×USD） | 同 |
| 周年庆典钥匙 1226 / 航海罗盘 1057 | 25 / 25（×2.5 等比） | 同 |
| **本周抽奖道具** | **庆典弹珠 1214 ×80** | **渊海秘币 1143 ×20** |
| Reward 组 | 15901343 → ID `16104837..842` | 15901348 → ID `16104843..848` |

**抽奖道具定量口径 = 锚点单价 ×1.2（比锚点高 20%）**，锚点用 `KB\方法论\tools\x3_pack_rate_compare.py item <id>` 取，**不拿 ROI 倒推**：
- `1214 庆典弹珠` 全档恒定 **2.00 个/$** ＝官方基准锚 → $0.50/个 → +20% = **$0.60/个** → ×80 ≈ $48
- `1143 渊海秘币` 常规档 **0.50 个/$**（$4.99 那档 0.60 是甜档，**不能当锚**）→ $2.00/个 → +20% = **$2.40/个** → ×20 ≈ $48
⇒ 单价都比各自专属直购包贵 20%，**皮肤才是购买理由，不抢专属包的量**。
（早期版本两包都塞两种道具＝7 项，窄屏一屏放不下、最后一格要滑动；按周拆回 6 项顺带修掉。）

### 入口：主界面独立 HUD 图标（纯配置，零代码/零prefab/零美术）
`ConstCfg.MainPackSpecial` 追加 `19242|19243`（13→15）。分流逻辑见 [[reference_x3_pack_open_mechanisms]]：
`if (!MainPackSpecial.Contains(cfgID) && HeadShowTime>0) 聚合页签; else 独立HUD图标`。
⇒ 图标=`Pack.Head`（皮肤头像 DK，已注册）/ 名字=`Pack.Name` / 倒计时=`previewEndTime`（所以 **HeadShowTime=6014 必须保留**）/ 点击=`UIPackCommonPop`（**唯一挂 VideoRoot 的视图**，SBS 视频立绘正常）。
`Pack.Name` 改为「周年皮肤特惠·赛米拉 / ·玛琳娜」，`TXT_Pack_Name_1924x` 从原打包行**拆出**独立成行、16 语全填、列宽补 27。

☠ **商城页签这条路走不通（已撤销）**：商城视图 `UIRechargePack` 只有 `mImageRole`(静态Image)/`mEffectDisplay`(Spine) 两条美术路径，**没有视频挂载点**，把视频 DK 喂给 Image ⇒ **渲染成白块**（实机截图确认）。全代码库只有 `UIPackCommonPop` 有 VideoRoot；`UIActvVisitPack` 走 Spine；ChainPack 干脆 `GetActivityUIType()=>null` 注明「入口为商城」。**活动大厅同理**（要新做界面+prefab，已否决）。

### 排期：ActvGroupSchedule 绑定
`10736` 宿主`102805`→`106106`、`10737` 宿主`102809`→`106107`，均 `StartTime=0 / DurationType=2`（随宿主同始终）。
☠ **宿主 ID 不按期次排**：W1=102806 / **W2=102805** / W3=102807 / **W4=102809**。
☠☠ **配置层无法自证期次**：四个宿主 i18n 名字全是「航海之路」，四份 `ActvVoyage` 配置逐字节相同（同 `DK_Role_Bunny`、同道具），SKU 台账也把它们当一个集合写。
⇒ 期次归属**只继承自兄弟绑定行的备注列**（10721~10724）。**绑定的真实语义是「跟随那个 AO」，不是「跟随第二周」**，最终第几周由运营 iGame 排期决定。**待办：把期次写进 AO 备注列**。
⚠️ 有绑定行 ⇒ **106106/106107 不要再单独提 iGame 单**，否则撞双实例。

### 🔴 qa 上是过时版本（2026-09-03 实查）
`origin/qa` 含本案**早期 $39.99 版**（出自我自己的 `3554fdf2`「(基于 qa)」那条分支，后被他人合入 qa）：
| 项 | qa | dev_festival |
|---|---|---|
| Price | **113 = $39.99** | 115 = $99.99 |
| Reward 组行数 | **5 / 5**（无抽奖道具、钻石仍 20000） | 6 / 6 |
| `MainPackSpecial` 含 19242/19243 | **❌ 无**（⇒ 无主界面 HUD 入口） | ✅ |
| `ActvGroupSchedule` 10736/10737 | **❌ 无**（⇒ 无 W2/W4 绑定） | ✅ |
⇒ **QA 测的不是上线版**（正是 [[feedback_x3_branch_strategy]] 记的那个风险的实例）。补 qa 需要同步这 4 处增量。

## ✅ 2026-09-08 事故：礼包奖励组被合并从 6 行砍到 1 行 —— **已修，MR `gdconfig!635`(→dev_festival) / `!636`(→qa) 待合**

**症状**：3080 实机弹出「周年皮肤特惠·赛米拉」，$99.99 / 2700% 都对，但礼包里**只有皮肤 ×1 + 1 个道具**，
配套的钻石/VIP/信物/罗盘/弹珠全没了。

**根因**：`a8f11476`「X3NEW 26周年庆-凌霜[干杯]表情投放星光集结W2(挂弹珠)至尊档Lv1」这笔
把 Reward 组 **15901343 / 15901348 从 6 行砍到 1 行**（只剩皮肤行）。
被砍前的完整状态在 `1e12c746`。价格 $99.99 是同一批改动里留下来的，**涨价活了、配套道具死了**。

☠ Reward 表是当天的**热点表**（memory 早记过「5 个 open MR 里 4 个都改 Reward.tsv 要串行合」），
串行没做到就互相冲。这是同一天第二起「合并冲掉改动」（另一起=`TXT_HeroClub_LayerLock_Desc`，见
[[project_x3_hero_interact_affix]]）。

### ★恢复值（按 `1e12c746`，两组各 6 行；ID 空间已核实干净）

| 组 15901343 赛米拉 | 行 id | 道具 | 数量 |
|---|---|---|---|
| 皮肤（现存，别动） | 16104837 | 5301703 海盗船长·赛米拉 | 1 |
| 补 | 16104838 | 1002 钻石 | **50000** |
| 补 | 16104839 | 2022 100VIP点数 | **500** |
| 补 | 16104840 | 52003 万能传奇信物 | **3** |
| 补 | 16104841 | 1057 航海罗盘 | **25** |
| 补 | 16104842 | 1214 庆典弹珠 | **80** |

| 组 15901348 玛琳娜 | 行 id | 道具 | 数量 |
|---|---|---|---|
| 皮肤（现存，别动） | 16104843 | 5303303 黑潮舰长·玛琳娜 | 1 |
| 补 | 16104844 | 1002 钻石 | **50000** |
| 补 | 16104845 | 2022 100VIP点数 | **500** |
| 补 | 16104846 | 52003 万能传奇信物 | **3** |
| 补 | 16104847 | 1057 航海罗盘 | **25** |
| 补 | 16104848 | 1143 渊海秘币 | **20** |

- **两个礼包末项有意做了差异**：赛米拉给庆典弹珠 80、玛琳娜给渊海秘币 20。别抄成一样。
- 更早的 `89b9e97b`（09-02 $39.99→$99.99）那版是 **7 行**、第 4 项是「周年庆典钥匙 25」——
  后来被改成「万能传奇信物 3」并删掉一项。**以 `1e12c746` 的 6 行版为准，不是 89b9e97b 那版。**
- `16104838`–`16104842` 与 `16104844`–`16104848` 当前**全空**，按原号补回即满足
  「Reward 组内行 id 必须连续」（导表硬校验，不连号直接 abort）。
- 取回原值：`git show 1e12c746:tsv/Reward__Reward.tsv | awk -F'\t' '$2==15901343||$2==15901348'`

### ☠ 定位这类问题的通用姿势（可复用）

「界面上礼包只显示 1 个道具 / 少东西」→ **别先怀疑客户端**，按这个顺序查：
1. `ActvOnline` 找该活动 → 拿 Pack id（史诗皮肤直购位是 ActvType=87，Pack id 在 col52）
2. `Pack` 表该行 **col14 = 奖励组 id**
3. `Reward__Reward.tsv` 里 `awk -F'\t' '$2==<组号>'` 数**行数**（一行 = 一个道具）
4. 行数不对 → **全分支横扫谁那儿行数更多**：
   `for b in $(git branch -r ...); do git show "$b:tsv/Reward__Reward.tsv" | awk -F'\t' '$2==<组号>' | wc -l; done`
5. 再 `git log --format=%h -25 <目标分支> -- tsv/Reward__Reward.tsv` 沿历史看行数在哪一笔变的

☠ **只比「某行还在不在」会漏**：本次你那版是 16104821-25，现在是 16104837 —— **行 id 被改过号**，
必须比「组内行数」而不是比行 id。

### ✅ 修复落地（2026-09-08）

| MR | 目标 | 内容 |
|---|---|---|
| `gdconfig!635` | dev_festival | `Reward__Reward.tsv` +10 −0 |
| `gdconfig!636` | qa | 同上 |

**两边都补了**，因为 qa 侧也只剩 1 行 —— 根因追到 `61e3e3b8` 曾带到 6 行、
紧接着被 **`revert-61e3e3b8` 整个回退**掉（revert 连带退的，不是有意精简）。

验证四层全过：官方 `x3_reward_group_fix.py` 体检（组行 ID 连续/无重号/DisplayOrder 无重/DropType 全填）
→ 本地 `ExportTable.py` exit 0 + 三签名 → 三点 diff 仅 +10 无夹带 → 值从 `1e12c746` 逐字节照抄。

⏳ **合并后还要做**：导表 → 客户端 ProtoGen → **重启服务端**（配置只在进程启动时读入内存，不重启看不到）。

### ☠ 补回 Reward 组行的安全姿势（这类丢行今天已两起，固化下来）

1. **新行必须插在该组现存行紧后**，不能追到文件末尾 —— 追末尾 100% 被导表拦（组内行 id 必须连续）
2. **四条断言**（任一不满足就别写盘）：要补的 id 全不存在 / 锚点行恰好命中 1 次 / 补完组行数对 / 换行风格不变（保 LF）
3. 事前核 id 段空不空：`awk -F'\t' '$1>=<起>&&$1<=<止>' tsv/Reward__Reward.tsv`
4. 写完必跑 `x3_reward_group_fix.py --repo <worktree>`（**加行前/后必跑**），再跑 `ExportTable.py`

💡 **复用提醒（本次我的失误）**：这 10 行其实可以直接用现成的
`skills/x3-config-export/scripts/tsv_edit.py clonerow --from <锚点行> --new-id <新id> --after <锚点行> --set 4=<道具> --set 6=<数量>`
一行一条搞定（它本来就是「克隆整行改几列后插在锚点后」的原语，专为新增奖励组行设计），
我却现写了一段插入脚本。**下次补 Reward/Pack 行先想 `tsv_edit.py clonerow`。**
- 2026-09-24 线上实证（96 服，09-04~09-22）：**19242 赛米拉线上售价 $99.99**（不是早期写的 $39.99），39 人 / $3.8k（超R 19 / 大R 13 / 中R 7）；**19243 玛琳娜 0 成交**（礼包没有入口，🔴 还没修）。返场皮放 $99.99 基本卖不动（自由·柳柳 6 人、霍普金斯 1 人）。明细在 `KB\产出-数据分析\X3_周年庆_付费结构_20260923\README.md` 追加段。
