# Codex LESSONS 周蒸馏报告 — 2026-10-09

## 口径与窗口

- 窗口 = REPEAT_LOG 第 **1968-1979** 行，共 **12** 条（lesson 1 / lint 10 / errata 再犯 1），日期 10-05 → 10-09。按行号切，不按日期切。
- 开工即冻结快照 `reports\_repeatlog_snapshot_20261009.jsonl`（1979 行），全程只读快照；闸门当日备份 `cmd_lint_gate.py.bak-20261009`、卡备份 `reports\_LESSONS.md.bak-20261009` 已做。
- 第 0 步：闸门 md5 = `90c1f1d0d49d279b7d7cfb33967ff19e`，与 .bak-0904 / 0918 / 0925 / 1002 / 1009 一致 → **09-04 补丁仍未装（第 35 天）**。
- 口径：lint 先过闸门反向体检再计入卡行；看 note 不看 key；缺陷闸门未修期间不新增闸门；窗口 <20 条按速率说话。

## 头条：补丁逾期第 35 天；本周 lint 10/10 全是误拦，真实信号 2 条

| 规则 | 本周命中 | 体检结论 | 计入卡？ |
|---|---|---|---|
| `rg-glob-after-path` | 8 | 8 条 note 的路径段（`'C:\x3-project\client\Assets'`、`...\x3-media\state\tasks`、两个 .md 文件等）**均无通配符**，只是 `-g` 后置——09-04 已实测合法 → **误拦** | 否 |
| `ps-foreach-pipe` | 2 | 两条都是 foreach 体**内部**的 Where-Object 嵌套管道（`$p` 管道进 `Where-Object {...}`、`Get-ChildItem` 管道进 `Where-Object`），体的真闭合 `}` 尚未出现 → **误拦** | 否 |

- 误拦 10 / 10 = **100%**；五周累计误拦 **252 次**（129 + 70 + 40 + 3 + 10）。
- 作业量从上周 6 条回升到 12 条，误拦从 3 回升到 10（约 2 次/天）——上周「误拦少=活少，不是规则好」的判断被印证。
- 正面信号：本周 10 次误拦**没有诱发任何自责 errata / lesson**（09-18 窗口还有 21 条）。卡上「被它拦到就是闸门错了、别写 errata」的措辞在起作用；假账闭环目前只剩 lint 本身。

## 闸门逐条体检（13 条 RULES）

- 有命中 2 条：见上表，均为待批补丁里的两条缺陷规则。
- 零命中 11 条：rg-wildcard-path / call-grfal-fake-flag / js-destructure-shell / git-push-protected-dev / ps-convertfrom-csv-x3tsv / magick-not-installed / exec-tty-true / jenkins-anon-build / trino-raw-schema / ps-inline-git-in-expr / clientpy-fake-iface —— 样本小，别删。

## TOP 再犯（已扣除闸门误判）

| 卡行 | 本周 | 累计 | 依据（note） |
|---|---|---|---|
| 补丁/大文件：apply_patch 前重读精确行、长单行 HTML 禁当上下文 | 1 | ×35→×36 | 1979「HTML长单行补丁上下文再次不精确」，lesson key 与 note 一致 |
| PowerShell 跨层引号/转义 | 1 | ×123→×124 | 1968 errata「PowerShell 多条 git 命令被当作同一参数」——**key 错挂**在 worktree Get-Item 条目上，按 note 归本行；当日 `ps-inline-git-in-expr` 零 lint，说明不是表达式内嵌 git 那种写法，归属置信度中等 |

## 动作（本次已执行）

1. 冻结快照 + 闸门当日备份 + 卡备份。
2. 卡 96 → 96 行：卡头合并说明 / 逾期天数（35 天）/ 累计误拦（252）/ 补丁指针更新；apply_patch 行 ×36、跨层引号行 ×124；foreach 行、rg -g 位置子条补本周误拦记录（不计入累计）。
3. 待批补丁滚动为 `scripts\PENDING_GATE_PATCH_20261009.md`（1002 版原文 + 本周横幅）；README「当前待批」节同步。
4. checkpoint → `merged_through_line=1979`。
5. KB 周报 `Codex蒸馏周报_latest.md` + `Codex蒸馏周报_2026-10-09.md` 已写（包装脚本新鲜度闸门依赖它）。
6. 调度 prompt `~\.claude\scripts\codex_lessons_distill_prompt.txt` mtime 仍是 2026-08-10——人工待办第 3 周未做。

## 升级候选（周再犯≥3 且可正则化）

**空。** 缺陷闸门未修期间按硬口径不新增闸门；本周真实信号 2 条、各 1 次。

## 观察名单（周 2-3 次，任一破 3 下周进卡/闸门）

- apply_patch 长单行 HTML 上下文 —— 本周 1 次；HTML 交付类作业回升时容易连发。
- PS 多条 git 命令被当同一参数 —— 本周 1 次；若下周再现且 note 能看到命令形态，考虑在跨层引号行补一个具体示例。
- foreach 行「无 lint 对应的自我归咎 lesson」—— 本周 0 条（上周 2 条），先不改卡行措辞。

## 下周必做

1. 第 0 步照旧 `md5sum` 比对闸门。**仍是 90c1f1d0 就到第 6 周**；最小止血只需注释掉两条三元组。
2. 人工把调度 prompt 改成指向 `scripts\README_distill.md`（第 3 周提醒）。
3. 若补丁已装：重测 foreach / rg 真实频次，核实两行历史累计要不要回冲。
