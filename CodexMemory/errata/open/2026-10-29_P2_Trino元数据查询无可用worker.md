# P2 Trino元数据查询无可用worker

- 日期：2026-10-29
- 现象：查 ods_user_event 字段的 information_schema 和 DESCRIBE 连续两次等待60秒后报 Insufficient active worker nodes，0个活跃worker。
- 根因：TRINO_AWS 后端worker暂时不可用，元数据查询未执行；此前已完成的资产和任务明细查询仍有结果。
- 处理：停止重复元数据探测，先用已核实的 ods_user_asset 与 ods_user_task 关联完成活动任务归属；具体触发条件保留未确认。
- 状态：已修正
