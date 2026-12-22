# 资源监控 C051 · 2026-12-22 08:03

## 一、Unity（本次自查 07:56:12–07:56:17，x3_unity_lease.py status，RESULT code=2）
- **在用**：本人查看-C042，从 12-21 19:02 起已占 **12h53m**；isPlaying=True、isCompiling=False；桥接 21891 正常（58ms）；主仓 local/df-20261221 @c9c843af6e6e，git status 140 条，基线 128，**+12**（和 C046–C050 一样，没有变化）。
- **排队工具**：unity 队列空，没人登记等待（queue_updated 12-21 19:03）。
- **管线等待与排位**：
  1. T0032 圣夜纪念册页签 ICON「DK 载入」，due **12-23（明天）**，从 12-21 21:12 等到现在。排第 1：这是唯一在等的任务，开放日最近，活也小（DK 落库加截图核对），不会大量写盘，C 盘红灯时也能排。Unity 释放后它得自己 claim，位子不会自动轮到它。
- **该还没还**：本人查看-C042 已经连续第 6 次提醒（C046 起）。登记的是本人，facts.windows 里对不上窗口名。
- **挂死回收**：第一步就没通过：已超过 6h，但 isPlaying=True，算还在用，**不收回**。
- 环境正常（code 不是 3）。

## 二、磁盘（status 07:56 / scan 约 07:58 / 08:03 复测）
| 盘 | 余量 | 灯 |
|---|---:|---|
| C | 1.8G（08:03 复测 1.75G） | **红** |
| D | 6.2G | 黄 |
| E | 10.5G | 黄 |

- **C 盘从 05:56 的 4.0G 掉到 1.75G**，这次查到的来源：
  - 06:19 Codex 桌面版自动更新，往 `C:\Program Files\WindowsApps\OpenAI.Codex_26.1215.5372.0` 写入约 1.8G（Program Files 2.5h 内新写 1.81G）。当前注册的版本仍是 26.1106.6628.0，新旧两份都在盘上，新版应该是等重启后才切换。
  - Claude Code 07:07 自更新，`claude-code\bin` 下堆了 3 个 `claude.exe.old.*`，合计约 0.9G（12-15、12-17、12-22 各一个）。
  - 其余是 .claude 会话日志（0.36G）等零散写入。
- **本次动作**：wt_eligible、wt_backup_candidates、wt_archive_eligible 三类候选都是空的，没执行 wt-remove、wt-backup、wt-archive-remove。过程稿 `D:\KB_录屏过程稿\_D盘直写`（0.55G）move_ok=false，原因是含 11 个目录链接。**本次腾出 0G**，没有动作被工具拒绝。07:30 的自动三盘清理也腾了 0G（报告「安全候选不足，仍低于启动线 C/D/E」）。
- **scan**：C 可删 0.05G、需确认 2.64G（KB 拆帧 T0024 rec_raw 等，可以搬到 D，需本人定）；D 需确认 0.50G；E 需确认 0.05G。
- **主仓 .git**：零散对象 15.5G、819 个包，alert=true。ClaudeRepoMaint 03:30 因为「10 分钟内有 fetch」跳过（第 3 次）。另外 C 盘低于 18.5G 时打包步骤本来就不会跑。
- **内存提交**：57.8/70.9G；pagefile（E）分配 40.1G，峰值 9.9G。不建议缩 pagefile。
- Unity 占用中，主仓和当前工程相关的目录一律没碰。

## 三、需要本人处理
1. **C 盘只剩 1.75G（红灯第 4 次，比上次又少了 2.25G）**：建议 ①重启一次 Codex 桌面版，让新版生效，Windows 一般会回收旧版 26.1106 的包（约 1.8G）；②删掉 `C:\Users\linkang\AppData\Roaming\npm\node_modules\@anthropic-ai\claude-code\bin\claude.exe.old.*` 这 3 个旧文件（约 0.9G）；③把 scan 需确认里的 KB 拆帧 2.64G 搬到 D。以上都不在本岗允许的命令范围内，本岗没动。
2. **Unity 本人查看-C042 已占 12h53m 还在 Play**（第 6 次提醒）：T0032 DK 载入明天到期，看完请退出 Play 并 `x3_unity_lease.py release --who 本人查看-C042`。
3. 主仓 .git 夜间整理连续跳过（已知，记第 3 次，不单独问）。
