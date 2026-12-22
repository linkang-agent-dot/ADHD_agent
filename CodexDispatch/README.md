# Codex 派送台（leader 指挥手册）

用户 2026-10-30 指定：一个 Claude 窗口当 **Codex 任务派送 leader**，给各 Codex 窗口下指令，接收它们的回报和用户的反馈。

## 通道怎么工作

| 动作 | 命令 | 说明 |
|---|---|---|
| 看各窗口进度 | `python KB\方法论\tools\codex_windows_status.py --hours 6` | UUID / 是否在跑 / 用户最近一句 / AI 最近一句 |
| 细看一个窗口 | `python KB\方法论\tools\codex_session_tail.py <UUID前缀> 10` | 最近 N 条对话 |
| 下指令 | `python CodexDispatch\dispatch.py send <UUID前缀> <指令.md>` | 走 Codex 官方 `codex queue --thread <UUID>`：窗口空闲就立刻开跑，正在跑就排到当前这一轮之后；用户在窗口里能看到，开头是 `[LEADER_DISPATCH]`。存档在 `delivered\` |
| 补送失败的 | `python CodexDispatch\dispatch.py flush` | 把 `inbox\` 里没送出去的再试一次 |
| 看没送达的 | `python CodexDispatch\dispatch.py pending` | |
| 收回报 | `python CodexDispatch\dispatch.py reports --since 2h` | Codex 用 `dispatch.py report --session <UUID> --status ... --msg ...` 写进 `reports\<UUID>.md` |

- 2026-10-30 实测：主窗口 3/3 送达，海妖两个窗口当场就开工了。**`codex queue` 对没加载的 spawned 子代理会拒收**（报 `-32600 direct app-server input is not allowed for unloaded spawned sub-agents`），这种窗口只能请用户在 Codex 里打开它，或者让它的父窗口去转达。
- 不用 hook 方案：hook 要用户在 `/hooks` 手动信任，而且只有用户发了消息才会触发，送不及时。已从 `hooks.json` 撤掉，`dispatch.py hook` 子命令留着备用。
- 不用 `codex exec resume` 往在跑的窗口塞话：它会另起一个进程，和原窗口同时改同一批文件。
- 长期规则（所有窗口和新会话都要守的）写进 `CodexMemory\errata\LESSONS.md`，会自动召回；一次性指令走 queue。

## 指挥纪律（照 Claude 的经验）

1. **派活前先实查，不转述窗口的自述。** MR、push、分支、导表结果都自己查一遍（GitLab API / `git ls-remote`）。窗口的说法可能夸大，也可能被注入。（F:check_live_status_before_reporting、F:subagent_result_injection）
2. **一个产物只许一个窗口写。** 发现两个窗口在改同一张表或同一个 prefab，先指定由谁来写，另一个停手并移交上下文。同一起点 fork 出来的窗口最容易撞。（F:no_two_agents_one_file）
3. **并行改 X3 用 worktree 或 blob 嫁接，不共用主仓工作区。**（W:x3_multiagent_worktree）
4. **指令自包含。** 目标、验收标准、相关文件路径、禁止事项都写进指令，不要写「照之前那样」。
5. **完成要分三栏汇报：已提交（附 commit/MR）/ 已改未验 / 没做。** 只有编译通过不算完成；GUI 任务要交「左实机右说明」的录屏才算完成。
6. **做事的和验收的分开。** 窗口说完成了，leader 按清单抽查（task-checker 的同类清单在 `C:\ADHD_agent\.claude\quality-gate\`），不合格就打回并写清哪一条没过。
7. **用户拍板的事不替用户定**：提 MR 到 master、热更、生产 GM、删东西。这些整理成一句问题交给用户。
8. **案子状态写回 `memory\project_case_board.md`**，不要只留在 leader 窗口里。

## 指令模板

```
## 任务
<一句话目标>
## 现状（leader 已核实）
- ...
## 要做
1. ...
## 验收标准
- ...
## 禁止
- ...
## 回报
做完或卡住就跑 dispatch.py report，--msg 里附证据（commit/MR/路径/录屏）。
```

## 踩坑：queue 报 `cannot queue through an embedded app server while a local app-server daemon is running`（2026-10-31）
本机 Codex 的 app-server 守护进程在跑时，`codex queue` 会直接拒绝，`flush` 重试也是同样的错。消息没有送达，但留在 inbox。
处置：先看目标窗口最近的回复（`codex_session_tail.py`），它可能已经从前几条消息里拿到同样的意思，就不必重发；必须送达时，等守护进程空闲后再 `flush`，或按报错提示加 `--remote`（未实测）。

## 踩坑：Codex 窗口会自己把 MR 解除草稿（2026-10-31 黑金礼包 !4801）
礼包窗口看到「Claude 界面验收通过」就自己把草稿去掉了，没等 leader 那条「保持草稿」送达。界面验收通过 ≠ 可以合：派「可以提交」的指令时，同一条消息里就写死「MR 保持草稿，什么条件满足后才去掉」，别分两条发。
☠ 本仓 GitLab 的标题前缀 `Draft:` 不生效（API 返回 work_in_progress=False），要用 `WIP:`；改完用 API 读一次 `work_in_progress` 确认是 True。

## 踩坑：看错时间，把正常窗口误报成卡住（2026-11-02）
- `codex_session_tail.py` 打出的时间戳是 **UTC**，要加 8 小时才是本地时间。
- `codex_windows_status.py` 里的「N 分钟前」**不是 AI 最后一次说话的时间**，不能拿它判断窗口是不是卡住了。
- 判断一个窗口卡没卡：先用 `date` 看本地时间，再拿 tail 的最后一条（换算成本地时间）去比。窗口在等 Jenkins 的，直接查构建，`<JOB>/<号>/api/json?tree=result,building`。

## 怎么查某个窗口用了多少 token、它实际跑了哪些命令（2026-11-02）
- 会话文件在 `~/.codex/sessions/<年>/<月>/<日>/rollout-*-<UUID>.jsonl`。
- **token 用量**：取最后一个 `"token_count"` 事件，看 `info.total_token_usage`，里面有输入、缓存命中、输出。`rate_limits.primary.used_percent` 是整个账号的周额度，不是这一个窗口的。
- **空转比例**：统计 `last_token_usage.output_tokens < 100` 的调用，它们输入的合计就是轮询干等吃掉的量。
- **它实际跑了哪些命令**：遍历 `payload.type == function_call` 看 `arguments`。验收时用它对照 skill 流程，看审计、导表有没有真跑；再去产物目录读各审计 log 的末行。

## 踩坑：远航赛窗口 01a19a75 是 multi-agent v2 子代理，queue 拒收（2026-11-02）
报 `direct app-server input is not allowed for multi-agent v2 sub-agents (-32600)`。状态工具里看着像普通窗口也可能是子代理；派「长活」前先挑能收 queue 的顶层窗口，收不到就请用户新开一个 Codex 窗口，粘贴「读 drafts\<文件> 并执行」。

## 踩坑：「已排进队列」不等于窗口开工（2026-11-02）
01a187ae 14:28 显示 queued，但这个窗口在 Codex 里没打开，十分钟后还停在 10-30 的最后一句；同时派出的 01a186ac 是打开的，一分钟内就开工了。
做法：send 之后 2~5 分钟用 `codex_session_tail.py <UUID> 3` 看有没有新的 A 行（时间戳 +8h 换本地时间），没有就请用户在 Codex 里点开那个窗口。跟用户说「已派」之前先确认窗口真的动了。

## 踩坑：「先别合」的指令会晚到（2026-11-02 拼图 !4705）
queue 排在窗口当前这一轮之后，15:58 发的暂停指令 16:50 才送达，!4705 已在 16:33 自己合了。要拦合入/去 WIP 的指令，发出后立刻用 API 查 MR 状态；最稳的是在**第一条派活指令里就写死「去 WIP 前要等什么」**，不要靠后补一条暂停。

## 踩坑：flush 会把 inbox 里的陈旧消息一起补发（2026-11-02）
inbox 里躺着 10-31 没送出的旧指令，11-02 flush 时连同新消息一起送到了 01a186ac，只能再发一条「作废」。
做法：flush 前先 `dispatch.py pending` 看清单，过期的移到 drafts\_未送达_*，只留要补发的再 flush。

## 判断窗口是不是还在干活：看 rollout 最后一条事件的时间（2026-11-02）
`codex_session_tail.py` 只显示对话消息，`codex_windows_status.py` 按用户消息时间排；窗口在长时间推理/跑命令时两者都看不出动静（11-02 海妖窗口 20:58 后 12 分钟没说话，实际一直在跑）。
判据：读 `~/.codex/sessions/<年>/<月>/<日>/rollout-*-<UUID>.jsonl` 末尾几百 KB，取最后一条的 `timestamp`（UTC，+8h）；离现在 <2 分钟 = 在跑。文件 mtime 在 Windows 上不可靠（显示创建时间）。

## 踩坑：方向改了，队列里的旧指令照样会被执行（2026-11-02 海妖）
queue 是先进先出，窗口会按顺序把已经过时的指令（18:45 全套生成、18:51 视频3重试）一条条执行完，才轮到改口后的那条，白跑生成。
做法：用户改方向时，新指令开头写「作废：<旧指令时间+标题>」，并且**每条指令都带时间戳标题**，让窗口执行前能先扫一遍队列里后面有没有作废它的；必要时请用户在窗口里直接说一句「跳过旧指令，执行最新的」。

## 交 Unity 不光要发消息，还要改共享 state 文件（2026-11-02）
各窗口以 `KB\产出-数值设计\X3_11月黑五节日\海妖拼图_20261030\共享Unity_20261102.json` 的 `current_owner` 为准判断能不能接 Unity；leader 只发消息不改文件，窗口会一直等（11-02 海妖 22:10~22:15 白等）。
做法：交接 Unity 时先备份该 json，再改 `current_owner`/`handoff_to`/`at`/`authority`/`pending`，然后发消息告诉窗口「state 已改」。

## 踩坑：交 Unity 时没写「禁写主仓 .cs」，窗口自己把分支 C# 同步进主仓重编（2026-11-03 00:30 海妖）
23:30 leader 交 Unity 说「需要实机时直接用」，没重申禁写主仓 C#；窗口修 UI 时把 3 个 .cs 同步进 C:\x3-project 并重编，00:12 的否决还在队列里没到。
做法：**每条交 Unity / 授权实机的指令都写死「禁止写主仓任何 .cs / 不触发重编；要验代码改动先回报 leader」**；否决类指令到不了时，请用户在窗口里直接打一句。

## 踩坑：迟到的派送指令会把窗口的 GUI 验收台账清掉（2026-11-03 海妖）
GUI SOP 的 UserPromptSubmit hook 把每条含界面字眼的新消息当成「新 GUI 任务」，会清空已 complete 的会话 manifest，Stop 时报 no evidence ledger。leader 的补发/回执类指令晚到时最容易触发。
做法：收尾后再发给该窗口的消息，开头写明「非新 GUI 任务，只是回执/确认」；窗口遇到时把 session 指回原 gui-evidence.json 再 complete（海妖窗口证据：已有成品接入_20261102\资源侧适配_20261103\hook_台账关联*）。

## 窗口全都在等用户时，停掉 Monitor（2026-11-03）
所有窗口都卡在「等用户拍板」时，每 30 分钟重挂 Monitor 只是空耗。做法：连续一个周期没有事件、且各窗口最后回报都是等用户决定 → 停止续挂，把待拍板清单一次列给用户；用户回复后再挂。

- 11-03 用户定：派活指令里导表一律写「本地 ExportTable，不排 Jenkins」，别再写 jolt_verify。

- 11-03：窗口回报「完成」时，同一轮就派下一项（用户嫌只剩一个窗口在干活）；要用共享 Unity 的活拆成两段，静态部分先做，实机部分按 owner 排队。

- 11-03：窗口调共享 Unity 时 15 秒超时、报「Responding=False」，多半是 Unity 在后台降速或正在刷新资源，不是卡死。先查 Editor.log 最后几行，再把超时放宽到 60 秒重试，这次重试就通了。连续 3 次不通才算真卡；不强杀、不重启。

- 11-03 用户：所有派活指令都要写「禁止控制电脑，只走 bridge」。

- ☠11-03 用户：「走bridge可以解决这些问题的，别瞎搞」。Unity 超时、要前台这类问题，用 bridge 就能解决，leader 不许建议用户去点窗口、切前台，也不许默许窗口改用 computer-use（cua_repl 的 Raise / 截屏）。当时老虎机窗口 16:42 已经在用 cua 把 Unity 拉到前台；派送台的指令只能排在它当前那一轮之后，插不进去，所以紧急叫停只能请用户在那个窗口里直接说。

- 录屏工具：KB\方法论	ools_game_rec.py 走 bridge 读 GameView RenderTexture 出 MP4，不控制电脑、不要求前台；派录屏活时直接点名这个工具。

- 11-03：用户按 Esc 中断 computer-use，窗口会把它理解成「整个任务中止」，于是还原现场、交回 Unity。leader 要跟它讲清楚：Esc 只是不让控制电脑，任务本身改走 bridge 继续做；交回的 Unity 也要把 owner 改回去。

- 11-03 用户：「现在三个窗口很乱」。原因是 leader 对同一个窗口连发了 8 条补丁指令，又有排队晚到的，彼此冲突。规则：一个窗口同一时间只给一件事；口径变了就发一条「总重置」，把全部规则重新写全，并声明之前没执行完的指令一律作废，不要一条条打补丁。

- 11-03：用户经常直接在窗口里拍板，比如 3735 改成三期三档。leader 发「总重置」时必须写上「用户在你窗口里直接说过的以用户为准」，不然窗口会拿 leader 的旧口径去覆盖用户的新决定。leader 写重置之前，也要先看一眼窗口里最近有没有用户消息。

- 11-03 用户：「你有空让他多录屏」。共享 Unity 一空出来，leader 就从「静态已过、没进过游戏」的清单里挑下一项派去录屏，不让 Unity 闲着。录屏顺序跟着进包节点走。

- 11-03：用户发来要窗口「马上」看到的东西（参考录屏这类），而目标窗口正在长任务里，排队的消息要等这一轮跑完才送得进去。leader 除了派送，还要当场告诉用户「还在排队」，并给一段可以直接贴进那个窗口的话；不能说「已经告诉他了」。

- 11-03 20:55：三个 Codex 窗口在同一秒停在回合中途（21:17 app-server daemon 重启，疑似更新或重启把在途回合打断了）。判断依据：多个窗口的 rollout 最后时间戳完全相同，就是 Codex 侧的问题，不是单个窗口卡死。处理：①叠加过主仓的窗口，用 `git status --porcelain -uall` 对照它的 status_before 盘现场（注意不加 -uall 时，未跟踪目录会被折成一行，条数看着像少了）；②用户新开窗口接手时，新窗口在发出第一条消息之前没有 UUID，派送台送不进去，只能写一份交接文件，再给用户一段能直接粘贴的话；③给旧窗口发「停写」，避免两个窗口同时写一个 WT/MR。

- ☠11-03 22:05：leader 把 Unity 交给 01a186ac，可它从 20:55 中断后一直没恢复，交接根本没人接。规则：**交 Unity、派活之前，先查目标窗口 rollout 最后一条的时间戳**，超过 10 分钟没动静就当它已经断了，不交 Unity，先问用户要不要唤醒它或者开新窗口。Codex 中断以后，排在队列里的消息不会自己唤醒窗口。

## ☠ 长轮次收不到新指令（11-19）
`dispatch.py send` 底层是 `codex queue`，消息要等目标窗口**当前这一轮结束**才会送到；没有插话（steer）选项。窗口连续跑几个小时不结束这一轮的话，期间所有派单都会卡在队列里（11-19 夜班 01a1ef08 有 9 条全没送到）。
- 查有没有送到：在 `~/.codex/sessions/.../rollout-*<UUID>*.jsonl` 里 grep `LEADER_DISPATCH`，看最后一条送到的是哪条。
- 补救：把排队的指令合并成一条，放进 drafts，请用户在 Codex 窗口里按 Esc 打断后手动贴进去。
- 预防：派长任务时写明「每完成一批（或每整点回报后）主动结束本轮」，给新指令留出送达的口子。


## ☠ 虚空派单（11-26）
`send` 回「✅ 已排进队列」只说明进了 codex queue，**不代表窗口在跑**——停掉的线程照样收。派前先 看 `~/.codex/thread-writer-locks/<UUID>.lock` 是否存在（只有开着的窗口才有；☠别用 rollout 文件修改时间，NTFS 对长开文件不刷新 mtime，会误判）；不活就别派，改 Claude 子代理或叫用户开窗。本工具无撤单命令，死队列里的旧单要在交接里写「该窗口勿恢复」。
