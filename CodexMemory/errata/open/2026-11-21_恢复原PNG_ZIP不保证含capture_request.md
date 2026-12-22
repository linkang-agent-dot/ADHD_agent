# 恢复原PNG ZIP不保证含capture_request

- 日期：2026-11-21
- 现象：诊断恢复原帧包时直接读取capture_request.json但成员不存在
- 根因：恢复包只含原周期metadata和PNG，请求由冻结stage单独保存
- 处理：先核ZIP成员，缺少请求时只读stage中已核SHA的原请求，不修改恢复包
- 状态：已修正
