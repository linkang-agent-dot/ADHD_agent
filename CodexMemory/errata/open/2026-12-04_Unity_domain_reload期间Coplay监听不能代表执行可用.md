# Unity domain reload期间Coplay监听不能代表执行可用

- 日期：2026-12-04
- 现象：CollectCard R2 看到6401握手及pong，execute_code 提前断开，21891同时超时或消失
- 根因：Editor.log证实Unity Bee在脚本导入后同步编译并域重载，端口早于主线程就绪被探到；Coplay原生ping还要求纯文本帧
- 处理：等Reload收敛后用同一连接验证主线程代码、工程路径、编译标志；写操作不在连接错误后自动重发
- 状态：已修正

- 再犯 2026-12-10：Tundra 编译日志成功后，独立 6401 execute_code 状态探针超时并报桥提前断开
