# Codex LESSONS 周蒸馏报告 — 2026-11-20

## 口径与窗口

- 窗口：REPEAT_LOG 第 2932-3454 行，共 523 条（lesson 197 / lint 54 / errata 272），日期 11-13 晚 ~ 11-20。上周 361 条，作业量回到高位，11-19、11-20 两天就占 326 条。
- 快照：`reports\_repeatlog_snapshot_20261120.jsonl`（16:00 冻结，3454 行），全程只读快照。
- 归行口径：看 note 不看 key；同日同 note 的重复条目只计 1 次（本周去重 12 条）；lint 先过闸门体检再计。
- 卡在两次蒸馏之间无人手改（mtime 仍是 11-13 16:06），蒸馏前备份在 `reports\_LESSONS.md.bak-20261120`。闸门当日备份 `cmd_lint_gate.py.bak-20261120` 已做。
- 分项数字按 note 关键词分桶后人工复看得出，带「约」的是估计值，误差在 ±3 以内。

## 头条

1. **闸门补丁第 77 天未落地**。md5 仍是 90c1f1d0，与 09-04 起的十二份备份一致。本周 54 次 lint 里 51 次是误拦（`rg-glob-after-path` 45、`ps-foreach-pipe` 6），误拦率 94%，十一周累计 458 次。待批补丁已滚动为 `scripts\PENDING_GATE_PATCH_20261120.md`，最小止血仍是注释掉这两条三元组。
2. **AGENTS.md 死路径还没改，本周再犯约 45 次（上周 33）**。`C:\Users\linkang\AGENTS.md` mtime 仍是 07-20，8 处 `.Codex\` 路径照旧，现在连媒体 worker 子进程也在照读。这是本周第二大单一来源，改一个文件就能消掉。
3. **新工具 AWM（远端机器作业）一周撞了约 45 次参数坑**，其中「`--queue-timeout` 要和 `--wait` 一起传、`--wait` 只等环境不等空槽」约 19 次，同一句话被不同窗口反复写成 errata。查了 `~\.claude\skills\awm\SKILL.md`：只在「等安装」例子里写了这对参数，没写约束——这是上游文档缺口，已列为 README 第三项待人工。卡上新增 AWM 行先兜住。

## 闸门逐条体检（13 条 RULES）

| 规则 | 本周命中 | 判定 | 依据 |
|---|---|---|---|
| `rg-glob-after-path` | 45 | **全部误拦** | 45/45 条 note 的路径段无通配符；含 `*` 的 5 条，`*` 都在正则模式里（如 `CreateInstance.*\(`），脚本逐条核过 |
| `ps-foreach-pipe` | 6 | **全部误拦** | 6/6 管道在 foreach 体内的 if/try 体或括号表达式里 |
| `rg-wildcard-path` | 3 | 真违规 | `GMDebug*.cs`、`UIActvMain*.cs`、`dnfile*` |
| 其余 10 条 | 0 | 已收住 | call-grfal-fake-flag / js-destructure-shell / git-push-protected-dev / ps-convertfrom-csv-x3tsv / magick-not-installed / exec-tty-true / jenkins-anon-build / trino-raw-schema / ps-inline-git-in-expr / clientpy-fake-iface |

- 本周零自责条目。
- 新疑点 1 条：11-20 errata「CLI 禁用参数出现在禁止说明文本里仍被 lint 误拦」（第 3443 行），疑似 `call-grfal-fake-flag` 在说明文字里命中参数名。窗口内没有该规则的 lint 记录，样本只有 1 条，先记观察。
- 另一个 hook（GUI 实施门禁）误拦约 15 次（上周约 19）：只读回归、媒体抽帧质检、准备检查脚本被当成界面修改，以及迟到派送清空 manifest 关联 3 次。不计入卡。

## TOP 再犯（已扣除闸门误判与错挂，按 note 归行）

| 排名 | 卡行 | 本周 | 累计 | 备注 |
|---|---|---|---|---|
| 1 | 非工作区路径先验证 | 约 85 | ×345 | 连续四周第一。压缩/恢复上下文后沿用摘要路径约 20、按相邻命名猜约 15、多根夹带 6 |
| 2 | AGENTS 死路径（memory 真源行） | 约 45 | ×120 | 见头条 2；该 key 下另有约 6 条是普通猜路径，已改记到第 1 行 |
| 2 | AWM CLI（新） | 约 45 | ×45 | 见头条 3 |
| 4 | 编码 | 约 27 | ×116 | 媒体 worker / GRFal 轮询子进程读 ffprobe 输出没写 UTF-8 约 18 |
| 5 | 读结构化产物先核形状 | 约 25 | ×42 | list/dict 混用、可空字段、单行大 JSON 按行读 |
| 6 | 跨层引号/转义 | 约 20 | ×187 | PS 内联 Python 约 14 |
| 7 | 交付前自验 | 约 12 | ×23 | 10 条原挂在「先做 > 准备」行，见下 |
| 8 | X3 TSV 表头 | 约 10 | ×79 | |
| 9 | apply_patch 前重读 | 约 9 | ×50 | |
| 10 | Unity 重编译/Play 窗口期 | 约 8 | ×72 | |
| 11 | 异步落盘竞态 | 7 | ×25 | 含 exec 会话结束后还去 poll 4 次（已并入本行说明） |
| 11 | 稀疏 worktree | 约 7 | ×59 | `sparse-checkout add --no-cone` 3 次 |

真实信号合计约 440 条（非 lint 去重后 457 条，扣 GUI 门禁噪声约 15、与 lint 重复的 lesson 1、加真违规 lint 3）。

**错挂发现**：「先做 > 做太复杂的准备」行本周吃进 12 条 lesson，其中 10 条是自验漏项被 leader/用户退回（缩略主体过小、对比度只验底板、动作只验一段、返场同英雄同题材冲突等），方向和行文正好相反。已改记到「交付前自验」行，并在「先做」行加了一句：最简路径砍的是额外证据，不砍交付物本身的肉眼自验。

## 动作（本次已执行）

1. 卡：按上表更新 28 行的累计与本周说明；其余带周计数的行归零。卡仍为 100 行。
2. 卡头：合并记录加 11-20 一条；补丁逾期改为第 77 天、十一周累计 458 次；补丁文件名指向 20261120；foreach 行与 rg -g 行补上本周误拦数。
3. 新增 1 行「AWM CLI 先读 --help 再拼参数」（6 个子坑，见卡）。
4. 「异步产物落盘竞态」行补上 exec 会话结束后不再 poll / write_stdin（本周 4 次：3004、3207、3302、3339 行），不单独成行。
5. 「稀疏 worktree」行补上 `sparse-checkout add` 不吃 `--no-cone`（本周 3 次：3101、3226、3425 行）。
6. 为保持 100 行，把两条子代理行合并成一行（新累计 ×19）。原文：

   > - **指定 agent_type（task-checker/media-worker/l1-checker）必须 `fork_turns=none`**，任务文本自包含（路径/口径/验收点全写进去）。(×12)
   > - media-worker 只传 TASK_ID + SKILL_ROOT；「首帧→视频」链路首帧确认后**必须检查视频任务已派发**；中断恢复按三查（list_agents + task.result + history.jsonl）。(×7；本周再犯 0)

7. 待批补丁滚动为 `scripts\PENDING_GATE_PATCH_20261120.md`；README「当前待批」节同步，并加了第三项待人工（awm 文档补约束）。
8. checkpoint 写到第 3454 行；KB 周报两份已写。
9. 没有改闸门（无头会话无权限），没有改 AGENTS.md 和 awm skill 文档（不在本任务写盘范围，留给人工）。

## 升级候选（周再犯≥3 且可正则化）

空。缺陷规则未修期间不新增闸门。补丁落地后按优先级评估：

- `awm ...--queue-timeout` 不带 `--wait`：本周约 19 次，可正则化，误伤面小。首选。不过先补文档可能就够了。
- `awm ...--no-source` 同时带 `--workspace`：本周 4 次，可正则化。
- `git sparse-checkout add ... --no-cone`：本周 3 次，可正则化。

## 观察名单（周 2-3 次，任一破 3 下周进卡/闸门）

- GitLab 新建 MR 后立即校验 diff，遇到异步计算还没出结果：2 次（3161、3358 行）。
- GIF 固定色板再量化仍会改动已有像素颜色：2 次（3228、3284 行）。
- Windows 证书吊销列表离线导致 GitHub 官方源下载失败：2 次（3047、3100 行）。
- Blender 导入的骨骼辅助网格参与取景/渲染：2 次（3193 行 + key 同名 1 条）。
- 上周观察项：pre_push_check 远端 ref 0 次、视频末帧取空 0 次、本地服还原漏 Hotfix 0 次、凭证脱敏 1 次（已计入卡行）。

## 下周必做

1. 第 0 步照旧：md5 比对。补丁若仍未落地，报告头条继续写逾期天数和累计误拦。
2. 看 AGENTS.md 是否已改；改了的话 memory 真源行应降到个位数，届时把行内的临时处理说明删掉。
3. 看 awm SKILL.md 是否补了约束；AWM 行下周应明显下降，若仍有十次以上且补丁已落地，就把 queue-timeout 那条上闸门。
4. 「先做 > 准备」行措辞会吸走自验类 lesson，下周看加的那句话之后错挂是否下降；不降就改行首措辞。
5. 调度 prompt 仍是 08-10 旧版（第 9 周），待人工改成指向 README。
