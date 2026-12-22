# Codex LESSONS 周蒸馏报告 — 2026-10-02

## 口径与窗口

- 窗口 = REPEAT_LOG 第 **1962-1967** 行，共 **6** 条（lesson 3 / lint 3 / errata 再犯 0），日期 09-28 → 10-02。按行号切，不按日期切。
- 开工即冻结快照 `reports\_repeatlog_snapshot_20261002.jsonl`（1967 行），全程只读快照；闸门当日备份 `cmd_lint_gate.py.bak-20261002`、卡备份 `reports\_LESSONS.md.bak-20261002` 已做。
- 第 0 步：闸门 md5 = `90c1f1d0d49d279b7d7cfb33967ff19e`，与 .bak-0904 / 0918 / 0925 / 1002 五份一致 → **09-04 补丁仍未装（第 28 天）**。
- 口径：lint 先过闸门反向体检再计入卡行；看 note 不看 key；缺陷规则未修期间不新增闸门。

## 头条：补丁逾期第 28 天；本周 lint 3/3 全是误拦，真实信号 0

| 规则 | 本周命中 | 体检结论 | 计入卡？ |
|---|---|---|---|
| `ps-foreach-pipe` | 2 | 两条 note 都是 foreach 体**内部**的 `$ps | Where-Object {...}`（第二条还包在 `$hits=@(...)` 里），体的真闭合 `}` 尚未出现 → **误拦** | 否 |
| `rg-glob-after-path` | 1 | `rg --files <目录1> <目录2> -g`，路径段无通配符 → 规则本身错（09-04 已实测）→ **误拦** | 否 |

- 误拦 3 / 3 = **100%**；四周累计误拦 **242 次**（129 + 70 + 40 + 3）。
- 3 条 lesson（1962 / 1963 / 1967）全挂在卡上 foreach 行，note 只有「foreach 语句块误接管道 / 直接接管道导致解析错误」，被截断看不到命令。
  09-28、10-01 两天**没有任何 foreach lint**——真违规的写法会先被闸门拦下（旧正则只多拦不漏拦，除 09-04 记过的 1 处），所以这两条更像是读了卡后自我归咎；1967 与同日 2 次误拦紧邻，判为误拦下游。**都不计入卡**，列观察名单。
- **作业量骤降**：本窗口 6 条/周，上周 55、再上周 126。误拦绝对数低是因为 Codex 这周几乎没干活，**不是规则修好了**——按上周 5.7 次/天的速率，作业量一恢复假账就回来。

## 闸门逐条体检（13 条 RULES）

- 有命中 2 条：见上表，均为待批补丁里的两条缺陷规则。
- 零命中 11 条：rg-wildcard-path / call-grfal-fake-flag / js-destructure-shell / git-push-protected-dev / ps-convertfrom-csv-x3tsv / magick-not-installed / exec-tty-true / jenkins-anon-build / trino-raw-schema / ps-inline-git-in-expr / clientpy-fake-iface —— 本周样本太小，零命中不说明问题，别删。

## TOP 再犯（已扣除闸门误判）

本周无真实再犯。没有任何卡行需要加计数。

## 动作（本次已执行）

1. 冻结快照 + 闸门当日备份 + 卡备份。
2. 卡 96 → 96 行：卡头合并说明 / 逾期天数（28 天）/ 累计误拦（242）/ 补丁指针更新；foreach 行、rg -g 位置子条补本周误拦记录（不计入累计）；跨层引号行、git 子命令行上周的「本周再犯 N」归零。
3. 待批补丁滚动为 `scripts\PENDING_GATE_PATCH_20261002.md`（0925 版原文 + 本周横幅）；README「当前待批」节同步。
4. checkpoint → `merged_through_line=1967`。
5. KB 周报 `Codex蒸馏周报_latest.md` + `Codex蒸馏周报_2026-10-02.md` 已写（包装脚本新鲜度闸门依赖它，不写会自动重跑第 2 次）。
6. 调度 prompt `~\.claude\scripts\codex_lessons_distill_prompt.txt` 仍是 08-10 版（mtime 未变）——上周的人工待办未做。

## 升级候选（周再犯≥3 且可正则化）

**空。** 缺陷闸门未修期间按硬口径不新增闸门；本周也没有任何真实信号。

## 观察名单（周 2-3 次，任一破 3 下周进卡/闸门）

- foreach 行的「无 lint 对应的 lesson」—— 本周 2 条（09-28 / 10-01）。下周若继续出现且无 lint，说明是卡上措辞诱发的自我归咎，而不是真犯错，考虑把卡行改成「被拦到先查是不是体内嵌套」的口吻。
- 上周的 3 条孤例（PS 空分支 `.Trim()`、Seedance 弱动作误判、Pillow 打开后 rename）—— 本周 0 次。
- 新拆的 git 子命令行 —— 本周 0 条挂入，errata_add 归属尚无法验证。

## 下周必做

1. 第 0 步照旧：`md5sum` 比对闸门。**仍是 90c1f1d0 就到第 5 周**。最小止血只需注释掉两条三元组。
2. 人工把调度 prompt 改成指向 `scripts\README_distill.md`（第 2 周提醒）。
3. 若补丁已装：重测 foreach / rg 真实频次，核实两行历史累计要不要回冲。
4. 作业量若仍是个位数：考虑把周蒸馏改成双周，或窗口 <20 条时只出核验不改卡。
