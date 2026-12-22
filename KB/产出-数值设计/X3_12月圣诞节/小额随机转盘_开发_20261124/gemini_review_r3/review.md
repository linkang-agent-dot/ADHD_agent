# 小额随机转盘（`!6136` / `X3NEW-4054`）r3 实机视觉与全流程验收报告（R7）

- **评审日期**：2026-11-25
- **对应源码**：`dev_small_random_wheel` @ `2c8e1d4d86a81dddea90053baeb82f30bb40ca69`（Draft MR `!6136 → dev_festival`）
- **验收素材**：
  - 完整实机录屏：[SmallRandomWheel_R7_完整流程.mp4](file:///E:/X3Evidence/SmallRandomWheel_r7/SmallRandomWheel_R7_完整流程.mp4)（`61.77s`，`2000×1740`，`H264/yuv420p`，`30fps`，左游戏右说明）
  - 6 态实机 1080×1920 截图：`E:\X3Evidence\SmallRandomWheel_r7\runtime_six\01_main.png` ~ `06_soldout.png`
  - 技术体检证据：[native-floor-binding-proof.value.json](file:///E:/X3Evidence/SmallRandomWheel_r7/native-floor-binding-proof.value.json)、[native-prefab-inspection-final.value.json](file:///E:/X3Evidence/SmallRandomWheel_r7/native-prefab-inspection-final.value.json)

---

## 一、总评结论

| 维度 | 权重 | 得分 | 结论 |
|---|---:|---:|---|
| 6 态实机画面（对比 v7 + 用户 R6 五项精调单） | 70% | **65.5 / 70** | ✅ 通过 |
| R7 连续实机全流程 MP4（交互 / 支付闭环 / 延迟补弹 / 干净度） | 30% | **28.5 / 30** | ✅ 通过 |
| **综合评分** | **100%** | **94 / 100** | **✅ 达标通过（≥90）** |

> 注：本结论覆盖 **GUI 视觉、原生化表现与完整功能交互流程**；正式数值/海妖占位道具替换及 MR 去 Draft 合并仍保持独立业务门禁，不因本轮 GUI 通过自动合入。

---

## 二、用户 R6 五项 UI 精调逐项核验

| # | 用户要求 | R7 实机核验结果 | 状态 |
|---|---|---|---|
| ① | 「随机获取其中之一」字体更大 | `01_main`~`06_soldout` 统一 `32pt` 暖金渐变粗体 + 深棕描边，清晰醒目，与后排礼盒保持安全间距 | ✅ 通过 |
| ② | 命中/抽中 UI 不复用转盘底板，改亮黄粗字 + 无底板 | `03_stopped`「命中」、`06_soldout`「已中」及底部「恭喜抽中 万能传奇信物 ×1！」全部去除红飘带/棕菱形底板，改悬浮亮金黄粗体 + 强描边 + 柔光晕，与中心红色「大奖」明确区分 | ✅ 通过 |
| ③ | 道具数量改为 X3 原生表达方式 | 转盘 5 格礼盒（`x1/x5/x10/x50/x100`）、底部 5 档卡片（`x1/x2/x4/x6/x8`）及结果记录图标全部统一 `LowerRight` + 小写 `x` 前缀粗体白字深描边 | ✅ 通过 |
| ④ | 底部 5 档去外框、去价格UI条、大号价格直出、居中、更原生化 | 移除多余外层巨型羊皮纸套框、顶部价格条与假红色 `+随机转盘` 按钮条；5 张原生浅羊皮纸卡片直接落于暗木背景上，采用 `上 3 下 2 居中` 排布，大号 `$1.99~$19.99` 直出，文字层级清爽 | ✅ 通过 |
| ⑤ | 「结果记录」字体更清晰、排版优化 | 全量采用 `AlibabaPuHuiTi`，6 筛选页签加粗清晰；摘要条左右 24px 严格对齐（`已购礼包：1/25` 暖红加粗）；单条记录重构为两行清爽层级 + 细竖线分割；右侧 `96×96` 图标与下方 `固定`/`转盘` 留白充足不贴边 | ✅ 通过 |

---

## 三、6 态实机逐图明细

1. **[01_main.png](file:///E:/X3Evidence/SmallRandomWheel_r7/runtime_six/01_main.png)（初始主页 · 94/100）**
   - 顶底 Hub 导航完整，无开场绿箭头；引导字、转盘 5 格 `xN`、底部 3+2 居中原生卡片及 `199` 金砖按钮层次分明。
2. **[02_running.png](file:///E:/X3Evidence/SmallRandomWheel_r7/runtime_six/02_running.png)（跑灯态 · 95/100）**
   - 避开了原生 `购买成功` toast 浮层；高亮框落于 `x10` 格、拖尾落于 `x5` 格，底部按钮正确切为灰态 `开奖中...`。
3. **[03_stopped.png](file:///E:/X3Evidence/SmallRandomWheel_r7/runtime_six/03_stopped.png)（停格命中态 · 94/100）**
   - 无底板亮金黄「命中」浮于中奖格 `x1` 上方，底部无底板亮金黄「恭喜抽中 万能传奇信物 ×1！」清晰醒目；`$1.99` 卡片即刻转为 `共得 x2` + 绿勾，`$4.99` 解锁。
4. **[04_result.png](file:///E:/X3Evidence/SmallRandomWheel_r7/runtime_six/04_result.png)（原生领奖弹窗 · 98/100）**
   - 真实 Play 渲染公用 `Public/UIItemReceive.prefab`（模糊背景、`收到物品！`、两枚 `x1` 金框道具、绿色 `确认` 按钮），未修改公共 prefab。
5. **[05_history.png](file:///E:/X3Evidence/SmallRandomWheel_r7/runtime_six/05_history.png)（结果记录弹窗 · 92/100）**
   - 字体锐利、摘要条对齐、两行记录与右侧双槽留白规整；1 笔与 5 笔（MP4 `54.0s`）均干净无残留箭头。
6. **[06_soldout.png](file:///E:/X3Evidence/SmallRandomWheel_r7/runtime_six/06_soldout.png)（5 档售罄态 · 94/100）**
   - 无底板亮金黄「已中」、累计 `×42`、5 张已购卡 `共得 x2~x16` + 绿勾、底部「本页礼包已全部购完」+ 灰态「已售罄」完整准确。

---

## 四、R7 全流程 MP4 与工程体检核验

- **MP4 抽帧逐段实看（`0.5s / 2.0s / 5.0s / 15.4s / 18.0s / 27.8s / 46.3s / 54.0s / 59.8s`）**：
  - `0.0s~2.0s` 入口干净，**彻底消除 R6 开场 0–3s 绿色引导箭头残留**；
  - `3.3s` 5 个养成页签切换正常；
  - `8.9s~48.9s` 连续完成 5 档真实金砖购买与领奖，购买期间始终留在转盘页不被累充打断；
  - `50.0s` 买满售罄 → `52.3s` 查看 5 笔结果记录（画面干净无箭头）→ `56.4s~59.8s` 退出转盘页后真实弹出 `101108 累计充值` 延迟补弹。
- **工程体检**：
  - `BackgroundFloor` 已改为 `RectMask2D + atlas-aware Image`（`floorUsesImage=true, sameSprite=true, rawImage=false`）；
  - 两个 prefab（`UIActvSmallRandomPack` / `UIActvSmallRandomHistory`）均确认 `missingScripts=0, rawImageCount=0`。

---

## 五、残留 P2 微小观察（不阻断验收）

1. 卡片及记录中的美元价格（`$1.99~$19.99`）使用粗体时字重略偏厚，整体清晰无重叠；若后续顺手可微调字重。
2. 停格态中奖格右上角小绿勾略压高亮金框右缘；底部中奖提示 `×1` 沿用既有 i18n 全角乘号，其余数字统一小写 `x`。
3. 正式上线前业务门禁（保持不变）：替换占位数值与海妖道具（`1143` 等）后，再由负责人决定取消 `!6136` Draft 并合并。
