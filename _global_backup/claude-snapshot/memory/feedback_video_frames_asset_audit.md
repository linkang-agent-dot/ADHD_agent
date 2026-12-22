---
name: feedback-video-frames-asset-audit
description: 实机录屏抽帧=资产盘点/交互还原的必要补充证据源——静态扫描会漏运行时区块和跨目录公共件，搬运案要视频
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 0213ed64-c73a-4cb3-b21e-bc2c661dfd3d
  modified: 2026-08-04T07:00:32.290Z
---

搬运/换皮案的资产盘点**不能只靠静态扫描**（prefab YAML+代码 grep）。挖孔案实证：静态扫描做得再全（拆解到节点级坐标），仍漏了 2 处，都是实机录屏抽帧才抓到的：
1. **运行时才可见的区块**——主界面右上「代币展示条」（两行 8 图标带 tooltip），prefab 分区表未登记（可能是运行时挂载/嵌套实例）；
2. **跨目录公共件**——结算「恭喜」金绶带不在活动专属 Sprite 目录里，按目录列图素清单天然漏它。

**Why:** 2026-08-04 挖孔 P2→X3 案，用户补两段实机录屏后 agent 抽帧对齐，缺口三表里 C 类（扫描漏项）非空。

**How to apply:** 搬运案开工清单加一条：向用户/QA 要**实机录屏**（或自己起服录），抽帧（1fps+scene 变化帧）后按「A 表现缺口 / B 未用图素 / C 扫描漏项」三表对照静态扫描结论；C 类非空=扫描方法有盲区，回填修正。交互 demo 的实机对齐也用同一套帧素材。关联 [[workflow_p2_to_x3_asset_port]]（guid/assetPath 盲区之外的第三类盲区）。
