# 轮询命令总耗时超过 shell timeout

- 日期：2026-08-14
- 现象：Start-Sleep 45秒后调用 check-task，shell timeout设60000ms，实际总耗时64秒导致exit124。
- 根因：未给睡眠+Python启动+网络请求预留足够超时余量。
- 处理：45秒轮询命令的 shell timeout 至少设90000ms，或缩短睡眠并单独wait。
- 状态：已修正
