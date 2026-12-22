[LEADER_DISPATCH] 项目=本机工具 · 单子=AgyDispatch 支持「派进用户看得见的普通 agy 窗口」· leader=Claude linkang-66
用户 11-24 原话：「agy 你为啥不派我能看到的窗口里面呢」「这个应该要修」「就得派普通版本，不然我看不到」

## 现状/问题
- `C:\ADHD_agent\AgyDispatch\`（agy_chat.py ACP 版，01a20765-17a8 做的）能用，但 leader 用 Start-Process 拉起的窗口用户桌面上看不见（无 MainWindow，疑似后台会话无桌面）；用户要的是**他自己双击打开的普通 `agy` 交互窗口**（原版 TUI）也能被派单。
- 不改 agy 安装、不改普通 agy 的启动方式。

## 要做
1. `send_plain.py list`：列出本机普通交互 agy（`agy.exe` 且命令行不含 `acp`/`-p`）：PID、启动时间、所属控制台/终端窗口标题、对应 conversationId（用 `~/.gemini/antigravity-cli/history.jsonl` + `brain/<id>/.system_generated/logs/transcript.jsonl` 关联，关联不上写未知）、当前是否空闲（transcript 最后一步状态推断）。
2. `send_plain.py <PID> <md路径>`：往该 agy 的控制台输入缓冲注入**一行**文字 `读 <md路径> 并按要求执行（leader 派单）` + 回车（AttachConsole + WriteConsoleInputW，不抢键盘焦点、不模拟全局按键；Windows Terminal 下也要实测可行，不行给替代方案并说明）。忙时排队，空闲再注入；用户正在输入（输入行非空）时不注入。
3. 回报：轮询该会话 transcript，一轮结束追加 `AgyDispatch\reports\plain-<PID>.md`（与现有格式一致），`watch.py` 能盯。
4. 实测：用户当前 11:04 开的普通 agy 窗口是 PID 113620（**它在用户眼前，别发测试垃圾**）；自测请自己开一个普通 agy 窗口验证注入、排队、回报，再对 113620 只做 list 不做注入。
5. README 补「派进普通窗口」一节；修掉 leader Start-Process 起的对话版窗口看不见的问题（至少写清原因与正确启动方式）。

## 禁止
不改 agy 安装、不动 CodexDispatch 现有文件；不往用户在用的窗口发测试内容。
回报：`python C:\ADHD_agent\CodexDispatch\dispatch.py report --session <你的UUID> --status done|blocked --msg "<摘要+路径>"`
