# jolt_verify 首次调用超时配置过短

- 日期：2026-08-10
- 任务：验证提亚马特皮肤 MechaSkin 配置导出
- 现象：首次调用 `jolt_verify.py dev_festival` 时给 shell 的 `timeout_ms` 过短，进程在进入轮询前被终止并报 exit 124。
- 根因：把工具前台让出时间误当成命令总运行上限；Jenkins 触发与轮询本来需要数分钟。
- 处理：改用长命令超时配合 `functions.exec` 提前 yield，再用 wait 分段获取输出，避免杀掉验证进程。
- 状态：open

- 再犯 2026-08-24：dev_festival推送后运行jolt_verify，172.20.110.33:8901登录接口60秒超时，未拿到新队列项；只能查到上一轮#2992 SUCCESS。

- 再犯 2026-08-26：配置已推dev_festival后，jolt_verify登录172.20.110.33:8901超时，未拿到新队列项；只能看到旧lastBuild 3038 SUCCESS

- 再犯 2026-08-26：触发 dev_festival 导表时 Jolt 登录 172.20.110.33:8901 超时，脚本仅返回旧 lastBuild #3068 SUCCESS

- 再犯 2026-08-28：dev_festival推送后jolt_verify无法连接172.20.110.33:8901，60秒超时，未拿到新队列项。
