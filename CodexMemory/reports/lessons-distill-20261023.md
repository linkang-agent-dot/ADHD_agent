# Codex LESSONS 周蒸馏报告 — 2026-10-23

## 口径与窗口

- 窗口 = REPEAT_LOG 第 **1994** 行，共 **1** 条（lint 1），日期 10-19。按行号切，不按日期切。
- 开工即冻结快照 `reports\_repeatlog_snapshot_20261023.jsonl`（1994 行），全程只读快照；闸门当日备份 `cmd_lint_gate.py.bak-20261023`、卡备份 `reports\_LESSONS.md.bak-20261023`、checkpoint 备份 `reports\_checkpoint.bak-20261023` 已做。
- 第 0 步：闸门 md5 = `90c1f1d0d49d279b7d7cfb33967ff19e`，与 .bak-0904 一致 → **09-04 补丁仍未装（第 49 天）**。
- `gate_audit.py --from 1993`（checkpoint 原值，按 README 第 3 步口径），窗口首行无遗漏。
- 口径：lint 先过闸门反向体检再计入卡行；看 note 不看 key；缺陷闸门未修期间不新增闸门；窗口 <20 条按速率说话（口径 7）；自称违反闸门规则但当日无该 lint 的条目不计（口径 6）。

## 头条：补丁逾期第 49 天；本窗口唯一一条记录就是误拦

- 10-16 定稿后七天只新增 1 条，就是 `ps-foreach-pipe` 误拦（10-19 盘点 mahjong 相关目录的 `foreach($root in $roots){ if(Test-Path ...){ Get-ChildItem ... | Where-Object {...}`，管道在 if 体内，合法）。**七周累计误拦 260 次**。
- 作业量是有记录以来最低（上周 14 条、本周 1 条）。误拦绝对数低是因为活少，不是规则修好（口径 7）；速率仍是 lint 100% 误拦。
- 正面信号：零自责条目（上周 2 条）。
- 最小止血仍是把两条三元组注释掉（fail-open），见 `scripts\PENDING_GATE_PATCH_20261023.md`。

## 闸门逐条体检（13 条 RULES）

| 规则 | 命中 | 判定 | 依据 |
|---|---|---|---|
| `ps-foreach-pipe` | 1 | 误拦（规则缺陷） | note 可见第一个 `|` 在 `if(...){ ... }` 体内（`... -Directory | Where-Object {...}`），foreach 体未闭合；历史七周 0 真违规 |
| 其余 12 条 | 0 | 零命中 | rg-wildcard-path / rg-glob-after-path / call-grfal-fake-flag / js-destructure-shell / git-push-protected-dev / ps-convertfrom-csv-x3tsv / magick-not-installed / exec-tty-true / jenkins-anon-build / trino-raw-schema / ps-inline-git-in-expr / clientpy-fake-iface |

## TOP 再犯（已扣除闸门误判与错挂）

| 卡行 | 本周计入 | 累计 | 明细 |
|---|---|---|---|
| （全部） | 0 | 不变 | 唯一条目是误拦，不计 |

## 动作（本次已执行）

- 卡头：合并记录追加 10-23 窗口；逾期天数 42→49；误拦累计 259→260；待批补丁指针改为 `_20261023.md`。
- 卡行：foreach 行追加本窗口误拦说明（累计不增）；跨层引号行本周计数归零（10-16 明细保留）。卡 96→96 行（≤100）。
- 待批补丁滚动为 `scripts\PENDING_GATE_PATCH_20261023.md`（1016 版原文 + 本周横幅）。
- README：当前待批节更新（49 天 / 260 次 / 九份 md5 一致）。
- checkpoint → `merged_through_line=1994`。
- KB 周报 `_latest.md` + `_2026-10-23.md` 归档已写（新鲜度闸门）。
- **未改闸门**（无头会话无权写 `~\.codex\hooks\`，且缺陷规则未修期间不新增规则）。

## 升级候选（周再犯≥3 且可正则化）

- **无。** 真实信号 0 条；缺陷闸门未修期间按硬口径不新增闸门。

## 观察名单（周 2-3 次，任一破 3 下周进卡/闸门）

- 沿用上周四项（复杂单行 PS 聚合括号不配平 / Select-String 路径当正则 / GRFal 模型容量不足 / worktree 盘点类作业是 foreach 误拦主要来源），本周均 0 次。
- 新增一个误拦来源形态：「`foreach + if(Test-Path){ ... | Where-Object }`」的目录探查，和 worktree 盘点是同一类（体内嵌套管道）。

## 下周必做

1. 第 0 步 md5 复查；仍为 90c1f1d0 则补丁进入第 56 天，继续当头条。**建议人工这周就做最小止血**（注释两行三元组）。
2. 装完后重测 foreach / rg 真频次，核验 `gate_matcher_selftest.py` 18 条全绿。
3. 调度 prompt `~\.claude\scripts\codex_lessons_distill_prompt.txt` 仍是 08-10 旧流程（第 5 周，mtime 仍 08-10），待人工改为指向 `scripts\README_distill.md`。
4. 作业量连续骤降（14→1）：若下周仍 <5 条，考虑把周蒸馏改为双周，或窗口 <5 条时只做第 0 步 + 核验。
