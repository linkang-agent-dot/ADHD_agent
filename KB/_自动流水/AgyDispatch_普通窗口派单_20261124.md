# AgyDispatch 普通窗口派单 · 11-24交付

目标：leader把任务直接派入用户自己打开、用户看得见的原版agy TUI，不替换其启动方式。

## 结论与入口

已实现并实测普通控制台与Windows Terminal。入口：`C:\ADHD_agent\AgyDispatch\README.md`“派进普通窗口”。

- 列表：`python -X utf8 C:\ADHD_agent\AgyDispatch\send_plain.py list`
- 派单：`python -X utf8 C:\ADHD_agent\AgyDispatch\send_plain.py PID Markdown绝对路径`
- 回报：`reports/plain-PID.md`；`watch.py plain-PID`兼容。
- 新开可见宿主：`launch_visible.py --terminal wt|classic --cwd 工作目录`，交互桌面验证不通过就报错。

## 现行机制与决策

1. 不改agy安装、不改普通agy启动方式、不改CodexDispatch实现。新增send_plain.py、plain_console.py、launch_visible.py及两份测试；README补用法。
2. 普通进程过滤ACP/批处理。presence锁PID所有者与history/transcript交叉关联；不按创建时间猜会话。113620只列出：11:04:01启动，PowerShell，尚无可核会话，明确unknown。
3. AttachConsole+WriteConsoleInputW定向缓冲写入一行“读 路径 并按要求执行（leader 派单）”+回车，不使用全局按键/焦点API。中文按屏幕单元读取，不用字符流切行。
4. FIFO等待忙态和草稿；轮次状态追踪GENERIC RUNNING的异步task及finished通知，收到后续模型最终答复才回报/投下一单。原生进度回复不是完成。
5. 首次写前processing持久化；异常只继续观察，不盲重放。源文件排队中改动、PID复用、未知输入布局都阻塞。原生输入没有跨进程编辑锁，最终两次检查降低同时输入竞争，不能宣称绝对原子锁定用户输入。
6. MainWindowHandle=0不证明窗口不可见；真正后台Session0/非交互桌面不能靠Start-Process变成用户可见。旧ACP“用户可见”验收结论撤回，旧证据保留。新辅助显式WinSta0/Default+CREATE_NEW_CONSOLE/SW_SHOW或WT宿主；优先仍派进用户自己打开的窗口。

## 验证

7项回归PASS；6项真实检查PASS：草稿保留并排队、草稿清空后完成、忙时不注入、FIFO等最终BUSY_DONE才执行下一单、Windows Terminal返回WINDOWS_TERMINAL_PONG、watch收到完成。

当前验收：`C:\ADHD_agent\AgyDispatch\evidence\plain_acceptance.json`（源码SHA、测试与清理核实）。真实记录：`evidence/plain-live-20261124-113018/result.json`、watch.txt、console快照、inbox/processing/delivered及transcript。

两个自测普通窗口162692/23676已按创建时间核身份后仅清理各自进程树，退出已回读；用户113620仍存活、没有测试注入、未建测试队列。没有向用户原有其他窗口发测试内容。

## 交接与边界

可直接对113620派真实业务Markdown；本轮只list，不代leader派新业务。未知TUI/权限菜单要用户在原窗口处理。文件只做本机改动，未commit/push；不占Unity，不改X3/P2。

历史失败plain-live-112656保留并标明失败：它暴露异步进度误判，已由113018新验收替代，不能混用。
