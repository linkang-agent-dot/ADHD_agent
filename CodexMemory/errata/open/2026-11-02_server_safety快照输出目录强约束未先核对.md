# server safety快照输出目录强约束未先核对

- 日期：2026-11-02
- 现象：传authorized_1750子目录被output.parent==ROOT断言拒绝
- 根因：沿摘要输出参数未读当前工具目录约束
- 处理：改存任务根before_server_switch_1803.json
- 状态：已修正
