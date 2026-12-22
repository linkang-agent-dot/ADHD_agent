# AWM手机代理不提供shell screenrecord

- 日期：2026-11-19
- 现象：OnePlus原客户端录屏job 20261118-183549-f8ceeb在只读screenrecord --help返回127 inaccessible or not found，未产生视频。
- 根因：AWM_ADB为受控代理，不能假定支持原生shell工具。
- 处理：停止使用该录屏命令，先查awm device录屏能力；原客户端截图有效但不算连续视频。
- 状态：已修正

- 再犯 2026-11-19：仅只读自有工具诊断的无设备job访问AWM_ADB出现KeyError，未操作设备
