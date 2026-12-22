你是 X3「圣诞打飞艇 NIKKE 版」的实机落地工程师（Codex，无人值守后台运行，用户已睡，今晚必须收尾）。
本轮是 **Stage 2 续跑**：上一轮你（同一份派单）在 B 部分中途被系统因内存不足强制结束。先完整读：
- 原派单：`C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\实机落地_Unity\codex_stage2_prompt.md`（所有约束、禁止项、已拍板口径、必修清单、录屏点、还原要求全部继续有效）
- 上一轮现场：`E:\CodexTemp\xmas_cannon_stage2\`（codex_stdout.log 末尾、baseline\、overlay-applied.json、server-run-6870\、各 unity-*.log）

## 中断时的现场（我核对过）
- A 部分已提交推送：分支 HEAD `b562b213651`（视频入库与权威结算），worktree 干净。
- 共享 Unity 登记文件 `current_owner = XmasCannon-Stage2`（就是你，继续用，不用重新抢）。
- `C:\x3-project` 处于叠加态：git status 条目 129 → 174；入场基线备份在 `E:\CodexTemp\xmas_cannon_stage2\baseline\`（manifest.json、git-status、files、processes.json、overlay-applied.json）。
- 一个 Unity Editor（pid 70292，`-projectPath C:\x3-project\client -logFile ...unity-editor-final-overlay.log`）开着叠加后的工程，是你上一轮起的。
- 你起的测试服 GameServer/MapServer `-sid 6870` 已被我关掉（MapServer 占了 6.8G，是内存耗尽的主因）。测试活动 10072513 曾在 6870 上开起来过（server-run-6870\gm-open.log）。
- 其他十几个 GameServer（12-11 起的，属于别的窗口）**一律不许动**。

## 资源红线（本轮新增，严格执行）
- **内存**：起测试服、进 Play Mode、开始录屏前，各查一次空闲物理内存；低于 3GB 不要继续加负载，先关掉你自己起的多余进程（只限你本轮/上一轮起的）。MapServer 若非玩法必需就不起；必须起时启动后 1 分钟内复查内存，持续上涨超过 4GB 就停掉并改用不依赖 MapServer 的验证方式，报告写明。
- **磁盘**：E 盘约 4.7G、C 盘约 8G、D 盘约 17G。录屏帧、MP4、日志本轮写到 **`D:\KB_录屏过程稿\_D盘直写\圣诞打飞艇_Stage2_20261214\`**；任一盘低于 1.5G 立刻停手进入还原。
- 收尾时关掉你起的所有测试服和 Unity 之外的临时进程。

## 本轮要做
1. 从现场接着走原派单的 B 部分：确认叠加完整、Editor 编译 0 错误 → 生成 prefab（回写 worktree、提交推送，MR 保持 Draft）→ 起测试服（照内存红线）→ Play Mode → 录原派单第 7 条的点，最低限度必须录到最短主流程：进界面待机 → 按住起身 → 完整起身后出弹 → 炮弹从炮口滑出、空中点火 → 打破弱点 → 开齐射 → 击沉并收到奖励。
2. 录屏中发现的 bug：能在 worktree 修就修（修完离线验证 + 提交推送），再复录该点；修不了的如实写。
3. **无论前面成败，最后必须执行原派单第 8 条还原**：退出 Play Mode → 关你起的测试服 → 用 baseline 逐字节还原 `C:\x3-project`（git status 回到 129 条、在途文件 SHA256 0 差异、叠加文件 0 残留）→ 处理 Unity：baseline\processes.json / unity-before.json 里入场前如果没有开着的共享 Editor，就把你起的 Editor 正常关掉；如果原来开着，就按原命令行恢复并编译到 0 错误 → 签 `E:\CodexTemp\xmas_cannon_stage2\restoration-receipt.json` → 单独读一次登记文件后把 owner 释放回 `leader`、state 改回空闲、history 追加本次记录。
4. 时间预算：从现在起最多约 4 小时；到 3 小时还没录完主流程，就停止录制、直接还原并写报告。

## 报告
最后一条消息就是报告（会写进 `Stage2_报告.md`），中文：每个录屏点的 MP4 路径与结论（通过 / 未通过 / 未核）、发现与修复的 bug、新提交 SHA、还原回执路径与逐项结论（git status 条数、SHA 差异、Unity 状态、登记文件最终内容）、内存与磁盘峰值、「需拍板」与后续项。不要写自评分。
