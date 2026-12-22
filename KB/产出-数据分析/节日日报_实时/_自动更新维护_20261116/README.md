# 黑五日报自动更新维护（2026-11-16）

目标：打开固定 latest 页面即可看到最新可用的黑五收入数据；自动更新失败时保留上一版完整报告。

现役入口：`C:\ADHD_agent\skills\x3-festival-monitor\run_blackfriday_daily.ps1`。

| 任务 | 频率 | 参数 | 内容 |
|---|---|---|---|
| ClaudeX3BlackFridayMonitor | 每小时 :30 | -Realtime | UTC 当天实时累计 |
| ClaudeX3FestivalMonitor | 每天 09:00 | 无 | UTC 昨天整日 |

两任务均用 pwsh，保留原触发时间、IgnoreNew 与账户。入口从当前进程/用户级环境加载 DATAIN_API_KEY（不写入脚本、不打印），先 fetch dev_festival，再运行日报；失败最多重试一次，最终退出码回传任务计划程序。UTF-8 日志分别为用户目录 `_x3_blackfriday_hourly_log.txt` / `_x3_blackfriday_daily_log.txt`。

原故障：11-16 09:30 小时任务 exit 1，日志有 Python subprocess reader MemoryError；09:00 整日任务成功。当前 Codex 进程另有未继承用户级密钥问题，用户级密钥本身存在。没有据此宣称已消除机器内存压力，重试用于单次失败恢复。

报表仍用既有 93 服 / 160 礼包 / UTC 日切 / 万圣开场同期口径。生成源码由 `_reskin_patch_黑五_20261113.py` 维护，重新运行补丁生成，禁止单改生成文件。本轮补丁修正遗留的万圣 D0 文案，并把日期版与 latest 写入改为临时文件写完后 os.replace，避免失败清空旧报告。DEMO_PUBLISH 仍为 False。

备份：两任务原 XML、原入口脚本、生成脚本和补丁、小时任务失败日志均在本目录。恢复可用原 XML 和 `.before` 文件，未经确认不删除。

验收：11-16 10:01 实际启动小时计划任务，10:07:31 日志结束 exit=0，任务 LastTaskResult=0，下一次10:30:30；D3/latest 均正常生成。`check_report.py <latest绝对路径>` 复核 D0–D3 日汇总/模块合计、D0 文案、页面 JS（0错误）与截图，结果写 validation.json / report.png。PowerShell解析0错误；新任务XML与运行结果见 after.xml / task_result.json。整日模式参数保持--yesterday，本轮未额外跑整日取数。

内容更新同时进入生成补丁：基线说明改为“基线窗口日均值”（本期实际11-07~12六天），万圣开场改“实际开场”，集卡册/黑金至尊改为按实际成交计入。最后三项纯文案由 refresh_report_copy.py 同步到刚生成的D3/latest，不重查数仓、不改内嵌数据；以后小时更新自动沿用新生成模板。

历史注意：D1 的独立归档文件在本次前已是 0 字节；当前 latest 内含完整 D0–D3 数据，自动入口修复不冒称已经回填历史归档。

## 11-18 整体节日同比加「流水」
- 用户：「这个对比监控缺了个流水」。补丁末尾加 6 条 rep：FC_METRICS 加「节日流水」（festRev，节日收入 $）和「服段总流水」（totalRev），分日 / 累计都有；口径行加一句「绝对值、各期服段数不同、不能直接横比」；标题「大盘四指标」→「大盘指标」；Y 轴 ≥$10k 显示 $Nk。数据用页面已有字段，没加新查询。
- ☠ check_report.py 把标题写死成 "X3黑五日报 D3"，D4 以后照原样跑一定失败，而且会覆盖本目录 report.png / validation.json。11-18 用的是 scratchpad 里的副本（只把标题断言改成前缀匹配），原文件没改，等 leader 定。
- 已知显示问题（没改）：当天 Dk 是部分数据、往期是整天，分日图最后一个点看起来像断崖。
- 11-18 leader 补：这张图的 Y 轴改成取整刻度（步长 1/2/2.5/5×10^n，格数 3~6 跟步长走，上限 ≥$10k 时刻度一律用 k），原来是 maxV×1.12 固定 4 格，会出 $6,289 这种值。同样在补丁里改。
