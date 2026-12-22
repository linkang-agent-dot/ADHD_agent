from pathlib import Path
import json,sys
from datetime import datetime
sys.path.insert(0,r'C:\ADHD_agent\AgyDispatch')
from common import ROOT,atomic_json
from plain_console import process_birth
out=ROOT/'evidence'/'plain-live-20261124-113018'
checks={str(pid):process_birth(pid) is None for pid in [162692,23676]};assert all(checks.values()),'owned test process not closed'
assert process_birth(113620)==134399630414737812,'User process identity changed; do not claim unchanged'
a=ROOT/'evidence'/'plain_acceptance.json';j=json.loads(a.read_text(encoding='utf-8'));j['cleanup_verified']=checks;j['protected_user_process_still_alive']=True;atomic_json(a,j)
kb=Path(r'C:\ADHD_agent\KB\_自动流水');assert kb.is_dir()
report=kb/'AgyDispatch_普通窗口派单_20261124.md'
report.write_text('''# AgyDispatch 普通窗口派单 · 11-24交付

目标：leader把任务直接派入用户自己打开、用户看得见的原版agy TUI，不替换其启动方式。

## 结论与入口

已实现并实测普通控制台与Windows Terminal。入口：`C:\\ADHD_agent\\AgyDispatch\\README.md`“派进普通窗口”。

- 列表：`python -X utf8 C:\\ADHD_agent\\AgyDispatch\\send_plain.py list`
- 派单：`python -X utf8 C:\\ADHD_agent\\AgyDispatch\\send_plain.py PID Markdown绝对路径`
- 回报：`reports/plain-PID.md`；`watch.py plain-PID`兼容。
- 新开可见宿主：`launch_visible.py --terminal wt|classic --cwd 工作目录`，交互桌面验证不通过就报错。

## 现行机制与决策

1. 不改agy安装、不改普通agy启动方式、不改CodexDispatch实现。新增send_plain.py、plain_console.py、launch_visible.py及两份测试；README补用法。
2. 普通进程过滤ACP/批处理。presence锁PID所有者与history/transcript交叉关联；不按创建时间猜会话。113620只列出：11:04:01启动，PowerShell，尚无可核会话，明确unknown。
3. AttachConsole+WriteConsoleInputW定向缓冲写入一行“读 路径 并按要求执行（leader 派单）”+回车，不使用全局按键/焦点API。中文按屏幕单元读取，不用字符流切行。
4eux. FIFO等待忙态和草稿；轮次状态追踪GENERIC RUNNING的异步task及finished通知，收到后续模型最终答复才回报/投下一单。原生进度回复不是完成。
5. 首次写前processing持久化；异常只继续观察，不盲重放。源文件排队中改动、PID复用、未知输入布局都阻塞。原生输入没有跨进程编辑锁，最终两次检查降低同时输入竞争，不能宣称绝对原子锁定用户输入。
6. MainWindowHandle=0不证明窗口不可见；真正后台Session0/非交互桌面不能靠Start-Process变成用户可见。旧ACP“用户可见”验收结论撤回，旧证据保留。新辅助显式WinSta0/Default+CREATE_NEW_CONSOLE/SW_SHOW或WT宿主；优先仍派进用户自己打开的窗口。

## 验证

7项回归PASS；6项真实检查PASS：草稿保留并排队、草稿清空后完成、忙时不注入、FIFO等最终BUSY_DONE才执行下一单、Windows Terminal返回WINDOWS_TERMINAL_PONG、watch收到完成。

当前验收：`C:\\ADHD_agent\\AgyDispatch\\evidence\\plain_acceptance.json`（源码SHA、测试与清理核实）。真实记录：`evidence/plain-live-20261124-113018/result.json`、watch.txt、console快照、inbox/processing/delivered及transcript。

两个自测普通窗口162692/23676已按创建时间核身份后仅清理各自进程树，退出已回读；用户113620仍存活、没有测试注入、未建测试队列。没有向用户原有其他窗口发测试内容。

## 交接与边界

可直接对113620派真实业务Markdown；本轮只list，不代leader派新业务。未知TUI/权限菜单要用户在原窗口处理。文件只做本机改动，未commit/push；不占Unity，不改X3/P2。

历史失败plain-live-112656保留并标明失败：它暴露异步进度误判，已由113018新验收替代，不能混用。
'''.replace('4eux.','4.'),encoding='utf-8')
mem=Path(r'C:\ADHD_agent\CodexMemory\MEMORY.md');text=mem.read_text(encoding='utf-8-sig');lines=text.splitlines()
for i,line in enumerate(lines):
 if line.startswith('- [AgyDispatch终端派单窗口11-24]'):
  lines[i]='- [AgyDispatch普通窗口派单11-24](../AgyDispatch/README.md)：send_plain.py list / PID md直接派入原版agy；AttachConsole+WriteConsoleInputW单行+回车，无全局按键/焦点。PID创建时间+presence锁所有者+history/transcript关联，未知明确标注；中文读Console cells。草稿/忙态留FIFO，异步RUNNING不能凭中途文字判完成，等task finished与后续模型最终回复；processing只观察不重放。7回归+6 live检查PASS，含真实WT与watch；evidence/plain_acceptance.json。113620只list零注入，自测162692/23676已清理。旧ACP仍可用但原“用户可见”结论已被用户否定，README撤回；launch_visible明确交互桌面门禁与显式宿主，不在Session0假装可见。未改agy安装/CodexDispatch实现/X3，未提交。交接KB/_自动流水/AgyDispatch_普通窗口派单_20261124.md。'
 elif line.startswith('- [AI45301最新21:45'):
  lines[i]='- [AI45301退款当前唯一状态入口](../KB/_自动流水/客服单/双倍券数量争议_2803199_20261123/README.md)：11-24最新已提交四条adddebt GM14835（不含querydebt）与返1999金砖+1券邮件4951734，最后回读均待平台审批，未核实实扣/发送；14832/14833已撤回，勿再审批/重提。邮件审批名单姚元超/蒋华亮/邹翰翎/龚亮；前3中的姚/邹/龚可同时批GM。禁止重发非幂等GM/邮件、不走v3 MR/热更。后续必须先读README及执行回执_按v2最终授权/execution_state.json、回读原op/mail，不能依赖此索引旧快照。'
mem.write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(str(report));print('cleanup verified, protected user process alive; memory pointers updated')
