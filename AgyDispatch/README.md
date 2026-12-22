# Gemini 可派单对话窗口（AgyDispatch）

双击 `agy_chat.cmd`，即可在终端与现有 agy 多轮对话；leader 用 `send.py` 把 Markdown 派入同一个会话。无需修改 agy 安装、CodexDispatch 或游戏仓库。

## 启动和恢复

```powershell
# 固定窗口名字，并指定 agy 的工作目录
python -X utf8 -u C:\ADHD_agent\AgyDispatch\agy_chat.py --session gemini-a --cwd C:\ADHD_agent\AgyDispatch\evidence\probe_workspace

# 也可以双击 agy_chat.cmd：自动生成名字；启动横幅显示名字和会话ID
C:\ADHD_agent\AgyDispatch\agy_chat.cmd --session gemini-a

# 退出后恢复同一对话、目录及上下文；不带名字则恢复最近保存的窗口
python -X utf8 -u C:\ADHD_agent\AgyDispatch\agy_chat.py --resume gemini-a
python -X utf8 -u C:\ADHD_agent\AgyDispatch\agy_chat.py --resume
```

同名窗口互斥，不能同时启动两份。新窗口用新名字；已有名字须显式 `--resume`，不会覆盖原会话。会话元数据在 `sessions\<名字>.json`，其中 `session_id` 是 agy 的原生对话ID。

默认工作目录为启动命令的当前目录；恢复时默认沿用保存的目录。双击启动通常以本工具目录为工作目录。需要别的目录时显式 `--cwd`。

## 派单、查询和回报

```powershell
python C:\ADHD_agent\AgyDispatch\send.py list
python C:\ADHD_agent\AgyDispatch\send.py gemini-a C:\path\task.md
python -X utf8 -u C:\ADHD_agent\AgyDispatch\watch.py gemini-a --interval 5
```

- 输入文字后按回车，进入用户消息队列；接收中的回复与工具摘要实时打印。
- 派单文件原子写入 `inbox\<名字>\*.md`。窗口空闲时打印 `📥 leader 派单: <文件名>`，将正文作为同一 agy 会话的新一轮。
- 已在执行的一轮不被派单打断。下一轮开始前，已输入的用户消息优先；有 prompt_toolkit 时，正在输入、尚未回车的文字也会让派单等待。
- 运行中的派单保留在 `processing`；正常结束才移到 `delivered`。取消或异常任务保留在 `failed`，不自动重试，防止工具操作重复执行。
- 窗口未启动也能派单，文件保持待处理；下次以该名称新建或恢复后接收。
- 每轮结束向 `reports\<名字>.md` 追加时间、状态和回复末段摘要；完整用户消息、回复和工具摘要在 `logs\<名字>.jsonl`。

回报行与 CodexDispatch 兼容：`- YYYY-MM-DD HH:MM [完成|阻塞|已提交] 内容`。原 `codex_reports_watch.py` 硬编码 Codex 报告目录，所以提供独立 `watch.py`，没有改原工具。watch 只打印启动后新增的完成、阻塞等状态行。

这里的 `[完成]` 表示本轮 ACP 正常结束、消息已处理；业务任务是否完成仍看回复正文，不由窗口程序代判。

## 权限和退出

默认自动允许工具权限，对应现有 agy 的 `--dangerously-skip-permissions`。按本次需求保留此默认值；可用以下方式关闭：

```powershell
python C:\ADHD_agent\AgyDispatch\agy_chat.py --session gemini-review --no-dangerously-skip-permissions
```

收到权限请求时，终端列出实际选项：`/allow` 允许一次、`/deny` 拒绝，或 `/permission 2` 按序号选择。权限消息单独处理，用户对话不会被误当作批准。

- `/quit` 或 `/exit`：退出窗口程序，结束其拥有的整棵 agy 进程树。
- `/cancel`：请求取消当前一轮；等待 agy 返回后继续对话。需要立即停进程时用 `/quit`。
- `/status`：查看当前状态与两类队列长度。
- `/help`：显示上述命令。终端 EOF 也会退出。
- 关闭控制台或强制结束 Python 时，Windows Job Object 的 `KILL_ON_JOB_CLOSE` 负责清理 agy 及后代，不依赖正常 Python 收尾；不会结束其它窗口的 agy。

每2秒合计本 Job 内各进程的私有内存（包括 agy 工具进程与 conhost），超过 **8 GiB** 在窗口告警并写 `[阻塞]` 回报；告警本身不会擅自杀掉正在做的任务。`--memory-warning-gb` 可调阈值。`--turn-timeout 600` 可选单轮超时，超时会退出并清理整棵树；默认0表示不限制。

## 协议选型与接管要点

采用 **ACP v1 stdio JSON-RPC**。本机真实 `initialize` 返回 Antigravity ACP Server 1.5.15，支持 `loadSession`；已观察：

1. `initialize` → `session/new` 获得原生 `sessionId`。
2. `session/prompt` 期间收到 `session/update` 的 `agent_message_chunk`、`tool_call`、`tool_call_update`。
3. `session/request_permission` 带 `options`，真实允许一次为 `kind=allow_once`，回复 `result.outcome={outcome:selected,optionId:allow}`。
4. `session/prompt` 返回 `stopReason=end_turn` 后才开始下一轮。
5. 重启 ACP 后通过 `session/load` 恢复原ID，历史上下文仍在。

选 ACP 的原因：同一进程、同一会话可持续对话，工具状态和权限都是结构化消息，续会话有明确协议。实际探针已成功，所以没有改用 stream-json，也没有加入未经验证的自动降级。

原始实报文在 `evidence\acp_probe.jsonl`；`evidence\probe_session.json` 保存 new 会话结果。日常默认只存对话与工具摘要，`--trace-protocol` 才额外保存原始协议报文。不会打印思考流，也不提供客户端文件/终端RPC；命令由 agy 自己执行。

ACP外壳只控制自己启动的 agy 子进程。派入用户原版TUI窗口请用下节 `send_plain.py`，无需换启动方式。两条通道均不使用 remote-control；实际模型请求仍由本机现有 agy 及其登录账号完成。

## 派进普通窗口（用户自己打开的原版 agy）

```powershell
# 只读列出普通交互agy：PID、启动时间、控制台标题、原生会话与状态
python -X utf8 C:\ADHD_agent\AgyDispatch\send_plain.py list

# 对明确的PID派单；忙或用户正在输入时留在本地FIFO，不打断
python -X utf8 C:\ADHD_agent\AgyDispatch\send_plain.py <PID> C:\path\task.md
python -X utf8 -u C:\ADHD_agent\AgyDispatch\watch.py plain-<PID> --interval 2
```

普通 `agy.exe` 自动排除 `acp`、`-p`/`--prompt`/`--print`批处理模式。控制台标题通过 `AttachConsole` 只读取得；PID+进程创建FILETIME绑定目标，PID复用不会误投。presence锁由Windows Restart Manager只读查持有者，再交叉核对 `history.jsonl` 与 `brain/<id>/.system_generated/logs/transcript.jsonl`。新开而未说过话的窗口可能没有会话记录，输出 `transcript_state=unknown`，不靠启动时间猜ID。

注入内容只有一行：`读 <Markdown绝对路径> 并按要求执行（leader 派单）`，末尾一个回车。源文件排队期间若被改动，任务阻塞，不偷偷执行新内容。`WriteConsoleInputW`直接写该控制台输入缓冲，不用SendKeys/SendInput、不改焦点、不移动光标，不清空或消费用户输入。原生TUI输入框、光标、边框和未消费键盘事件都要确认安全；未知布局、弹窗、草稿、忙状态一律等。最后会短暂复查再一次写入；原生TUI没有跨进程编辑锁，无法保证与恰好同时发生的物理输入绝对互斥。

文字宽度按 `ReadConsoleOutputW` 的屏幕单元读取，避免中文双宽字符把后续输入框行错位。队列在 `inbox/plain-<PID>`，首次注入前原子移入`processing`；只在明确“零写入”时退回队列。超时、部分写入或进程退出都不盲重发。观察器重启只续读原processing，不再次注入。同一路径重复派送按最小step识别新轮次，避免把旧回复当新回报。

一轮原生 `PLANNER_RESPONSE/DONE`、无待执行tool_calls、无尚未结束的异步task时追加 `reports/plain-<PID>.md`，格式与原有watch兼容。GENERIC/RUNNING的task需等SYSTEM finished通知及后续模型回复，不能把“正在执行”进度当完成。`[完成]`表示该轮回复结束，业务是否完成看正文。首条history缺conversationId的版本，以PID持有的presence锁和transcript中的精确派单内容补关联。观察器也回报启动监视后的用户手动轮次；不会补报全部旧历史。普通窗口退出后监视器自行退出，未确认任务保留待核。原版agy的权限弹窗仍由原窗口用户处理，本工具不会替它批准权限或工作区信任。

### 为什么Start-Process后可能“看不见”

ACP外壳不是普通agy TUI。进程存在、ACP返回或`MainWindowHandle=0`都不能证明用户看得到窗口：Console宿主可能属于conhost/Windows Terminal；后台服务的Session0或非交互window station/desktop则根本不是用户桌面。原先“可见演示”的报告只证明程序跑通，用户反馈否定了实际可见性，不能继续拿它当用户侧验收。

**优先派入用户自己打开的普通agy PID**。需要新开时，在用户桌面终端直接运行普通`agy`，或双击原有快捷方式，不改安装和普通启动方式。本工具也提供显式启动辅助：

```powershell
python C:\ADHD_agent\AgyDispatch\launch_visible.py --terminal wt --cwd C:\Users\linkang
# 明确选择传统新控制台：CREATE_NEW_CONSOLE + SW_SHOW + WinSta0\Default
python C:\ADHD_agent\AgyDispatch\launch_visible.py --terminal classic --cwd C:\Users\linkang
# 如确实需要旧ACP外壳，可明确新开可见宿主
python C:\ADHD_agent\AgyDispatch\launch_visible.py --chat --session gemini-visible
```

启动辅助先验证当前是非Session0且WinSta0/Default；不符合就明确报错，要求从用户桌面启动，不制造“启动成功但不可见”的假完成。它不能把服务会话偷偷变成用户桌面。普通窗口模式保持现有`--dangerously-skip-permissions`行为，不改用户自己启动的窗口。

可复跑验收：`python -m unittest -v test_plain`；`test_plain_live.py`只接受登记为本轮创建的两处自测PID，硬拒绝113620等用户窗口，真实验证草稿保护、忙时FIFO、转录回报、watch与WT。证据落`evidence/plain-live-*`。未向用户113620注入测试内容。

Win32接口语义参考：[WriteConsoleInput](https://learn.microsoft.com/en-us/windows/console/writeconsoleinput)、[低层控制台输入](https://learn.microsoft.com/en-us/windows/console/low-level-console-input-functions)。跨主机SSH等传输不保证该输入API可用；本工具仅支持本机控制台，失败时保留队列并报错，不降级到全局按键。

## 验证与文件目录

```powershell
cd C:\ADHD_agent\AgyDispatch
python -m unittest -v test_local
python -X utf8 -u test_live.py
```

`test_local.py` 检查会话互斥、路径校验、离线派单保留、进程树清理（含强关父进程）。`test_live.py` 使用真实 agy 检查多轮用户输入、派单 pong/列目录、用户优先、活跃会话列表、告警路径、续会话保留口令、手动权限和退出清理；告警测试通过降低阈值触发，不分配8GB内存。每次实测的 `result.json`、终端原文、派单回执都保留在独立 `evidence\live-*` 目录。

**2026-11-24旧ACP验收**：本地6项测试全过；真实ACP测试 `evidence/live-20261124-102634-9d2a/result.json` 为pass；`gemini-demo-20261124`收到派单、watch打印回报。`evidence/visible-20261124-103116-9978/`只证明程序交互，用户已反馈其窗口不可见，**撤销“用户实际可见”验收结论**。新版普通窗口验收独立保存在`evidence/plain-live-*`，不篡改旧证据。

- **正式入口**：`agy_chat.cmd`、`agy_chat.py`、`send.py`、`watch.py`。
- **支撑实现**：`acp_client.py`、`process_guard.py`、`common.py`。
- **可复跑验证**：`probe_acp.py`、`test_local.py`、`test_live.py`、`test_support_process.py`、`test_visible_dispatch.py <已打开会话名>`；探针和实测会调用现有 agy 模型。
- **运行数据**：sessions / inbox / processing / delivered / failed / reports / logs / locks。
- **历史证据**：evidence 下探针、离线测试与每次 live 测试；保留，不自动清理。

已知限制：基础终端对话，不实现普通 agy 的全屏TUI；prompt_toolkit 缺失时退到标准输入，流式输出可能穿插到正在编辑的行。中断任务不会自动续跑，只恢复对话上下文；工具已做过什么须看日志后再决定是否重派。
