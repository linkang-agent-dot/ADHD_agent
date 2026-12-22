# 给已完成agent发send_message不会触发新验收

- 日期：2026-11-02
- 现象：已将新增验收任务send_message给completed checker但等待无新结果，list_agents仍显示旧final
- 根因：send_message只排队不触发空闲agent轮次，应使用followup_task
- 处理：已改followup_task显式触发两案验收，后续给completed agent新任务先用followup_task
- 状态：已修正

- 再犯 2026-11-06：向leader写3片独审已返回，实际只有第2和3片，1和4仍运行
