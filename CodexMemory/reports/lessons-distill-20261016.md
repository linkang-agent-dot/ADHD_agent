# Codex LESSONS 周蒸馏报告 — 2026-10-16

## 口径与窗口

- 窗口 = REPEAT_LOG 第 **1980-1993** 行，共 **14** 条（lesson 4 / lint 8 / errata 再犯 2），日期 10-09 → 10-16。按行号切，不按日期切（第 1980 行是 10-09 晚间条目，按日期切会漏）。
- 开工即冻结快照 `reports\_repeatlog_snapshot_20261016.jsonl`（1993 行），全程只读快照；闸门当日备份 `cmd_lint_gate.py.bak-20261016`、卡备份 `reports\_LESSONS.md.bak-20261016`、checkpoint 备份 `reports\_checkpoint.bak-20261016` 已做。
- 第 0 步：闸门 md5 = `90c1f1d0d49d279b7d7cfb33967ff19e`，与 .bak-0904 / 0918 / 0925 / 1002 / 1009 / 1016 一致 → **09-04 补丁仍未装（第 42 天）**。
- 口径：lint 先过闸门反向体检再计入卡行；看 note 不看 key；缺陷闸门未修期间不新增闸门；窗口 <20 条按速率说话（口径 7）；自称违反某闸门规则但当日无该 lint 的 lesson/errata 不计（口径 6）。
- 工具坑：`gate_audit.py --from N` 的 N 要传 checkpoint 原值（1979），本次先传了 1980，漏看第 1980 行一条 rg lint；已按 1980-1993 全量人工复核，README 第 3 步已补注。

## 头条：补丁逾期第 42 天；lint 8 次里 7 次误拦，自责条目重新出现

- 两条缺陷规则本窗口误拦 **7 次**（`ps-foreach-pipe` 5、`rg-glob-after-path` 2），占 lint 88%；**六周累计 259 次**。
- 上周的正面信号（误拦零自责）**没有维持**：10-11 errata「foreach 语句块直接接管道导致盘点命令解析失败」、10-13 lesson「foreach 块直接接管道导致解析错误」——两天都没有任何 foreach lint，即命令根本没以违规形态执行过，属读卡后自我归咎。
- 误拦集中在 worktree 盘点类命令（10-12、10-16 各一串 `foreach($p in $paths){...}`），这类作业每周都会跑，**不修就每周固定计息**。
- 最小止血仍是把两条三元组注释掉（fail-open），见 `scripts\PENDING_GATE_PATCH_20261016.md`。

## 闸门逐条体检（13 条 RULES）

| 规则 | 命中 | 判定 | 依据 |
|---|---|---|---|
| `ps-foreach-pipe` | 5 | 误拦（规则缺陷） | 3 条 note 可见体内「$ignored 管道接 Group-Object {...}」、`$measure=Get-ChildItem ...` 等合法嵌套；2 条截断在第一个管道前不可判，历史六周 0 真违规 |
| `rg-glob-after-path` | 2 | 误拦（规则本身错） | `rg -n ... 'C:\\...\\x3-media' -g`、`rg -n -i ... 'C:\\ADHD_agent\\CodexMemory' -g`，路径无通配符 |
| `ps-inline-git-in-expr` | 1 | **真违规** | `(git -C C:\\x3-project cat-file -e $sha 2>$null; ...`，09-25 已实测 pwsh ParserError |
| 其余 10 条 | 0 | 已收住 | rg-wildcard-path / call-grfal-fake-flag / js-destructure-shell / git-push-protected-dev / ps-convertfrom-csv-x3tsv / magick-not-installed / exec-tty-true / jenkins-anon-build / trino-raw-schema / clientpy-fake-iface |

## TOP 再犯（已扣除闸门误判与错挂）

| 卡行 | 本周计入 | 累计 | 明细 |
|---|---|---|---|
| 跨层引号/转义 | 2 | ×124→×126 | 10-14 Select-String 把绝对路径当正则（反斜杠被当转义）；10-14 ps-inline-git 真违规 1 |
| 其余各行 | 0 | 不变 | — |

不计入的 10 条：lint 误拦 7；10-11 errata + 10-13 lesson（foreach 自责，口径 6）；另有 3 条错挂只入观察——10-09 errata「媒体 worker 连续遭遇模型容量不足」挂在 GRFal 模型别名条目（实为容量问题）、10-09 lesson「安全构图修订误加动作提示」挂在 GRFal 返图验收四铁律（实为 prompt 修订问题）、10-15 lesson「复杂聚合命令括号未配对」挂在跨层引号行（非引号问题）。（10-09 两条是同日作业，与本窗口其它条目分开计。）

## 动作（本次已执行）

- 卡头：合并记录追加 10-16 窗口；逾期天数 35→42；误拦累计 252→259；待批补丁指针改为 `_20261016.md`。
- 卡行：跨层引号 ×124→×126；foreach 行追加本窗口误拦与自责说明（累计不增）；apply_patch 行上周计数归零。卡 96→96 行（≤100）。
- 待批补丁滚动为 `scripts\PENDING_GATE_PATCH_20261016.md`（1009 版原文 + 本周横幅）。
- README：当前待批节更新；第 3 步补注 `--from N` 的取值口径。
- checkpoint → `merged_through_line=1993`。
- KB 周报 `_latest.md` + `_2026-10-16.md` 归档已写（新鲜度闸门）。
- **未改闸门**（无头会话无权写 `~\.codex\hooks\`，且缺陷规则未修期间不新增规则）。

## 升级候选（周再犯≥3 且可正则化）

- **无。** 真实信号仅 2 条，无单规则达到 3 次；且缺陷闸门未修期间按硬口径不新增闸门。

## 观察名单（周 2-3 次，任一破 3 下周进卡/闸门）

- 复杂单行 PowerShell 聚合命令括号不配平（10-15，1 次）——若复现，提炼为「超过 2 层嵌套的聚合落成 .ps1 再跑」。
- Select-String 路径当正则（10-14，1 次，已归跨层引号行）——若单独复现 ≥2，在该行示例位补 `-SimpleMatch`。
- GRFal 模型容量不足（10-09，1 次）——属外部服务状态，非规则可管，先只观察。
- worktree 盘点类作业是 foreach 误拦的主要来源（10-12、10-16）——装补丁后重测它的真频次。

## 下周必做

1. 第 0 步 md5 复查；仍为 90c1f1d0 则补丁进入第 49 天，继续当头条。**建议人工这周就做最小止血**（注释两行三元组）。
2. 装完后重测 foreach / rg 真频次，核验 `gate_matcher_selftest.py` 18 条全绿。
3. 调度 prompt `~\.claude\scripts\codex_lessons_distill_prompt.txt` 仍是 08-10 旧流程（第 4 周），待人工改为指向 `scripts\README_distill.md`。
4. 跟踪自责条目：本周回到 2 条，若下周继续出现，在卡上 foreach 行加「被拦不是你的错、别写 errata」的醒目提示。
