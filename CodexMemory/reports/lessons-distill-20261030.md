# Codex LESSONS 周蒸馏报告 — 2026-10-30

## 口径与窗口

- 窗口 = REPEAT_LOG 第 **1995-2156** 行，共 **162** 条（lesson 39 / lint 51 / errata 72），日期 10-29（80 条）、10-30（82 条）。按行号切。
- 开工即冻结快照 `reports\_repeatlog_snapshot_20261030.jsonl`（2156 行），全程只读快照；闸门备份 `cmd_lint_gate.py.bak-20261030`、卡备份 `reports\_LESSONS.md.bak-20261030`、checkpoint 备份 `reports\_checkpoint.bak-20261030` 已做。
- 第 0 步：闸门 md5 = `90c1f1d0d49d279b7d7cfb33967ff19e`，与 .bak-0904 一致 → **09-04 补丁仍未装（第 56 天）**。
- `gate_audit.py <快照> --from 1994`（checkpoint 原值）。
- 口径：lint 先过闸门体检再计入卡行；看 note 不看 key；同一事件的 lesson+errata 重复记录只计 1 次；缺陷闸门未修期间不新增闸门；自称违反闸门规则但当日只有误拦的条目不计（口径 6）。
- 注意：卡在本次蒸馏前已被他人（10-30 11:54）加了 4 行（接手先读前人产物 / 交付前自验分栏汇报 / GUI 禁截图试坐标 / Unity 桥接调用合并），卡由 96 行变 100 行。本次保留这 4 行，只给其中 2 行按 note 加计数。

## 头条：补丁逾期第 56 天；作业量回升后误拦立刻回到 48 次/周

- 作业量从上周 1 条回升到 162 条，lint 51 次里 **48 次（94%）是两条缺陷规则误拦**：`rg-glob-after-path` 44、`ps-foreach-pipe` 4。**八周累计误拦 308 次**。
- 这证实了口径 7：前两周误拦低是因为活少，不是规则好了。
- 自责条目复发：10-29 有 5 条 lesson/errata 自称 foreach 接管道失败，同日 3 次 foreach lint 都是误拦，按口径 6 不计。
- 最小止血仍是把两条三元组注释掉（fail-open），见 `scripts\PENDING_GATE_PATCH_20261030.md`。
- 真实信号的最大头是「路径未验证就用」：25 次独立事件，占本周真实再犯约三分之一。这类是语义问题，正则拦不住。

## 闸门逐条体检（13 条 RULES）

| 规则 | 命中 | 判定 | 依据 |
|---|---|---|---|
| `rg-glob-after-path` | 44 | 误拦（规则本身错） | 44 条 note 的路径段全无 `*`（4 条含 `*` 的都在正则模式 `.*` 里，不在路径里）；09-04 已实测 `-g` 位置无所谓 |
| `ps-foreach-pipe` | 4 | 误拦（规则缺陷） | 2 条可见管道在体内（`$cells | Where-Object {...} |`、`[pscustomobject]@{...} |`），2 条 note 截断在 160 字符；历史八周 0 真违规 |
| `rg-wildcard-path` | 2 | 真违规 | 10-29 `rg --files -g ... C:\x3-project\server\CenterServer*`；10-30 一条 note 截断，闸门在完整命令上命中 |
| `jenkins-anon-build` | 1 | 真违规 | ` buildWithParameters` 直触 |
| 其余 9 条 | 0 | 零命中 | call-grfal-fake-flag / js-destructure-shell / git-push-protected-dev / ps-convertfrom-csv-x3tsv / magick-not-installed / exec-tty-true / trino-raw-schema / ps-inline-git-in-expr / clientpy-fake-iface |

## TOP 再犯（已扣除闸门误判与错挂，按 note 归行）

| 卡行 | 本周计入 | 累计 | 明细 |
|---|---|---|---|
| 非工作区路径先验证 | 25 | 90→115 | 猜 X3 TSV/UI/TFW/server 子目录、过期 gdconfig 路径、压缩恢复后再猜可选路径、交接文件未定位就读 |
| 跨层引号/转义 | 8 | 126→134 | PS 传 SQL / settings JSON 双引号被拆、反斜杠正则、C# 路径触发 Python 转义 |
| X3 TSV 表头多行 | 5 | 32→37 | 历史行列宽不统一、多行表头、splitlines、新行沿用旧列宽 |
| 稀疏 worktree 整链展开 | 5 | 6→11 | 未物化、子模块 skip-checks、ProtoGen 目录、钩子依赖、未检出文档 |
| 编码 | 3 | 67→70 | GBK 打印俄文/emoji、subprocess 未显式 UTF-8 |
| X3 i18n 追加行与 --changed 审计（**新行**） | 3 | 3 | 10-29 两次、10-30 一次 |
| 其余 2 次的行 | 各 2 | | memory 真源、apply_patch 锚点、helper 猜签名（Unity 命名空间）、git 子命令参数、接手先读前人产物、隔离 worktree、Unity 窗口期、MCP eval |
| 1 次的行 | 各 1 | | call_grfal、GitLab token、Jenkins（lint 真违规）、ExportTable、GUI 布局、Datain 表名、rg 通配符路径 +2（lint 真违规） |

不计：foreach 相关 lesson/errata 5 条（误拦下游）；同一事件被重复记录的 4 条（第 2091、2099、2132-2133 行）。

## 动作（本次已执行）

- 卡头：合并记录追加 10-30 窗口；逾期 49→56 天；误拦累计 260→308；待批补丁指针改为 `_20261030.md`。
- 卡行：21 行按 note 加计数（见上表）；foreach 行追加本窗口误拦说明（累计不增）。
- **新增 1 行**「X3 i18n 新 key 独立追加 + --changed 审计先按新增 key 过滤」（本周 3 次，新坑第 2 次即进卡）。
- **移出 1 行**以守住 100 行上限：「保留字：循环变量别用 `$PID/$HOME/$HOST`；函数名避开 `data/filter/class`。(×2)」，累计仅 2 次且长期零再犯。原文留在本报告。
- 卡 100→100 行（≤100）。
- 待批补丁滚动为 `scripts\PENDING_GATE_PATCH_20261030.md`（1023 版原文 + 本周横幅）。
- README：当前待批节更新（56 天 / 308 次 / 十份 md5 一致）。
- checkpoint → `merged_through_line=2156`。
- KB 周报 `_latest.md` + `_2026-10-30.md` 归档已写（新鲜度闸门）。
- **未改闸门**（无头会话无权写 `~\.codex\hooks\`，且缺陷规则未修期间不新增规则）。

## 升级候选（周再犯≥3 且可正则化）

- **无。** 「路径先验证」25 次、「跨层引号」8 次都是语义型，正则拦不住；按硬口径缺陷闸门未修期间也不新增闸门。
- 「路径先验证」连续高发，建议在提示词层加强：把卡上这一行挪到开工注入的最前面（`inject_lessons.py`），需人工决定。

## 观察名单（周 2-3 次，任一破 3 下周进卡/闸门）

- 凭证脱敏：Datain 502 异常回显带 API key 的 URL、读 Jira 记忆时漏脱敏 curl 行内凭证（2 次）。**这是安全问题，建议人工优先看**。
- worktree/临时目录删除被自动策略拒绝（2 次）、worktree 清理只核 Git 登记未核实删（2 次）。
- Jolt 导配置别名迁移导致旧验证脚本/快捷脚本失效（2 次）。
- GitLab API 语义：approvals 404 ≠ 无审批、旧版 Draft 标题 ≠ work_in_progress（2 次）。
- 复杂单行聚合括号不配平：10-16 一次，本周 functions 编排闭括号缺失一次（累计 2）。
- Git LFS：指针字节与工作区原图直接比较、worktree 初始化 LFS 覆盖团队钩子（各 1）。

## 下周必做

1. 第 0 步 md5 复查；仍为 90c1f1d0 则补丁进入第 63 天，继续当头条。**本周作业量恢复后误拦 48 次/周，建议人工这周就做最小止血**（注释两行三元组）。
2. 装完后重测 foreach / rg 真频次，核验 `gate_matcher_selftest.py` 18 条全绿。
3. 调度 prompt `~\.claude\scripts\codex_lessons_distill_prompt.txt` 仍是 08-10 旧流程（第 6 周），待人工改为指向 `scripts\README_distill.md`。
4. 卡已到 100 行上限，下周再有新坑要先决定移出哪行。候选：×2-×3 且长期零再犯的行（正式产物归档、双形态角色出图）。
5. 上周「作业量 <5 条改双周」的提议撤回：本周 162 条。
