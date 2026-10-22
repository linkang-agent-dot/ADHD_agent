# 仅替换GiftInfo.cfgID导致专用礼包内容假完整

- 日期：2026-08-27
- 现象：批量截图表面成功但用户发现部分礼包内容未正确显示
- 根因：复用通用弹窗的真实GiftInfo后只替换cfgID，未构造目标礼包需要的extraInfo、activityId、ChainCfgID和专用Meta
- 处理：立即停止批处理并将现有截图标记为无效中间产物；按PackType、UIType和完整引用链走真实入口，无法构造真实状态的礼包明确列失败而不伪造截图
- 状态：open
