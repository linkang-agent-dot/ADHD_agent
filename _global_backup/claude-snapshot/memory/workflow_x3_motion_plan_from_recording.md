---
name: workflow_x3_motion_plan_from_recording
description: X3 界面动效方案做法=实机录屏现版 + 同一帧原位抠块 CSS 加动效新版；万圣第一周(10-15)生成器可复用
metadata:
  type: project
---
做「XX 动效优化方案」照礼包动效方案（demo x3-pack-motion_16aa）范式：左现版=实机录屏片段，右新版=同一张实机帧把格子/按钮/行原位抠出（同图做 background + background-position）再加 CSS 动效，最终帧=实机画面。

- 可复用生成器：`KB\产出-交互原型\X3_2026万圣节\第一周活动动效方案_20261015\_生成源\`（build.py 的 `cut()` 按 468×870 帧像素坐标抠块；content.py 写文案；输出单文件 base64）。
- 录屏素材优先用 KB 已有的全活动录屏（`万圣全活动录屏_20261013`），视频是 2000×1740 合成图，游戏区 `crop=936:1740:0:0`。☠ steps.json 时间点比实际画面早 1~3 秒，切片段要按画面找起点。
- 抠块坐标先画框到关键帧上看一遍再写；用 headless Chrome 截整页验渲染。
- 先派 Explore 查 origin/dev_festival 各界面现有动效，「已经在动的不再加」；共用零件（UIBtnPurchase / UIItemReceive / ItemUnitView.showQualityEffect）归礼包方案。
- 福箱开箱光效颜色按奖励品质写死（1 绿 2 蓝 3 紫 4 橙），普通抽多是绿火，不是素材错。

- 纯文本方向版生成器：`万圣全节日动效优化方向_20261019\_生成源\`（build.py 表格版，无图）。☠ 表头 `th{position:sticky}` 放在 `overflow:auto` 的表格容器里会把表头下推、盖住第一行（10-19 踩过），表格表头别用 sticky，只给 nav 用。

**Why:** 用户拿礼包动效方案当参考要求「这批活动也跑一遍」，范式要能复用到下一批节日。
**How to apply:** 新一批活动要动效方案时，复制 _生成源，换关键帧/片段/坐标/文案即可。

- 10-22 公会远航赛复用（`KB\产出-交互原型\X3_公会远航赛动效方案_20261022\_生成源\`，540×960 帧）：要「移动」的物件（船、锁）先用 `mkclean.py` 抹出干净底图（大块用同航道空白海面贴片+按周边亮度校色，小件 cv2.inpaint），再从原帧 cut 出来做位移，否则底图残影。录屏缺的界面可用 `D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\实机测试_20261015\` 的实机截图（含英文包全页签）。冻结验帧：注入 `.stage *{animation-play-state:paused;animation-delay:-Xs}` 用 headless Chrome 截多个时间点。
