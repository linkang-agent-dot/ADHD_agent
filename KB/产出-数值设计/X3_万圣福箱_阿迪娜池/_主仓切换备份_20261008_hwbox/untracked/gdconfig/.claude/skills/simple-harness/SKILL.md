---
name: simple-harness
description: >
  编排和执行复杂的长任务。通过 Python 脚本启动多个 CLI 子进程（Claude Code CLI 或 Codex CLI agent），
  实现需求分析→验收标准→任务分拆→并发执行→审计验收→归纳总结的完整 6 阶段流程。
  当用户提到"长任务"、"大任务"、"复杂任务"、"多步骤任务"、"long mission"，
  或描述了一个需要拆分成多个独立子任务并行执行的工作时触发。
  即使用户只是说"这个任务比较大"或"需要分几步来做"，也应触发此技能。
---

# Simple Harness — 复杂长任务编排

> **`<skill-path>` 替换规则:** 本文档中所有 `<skill-path>` 占位符必须替换为本技能的实际安装路径。
> 该路径即本文件 (SKILL.md) 所在的目录，通常为 `.claude/skills/simple-harness`。
> 在执行任何 bash 命令前，请先确认并替换。

通过 Python 编排多个 CLI 子进程（默认 Claude Code CLI；配置 `cli_type=codex` 时使用 Codex CLI），实现 6 阶段流程:

```
Phase 1: 需求确认 → Phase 2: 验收标准 → Phase 3: 任务分拆
    → Phase 4: 并发执行 → Phase 5: 审计验收 → Phase 6: 归纳总结
```

Phase 1-3 由你（主 agent）与用户交互完成。Phase 4-6 由 Python 编排器自动执行。

**宣告:** "我正在使用 simple-harness 技能来编排这个复杂任务。"

---

## Hook 重入机制

如果 SessionStart hook 注入了 `[Simple Harness] 检测到未完成的长任务` 消息，说明有上次未完成的任务。立即询问用户是否恢复，如果是，执行:

```bash
python <skill-path>/scripts/orchestrator.py --mission-dir .simple-harness --phase resume --work-dir <cwd>
```

> **向后兼容:** 运行时数据目录默认为 `.simple-harness`，同时也支持旧版 `.long-mission` 目录名（如检测到 `.long-mission` 存在而 `.simple-harness` 不存在，则自动使用 `.long-mission`）。

---

## Phase 1: 需求确认

**目标:** 与用户充分沟通，确认清楚需求，落地成文档。

**步骤:**

1. 仔细阅读用户的任务描述
2. Confirm key details with the host-supported question mechanism (scope, constraints, expected outputs; Codex CLI does not require an AskUserQuestion tool).
   - Also ask whether to enable cross-audit mode (`cross_audit_cli`): one CLI does worker execution while the other CLI performs audit/checker review. Default is disabled unless the user opts in.
3. 初始化任务目录和状态:

```bash
# 创建目录
mkdir -p .simple-harness/requirements .simple-harness/acceptance .simple-harness/tasks .simple-harness/summary
```

4. 将确认后的需求写入 `.simple-harness/requirements/requirement.md`
   - 格式参考: `<skill-path>/references/doc-formats.md`
5. 将用户原始输入写入 `.simple-harness/requirements/user-input.md`

**检查点（MUST）:**
- `.simple-harness/requirements/requirement.md` 存在且非空
- 用户已明确确认需求

**然后:** 初始化 mission.json:

```python
# 在 Python 中或通过 Bash 调用
import sys; sys.path.insert(0, '<skill-path>/scripts')
from state_manager import MissionState
state = MissionState('.simple-harness')
config = {
    # Set from the user's Phase 1 answer. Keep false unless the user opts in.
    "cross_audit_cli": False,
    # Optional examples:
    # "cli_type": "codex",
    # "audit_cli_type": "claude",
    # "audit_cli_path": "/absolute/path/to/audit-cli",
}
state.init_mission(work_dir='<cwd>', config=config)
state.advance_phase('REQUIREMENTS')
```

---

## Phase 2: 验收标准

**目标:** 分析需求，反推验收标准，主动收集调用方的工作目标和自定义验收要求，向用户确认，收集铁律。

**核心原则:** 审计 agent 的验收依据不仅来自你分析出的标准，更需要调用方（用户）明确的工作目标和验收期望。只靠你自己推导的标准容易遗漏调用方真正关心的维度。

**步骤:**

1. 阅读 `.simple-harness/requirements/requirement.md`
2. 分析需求，列出验收标准（功能验收 + 质量验收）
3. Proactively collect caller goals and custom acceptance criteria with the host-supported question mechanism:
   - "对于这次任务，你最核心的工作目标是什么？审计时最看重哪些维度？"
   - "你是否有额外的验收标准或验收文档？可以直接告诉我路径，或口头描述。"
   - "是否有需要补充的'铁律'？"
   - 常见铁律示例: "禁止用 Python 脚本糊弄了事"、"必须实打实分析相关代码"、"必须脚踏实地实现目标"
4. 将验收标准写入 `.simple-harness/acceptance/criteria.md`
5. 将铁律写入 `.simple-harness/acceptance/iron-rules.md`
6. **如果调用方提供了额外的工作目标或自定义验收文档:**
   - 将调用方的工作目标写入 `.simple-harness/acceptance/objectives.md`
   - 如果调用方提供了验收文档（路径或内容），复制/写入 `.simple-harness/acceptance/custom-criteria.md`
   - 这些文件会被审计 agent 自动读取并作为额外验收依据
7. 推进阶段:

```python
state.advance_phase('ACCEPTANCE')
```

**调用方提供验收标准的两种方式:**
- **对话收集:** 你主动询问用户，将用户的回答整理成 `objectives.md` 和/或 `custom-criteria.md`
- **直接提供:** 调用方在启动任务时已经给出了目标或验收文档，直接写入对应文件

**检查点（MUST）:**
- `.simple-harness/acceptance/criteria.md` 存在且包含至少 2 条标准（默认 `criteria_min_count=2`）
- `.simple-harness/acceptance/iron-rules.md` 存在（即使为空也要创建）
- 用户已确认验收标准
- 如果调用方提供了工作目标，`.simple-harness/acceptance/objectives.md` 已写入

**criteria.md 验证关键词陷阱（坑过谁请举手）:**

`_validate_documents()` 会逐 bullet（`-` / `*` / 数字开头）做子串匹配，**每条必须含**以下关键词之一，否则 `--phase execute/resume` 直接 exit 3：

`{"验证", "验证方式", "如何验证", "检查点", "通过条件", "verify", "验收", "校验", "检查", "测试", "断言"}`

写 bullet 时建议直接用「校验/检查/验证 X」开头。常见反例：「**确认** A 不为空」「**确保** B 一致」（这两个词不在白名单）。

---

## Phase 3: 任务分拆

**目标:** 将大任务拆分成小目标，每个小目标有完整的 agent 上下文文档。

**关键原则:**
- 每个子任务必须是一个 agent 能独立完成的单元
- 拆分要合理，不能让单个 agent 觉得工作量很大
- 公共上下文单独一个文档，避免每个 agent 都要分析大量重复内容
- 每个 task 的 context.md 必须包含完整的上下文（不能假设 agent 知道其他 task 的内容）

**任务粒度铁律（违反 `add_tasks` 直接 ValueError 拒绝）:**

| 约束 | 默认值 | 配置项 |
|---|---|---|
| 单 task 的 `output_files` 上限 | 3 | `max_output_files_per_task` |
| 单 task 的 `input_files` 上限 | 10 | `max_input_files_per_task` |
| 总产物 ≥ 6 时强制至少 N 个 task | N=3 | `min_tasks_when_outputs_above` |

**为什么要强制：** 实测发现单 task 塞 9 个产物时 worker 反复"挑 1-2 个文件就交工"，redo 9 次都通不过审计——本质是单 task 认知负载过载。粒度切细后，按 `max_concurrent_workers=3` 自然并发，单 task 短而独立，审计也独立。

**正反例:**
```python
# ❌ 9 个产物塞一个 task → ValueError
{"id": "task-001", "output_files": [
    "validate_a.py", "validate_b.py", ..., "validate_i.py"]}

# ✅ 拆成 3 个 task，每个 ≤3 个产物（且语义相关）
{"id": "task-001", "output_files": ["validate_a.py", "validate_b.py", "validate_c.py"]}
{"id": "task-002", "output_files": ["validate_d.py", "validate_e.py", "validate_f.py"]}
{"id": "task-003", "output_files": ["validate_g.py", "validate_h.py", "validate_i.py"]}
```

**特殊场景**：单个产物文件确实需要复杂修改（比如重写一个 1000 行的核心模块），仍可单独成 task；铁律针对的是"多产物打包"，不是"工作量"。如必须放宽，在 mission config 中设 `max_output_files_per_task=99` 等同关闭。

**上下文分配判断树:**

在决定某段信息放入哪个文件时，按以下顺序判断：

```
该信息是否被 ≥ 50% 的任务使用？
  → 是：放 shared-context.md
该信息是否任务专属（仅本 task 引用的文件 / 算法）？
  → 是：放 tasks/task-NNN/context.md
该信息是否会被审计 agent 引用（验收依据）？
  → 是：放 acceptance/criteria.md
该信息是否是禁止性约束（不得做某事）？
  → 是：放 acceptance/iron-rules.md
```

> 具体正反例详见 `<skill-path>/references/doc-formats.md` "上下文分配示例" 章节

**步骤:**

1. 分析需求，规划任务拆分方案
2. Confirm the task split with the host-supported question mechanism
3. 写入公共上下文: `.simple-harness/tasks/shared-context.md`
4. 为每个任务创建目录和上下文文档:

```bash
mkdir -p .simple-harness/tasks/task-001
# 写入 .simple-harness/tasks/task-001/context.md
```

5. 在 state_manager 中注册任务:

```python
# 必须先推进到 PLANNING（add_tasks 的前置条件，颠倒顺序会 ValueError）
state.advance_phase('PLANNING')
state.add_tasks([
    {"id": "task-001", "name": "任务1描述", "depends_on": [],
     "input_files": ["Assets/Scripts/SomeFile.cs"],
     "output_files": ["Assets/Scripts/SomeFile.cs"],
     "acceptance_criteria": "针对此任务的特定验收要求（可选）"},
    {"id": "task-002", "name": "任务2描述", "depends_on": [],
     "input_files": ["Assets/Config/"],
     "output_files": ["Assets/Config/NewConfig.cs"]},
    {"id": "task-003", "name": "任务3描述", "depends_on": ["task-001"],
     "input_files": [], "output_files": []},
])
state.advance_phase('EXECUTING')
```

**input_files / output_files / acceptance_criteria 说明:**
- `input_files`: agent 需要读取的文件或目录列表（相对于项目根目录）。tempdir 模式下会复制到临时目录。
- `output_files`: agent 会修改或创建的文件或目录列表。tempdir 模式下完成后回写到项目目录。
- `acceptance_criteria`: 针对此任务的特定验收标准（可选，字符串）。会被审计 agent 作为额外验收依据，与全局的 criteria.md 共同生效。适合为不同子任务设定差异化的验收要求。
- 如果任务不需要隔离（如纯分析任务），input/output_files 可以留空。
- 支持目录级别声明（如 `"Assets/Config/"`），会递归复制整个目录。

**检查点（MUST）:**
- mission.json phase 已为 PLANNING（add_tasks 的前置条件，必须先调用 advance_phase('PLANNING')）
- `.simple-harness/tasks/shared-context.md` 存在
- 每个 task 的 `context.md` 存在且包含完整上下文
- 用户已确认任务拆分方案
- mission.json 中 tasks 列表非空

---

## Phase 4: 并发执行

**目标:** 用 Python 编排器启动配置的 CLI 子进程执行任务（Claude Code CLI 或 Codex CLI）。

**这一步由 Python 脚本自动执行，不是你手动做的。** 调用:

```bash
# 注意: 将 <skill-path> 替换为技能的实际安装路径（如 .codex/skills/simple-harness 或 .claude/skills/simple-harness）
python <skill-path>/scripts/orchestrator.py \
  --mission-dir .simple-harness \
  --phase execute \
  --work-dir <cwd>
```

**CLI 选择:**
- 默认 `cli_type` 为 `claude`，保持 Claude Code CLI 兼容，worker/advanced tier 默认仍使用 Sonnet/Opus 抽象模型。
- 设置 mission config `cli_type: "codex"`（或环境变量 `SIMPLE_HARNESS_CLI_TYPE=codex`）时，worker/audit/summary 全部通过 Codex CLI 启动；同一套抽象 tier 会由 adapter 翻译为 Codex 模型。
- Codex mapping: Sonnet abstract tier -> `gpt-5.5 low`; Opus/advanced abstract tier -> `gpt-5.5 high`; Codex path no longer uses the old 5.4 tier.
- Cross-audit mode is optional: ask the user during skill startup whether to enable `cross_audit_cli`. When enabled, `cli_type="codex"` uses Claude CLI for audit/checker, and `cli_type="claude"` uses Codex CLI for audit/checker; worker and summary stay on the main CLI.

**编排器核心行为:**
- 执行前自动校验 Phase 1-3 文档，缺失或为空拒绝执行（exit code 3）
- 最多 3 个 worker agent 并发 + 3 个 audit agent 并发（独立线程池）
- 每个 agent 完成后自动审计，审计失败自动重做（默认上限 200 次，可通过 max_redo_count 配置；无硬性上限，超大任务可设置非常大的值或 sys.maxsize 表无限）
- Redo guard: when a task's next `redo_count` is > 6 (after 6 failed redo attempts, before redo #7), launch one fresh-session read-only guard review; > 10 launches a detailed guard before every redo. The guard reads task artifacts/history attempts, points to simple-harness source when framework bugs are suspected, retries transient/parse failures via `redo_guard_max_retries` with `audit.jsonl` warnings, and only writes `redo-guard-stop.json` / stops all tasks for evidence-backed framework bugs or redo dead loops; monitor shows `[REDO GUARD]`, including a running heartbeat line while the guard is active.
- 所有任务完成后自动触发 Phase 6 归纳总结
- Phase 6 完成后自动归档为 `.simple-harness-archive-{时间戳}/`
- Rate limit 触发时立即中断所有任务，并写入全局冷却标记（默认 4 小时）；冷却期内拒绝 `execute/resume`，到期后自动可恢复

> 完整的编排器机制详见 `<skill-path>/references/internals.md`
> 所有可配置参数详见 `<skill-path>/references/config-reference.md`

**你需要做的:**
1. 执行上面的命令
2. 等待命令完成。进度展示行为因平台而异:
   - **Windows**: 若安装了 Windows Terminal (`wt.exe`)，monitor 在命名 wt 窗口以 tab 显示；否则自动弹独立 console 窗口
   - **macOS**: 自动用 `osascript` 在 Terminal.app 新窗口运行 monitor；如果 osascript 失败(如没有授予 Terminal 自动化权限)则降级为后台模式
   - **Linux**: 默认后台模式，不弹窗。想查看进度可另开终端执行 `python <skill-path>/scripts/monitor.py --mission-dir .simple-harness --follow`
   - **静默模式** (配置 `silent_mode: true` 或 `CI` 环境): 所有平台统一后台模式
3. 阅读输出的状态 JSON，按下方速查表处理
4. Phase 6 归纳总结会自动执行，完成后阅读归档目录中的 `summary/summary.md` 向用户汇报

**错误处理速查表:**

| 输出状态 | 含义 | 你应该做什么 |
|----------|------|-------------|
| `"status": "completed"` | 全部完成 | 阅读 `summary/summary.md` 向用户汇报。如果输出含 `archive_cleanup`，告知用户自动清理了多少个旧归档 |
| `"status": "rate_limit_shutdown"` | 本次运行命中 rate limit 已安全中断 | **必须立即设置定时恢复**（见下方"Rate Limit 自动恢复"），然后告知用户 API 限流及预计恢复时间 |
| `"status": "rate_limit_cooldown"` | execute/resume 被冷却期拒绝 | 读 `remaining_seconds` 告知用户剩余等待时间；如确需立即继续，运行 `--phase clear-rate-limit` 强制清除 |
| `"status": "rate_limit_cooldown_corrupt"` | 冷却标记文件损坏（JSON 损坏/字段缺失） | 提示用户检查 `.simple-harness/rate-limit-stop.json`，确认无误后运行 `--phase clear-rate-limit` 清除标记再恢复 |
| `Selected model is at capacity` (Codex) | Transient capacity interruption | **Lossless retry after backoff**; no rate-limit cooldown, no session clear, no redo/audit_retry consumption; summary falls back after its retry cap |
| `"status": "redo_guard_shutdown"` | redo guard 判定 framework bug / redo dead loop 并中止 | 阅读 `.simple-harness/redo-guard-stop.json` 和 `.simple-harness/guard/` 证据；修复框架/循环问题后可运行 `--phase clear-redo-guard` 清除标记并恢复源任务 |
| `"error": "前置校验失败"` (exit 3) | Phase 1-3 文档缺失 | 检查 `validation_errors` 列表，补全缺失文档后重新执行 |
| `"status": "cannot_resume"` | 任务在 Phase 1-3 崩溃 | 检查 `mission.json` 的 `phase` 字段，手动补全文档并推进 phase |
| `"status": "nothing_to_resume"` | 无可恢复任务 | 所有任务已完成或无未完成任务 |
| 有 FAILED 任务 | 任务重试/重做耗尽 | 告知用户哪些任务失败及原因，建议手动检查或调整任务拆分 |

> **归档自动清理:** Phase 6 完成后，编排器保留最近 2 个旧归档（加上本次共 3 个），删除更老的。如果输出含 `archive_cleanup` 字段，向用户简要告知清理了几个旧归档即可。

**Rate Limit 自动恢复（必须执行）:**

收到 `rate_limit_shutdown` 后，你**必须**立即用 CronCreate 设置一次性定时恢复，作为 monitor 自动恢复的双保险：

1. 从输出 JSON 读取 `remaining_seconds`
2. 计算恢复时刻（当前时间 + remaining_seconds），转换为 cron 表达式（精确到分钟，pin day/month）
3. 调用 CronCreate 设置一次性任务（`recurring: false`），prompt 内容为：

```
检测到 simple-harness 有未完成的长任务需要恢复（rate limit 冷却已到期）。请执行恢复：
python <skill-path>/scripts/orchestrator.py --mission-dir .simple-harness --phase resume --work-dir <cwd>
```

4. 告知用户：API 限流已安全中断，预计 X 点 Y 分自动恢复，也可手动执行 `--phase resume`

> monitor 窗口也会在冷却到期后自动拉起 resume，CronCreate 是第二道保险。两者都触发不会冲突——orchestrator 的冷却检查保证幂等。

---

## Phase 5: 审计验收（内嵌在 Phase 4 中）

审计由 Python 编排器自动触发，不需要你手动操作。

**Core mechanism:** after each worker finishes, an audit agent checks `criteria.md` and `iron-rules.md`. The result is parsed first from `audit_verdict.json` and then from `audit.md`. Redo defaults to session reuse; default automatic isolation is periodic (first 5 runs reuse, the 6th starts fresh), while explicit fork thresholds remain configurable (Claude Code CLI uses fork-session; Codex CLI degrades to a new session), with feedback overwritten in `current_feedback.md` and truncated at MAX_PROMPT_CHARS when needed.

**如果需要手动触发审计:**

```bash
python <skill-path>/scripts/orchestrator.py \
  --mission-dir .simple-harness \
  --phase audit \
  --work-dir <cwd>
```

---

## Phase 6: 归纳总结

**目标:** 启动归纳总结 agent，汇总整个任务的成果。

Phase 6 在所有任务完成后由编排器自动触发，通常不需要手动调用。如需手动触发:

```bash
python <skill-path>/scripts/orchestrator.py \
  --mission-dir .simple-harness \
  --phase summarize \
  --work-dir <cwd>
```

**你需要做的:**
1. 阅读 `.simple-harness/summary/summary.md`
2. 向用户汇报总结内容

---

## 查看状态

随时可以查看任务状态:

```bash
python <skill-path>/scripts/orchestrator.py \
  --mission-dir .simple-harness \
  --phase status
```

---

## Rate Limit 冷却

任一 agent（worker/audit/summary）一旦命中 rate limit，编排器立即:

1. **原子**写入 `.simple-harness/rate-limit-stop.json`（`O_CREAT|O_EXCL` + 进程内锁），含 `triggered_at`、`cooldown_until`、`source_phase`、`source_task_id`、`agent_role`、`cooldown_hours`。首个触发者的时间戳受保护，后续并发触发不会延长冷却窗口。
2. 触发全局 shutdown 并 kill 所有正在运行的 agent；被中断的 worker 任务置为 `RATE_LIMITED`，审计任务按当前阶段回滚到 `RATE_LIMITED`（不会再命中重试循环）
3. 本次运行以 `"status": "rate_limit_shutdown"` 结束，附带 `rate_limit` 摘要字段

**Codex special case:** `Selected model is at capacity` is not treated as rate limit. Worker / audit preserve the existing session and retry losslessly after `lossless_retry_backoff_seconds` (default 5s); the same task/role relaunch does not consume `max_total_agent_runs` or redo/audit_retry. Summary uses the same backoff but is capped by `summary_lossless_retry_max_count` (default 12), then writes fallback summary to avoid infinite busy retry.

冷却时长由 `rate_limit_cooldown_hours` 配置（默认 4 小时，上限 168 小时/7 天，超过自动截断，见 `references/config-reference.md`）。冷却期内 `execute/resume` 会被直接拒绝并返回 `"status": "rate_limit_cooldown"` + `remaining_seconds`。冷却到期后下一次 `execute/resume` 会自动清理标记文件并继续。

**冷却标记损坏:** 如果 `rate-limit-stop.json` 文件 JSON 损坏或 `cooldown_until` 字段缺失，`execute/resume` 会返回 `"status": "rate_limit_cooldown_corrupt"` 而不是静默忽略——避免把损坏当作"无冷却"继续刷 API。需手动检查并 `--phase clear-rate-limit` 后再恢复。

**查看当前冷却状态:**

```bash
python <skill-path>/scripts/orchestrator.py --mission-dir .simple-harness --phase status
```

输出 JSON 的 `rate_limit` 字段会展示 `active`、`remaining_seconds`、`cooldown_until`、`corrupt` 等信息。

**强制清除（仅在确定可以继续时使用）:**

```bash
python <skill-path>/scripts/orchestrator.py \
  --mission-dir .simple-harness \
  --phase clear-rate-limit
```

---

## 重入恢复

如果任务中断（超时、会话关闭等），下次启动时:

1. SessionStart hook 会自动检测未完成任务
2. 询问用户是否恢复
3. 执行恢复:

```bash
python <skill-path>/scripts/orchestrator.py \
  --mission-dir .simple-harness \
  --phase resume \
  --work-dir <cwd>
```

恢复逻辑:
- TIMEOUT 任务 → 重置为 PENDING，保留 session_id
- RUNNING 任务（孤儿）→ 重置为 PENDING，清除 session_id
- AUDIT_FAIL 任务 → 重置为 PENDING
- RATE_LIMITED 任务 → 重置为 PENDING，保留 session_id
- AUDITING 任务（审计中断）→ 重置为 COMPLETED，重新审计
- COMPLETED 未审计任务 → 重新审计
- **FAILED 任务（错误内容含 rate-limit 关键字）→ 重置为 PENDING + 清 session + 清 audit 升档标志**（兜底：rate limit 检测漏判把任务终态成 FAILED 时仍可恢复）
- 其他 FAILED（重试上限/死循环/真错）→ 保持终态
- 然后自动进入 Phase 4 执行

**Phase 1-3 崩溃恢复:**

如果在 Phase 1-3 期间崩溃（如会话关闭），resume 会提示 `cannot_resume`，因为任务尚未推进到 EXECUTING 阶段。此时需要手动完成未完成的 phase：

1. 检查 `.simple-harness/mission.json` 中的 `phase` 字段
2. 补全缺失的文档（如 requirement.md、criteria.md 等）
3. 手动推进 phase：

```python
import sys; sys.path.insert(0, '<skill-path>/scripts')
from state_manager import MissionState
state = MissionState('.simple-harness')
state.advance_phase('ACCEPTANCE')  # 推进到下一阶段
```

### Phase 1-3 崩溃恢复细则

`cannot_resume` 是因为任务尚未进入 EXECUTING 阶段。根据 `mission.json` 中 `phase` 字段的值，按以下细则处理：

| `phase` 值 | 现有状态 | 恢复操作 |
|-----------|---------|---------|
| `INIT`，`tasks=[]` | Phase 1 未完成 | 从 Phase 1 重新开始：写入 requirement.md，推进到 REQUIREMENTS |
| `REQUIREMENTS`，`requirement.md` 已写 | Phase 1 已完成 | 直接进入 Phase 2：补全 criteria.md / iron-rules.md，推进到 ACCEPTANCE |
| `ACCEPTANCE`，`criteria.md` 已写 | Phase 2 已完成 | 直接进入 Phase 3：补全 shared-context.md 和各任务 context.md，注册任务，推进到 EXECUTING |
| `PLANNING`，`tasks=[]` | Phase 3 写文档但未注册 | 检查 `tasks/` 目录是否有 task-NNN/ 文件夹，有则直接 `add_tasks` 注册，然后 advance 到 EXECUTING |
| `PLANNING`，`tasks` 非空 | Phase 3 已注册任务 | 直接重新运行 `--phase execute`，orchestrator 会自动推进到 EXECUTING |

```python
import sys; sys.path.insert(0, '<skill-path>/scripts')
from state_manager import MissionState
state = MissionState('.simple-harness')
# 根据上表选择对应的 advance_phase 调用
state.advance_phase('EXECUTING')
```

**任务完成后清理:**

Phase 6 完成后，可以使用 cleanup.py 清理或归档：

```bash
# 归档（保留备份）
python <skill-path>/scripts/cleanup.py --mission-dir .simple-harness --mode archive --delete-after

# 直接清理
python <skill-path>/scripts/cleanup.py --mission-dir .simple-harness --mode clean

# 清理系统临时目录中的残留 tempdir
python <skill-path>/scripts/cleanup.py --mode clean-tempdirs
```

---

## 确定性保障（防止 AI 偷懒）

1. **文档校验门控**: Phase 4 启动前强制校验所有前置文档
2. **状态机与持久化**: mission.json 原子 read-modify-write，锁降级时使用 CAS 语义防止并发 lost update
3. **Audit independence**: audit agents run in an independent thread pool. Default audit tools are read-only (`Read`/`Glob`/`Grep`/`Agent`); Python materializes `audit_verdict.json` / `audit.md` from the final structured response. Codex audit additionally uses a process-level read-only sandbox.
4. **重试 vs 重做分离**: 重试=CLI 异常自动 resume；重做=审计失败，策略随次数递进
5. **Global rate-limit interruption**: real rate-limit hits are detected immediately, write the cooldown marker atomically (`O_CREAT|O_EXCL` + lock), kill active agents, reject execute/resume during cooldown, cap cooldown at 168h, and refuse corrupt cooldown markers instead of ignoring them. Redo has no hard cap by default; global rate-limit cooldown is the API-abuse safety net. **Codex `Selected model is at capacity` is explicitly excluded: worker/audit retry losslessly after backoff, and summary retries with backoff until its cap before fallback.**
6. **CLI 适配层**: Claude Code CLI 与 Codex CLI 的专有行为（命令构造、stream/JSON 事件、session/resume 语义、rate limit 关键字匹配、瞬时容量中断重试）封装在 `scripts/cli_adapter.py` 的 `CliAdapter` 子类中；上层 `AgentRunner` / `Auditor` / `Orchestrator` 只依赖 adapter 抽象，避免把 Claude 专有行为写死到 worker/checker 流程
7. **安全与隔离**: task_id 白名单校验防注入；tempdir 隔离 + staging 目录原子回写

> 完整的机制详见 `<skill-path>/references/internals.md`
> 所有可配置参数详见 `<skill-path>/references/config-reference.md`

---

## 重审标准（reaudit）

当 `criteria.md` 或 `iron-rules.md` 内容更新后，已通过审计的任务可能需要按新标准重新校验。使用 `--phase reaudit` 无需手动修改 `mission.json`，orchestrator 会自动归档旧审计产物并重走审计流程。

### 触发方式

```bash
# 重审单个任务
python <skill-path>/scripts/orchestrator.py \
  --mission-dir .simple-harness \
  --phase reaudit \
  --task-id t1

# 批量重审指定任务
python <skill-path>/scripts/orchestrator.py \
  --mission-dir .simple-harness \
  --phase reaudit \
  --task-ids t1 t2 t3

# 重审所有当前 AUDIT_PASS 任务
python <skill-path>/scripts/orchestrator.py \
  --mission-dir .simple-harness \
  --phase reaudit \
  --all-passed
```

### 前置条件

- mission 必须处于 `EXECUTING` 或 `AUDITING` 阶段
- 目标任务状态必须为 `AUDIT_PASS`
- `criteria.md` 须通过文档门控校验（≥2 条标准，每条含验证关键词；占位符密度 ≤30%；`requirement.md` 须有非空 `## 目标` 和 `## 范围`）

### 归档结构

重审前，旧审计产物自动归档至：

```
tasks/<task-id>/attempts/<N>-reaudit-<timestamp>/
  audit_verdict.json
  audit.md          # 若存在
```

### 调试选项

```bash
# 跳过文档前置校验（仅用于本地调试，不应在生产中使用）
python <skill-path>/scripts/orchestrator.py \
  --mission-dir .simple-harness \
  --phase reaudit \
  --all-passed \
  --skip-doc-validation
```

---

## 参考文档

- `<skill-path>/references/prompt-templates.md` — 各角色 agent 的 prompt 模板
- `<skill-path>/references/doc-formats.md` — 各阶段文档格式规范
- `<skill-path>/references/config-reference.md` — 所有可配置参数说明（含 reaudit / allow_empty_iron_rules / criteria_min_count）
- `<skill-path>/references/internals.md` — 内部实现机制详解
