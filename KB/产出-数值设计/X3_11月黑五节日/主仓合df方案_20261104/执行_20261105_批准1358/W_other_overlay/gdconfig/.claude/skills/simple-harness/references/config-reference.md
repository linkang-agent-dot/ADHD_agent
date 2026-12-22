# Simple Harness 配置参考

所有配置项在 `state_manager.py` 的 `DEFAULT_CONFIG` 中定义，可通过 `init_mission(config={...})` 覆盖。

## 并发与超时

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `max_concurrent_workers` | int | 3 | 干活 agent 最大并发数 |
| `max_audit_concurrency` | int | 3 | 审计 agent 最大并发数（独立线程池，不占 worker 槽位） |
| `startup_timeout_minutes` | int | 3 | 启动后首个事件的等待上限（分钟） |
| `idle_timeout_minutes` | int | 10 | 两个事件之间的最大间隔（分钟） |
| `timeout_minutes` | int | 60 | 单次执行的总时间上限（分钟） |

## 重试与重做

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `max_retry_count` | int | 0 | 超时重试上限（CLI 异常：无响应/超时/崩溃）。**设 0（默认）表示无限重试** |
| `max_redo_count` | int | 200 | 审计重做上限（审计失败后重新执行）。设 0 表示无限重做 |
| `redo_guard_enabled` | bool | true | Enables redo guard. When a task is repeatedly rejected by checker/audit, launch an independent read-only guard review of the worker/checker/redo loop. |
| `redo_guard_review_after` | int | 6 | Run one standard guard review when the next `redo_count` is greater than this value; default means after 6 failed redo attempts, before redo #7. |
| `redo_guard_detailed_after` | int | 10 | When the next `redo_count` is greater than this value, run a fresh-session detailed guard review before every redo. |
| `redo_guard_timeout_minutes` | int | 30 | Timeout for one guard review agent run. |
| `redo_guard_max_retries` | int | 1 | Retry count after the initial guard attempt for transient runner failures or unparseable guard output. `0` disables guard retries. |
| `redo_guard_tools` | list | `["Read","Glob","Grep"]` | Read-only tool allowlist for the guard review agent. |
| `max_audit_retries` | int | 2 | 审计 agent 连续失败后触发 tier 升档的阈值（审计 agent 可无限重试，不会因耗尽而标记 FAILED） |
| `max_audit_error_retries` | int | 5 | 审计 agent 连续 ERROR/no_output 达此值时放弃任务（标记 FAILED）。区别于 max_audit_retries 的"升档阈值" |
| `max_audit_error_retries_advanced` | int | 50 | 升档到 advanced (opus) 后 ERROR 重试的硬上限。0 表示无限（旧行为）。**opus 撞 quota 503 时旧逻辑会刷 API 数千次**，加这个 cap 兜底。仅在升档后生效；升档前走 `max_audit_error_retries` |
| `max_execute_audit_cycles` | int | 0 | 执行-审计循环全局上限。**设 0（默认）表示不限，仅 rate limit 停止** |
| `max_total_agent_runs` | int | 0 | 全局 agent 启动次数保底上限（worker+audit 合计，跨 resume 累计）。**设 0（默认）表示不限制** |
| `lossless_retry_backoff_seconds` | int\|float | 5 | Backoff seconds before a Codex transient capacity lossless retry (`Selected model is at capacity`); shared by worker / audit / summary, and `0` means no wait |
| `summary_lossless_retry_max_count` | int | 12 | Maximum direct summary retries for transient Codex capacity errors; after this limit, write fallback summary instead of busy-looping |

**`max_redo_count` 使用说明:**

- 默认 200 次足够覆盖反复失败的复杂任务；可设为 1000、10000 或 `sys.maxsize` 模拟无限。
- **无硬性上限**：重做次数无上限约束，rate limit 全局冷却是 API 滥用的唯一兜底。
- **警告**：过低的值（< 5）会让审计稍微反复就放弃任务，不推荐。


### Redo guard behavior

- Standard guard: when the next redo count is greater than `redo_guard_review_after` (default: after 6 failed redo attempts, before redo #7), simple-harness launches one fresh-session read-only guard review before normal redo handling.
- Detailed guard: when the next redo count is greater than `redo_guard_detailed_after` (default: before redo #11), every redo first gets a fresh-session detailed guard review. There is intentionally no interval throttle; set `redo_guard_detailed_after` higher or disable redo guard if this cost is not acceptable.
- Guard reviews use the audit/checker CLI adapter, `redo_guard_tools`, and `redo_guard_timeout_minutes`; they do not reuse worker/checker sessions, and every initial/retry attempt still counts against `max_total_agent_runs`.
- Transient guard runner failures and parse failures retry up to `redo_guard_max_retries` times. Each failed attempt writes a `redo_guard_warning` entry to `audit.jsonl`; exhausted failures are persisted as non-blocking `CONTINUE/unclear` decisions instead of silently disappearing.
- If a process crashes after writing a guard artifact but before updating the task counter, resume reuses the existing guard artifact for the same task/redo count instead of launching a duplicate guard review. Parse-error artifacts are reused to avoid duplicate CLI calls, but they are not counted as completed guard reviews.
- Guard prompts preload recent `audit_verdict.json`, `audit.md`, `result.md`, and `change_report.json` attempt tails. If `framework_bug` is suspected, the prompt points the guard to simple-harness source files such as `orchestrator.py`, `auditor.py`, and `state_manager.py` for evidence.
- Guard only stops the mission when it returns evidence-backed `framework_bug` or `redo_dead_loop`. `worker_output_issue`, `worker_model_limit`, parse failures, and unclear findings are persisted but keep the normal redo flow.
- If the guard agent itself hits rate limit, simple-harness writes `rate-limit-stop.json` and a non-blocking guard artifact, not `redo-guard-stop.json`; resume via the normal rate-limit cooldown/`--phase clear-rate-limit` path.
- Blocking guard writes `redo-guard-stop.json` plus `guard/redo-guard-*.json/.md`, marks the source task `FAILED`, returns other active tasks to a resumable state, and makes monitor show `[REDO GUARD]`. While a guard is actively running, monitor also shows a `[REDO GUARD] running ...` line from the guard heartbeat.
- After reviewing/fixing the guard finding, run `--phase clear-redo-guard` to remove `redo-guard-stop.json`. If the stopped source task is still `FAILED` because of the guard, the phase resets that source task to `PENDING` so `resume` can continue without manual `mission.json` edits.

## 分级升级

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `escalation_warn_at` | int | 10 | Tier 1: 单任务 attempt 达到此值时注入方向性警告。设 0 禁用 |
| `escalation_reset_at` | int | 20 | Tier 2: 清 session + 剥离所有反馈，只留原始需求 + 换思路指令。设 0 禁用 |
| `escalation_deep_reset_at` | int | 50 | Tier 3: clear session + strip feedback + inject historical failure summary (from current `audit_verdict.json` and archived `attempts/*/audit_verdict.json`). Set 0 to disable |
| `escalation_nuclear_at` | int | 100 | Tier 4: 清 session + 原始需求 + 全量错误汇总 + "从第一原则重新推导"。设 0 禁用 |
| `escalation_upgrade_at` | int | 30 | Tier 5: 单任务 attempt 达此值时升档——worker tier 切到 `advanced`（sonnet→opus），清 session 并以升档点为基准重置 escalation 计数。每任务仅升档一次；设 0 禁用 |
| `audit_last_retry_tier` | str | `"advanced"` | 审计 agent 连续失败达到 `max_audit_retries` 阈值时升档到的 tier 名。当当前 audit tier 已是 advanced 时不生效。默认行为：audit 从 worker（sonnet）开始，失败达阈值时升档到 advanced（opus）。设为空串禁用 |

## 停滞检测

当 worker agent 连续多次 redo 但没有实质性改动（产出文件指纹无变化，或审计问题与上次高度重合 >70%），系统判定 worker 陷入停滞，自动跳级到更高的 escalation 级别。

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `stagnation_threshold` | int | 3 | 连续无实质性改动次数达到此值时触发加速升级。加速映射: ×1→reset, ×2→deep_reset, ×3→nuclear。设 0 禁用 |

**检测信号（任一为 true 即判定停滞）：**
- `change_report.json` 中 `any_change=false`（产出文件指纹无任何变更）
- 本次审计问题与上次审计问题重合度 >70%（基于 `audit.jsonl` 历史）

**行为：** 停滞检测与基于 attempt 的正常 escalation 独立计算，取两者中更高的级别。当 worker 做出实质性改动后，停滞计数自动归零。

## 监控与检测

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `context_size_warn_threshold` | int | 30000 | worker prompt 上下文警告阈值（字符数），超过时输出警告建议拆分。默认 = `MAX_PROMPT_CHARS`(100000) 的 30%（R2 6.1 调整） |
| `audit_context_size_warn_threshold` | int | 64000 | audit prompt 预估体积警告阈值（含 acceptance/ 下五类共享文件）。约 80% × `MAX_AUDIT_PROMPT_CHARS`(80000)，超过该值有触发结构感知截断的风险（R2 4.3） |
| `discovered_inline_max_lines` | int | 200 | discovered-criteria.md 内联到 audit prompt 时的最大行数（仅在触发超限截断时生效，正常路径 audit agent 自己 Read 完整文件） |
| `discovered_criteria_max_records` | int | 500 | discovered-criteria.md 活跃文件最大记录数。超过时 FIFO 截断到归档文件 `discovered-criteria-archive.md`（R3 P-CHK-3.7） |
| `discovered_prompt_max_items` | int | 50 | 注入 worker prompt 的当前 pending discovered findings / promoted criteria 最大条数。只限制结构化 pending 条目数量，不压缩或改写 `current_feedback.md` 原文 |
| `karpathy_guidelines_max_chars` | int | 5000 | karpathy-guidelines.md 注入到 audit prompt 时的最大字符数（防单一参考文件撑爆 prompt 预算）（R2 4.2） |
| `heartbeat_stale_threshold_sec` | int | 300 | 心跳文件过期阈值（秒），resume 时判断孤儿任务是否仍活着 |

## 工具白名单

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `worker_tools` | list[str] | `["Bash", "Read", "Write", "Edit", "Glob", "Grep"]` | 干活 agent 可用工具 |
| `audit_tools` | list[str] | `["Read", "Glob", "Grep", "Agent"]` | 审计 agent 可用工具（默认只读 + Agent；`audit_verdict.json` / `audit.md` 由 Python 从最终回复解析后物化） |
| `summary_tools` | list[str] | `["Read", "Glob", "Grep", "Write", "Bash"]` | 归纳总结 agent 可用工具 |

## 模型、Effort 与 CLI

### Tier 抽象层（推荐入口）

simple-harness 采用 **CLI-neutral 的 tier 抽象**：上层按"能力档位"（如 `worker` / `advanced`）
描述模型，不直接写 CLI 专属 ID。抽象层到 CLI 实际参数的翻译由 `cli_adapter.py` 完成，
便于将来接入 codex / gemini 等其他 CLI 时只改 adapter。

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `tiers` | dict[str, dict] | 见下表 | 能力档位定义。每个 tier 有 `model` 和 `effort` 两个字段 |
| `role_tier` | dict[str, str] | 见下表 | 角色 → tier 的映射。角色: `worker` / `audit` / `summarize` |

默认 `tiers`（v5: 锁定到具体版本号，避免 alias 在 CLI 升级时跳到未测过的新版本）：

| Tier | model | effort | 用途 |
|------|-------|--------|------|
| `worker` | `claude-sonnet-4-6[1m]` | `high` | 常规执行 / 归纳（1M context Sonnet） |
| `advanced` | `claude-opus-4-6[1m]` | `max` | 审计等需高推理质量的角色（1M context Opus） |

**模型字面量说明（v5）:**
- 默认锁版本：`claude-sonnet-4-6[1m]` / `claude-opus-4-6[1m]` 两个固定版本
- CLI 也接受 alias：`sonnet[1m]` / `opus[1m]` / `haiku[1m]`（永远跟随当前推荐），需要时可在 mission config 覆盖
- 不带 `[1m]` 后缀（如 `claude-sonnet-4-6`）走默认 200k 上下文
- 若环境/plan 不支持 1M，CLI 启动报错；按需在 `mission.json.tiers` 改回非 1m 版本

默认 `role_tier`：

| Role | Tier | 说明 |
|------|------|------|
| `worker` | `worker` | 任务执行 agent |
| `audit` | `worker` | 审计 agent（先用 sonnet[1m]，连续失败时自动升档到 advanced/opus[1m]） |
| `summarize` | `worker` | 总结 agent |

**调用方约定:** 不要在 setup 脚本里写死 `worker_model` / `audit_model` 等具体模型字面量。要"audit 一开始就用 opus[1m]"时，应在 config 里设 `"role_tier": {"audit": "advanced"}`，让 tier 系统接管模型选择。

### Effort 抽象值

合法值：`low` / `medium` / `high` / `xhigh`。
各 CLI 适配器负责把抽象值翻译为自己的实际接受值——例如 `ClaudeCliAdapter` 把 `xhigh` 映射为 `max`。
未识别的 effort 会在启动日志打印警告，并**省略 --effort**（由 CLI 决定默认），不会静默 fallback。

### 显式覆盖（向后兼容，不推荐）

以下字段若设置，**优先于 tier 配置**；保留它们是为了兼容旧 mission.json：

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `model` | str\|None | None | 通用模型覆盖，优先级仅低于 `{role}_model` |
| `worker_model` / `audit_model` / `summarize_model` | str\|None | None | 角色专属模型覆盖 |
| `effort` | str\|None | None | 通用 effort 覆盖，优先级仅低于 `{role}_effort` |
| `worker_effort` / `audit_effort` / `summarize_effort` | str\|None | None | 角色专属 effort 覆盖 |

解析优先级：`{role}_model` > `model` > `tiers[role_tier[role]].model`（effort 同理）。
Fallback 使用 `is None`，显式设为空字符串 `""` 不会触发 fallback。

### CLI 路径与类型

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `cli_path` | str\|None | None | CLI 可执行文件路径。None 时优先检查 `SIMPLE_HARNESS_CLI_PATH`；`cli_type="claude"` 时再检查 `CLAUDE_CLI_PATH` 并回退到 `"claude"`；`cli_type="codex"` 时再检查 `CODEX_CLI_PATH` 并回退到 `"codex"` |
| `cli_type` | str\|None | None | CLI 适配器类型。None 或 `"claude"` 使用 Claude Code CLI 适配器；`"codex"` 使用 Codex CLI 适配器 |
| `cross_audit_cli` | bool | false | Cross-audit mode. Worker and summary keep using the main `cli_type`; audit/checker uses the other supported CLI (`claude` <-> `codex`). |
| `audit_cli_type` | str\|None | None | Explicit audit/checker CLI override. When set, it takes precedence over `cross_audit_cli`. |
| `audit_cli_path` | str\|None | None | Optional executable path for the audit/checker CLI. Priority: explicit `audit_cli_path` > CLI-specific env (`CLAUDE_CLI_PATH` / `CODEX_CLI_PATH`) > default executable. In cross-audit mode, generic `SIMPLE_HARNESS_CLI_PATH` is intentionally not used for the other CLI. |

### Codex CLI 映射

当 `cli_type` 为 `"codex"` 时，任务仍可继续使用同一套 Sonnet/Opus 抽象 tier；`CodexCliAdapter` 会在启动前做映射：

| 抽象 tier/model | Codex model |
|---|---|
| `claude-sonnet-4-6` / `claude-sonnet-4-6[1m]` / `sonnet` | `gpt-5.5` + `low` effort |
| `claude-opus-4-6` / `claude-opus-4-6[1m]` / `claude-opus-4-7` / `opus` / `advanced` | `gpt-5.5` + `high` effort |

Codex effort mapping: Sonnet abstract tiers force `low`; Opus/advanced abstract tiers force `high`; native Codex models keep explicit effort mapping, with `max` normalized to `high`.

### CLI 适配层

CLI-specific behavior (command construction, stream event parsing, session/resume semantics, and rate-limit matching) is abstracted in `scripts/cli_adapter.py` via `CliAdapter`. The registry currently includes `ClaudeCliAdapter` and `CodexCliAdapter`; new adapters should add a subclass and register it in `_ADAPTER_REGISTRY` without changing `AgentRunner` / `Auditor` / `Orchestrator`.

典型配置示例:

**推荐：改 tier，不改角色字段**

```json
{
  "tiers": {
    "worker":   {"model": "claude-sonnet-4-6[1m]", "effort": "high"},
    "advanced": {"model": "claude-opus-4-6[1m]",   "effort": "max"}
  },
  "role_tier": {
    "worker":    "worker",
    "audit":     "advanced",
    "summarize": "worker"
  }
}
```

上例让 audit 角色一开始就走 advanced tier（opus[1m]），无需写 `audit_model` 字面量。

**临时实验：角色专属覆盖（不推荐，仅遗留兼容）**

```json
{
  "worker_model": "claude-opus-4-6[1m]",
  "worker_effort": "max"
}
```

上例会覆盖默认 worker tier 配置，审计仍走 `worker` tier 配置。优先使用 `tiers + role_tier` 抽象。

### v5: 任务粒度铁律

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `max_output_files_per_task` | int | 3 | 单 task 的 output_files 上限。0 禁用。违反 `add_tasks` 直接 ValueError |
| `max_input_files_per_task` | int | 10 | 单 task 的 input_files 上限。0 禁用 |
| `min_tasks_when_outputs_above` | dict | `{"outputs_threshold":6, "min_tasks":3}` | 总产物 ≥ outputs_threshold 时强制至少 min_tasks 个 task。设 None 或空 dict 禁用 |

铁律的目的是防止"9 个产物塞 1 个 task"导致 worker 反复挑 1-2 个文件就交工。

### v5: 升档语义层（推荐通过 `tier_upgrade_after_failures` 间接配置）

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `tier_upgrade_after_failures` | int | 5 | sonnet 失败这么多次后第 N+1 次启动用 opus（worker 段和 audit 段对称） |
| `escalation_upgrade_at` | int | 6 (=N+1) | 派生字段：worker 段 attempt 升档阈值。用户显式设置时尊重显式值 |
| `max_audit_retries` | int | 6 (=N+1) | 派生字段：audit 段 ERROR 升档阈值。用户显式设置时尊重显式值 |
| `max_audit_error_retries` | int | 10 | 普通 tier 的 audit 总放弃阈值（≥ max_audit_retries） |
| `max_audit_error_retries_advanced` | int | 50 | advanced tier 的 audit 总放弃阈值。0=无限 |

`init_mission` 时会把 `tier_upgrade_after_failures` 自动展开为 `escalation_upgrade_at` 和 `max_audit_retries`。设 `tier_upgrade_after_failures < 4` 会输出 stderr WARNING（铁律：sonnet 至少给 4 次失败机会）。

### v5: session 复用与 fork（worker 段）

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `fail_session_strategy` | str | `"resume"` | FAIL 路径默认走 `--resume` 复用 session，让 cache 命中。设 `"clear"` 回退到旧行为（每次清 session） |
| `fail_fork_at_redo` | int | 0 | 第 N 次 redo 时给下次启动加 `--fork-session`（隔离原对话历史）。0 禁用。默认禁用，自动隔离由 `fail_session_keep_period=6` 控制，确保第 1-5 次 redo 复用 session、第 6 次 fresh session |
| `fail_max_session_keep` | int | 0 | session 保留兜底上限：redo_count 超过此值强制清 session。0 表示无上限 |
| `fail_session_keep_period` | int | 6 | 周期性 session 重置：`new_redo_count` 为该值的非零倍数（6/12/18/...）时强制清 session。语义为「连续 5 次 redo 复用 session，第 6 次 redo 走全新 session」。0 禁用。与 `fail_max_session_keep`（一次性兜底）的区别：周期性反复触发 |

升级（sonnet→opus）和 escalation 触发 reset/deep_reset/nuclear 时仍会清 session，与现有路径一致。

默认策略不 fork、不 soft compact、不通过 PTY/ConPTY 注入 `/compact`，也不假设 Claude/Codex 存在可由 Python 稳定触发的 headless compact flag 或环境变量。若 CLI 未来提供官方 headless compact 能力，需先以本地 `--help` 或官方文档证实，再新增显式配置；当前实现只做 fixed-count resume/fresh。

### v5: session 复用与 fork（audit 段，与 worker 对称）

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `audit_session_strategy` | str | `"resume"` | audit 默认复用 audit_session_id（cache 命中） |
| `audit_fork_at_retry` | int | 0 | 第 N 次 audit ERROR 时给下次 audit 启动加 `--fork-session`。0 禁用。默认禁用，自动隔离由 `audit_session_keep_period=6` 控制 |
| `audit_fork_on_attempt_change` | bool | false | worker 跑了新一轮（attempt 边界）时，下次 audit 是否启动 `--fork-session`。默认关闭，避免第 1-5 次内提前隔离；如需每个 worker attempt 都隔离 audit 对话，可显式开启 |
| `audit_max_session_keep` | int | 0 | audit session 兜底：audit_retry_count 超过此值强制清 audit_session_id。0 无上限 |
| `audit_session_keep_period` | int | 6 | 周期性 audit session 重置：累计 `audit_total_invocations` 为该值的非零倍数（6/12/18/...）时强制清 audit_session_id。语义为「连续 5 次 audit 调用复用 session，第 6 次 audit 调用走全新 session」。0 禁用 |

升档清 audit_session_id（同 worker）；audit LOOP_DETECTED 时也清。

Codex 与 Claude 走同一 fixed-count 策略：五次以内 resume，第六次清 session fresh。Claude adapter 仍保留显式 `fork_session` 兼容能力，但 simple-harness 默认不调；Codex adapter 不依赖 fork 语义。

### v5: 第 2 次 FAIL 强制 checklist 回复

第 2 次 FAIL 起（`redo_count >= 2`），auditor 在 `current_feedback.md` 中输出 checklist：worker 必须在 `result.md` 中为每个未通过标准编号写一段，开头严格匹配 `[已修复] N: ...` 或 `[确认无需改] N: ...`。审计跑前会用 `_validate_checklist_completeness` 预校验：

- 漏写一条 → 直接 FAIL，不进 LLM 审计（节省 token）
- 出现 `[TODO]` / `[暂时无法判断]` / `[待定]` → 直接 FAIL

无配置项可关闭（铁律），如需关闭可在 prompt 中手工删除 checklist 段（不推荐）。

## 隔离与窗口

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `isolation_mode` | str | `"tempdir"` | 工作目录隔离模式：`"shared"`（共享）、`"tempdir"`（轻量临时目录）、`"worktree"`（git worktree） |
| `windowed` | bool\|None | None | 窗口模式：None=自动（Windows 下 True），True/False=强制 |

## 审计风格

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `chaos_mode` | str | `"strict"` | 审计反馈语气：`"strict"`（默认）使用强硬直接的语言（不含脏话），`"polite"` 使用专业温和的语言 |

## Rate Limit 全局冷却

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `rate_limit_cooldown_hours` | int\|float | 4 | Rate limit 触发后的全局冷却时长（小时）。该时长内 `--phase execute` 与 `--phase resume` 会被直接拒绝。**上限 168 小时（7 天），超过自动截断并打印警告**，防止误配导致任务被长期锁死 |

**行为:**

- 任何角色（worker / audit / summary）一旦命中 rate limit，立即**原子**写入 `.simple-harness/rate-limit-stop.json`（`os.open` 使用 `O_CREAT|O_EXCL` 标志 + 进程内 `threading.Lock`），包含 `triggered_at`、`cooldown_until`、`source_phase`、`source_task_id`、`agent_role`、`cooldown_hours`，随后触发全局 shutdown 并 kill 所有正在运行的 agent。
- 当前运行以 `"status": "rate_limit_shutdown"` 结束；被中断的 worker 任务状态置为 `RATE_LIMITED`，审计任务视当前阶段回滚到 `RATE_LIMITED` 或保留原状态，不会进入重试循环。
- 冷却期内再次 `execute/resume` 会立即返回 `"status": "rate_limit_cooldown"`，并在 `remaining_seconds` 字段给出剩余秒数。
- 冷却到期后，下一次 `execute/resume` 会自动清理标记文件并正常进入恢复流程。
- 后续 rate limit 不会延长已存在的冷却窗口（首次触发时间戳会被保留，`O_EXCL` 保证只有首个写入者落盘）。
- **Codex special case:** `Selected model is at capacity` is treated as a transient capacity interruption, not rate limit. It does not write `rate-limit-stop.json`, enter cooldown, or stop the mission. Worker / audit preserve the existing session, back off via `lossless_retry_backoff_seconds`, and reserve a same task/role quota credit so the next relaunch does not consume `max_total_agent_runs`. Summary uses the same backoff but is capped by `summary_lossless_retry_max_count`; after the cap it writes fallback summary.
- **标记文件损坏保护:** 如果 `rate-limit-stop.json` JSON 解析失败或缺失 `cooldown_until` 字段，`execute/resume` 会返回 `"status": "rate_limit_cooldown_corrupt"` 而不是静默当作"无冷却"继续执行，避免损坏标记导致的无限重试刷 API。
- `--phase status` 输出中的 `rate_limit` 字段会展示 `active` / `remaining_seconds` / `cooldown_until` / `corrupt` 等实时信息。

**手动后门:**

```bash
python <skill-path>/scripts/orchestrator.py \
  --mission-dir .simple-harness \
  --phase clear-rate-limit
```

输出 `{"phase": "clear-rate-limit", "status": "cleared"}`（文件被删除）或 `"status": "no_cooldown"`（文件本就不存在）。仅在确定可以继续时使用；正常流程应等待冷却自动到期。

### Redo guard 停机后的恢复

当 monitor 显示 `[REDO GUARD]` 或 orchestrator 输出 `"status": "redo_guard_shutdown"` 时，先检查：

- `.simple-harness/redo-guard-stop.json`
- `.simple-harness/guard/redo-guard-*.json`
- `.simple-harness/guard/redo-guard-*.md`

确认已修复 guard 记录的 framework bug / dead loop 后，可清除停机标记并恢复源任务：

```bash
python <skill-path>/scripts/orchestrator.py \
  --mission-dir .simple-harness \
  --work-dir <repo-root> \
  --phase clear-redo-guard
```

输出 `{"phase": "clear-redo-guard", "status": "cleared"}`（文件被删除）或 `"status": "no_guard_stop"`（文件本就不存在）。如果源任务仍是 redo guard 标记的 `FAILED`，会被安全重置为 `PENDING`；同时会清理 `guard/*.tmp` 孤儿临时文件并在 `tmp_removed` 中报告数量。

---

## 重审（Reaudit）配置参数

以下参数在 `DEFAULT_CONFIG` 中定义，用于控制 `--phase reaudit` 和审计门控行为。

### 文档验证

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `criteria_min_count` | int | `2` | `criteria.md` 中至少需要多少条验收标准（每条须含验证关键词）。低于该数量时，`--phase reaudit` / `execute` 前置校验失败，返回格式错误 |

### 空铁律兼容（Iron-rules Placeholder）

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `allow_empty_iron_rules` | bool | `True` | 为 `True` 时：若 `iron-rules.md` 缺失或内容为空，`_validate_prerequisites` 自动写入占位文本（`IRON_RULES_PLACEHOLDER`）并继续执行；若文件已含占位文本，auditor 跳过铁律校验层，不计为违规。为 `False` 时还原严格模式：缺失/空 iron-rules.md 直接返回 ERROR，审计行为不变 |

**占位文本内容（`auditor.IRON_RULES_PLACEHOLDER`）：**

```
无额外铁律。审计仅依据 criteria.md 与 objectives.md（如有）。
```

### Reaudit 行为说明

`--phase reaudit` 不受上述两个参数直接控制，但会经过相同的 `_validate_prerequisites` + `_validate_documents` 门控。触发后：

1. 将目标任务（`--task-id` / `--task-ids` / `--all-passed`）的旧审计产物（`audit_verdict.json`、`audit.md`）归档至 `tasks/<id>/attempts/<N>-reaudit-<ts>/`
2. 将任务状态从 `AUDIT_PASS` 重置为 `COMPLETED`，清零 `audit_retry_count`
3. 调用标准 `_audit_task()` 流程重新审计

| 参数 | CLI 选项 | 说明 |
|------|----------|------|
| `task_id` | `--task-id <id>` | 重审单个任务（与 `--task-ids` 互斥）|
| `task_ids` | `--task-ids <id1> <id2> ...` | 批量重审指定任务 |
| `all_passed` | `--all-passed` | 重审当前 mission 中所有 AUDIT_PASS 任务 |
