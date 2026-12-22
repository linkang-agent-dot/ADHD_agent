---
name: feedback_placeholder_video_ships_as_stuck
description: 拿静态立绘做「呼吸缩放」的占位展示视频会被玩家/用户当成「视频卡住」——11-13 黑五传说艾琳娜 skin02 线上反馈；占位必须标明并上线前替换，SBS 入库前跑白底残留检查
metadata:
  node_type: memory
  type: feedback
  originSessionId: 3eafe077-0376-4435-8dae-867b671ecc45
  modified: 2026-11-13T02:13:14.059Z
---

**事实**：10-28 为让福箱「传说/至尊」切换按钮露出，一个窗口用 `Role_F_47_Skin02.png` 做了 6 秒呼吸缩放当传说档入场 SBS（84a9fa25b93 / !4584）。美术流程里传说档展示 SBS 是「10-16 用户：先不做」，从没出过动态片。11-13 上线后用户在 MuMu 看到「传说艾琳娜卡住 / 没有动作 / 跟最早验视频不匹配」；同时立绘白底在腰侧、臂下两块没抠掉（白斑）。

**Why**：同页签旁边的至尊片是真动态，玩家一对比，静帧缩放就被看成「卡住」；占位没在 KB 决策记录/案子入口标注，后续没人知道要替换。

**How to apply**：
- 展示/入场视频不许用静帧缩放凑数上线；实在要占位，提交说明 + 案子 `_决策记录` 写「占位·上线前必须替换」，并登记进节日封包前检查。
- 排查「视频卡住」先量文件本身：逐帧差分（`tblend=difference`+signalstats）看人物动不动，再查播放端；先看入库提交说明，往往一句话就是根因。
- SBS（左彩/右 alpha）入库前跑 `KB\方法论\tools\x3_sbs_matte_residue_check.py <mp4> --mark out.png`，大白块 >0 就重抠。
- 相关：[[x3_tiered_pack_decoration_video]]、[[transparent_asset_diff_check]]
- 换展示视频要两处一起看：活动页（如 ActvCrafting.DK_LegendVideo）+ 皮肤页（HeroSkin.DK_Video，所有 ShowHeroSpine 界面读它）。11-13 传说艾琳娜 104702 的 HeroSkin.DK_Video 一直空着（皮肤页只有静帧），用户提醒「活动界面和皮肤界面都要改」才补（df !5524 / master !5523）。
