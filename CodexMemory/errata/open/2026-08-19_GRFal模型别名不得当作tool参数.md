# GRFal模型别名不得当作tool参数

- 日期：2026-08-19
- 现象：首次将task params.model=seadance直接传给--tool，提交表面成功但check-task返回工具不存在
- 根因：混淆了媒体模型名与GRFal原子工具名；视频应使用--tool generate_video并在--params传model=seadance
- 处理：已按允许诊断流程运行--list-tools，retry_count递增到1，并改用generate_video真实提交成功
- 状态：已修正

- 再犯 2026-08-20：--tool gpt submit-only返回任务ID，但check-task报在线工具异常:gpt

- 再犯 2026-08-20：media-worker 首次提交把 gpt 当作 tool，server_task_id gpt_* 随后失败

- 再犯 2026-08-20：task params.model=seadance，首次调用错误使用 --tool seedance；submit-only返回本地pending，但check-task报工具不存在。

- 再犯 2026-08-21：用task.params.model=gpt作为--tool提交后返回伪pending，check-task才报工具不存在gpt

- 再犯 2026-10-09：同一视频任务已提交 GRFal server task，但多个媒体 worker 启动/接管均返回 Selected model is at capacity，无法完成轮询与后处理。
