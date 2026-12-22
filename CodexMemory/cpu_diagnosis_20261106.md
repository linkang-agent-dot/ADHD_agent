# CPU 异常诊断（2026-11-06 14:14–14:19）

用户关注：定位持续 CPU 异常中可以停掉的无效工作。本次只读，未结束任何进程。

## 确认异常
- Git for Windows find.exe PID 3148、138948、132468：从 11-05 20:36–20:42 运行约 17.6–17.7h；cwd 都是 C:/Users/linkang/.claude/skills/x3-media；命令为 find / -path *x3-media/vendor/grfal-api/scripts/call_grfal.py、find / -path *vendor/grfal-api/scripts/call_grfal.py、find / -name call_grfal.py。父进程均已退出。
- 第一轮 CPU 合计 21.28%，第二轮合计 19.78%。第二轮句柄分别为 10,880,958 / 10,820,066 / 10,841,947，合计 32,542,971；3 秒采样无 IO 计数变化。优先结束对象，但本轮未终止。

## 可疑，需按用途区分
- Python 49780：12:00:56 启动，约 6.6–7.4% CPU；来自 Claude 38136 的 Bash 链，命令含空 python heredoc 和标题底板处理。2.3h 累计 write_bytes=4,521,113,652；3秒再写约1.6MB。WindowsTerminal 同时约6–7%，可能被输出拖高，未核实具体输出内容，不能断言是报错。
- Python 99804：昨夜23:38启动，父进程退出，约5.4% CPU，累计读取约1.74TB（进程 IO，包括管道和缓存，不等于物理磁盘读取）。观察到子进程 git show 0aec46ef2d0d6afaf8f601b0eec282cfecbd36c8:gdconfig/tsv/i18n/Text__Text.tsv。仍有读取活动，脚本目的未确认，不应只凭孤儿状态判空转。

## 有明确用途
- Unity 74472：约6.6–11%，打开主工程；是否应空闲需另查Editor状态。
- Python 133040：约6–6.5%，export_slot_local.py --worker，本地导表有IO进展，保留。
- Defender：截图约15.8%，本轮未取得其可归因CPU证据，不能断言由find引起。

## 接手规则
先按 PID+CreationDate+CommandLine 复核再停，避免PID复用。优先只停上述3个孤立find，不杀Claude/终端/Unity/全部Python。无需枚举全系统文件句柄：psutil.open_files 会因全局句柄过大抛 RuntimeError；num_handles/cpu/io 足以定位本案。

## 用户授权结束后的新鲜验证
已核PID、启动时间和命令行后结束3148/138948/132468；验证={"stopped_pids_still_alive": [138948, 132468], "machine_cpu_percent": 96.4, "top": [{"pid": 78896, "name": "MsMpEng.exe", "cpu_percent": 8.8}, {"pid": 49780, "name": "python.exe", "cpu_percent": 6.7}, {"pid": 18204, "name": "WindowsTerminal.exe", "cpu_percent": 5.5}, {"pid": 8488, "name": "WmiPrvSE.exe", "cpu_percent": 5.1}, {"pid": 138316, "name": "python.exe", "cpu_percent": 4.9}, {"pid": 95540, "name": "dwm.exe", "cpu_percent": 4.8}, {"pid": 99804, "name": "python.exe", "cpu_percent": 4.4}, {"pid": 111308, "name": "Taskmgr.exe", "cpu_percent": 3.8}]}

## 细查最终结果（用户授权直接结束后）
- 三只find已退出；句柄总量后续测得约79.9万，先前3254万异常句柄已被释放。
- Python49780：py-spy dump实测MainThread active+GIL，调用链为_py_repl交互控制台→InteractiveInterpreter.showtraceback→traceback.format_exception；结合持续输出4.5GB和2小时耗时，确认报错循环，已核启动时间和命令行后结束。
- Python99804：py-spy定位raw(t="i18n/Text__Text",ref="0aec46ef2d0d6afaf8f601b0eec282cfecbd36c8")。原始执行来自Codex session 01a1ab09-ab49-7a83-b94c-9478348b59e8，2026-11-05T15:38:17.208Z。脚本在遍历每行每个key时求tuple(x.get(l, '') for l in raw('i18n/Text__Text')[0][3:19])，raw会重载和解析整表，而不是缓存表头；old和new两轮均如此。属于陈旧审查的重复全表读取，已核身份后结束；只读Git子进程本次捕获时无须额外终止。
- 5个目标PID 3148/138948/132468/49780/99804最终全部不存在。
- Windows原生kernel32.GetSystemTimes连续4秒复测：结束49780后34.7%，再结束99804后15.1%。先前psutil.cpu_percent给出的96.4/100与原生交叉核对不一致，应废弃，不能宣称仍满载；不推断具体库根因。
- 一版逐进程psutil采样未把枚举开销计入分母，产生150.7%等不合法值，已弃用；按Get-Process累计CPU差/完整实际采样时长/逻辑核数的结果有效。
- 保留Unity、Claude、Codex、终端、导表和安全软件；未删文件，未改项目业务代码。

## 防复发要点
- 找call_grfal.py用已知固定真源或窄根文件名查找，禁止从/全盘find并遗留后台。
- 一次性脚本使用明确的非交互入口、显式超时和子进程清理；空heredoc后应快速退出，出现连续traceback应终止，不把它当媒体处理。
- 批量表审查把git show结果/解析表/表头缓存到循环外，严禁在每个key的表达式里重新解析完整Text表。
- CPU总量以Windows原生GetSystemTimes交叉核对；高句柄环境禁psutil.open_files全局枚举。
