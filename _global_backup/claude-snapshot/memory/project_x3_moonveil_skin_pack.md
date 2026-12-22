---
name: project_x3_moonveil_skin_pack
description: X3 月影华裳(霍普金斯103402)专属互动 + 三档$49.99礼包——脚本/ID台账/3处代码改动/链路坑
metadata:
  node_type: memory
  type: project
---

**2026-09-08 立项**（用户当晚要做完）。唯一入口＝`KB\产出-交互原型\X3_月影华裳专属互动\_互动脚本与ID台账.md`（脚本+ID台账+代码位+链路事实全在里面，别在本文重复）。

## 现在卡在哪
**脚本待用户过目** ⇒ 过了才落名字与配置。用户三次澄清：不做至尊皮/不碰进阶链 · 互动属性 **10%/20%** · 层名不必卡死"耳语/亲昵"、**脚本先行**。

## 五个一句话记住的点
1. **霍普金斯 1034 人设＝舞台兔女郎**（现有对白全是聚光灯/谢幕/观众），母题定「月光是今夜唯一的聚光灯」。金海商使/黑金契约是皮肤主题**不是**人设，别按商人写。
2. **前置门＝"当前皮肤要有进阶皮且已可用"**（`IsSupremeSkinUnlocked`，判 `AdvanceFromSkinID>0`）。全表只有柳柳101402/凌霜104303 两款至尊皮有这字段 ⇒ 霍普金斯组恒 false。用户选 **B 路：改判定认皮肤自己**（配置驱动＝`HeroClubInteract` 有 `DressCfgID==该皮肤` 的行即可）。
3. ☠**属性聚合 `HeroUtils.Affix.cs:1022` 写死 `DressCfgID == 0`** ⇒ 配在皮肤专属行上的 +10%/+20% **永远不生效**，这处必改。UI 侧倒是早支持皮肤专属行（`UIHeroClub.Interact.cs:457` 优先/`462` 回退）。
4. ☠**$49.99 = `Pack.Price` 116**（PackPrice Id=116/Dollar=4999）。表里"列5"只是备注列，有 6 个包"列5=49.99 但 Price=115($99.99)"是配错的，别照抄。
5. **新建专属信物天然专属**：配进 `WhisperUnlockItem/IntimateUnlockItem`，服务端只消耗该行配的道具，零代码（1230 是"万能"信物，语义不同）。

## 已落 / 未落
- ✅ Item **1232/1233**（commit `02712c14` @ `feature/moonveil-skin-pack-20260908`，名字待脚本定稿回改）
- ⏳ HeroClubInteract 57 · Reward 15901349/50/51 · Pack 19244/45/46 · i18n · 3 处代码 · 双端编译 · 实机
- worktree：`C:\x3\wt-moonveil-cfg`（配置）/ `C:\x3\wt-moonveil-code`（代码）；⚠️编译服务端前先建 20 条 junction

相关：[[project_x3_skin_moment_interactive]]（互动底座）· [[project_x3_hero_interact_affix]]（互动层加属性·含晋升英雄 cfgID 归一坑）· `KB\产出-数值设计\X3_8-10月节日需求\_决策记录_按模块.md`（皮肤获取率与投放）
