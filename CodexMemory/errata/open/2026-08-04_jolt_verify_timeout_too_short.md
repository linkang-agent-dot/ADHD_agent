# jolt_verify 被过短命令超时中止

- 日期：2026-08-04
- 场景：X3 101831 推送 dev 后触发 Jenkins 导表验证。
- 现象：首次执行 `jolt_verify.py dev` 时把 shell timeout 设为 1000ms，进程在约 7 秒后被宿主以 exit 124 中止，没有拿到构建结果。
- 根因：误把“希望尽快 yield”当成命令总超时；`jolt_verify` 本身需要等待远端构建，不能用短总超时。
- 绕行：改用足够长的命令超时重新执行，并持续向用户报进度。
- 后续规则：远程构建/轮询脚本总超时至少 5 分钟；需要早返回时使用异步 cell + wait，而不是缩短命令 timeout。

- 再犯（由 2026-08-10_jolt_verify_shell_timeout_too_short.md 合并，2026-08-11）

- 再犯 2026-08-15：外层 shell 1000ms 超时，误以为进程可能未提交

- 再犯 2026-08-19：ExportTable.py以1秒超时启动，被工具在5秒硬杀

- 再犯 2026-08-25：Jolt登录172.20.110.33:8901超时，脚本仅显示lastBuild #3027 SUCCESS，未取得本次新队列项

- 再犯 2026-08-25：jolt_verify.py dev 在 /api/login 连接 172.20.110.33:8901 超时，随后仅读到旧 lastBuild #3027 SUCCESS

- 再犯 2026-08-26：按常规调用--help时脚本直接把它作为branch参数进入Jolt流程

- 再犯 2026-08-31：jolt_verify.py qa 登录172.20.110.33:8901超时，exit 1，仅看到lastBuild #3167 building=True。

- 再犯 2026-10-29：jolt_verify.py dev_festival_11 返回任务不存在 excel，未触发新构建
