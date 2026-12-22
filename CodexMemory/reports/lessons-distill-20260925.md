# Codex LESSONS 周蒸馏报告 — 2026-09-25

## 口径与窗口

- 窗口 = REPEAT_LOG 第 **1907-1961** 行，共 **55** 条（lesson 6 / lint 42 / errata 再犯 7），日期 09-18 → 09-24。按行号切，不按日期切。
- 开工即冻结快照 `reports\_repeatlog_snapshot_20260925.jsonl`（1961 行），全程只读快照；闸门当日备份 `cmd_lint_gate.py.bak-20260925` 已做。
- 第 0 步：闸门 md5 = `90c1f1d0d49d279b7d7cfb33967ff19e`，与 .bak-0904 / .bak-0918 / .bak-0925 四者一致 → **09-04 补丁仍未装**。
- 口径：lint 先过闸门反向体检再计入卡行；看 note 不看 key；缺陷规则未修期间不新增闸门。

## 头条：补丁逾期第 21 天，本周 lint 95% 是误拦

| 规则 | 本周命中 | 体检结论 | 计入卡？ |
|---|---|---|---|
| `rg-glob-after-path` | 31 | 31/31 均为「路径无通配符 + -g 后置」合法命令（脚本扫全部 note，路径段 0 处含 `*`）→ **误拦** | 否 |
| `ps-foreach-pipe` | 9 | 9/9 逐条读 note 均为 foreach 体**内部**的合法嵌套管道（Where-Object / ForEach-Object / `[pscustomobject]@{...}`）→ **误拦** | 否 |
| `ps-inline-git-in-expr` | 2 | `(git -C ... merge-base ...; ...` —— pwsh 实测 `(git --version; 1)` 报 ParserError → **真违规** | 是 |

- 误拦 40 / 42 = **95%**；三周累计误拦 **239 次**（129 + 70 + 40）。
- 下游假账：确定 3 条（1908 rg lesson「glob 参数顺序错误」、1921 / 1924 errata「rg glob 参数位置触发闸门」——1924 还错挂到 foreach 文件）；
  疑似 5 条（1910 / 1946 errata + 1936 / 1944 / 1947 lesson，自称「foreach 接管道解析失败」，与同日误拦紧邻，不计）。
- 合计 43-48 / 55 条（78%-87%）为缺陷闸门的产物；**真实信号仅 7 条**。
- 速率：本周 40 次误拦 ≈ 5.7 次/天，比上两周（≈5 次/天）没有下降——零作业日不代表收敛。

## 闸门逐条体检（13 条 RULES）

- 有命中 3 条：见上表。`ps-inline-git-in-expr` 保留（真违规且正则准确）。
- 零命中 10 条：rg-wildcard-path / call-grfal-fake-flag / js-destructure-shell / git-push-protected-dev / ps-convertfrom-csv-x3tsv / magick-not-installed / exec-tty-true / jenkins-anon-build / trino-raw-schema / clientpy-fake-iface —— 提示层已收住，别删。
- 注意 `rg-wildcard-path` 上窗口 12 次真违规、本窗口 0 次：一周样本太小，下周再看。

## TOP 再犯（已扣除闸门误判）

| # | 卡行 | 本周真实次数 | 来源（看 note 判定） |
|---|---|---|---|
| 1 | 跨层引号/转义（PS 表达式内嵌 git + 分号、`stash@{0}` 未加引号） | 3 | lint 1929 / 1941 + lesson 1932（原错挂在 helper 行） |
| 2 | git 子命令参数禁跨命令迁移（本周新拆行） | 1 | errata 1931 git lfs fetch dry-run 误传 ref |
| — | 其余 3 条真实信号均为孤例新坑 | 各 1 | 见观察名单 |

没有任何规则的真实周再犯 ≥3（跨层引号行 3 次里 2 次已由现役闸门拦下）。

## 动作（本次已执行）

1. 冻结快照 + 闸门当日备份（`cmd_lint_gate.py.bak-20260925`）。
2. 卡 95 → 96 行：卡头合并说明/逾期天数/补丁指针更新；foreach 行本周 9 次标误拦不计；rg 行 -g 位置子条补上本周 31 次；跨层引号行 ×120 → ×123。
3. **拆「自建 helper 禁猜签名」行**（连续三周待办）：把「git 子命令参数禁跨命令迁移」一句拆成独立行（×1 起计，本周 git lfs fetch 1 次），历史 ×79 留在原行。
4. 陈旧的「本周再犯 N」全部归零，只保留本窗口实测值。
5. 待批补丁滚动为 `scripts\PENDING_GATE_PATCH_20260925.md`（0918 原文 + 本周横幅 + 「最小止血 = 注释掉两条三元组」）。
6. **查明 09-11 漏跑原因**：`_codex_distill_log.txt` 两次尝试均为「You've hit your weekly limit」——Claude 周额度耗尽，不是调度失灵。
7. **查明「每周都有同日二次进场」的来源**：包装脚本 `codex_lessons_distill.ps1` 的新鲜度闸门只认 `KB\_自动流水\Codex蒸馏\Codex蒸馏周报_latest.md` 首行日期，该文件 08-14 后无人写 → 每周判 FAILED 自动重跑。本次已写该文件 + 归档，README 新增「调度层」节。
8. checkpoint → `merged_through_line=1961`。健康检查：inject_lessons SessionStart 在位 ✓；handoffs 383M（<500MB）✓；errata\open\ 1080 个文件。

## 升级候选（周再犯≥3 且可正则化）

**空。** 缺陷闸门未修期间按硬口径不新增闸门；本周也没有达到门槛的真实信号。

## 观察名单（周 2-3 次，任一破 3 下周进卡/闸门）

- PS 空分支输出直接 `.Trim()` 导致变量沿用上一轮值（errata 1909）—— 1 次
- Seedance 弱动作被误判为模型问题（lesson 1918，错挂在 call_grfal 行）—— 1 次
- Pillow 打开图片后直接 rename，Windows 文件被占用（errata 1937，错挂在 TTC 字体文件）—— 1 次
- 新拆的 git 子命令行 —— 1 次，观察 errata_add 能否把新条目挂到新行而不是旧的泛行

## 下周必做

1. 第 0 步照旧：`md5sum` 比对闸门。**仍是 90c1f1d0 就到第 4 周**——建议人工至少做「最小止血」（注释掉两条三元组），装不装新匹配器可以之后再说。
2. 人工把 `~\.claude\scripts\codex_lessons_distill_prompt.txt` 改成指向 `scripts\README_distill.md`（现在的 prompt 还是 08-10 的旧 open\ 流程）。
3. 若补丁已装：重测 foreach / rg 真实频次，核实两行历史累计是否需要回冲。
4. 看新拆 git 行本周是否有条目挂进去（验证 errata_add 的归属）。
5. 额度耗尽会导致整周漏跑：考虑把调度挪离周额度紧张的时段，或在日志 FAILED 时发通知。
