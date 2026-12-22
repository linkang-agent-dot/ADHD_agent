# 周蒸馏（LESSONS 规则卡）唯一入口 — 冷启动看这一页就够

**这是什么**：每周五把 `errata\REPEAT_LOG.jsonl` 的再犯流水蒸馏成 ≤100 行的规则卡
`errata\LESSONS.md`，并把「周再犯≥3 且可正则化」的规则升级成物理闸门
`~\.codex\hooks\cmd_lint_gate.py`。无头调度任务，执行者是 Claude。

## 真源与产物（别新建平行文件）

| 东西 | 路径 | 说明 |
|---|---|---|
| 规则卡 | `errata\LESSONS.md` | **≤100 行**，硬上限 |
| 再犯流水 | `errata\REPEAT_LOG.jsonl` | 每条只有 date、无时刻；**有并发写入者** |
| 窗口 checkpoint | `errata\_distill_checkpoint.txt` | 记 `merged_through_line=N`，下次从 N+1 行起 |
| 闸门 | `~\.codex\hooks\cmd_lint_gate.py` | `RULES` = (名字, 匹配器, 修正提示) 三元组 |
| 周报告 | `reports\lessons-distill-<date>.md` | 归档位；**别往 `errata\` 放**（有 errata_gate 拦手建文件） |
| 窗口快照 | `reports\_repeatlog_snapshot_<date>.jsonl` | 开工第一步就 cp，全程只读快照 |
| 待批闸门补丁 | `scripts\PENDING_GATE_PATCH_<date>.md` | 无头会话无权改 hook 时的交付物 |

## 四步流程（每周五）

1. **冻结窗口**：`cp errata\REPEAT_LOG.jsonl reports\_repeatlog_snapshot_<date>.jsonl`。之后一切读快照。
2. `python scripts\distill_aggregate.py` —— 按 kind 出 key 频次。
3. `python scripts\gate_audit.py <快照> --from N` —— **闸门反向体检**（每条规则命中数 + 去重样本 note + 零命中清单）。
   **N = checkpoint 的 merged_through_line 原值**（脚本从 N+1 行起算）；传 N+1 会漏掉窗口首行（2026-10-16 踩到：漏了第 1980 行一条 lint）。
3.5 `python scripts\note_bucket.py <快照> --from N [--show 桶,桶|all]` —— 非 lint 条目按 **note** 关键词分桶（同日同 note 去重），只把 path_guess / other 等模糊桶拿出来人工复看（2026-11-20 固化，此前每周现写一次性脚本）。
   **某桶突然成簇且 note 高度同质（如 11-20 的 AWM 约 45 条）⇒ 先查上游指令/skill 文档是不是缺了约束**（AGENTS.md 死路径、awm SKILL.md 缺参数约束都是这样查出来的），别只给卡行加计数。
4. 合并计数改卡 + 写报告 → `python scripts\distill_verify.py <date>`（7 项核验，全绿退出码 0）。

**同日二次进场（当天已定稿又被调度起来）**：不重跑蒸馏，只跑
`python scripts\headless_verify.py <date>` —— 它把 distill_verify 的 7 项 + 三层无头核验
（selftest FAIL 是否全在待批范围内 / 闸门 md5 与当日 .bak 比对 / checkpoint 后新增条目归属）
一把跑完，全绿退出码 0。真源一律不动，结论追加进当日报告末尾「无头巡检核验」节。

## 八条已被咬过的口径（违反必出错）

1. **窗口按行号切，不按日期切** —— 条目无时刻，按日期会漏当天晚间条目。
2. **lint 计数先过闸门体检再计入卡行** —— 规则错了就是每周上百次误拦，还会诱发「自责 errata」
   （模型把被误拦当成自己犯错 → 写 errata → 抬高卡计数）形成假账闭环。
   2026-09-04 实测：174 次拦截里 129 次（74%）是误拦。
   **某规则拦得异常多或几乎拦不到，先怀疑正则/规则本身，别先怀疑模型。**
3. **看 note 不看 key** —— `errata_add.py` 机械判重约 1 成错挂，措辞过泛的卡行什么都吃得进。
4. **改闸门正则前后必跑** `python scripts\gate_matcher_selftest.py`；**存在待修缺陷时它是故意红的**，红≠harness 坏
   （`headless_verify.py` 会自动判定 FAIL 是否落在待批范围内）。放宽正则必须配反向断言。
5. **往文件写 Markdown / 正则 / 路径：先落一个 .py 脚本，别用 `python -c` 或 heredoc**。两个已被咬过的坑，要一起防：
   - **反斜杠**：工具层把 \\ 吃成 \，连带引号的字面 heredoc（`<<'EOF'`）也吃。
   - **反引号（2026-09-18）**：`python -c "..."` 里的 ` 被 shell 当**命令替换**执行掉，一串 command not found，
     所有行内代码连内容一起消失、Markdown 表格塌成空格。

   做法：Write 一个 `reports\_*.py`，脚本里用 `chr(92)` / `chr(96)` 拼反斜杠与反引号，再 `write_text`；
   **写完必须 grep 复核**，用完删临时脚本。
   省事做法（2026-10-09 验证）：一个脚本写完卡 / README / 补丁 / 报告 / checkpoint / KB 周报六处。正文里用占位符（如 Ƀ、¥），写盘前统一替换成 chr(96)、chr(92)。
   每次 replace 前先断言 old 文本**恰好出现 1 次**，命中 0 次或多次就让脚本直接报错。最后 grep 确认占位符没残留（**本 README 这一行自身就含占位符字面量**，残留检查要排除 README 或比对写前计数，否则误报——2026-10-23 踩到）。脚本一律 Windows 绝对路径（git-bash 的 `/tmp` 对 Windows Python 不可见）。

   再补三条（2026-11-27 踩到）：报告的 Markdown 表格单元格里不要出现竖线（放在反引号里也会把表格拆成多列）；「其余行周计数应归零」这类断言要排除本次准备删除或合并的行，否则断言会先报错；占位符后面别多打空格，否则写出来的行内代码会带前导空格。rg -g 误拦的逐条核验（路径段是否含星号）目前是现写脚本，补丁落地后这一步就不需要了，所以没有固化成工具。

6. **lesson 自称违反某条已有闸门的规则、但当天该规则零 lint ⇒ 不计**（2026-10-02 定）：真违规的写法会先被闸门拦下并写 lint，没有 lint 就说明命令根本没被执行成那样，多半是读卡后的自我归咎。note 截断看不到命令时以此为准。**例外（2026-12-04 体检发现）**：`rg-wildcard-path` 的正则只认盘符或 `./`、`../` 开头的路径，相对路径和变量路径里的 `*` 拦不到；note 写明实际报了 os error 123 的照常计数，不按本条剔除。
7. **窗口 <20 条（作业量骤降）时误拦绝对数低≠规则修好**，报告里按速率说话，别写「已收敛」。
8. **开工先 diff 卡与上周 `reports\_LESSONS.md.bak-<上周>`**（2026-10-30 定）：卡会在两次蒸馏之间被别的会话手加行（10-30 当天 11:54 加了 4 行，96→100）。保留手加行、按 note 给它们记数；卡已满 100 行时，加新行前必须先移出一行（选累计 ≤×3 且长期零再犯的），移出原文写进当周报告「动作」节。同一事件被 lesson 和 errata 各记一次的，只计 1 次。超出较多时（2026-11-06：当天上午手加 29 行、卡到 129 行，含 5 个「## 日期 标题 + 现象 + 规则」节），先把手加的日期节压成单行并入对应节（用户指令归「用户硬约束」节），再移出零再犯低计数行、合并同类行；被压缩/移出的原文全部进当周报告「动作」节，别丢。

## 权限边界

无头会话**写不了** `~\.codex\hooks\cmd_lint_gate.py`（Bash 写脚本 / Write / Edit 三种路径全被安全分类器拒）。
所以闸门改动只出「补丁 + 验证脚本」交人工放行，卡与报告写「待批」而不是「已升级」；
备份 `cp` 那步不受限，改前先做 `cmd_lint_gate.py.bak-<date>`。**不要尝试绕行。**

## 当前待批（2026-09-04 开出，**至 2026-12-18 已逾期 105 天未落地**）

`scripts\PENDING_GATE_PATCH_20261218.md`（= 1211 版正文 + 本周横幅，取代 `_20261211.md`）：
退役 `rg-glob-after-path`（规则本身错）、`ps-foreach-pipe` 换括号配对匹配器。
最小止血：两条三元组整行注释掉即可（fail-open）。

**逾期成本（实测）**：十五周累计误拦 **739 次**（09-04 窗口 129 / 09-18 窗口 70 / 09-25 窗口 40 / 10-02 窗口 3 / 10-09 窗口 10 / 10-16 窗口 7 / 10-23 窗口 1 / 10-30 窗口 48 / 11-06 窗口 64 / 11-13 窗口 35 / 11-20 窗口 51 / 11-27 窗口 55 / 12-04 窗口 35 / 12-11 窗口 94 / 12-18 窗口 97）。
09-25 窗口 42 次 lint 里 40 次（95%）是这两条的误拦，连同下游自责条目约 8 成是假账，真实信号仅 7 条。
判定未落地的硬证据 = 闸门 md5 == `90c1f1d0d49d279b7d7cfb33967ff19e`（与 `.bak-20260904` 一致）。

装完验收：`gate_matcher_selftest.py` 应 18 条全绿、`distill_verify.py <date>` 应 7 项全绿。

**最近一次复核：2026-12-18（周蒸馏）** —— md5 仍为 90c1f1d0，现役与 .bak-0904 至 .bak-1218 十六份备份全部一致，**第 105 天未落地**。12-18 窗口 177 条，`rg-glob-after-path` 误拦 87 次（占 lint 79%，超过 12-11 的 84 次），`ps-foreach-pipe` 误拦 10 次；`rg-wildcard-path` 12 次真违规全被拦到，本周没看到漏拦（前两周漏拦约 4、9 次，扩正则草案方向见补丁文件横幅）。

**第二项待人工（2026-11-13 查出，与闸门无关）**：`C:\Users\linkang\AGENTS.md`（2026-07-20 版）里 7 处 `.Codex\projects\C--Users-linkang\memory\` 与第 69 行 `.Codex\skills\x3-config-export\scripts\jolt_verify.py` 都是不存在的路径，真实位置是把 `.Codex` 换成 `.claude`。它是卡上「共享项目 memory 真源」行的唯一成因：11-06 窗口 10 次、11-13 窗口 33 次。改法=该文件内全局把 `.Codex\` 替换成 `.claude\`（共 8 处）。**蒸馏时某行计数高且 note 高度同质，先查上游指令文件是不是写错了，别只给卡行加计数。****11-20 复核：文件未改（mtime 仍是 07-20），本周该行再犯约 45 次，比上周 33 次还多。****11-27 复核：仍未改（mtime 07-20），本周降到约 11 次，但 11-25 还在发生。****12-04 复核：仍未改（mtime 07-20），但本周该行再犯 0——卡行措辞压住了，文件仍建议改。****12-11 复核：文件在 12-08 11:03 被改过，但 8 处 `.Codex\` 死路径原样还在；本周该行再犯 0（连续两周）。****12-18 复核：文件 mtime 仍是 12-08，8 处死路径还在；该行再犯 0（连续三周）。**

**第三项待人工（2026-11-20 查出）**：`~\.claude\skills\awm\SKILL.md` 只在「等安装」例子里写了 `--wait --queue-timeout 30m`，没写两条约束：`--queue-timeout` 单独传会被拒、`--wait` 只等 `--require` 的环境不等 worker 空槽。本周 Codex 在这上面撞了约 19 次（另有 `--no-source` 与 `--workspace` 不能同用 4 次）。改法=在该文档的参数说明里补这三句。卡上已新增 AWM 行先兜住。**11-27 复核：SKILL.md 在 11-25 有改动，但这三条约束仍没写进去；本周 AWM 再犯 12 次，全在 11-20/21，queue-timeout 那条 0 次——卡行起了作用，文档仍建议补。****12-04 复核：SKILL.md mtime 仍是 11-25，约束仍没写；本周 AWM 再犯 0。****12-11 复核：SKILL.md mtime 仍是 11-25，约束仍没写；AWM 再犯 0（连续三周）。****12-18 复核：SKILL.md 在 12-14 有改动，`--queue-timeout` 仍只出现在「等安装」例子里，约束没写；AWM 再犯 0（连续四周）。**

## 调度层（2026-09-25 查明，改流程前先看）

- 调度 = Windows 任务 `\ClaudeCodexLessonsWeekly`（周五 16:00，**仅交互登录时运行 + 电池模式不启动**）→
  `~\.claude\scripts\codex_lessons_distill.ps1` → `claude -p <codex_lessons_distill_prompt.txt>`，日志 `~\.claude\scripts\_codex_distill_log.txt`。
- **新鲜度闸门只认** `C:\ADHD_agent\KB\_自动流水\Codex蒸馏\Codex蒸馏周报_latest.md` 的首行 = `# Codex蒸馏周报 yyyy-MM-dd`。
  该文件 08-14 之后一直没人写 → 每周都判 FAILED 并**自动重跑第 2 次**（这就是每周都出现「同日二次进场」的来源）。
  **每次蒸馏必须同时写这个文件 + 同目录 `Codex蒸馏周报_<yyyy-MM-dd>.md` 归档**（≤30 行摘要）。
- `codex_lessons_distill_prompt.txt` 仍是 08-10 的旧流程（errata\open\ 逐文件移 resolved），与本 README 的四步流程不一致——以本 README 为准，prompt 待人工改成指向本页。
- **09-11 漏跑的真实原因**：日志两次尝试均为 `You've hit your weekly limit`（Claude 周额度耗尽），不是调度失灵；重试 2 次对额度耗尽无效。

## 每周开工第 0 步（2026-09-18 新增，别跳）

**先查上周的待批补丁是否落地，再开始蒸馏**：

```bash
md5sum ~/.codex/hooks/cmd_lint_gate.py ~/.codex/hooks/cmd_lint_gate.py.bak-*
```

md5 与最近一次 `.bak` 相同 = 补丁没装 = 缺陷规则还在生产假账，**本周 lint 计数继续不可信**，
报告头条应当是「补丁逾期 + 污染速率」，而不是把误拦当频次写进卡。
同时 `cp` 一份当日备份 `cmd_lint_gate.py.bak-<date>`（`headless_verify.py` 会检查它存在）。

⛔ **缺陷规则未修期间不要新增任何闸门** —— 信噪比已是 13:70（真违规:误拦），加规则只放大假账。

上游细节（历次踩坑全文）见 Claude memory `codex-lessons-weekly-distill`。
