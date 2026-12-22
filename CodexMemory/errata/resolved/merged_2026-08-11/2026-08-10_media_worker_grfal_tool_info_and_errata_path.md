# media-worker 调用参数与 errata README 路径误判

- 日期：2026-08-10
- 任务：x3-media game_video 任务 `20260810-153312-1e5e`
- 现象：对 `call_grfal.py` 使用不存在的 `--tool-info` 参数；随后误读 `errata/open/README.md`，实际 README 位于 `errata/README.md`；首次从内网 IP 轮询视频任务时连接被远端重置。
- 根因：未先读取脚本 `--help`，并把 AGENTS 中“同目录 README”机械理解为 `open` 子目录；内网 IP 的瞬时连接不稳定。
- 处理：改用 `--list-tools`/脚本源码确认参数；从 `C:\ADHD_agent\CodexMemory\errata\README.md` 读取格式；保留已提交服务端 task_id，改用正式域名继续查询，避免重复生成。
- 状态：open

- 再犯 2026-08-12：rg同时搜索一个不存在的agents目录，命令exit1并产生大量噪音

- 再犯 2026-08-14：task.params.model=gpt，首次误用 --tool gpt，异步检查后返回工具不存在。
