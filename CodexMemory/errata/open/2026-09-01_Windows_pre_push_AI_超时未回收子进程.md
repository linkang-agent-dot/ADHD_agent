# Windows pre-push AI 超时未回收子进程

- 日期：2026-09-01
- 现象：x3-project pre-push 配置 ai_timeout_seconds=180，但 Claude CLI 超时后遗留 bash/claude 子进程持有管道，git push 等待约二十分钟仍无返回。
- 根因：subprocess.run(timeout) 在 Windows 只结束直接进程，Claude 派生的 shell 进程继续占用 stdout/stderr 管道，TimeoutExpired 无法及时完成回收。
- 处理：用进程树核实为本次 hook 专属残留后，仅终止对应 Claude/bash 子进程；让 ai_code_compat_review.py 按既有 fail-open 逻辑输出超时并继续 push，随后用 ls-remote SHA 手工验真。
- 状态：已修正

- 再犯 2026-11-10：subprocess传select=eq(n,0)未加filter内部引号，被当成过滤器分隔符

- 再犯 2026-11-23：C:/ADHD_agent 14万余历史blob无pack，git lfs ls-files --long超过120秒导致subprocess.TimeoutExpired，尚未得到LFS清单。
