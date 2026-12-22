---
name: reference_x3_actv_ui_override_cumrecharge
description: X3 活动换界面不改类型=ActvOnline.UIOverride 填 UI 类名；累充类活动可复用 UIActvCumRecharge（E 方案），2026-10-10 万圣节日总累充落地
metadata:
  node_type: memory
  type: reference
  originSessionId: dc9598b7-8dfd-4bd0-978a-b9c98f668101
  modified: 2026-10-10T02:37:48.172Z
---

**ActvOnline.UIOverride（tsv 0-based 列 57）**：填 UI 类名（不带 `UI.` 前缀），`ActivityMeta.GetActivityUIType` 用 `Assembly.GetType("UI."+名)` 分流；空=原行为。⇒ 想给某个活动换界面、**不用新增 ActvType、服务端零改动**。先例：觉醒试炼 1065xx=`UIActvHeroTrial`（ActvType5）。

**累充界面复用 = `UIActvCumRecharge`**（新手累充 101108 的 E 方案：档位横排页签 + 大橱窗 + 进度 + 前往充值/领取 + 飞币）。101108 是 `UIActvMainPanel` 按 ID 写死分流，其它累充走 UIOverride。2026-10-10 加的能力（commit `eb513162de3`，分支 feature/halloween-total-recharge-20261010）：
- 皮肤道具档 → `Content/Role`（带 VideoRoot 的 EffectDisplay）经 `UIHelper.ShowHeroSpine(skinId,…)` 播 HeroSkin.DK_Video SBS
- 表情道具档（UseEffect 24）→ prefab 节点 `PreviewWindows/Content/EmojiBubble/Emoji`（聊天气泡 chat_frame_bubble_other 九宫格 + `ImageBindGifTools.DisplayKey=CEmoticons.Res`）
- 页签 icon1/2/3 + FlyIcon 换成 `TopResource[0]` 道具图标——**只对走 UIOverride 的活动**（101108 的 TopResource=1002 钻石，不能拿来换）
- ☠ 同一窗口实例会先后承载不同活动：原代码 tab 只建一次，换活动必须拆克隆重建（已修）

**踩坑**
- X3「行军表情」= Emoticons 表（聊天/行军共用），道具 Type9/子类24、UseParameter=表情 ID；渲染组件是 `ImageBindGifTools`（要 TFWRawImage），不是 TFWImage。
- 本地服**没有「模拟购买礼包」GM**（只有代币直购 gmoappaysimulate），验 902 累充进度得在 Editor 里真买白名单包。
- 主仓 client ProtoGen 常有别窗口未提交的 bytes；本地实测只手动拷本案几张表 + 只改 AllTableDataMd5 那几行，`x3_sync_bytes_to_local.py` 会把所有差异表都喂进去（冲别人）。

相关：[[reference_x3_recharge_isolation]] · `KB\产出-数值设计\X3_8-10月节日需求\_决策记录_按模块.md` · 唯一入口 `KB\产出-数值设计\X3_8-10月节日需求\万圣节日总累充_执行文档_20261009.md`
