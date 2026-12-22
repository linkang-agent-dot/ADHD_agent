# PowerShell 串流 git show 接 rg 提前结束会断管道

- 日期：2026-12-07
- 现象：合后回读 72MB Text TSV 管道在 rg -m 1 命中后显示管道正在被关闭，已打印目标行但产生 ResourceUnavailable
- 根因：下游首命中退出，PowerShell 上游原生 git 仍在写大 blob
- 处理：逐字节脏行复核改用 Python subprocess 完整读取 Git blob 再按前缀匹配，交付证据另用 21 文件 blob equality
- 状态：已修正
