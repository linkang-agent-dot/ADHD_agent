---
name: feedback_borrowed_asset_swap_check_existing_first
description: "换皮里「借用件换回自家主题」——先横比同族现役件的尺寸，往往零新美术就能换完；别一上来就开美需单"
metadata:
  node_type: memory
  type: feedback
---

换皮活动上线前总有一批**借用件**（沿用克隆源的图标/主视觉没换）。要把它们换回自家主题时，
**第一手动作不是开美需单，而是横比同族现役件的尺寸**：把该活动所在 ActvGroup 的兄弟行、
以及同一 ActvType 的其他行现用的 DK 全列出来，PIL 直读量一遍尺寸。

**Why**：2026-09-18 X3 海底探秘（挖孔）修「活动 ICON 不对」，group 151 有 6 处借用件。
横比后发现 **5 处可以直接指现役深海节资源**（尺寸与被替换件同规格：
入口/HUD 图标 124×136、售场背景 540×500、玩法主视觉 540×960），**零新美术零新注册**；
真正需要新图的只有 1 处，而那张图 9-17 其实已经出了、只是没入客户端仓。
⇒ 「借用件」听起来像美术缺口，实测大头是**指针问题不是资产问题**。

**判两个独立失败面（这次两个缺陷各占一个，都不是「填错了」）**：
| 症状 | 真因 | 查法 |
|---|---|---|
| 配置填的 DK 是对的但界面不对 | **DK 没注册**（或没过 Unity「Save And Generate Code」闸门） | 对**所有** `Display_*.asset` / `Path_*.asset` 一起 grep 那个 DK，看命中数 |
| 配置填的还是克隆源的 DK | **配置没改/没合** | 按 ActvGroup 横比兄弟行在用什么 DK |
症状容易混：DK 查不到时控件**沿用上一次的贴图**，看起来就像「填成别的活动的图了」。

**How to apply**：
1. 先 dump 该 group 全部行的 `[21]ActvIcon` / `[22]ActvImg`，以及同 ActvType 的取值分布
   （`Counter`），一眼看出哪些是借用、自家主题有哪些现成件。
2. 候选件按尺寸筛（同规格才敢换），再**拼成对比图看一眼**——尺寸对不代表主题对。
3. 只对筛不出候选的那几处开美需；开单前**再搜一遍 KB 产出目录**，图可能已经出了没入库
   （见 [[feedback_reuse_asset_open_and_look]]）。
4. 顺序铁律：**美术 → DK 注册 → 改配置**。反了就是「导表 exit0、检查全绿、界面空白」。
5. 报「缺配」前和克隆源逐格比（见 [[feedback_reskin_inspect_compare_source_first]]）：
   这次 `ActvGroup` 151 的边框五件 + 空 `BgMask` 与克隆源 147/148 **逐格一致**，属既有形状不是缺陷。

相关：[[reference_x3_client_resources]]（124×136 规格 / 命名空间按兄弟件查 / tableResInfo 是导表产物）
6. 2026-09-20 挖孔实证：美术出完**立刻测两层是否接上**，否则会留惰性件——
   `grep -rl "guid: <meta guid>" --include=*.prefab --include=*.asset` 查引用面 +
   `grep -rn "<图名>" Assets/{Editor,Res}/Config/DisplayKey/` 查注册面，两边都空 = 白做
   （本案两张 09-14 的礼包图标零引用零注册）。
   ⚠️ 但「尺寸不一致」要分清：配置驱动、`useNativeSize=false` 的图标，rect 在 prefab 写死，
   png 像素尺寸不影响显示大小；决定观感的是 **alpha 内容占画布比**，对齐它、靠补透明留白修。
   方法论全文见 `KB\方法论\活动程序开发\X3客户端GUI知识.md` 末段。
