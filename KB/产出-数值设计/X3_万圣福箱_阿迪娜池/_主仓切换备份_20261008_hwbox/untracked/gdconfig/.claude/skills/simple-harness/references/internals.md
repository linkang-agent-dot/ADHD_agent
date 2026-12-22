# Simple Harness — 内部实现细节

> 本文件包含从 SKILL.md "确定性保障"段落中移出的详细实现说明。
> 这些是编排器的内部机制，主 agent 通常不需要关心，仅供调试和深入理解时参考。

---

## 状态持久化细节

- **跨进程文件锁**: mission.json 写入使用文件锁（Windows msvcrt / Unix fcntl），防止并发写入竞争
- **CAS 降级增强**: 锁获取失败时降级为 CAS（compare-and-swap）语义，CAS 检查通过后尝试获取非阻塞锁进行锁内二次校验，消除 TOCTOU 竞态窗口。同时使用 `_version` 递增字段作为 `updated_at` 的补充校验
- **Lock 文件 PID 记录**: 获取文件锁后将当前 PID 写入 lock 文件内容，供 `_cleanup_stale_lock` 判断持有者是否存活，避免误删正在使用的锁
- **Phase 自动推进**: 所有任务完成后自动推进 EXECUTING → SUMMARIZING → DONE，确保 mission.json 状态正确，避免下次 resume 误判

## 审计实现细节

- **审计 prompt 精简 3 步结构**: prompt 按 3 步骤组织（阅读材料→验证与判定→输出结果），将结构化 JSON 输出要求前置；审计 agent 默认只读，Python 从最终回复解析并物化 `audit_verdict.json` / `audit.md`
- **baseline_commit 动态 git diff**: worker 启动前记录 `git rev-parse HEAD` 到 task 的 `baseline_commit` 字段，审计 prompt 动态注入精确的 `git diff {baseline_commit}` 指令。tempdir 模式下跳过（无 git 历史）
- **criteria_results 逐条追踪**: audit_verdict.json 新增 `criteria_results` 数组，每条验收标准记录 `criterion`/`passed`/`evidence`，redo 反馈中标注已通过和未通过的标准，支持 worker 局部修复
- **incomplete_hint.md 缺失信息传递**: INCOMPLETE 审计结果时，将缺失工作信息写入 `tasks/{task_id}/incomplete_hint.md`，resume prompt 自动注入该内容，让 worker 知道该补什么
- **chaos_mode 语气优化**: strict 模式改为强硬直接但不使用脏话的措辞，避免触发 LLM 安全过滤；polite 模式保持专业温和
- **score 阈值一致性**: prompt 中明确要求 "score < threshold 时必须判定为 FAIL"，系统侧保留强制翻转作为安全网，反馈措辞改为"未达到通过线"而非"强制判定"
- **产出文件清单注入**: 审计 prompt 自动从 task 元数据中读取 `output_files`，在 prompt 中列出任务声明的产出文件列表，引导审计 agent 逐个验证文件存在性和内容正确性
- **三层验收标准注入**: 审计 prompt 自动检测并注入三层验收依据：(1) 全局标准 `criteria.md` + `iron-rules.md`，(2) 调用方文档 `objectives.md` + `custom-criteria.md`（如存在），(3) 任务级 `acceptance_criteria` 字段（如非空）。三层标准具有同等效力，任何一层未满足都应判定为 FAIL
- **任务级验收标准**: `add_tasks` 支持 `acceptance_criteria` 字段（字符串），存入 mission.json，允许调用方为不同子任务设定差异化的验收要求
- **VERDICT 判定边界量化**: PASS/FAIL/INCOMPLETE 三种判定有明确的量化边界（INCOMPLETE 要求已完成 >50% 且方向正确），默认「拿不准选 FAIL」
- **评分锚点标定**: 审计评分提供 5 级参照表（0.9-1.0 优秀 / 0.8-0.89 达标 / 0.6-0.79 不足 / 0.4-0.59 较差 / 0.0-0.39 很差），使不同审计 agent 对同一质量水平的打分趋于一致
- **git diff 子代理模板**: 审计 prompt 包含明确的 Agent 子代理 prompt 示例，引导审计 agent 通过 `git diff HEAD~3 --stat` 和 `git diff HEAD~3 -- <file>` 验证实际代码变更
- **追加反馈不压缩**: redo 反馈写入 `current_feedback.md`，不压缩、不改写原文；历史 `[COMPACT]` 标记仅作为旧 context 切分兼容，不代表当前会主动 compact。
- **结构化 VERDICT 解析**: 优先从 audit_verdict.json 解析（最可靠），其次 audit.md 文件；兜底从 agent stdout 先解析结构化 JSON verdict，再回退到行首 VERDICT 声明，避免普通 stdout PASS 绕过 schema / 双源校验
- **VERDICT fallback 语义修正**: 审计 agent 正常完成（SUCCESS）但未输出有效 VERDICT 时，返回 FAIL（触发任务重做）而非 ERROR（触发审计重试），避免语义混淆
- **harness_diagnostics 边界**: schema/parser/fallback/gate 产生的框架诊断写入 `audit_verdict.json.harness_diagnostics[]`，业务 `issues[]` 只保留 audit agent 的软问题或项目问题。redo/error summary 会单独展示 diagnostics，但不会把它们提升为业务验收标准。
- **structured discovered findings**: checker 新发现的 blocking 质量问题必须通过 `new_quality_findings[]` 或 failed `criteria_results[]` 结构化表达，并带 evidence；普通 `issues[]` 不自动提升。promote 后写入 `acceptance/discovered-findings.jsonl`，并同步渲染当前 pending 的 `acceptance/discovered-criteria.md`。
- **discovered lifecycle**: `discovered-findings.jsonl` 是 append-only 事件流，同一 `hash` 的最后一条事件决定状态；支持 `pending` / `resolved` / `superseded`。hash 使用现有 `_normalize_issue()` 风格的 SHA-256，输入为 `criterion + "\n" + evidence`。JSONL append、hash 判重和 markdown 渲染在同一文件锁内完成；JSONL 写失败时不会单独写 markdown。
- **discovered 兼容读取**: `discovered-criteria.md` 读取兼容旧格式 `- [task_id @ timestamp] issue text` 与新格式 `- [task_id] criterion` + 缩进 `evidence/status` 元数据。worker/checker prompt 只注入当前 pending 条目，resolved/superseded 只保留在 JSONL 历史中。
- **审计 agent heartbeat**: 审计 agent 配置了 heartbeat_path 和 transcript_path，monitor 窗口可实时显示审计进度（turn/elapsed/last_tool）
- **审计 agent 可被 kill**: 审计 agent 的 AgentRunner 注册到 `_active_runners`，Ctrl+C 或 rate limit 时能同时终止 worker 和 audit agent
- **audit_executor 快速退出**: shutdown 时 `audit_executor.shutdown(wait=False)` 避免等待卡住的审计 agent 长达 30 分钟
- **审计响应停止文件**: 审计循环中每次审计前检查 shutdown 信号和停止文件，检测到时回退任务状态为 COMPLETED 并中断

## 重试与恢复细节

- **Resume prompt 增强**: resume 时包含上次执行进度（turn/last_tool/elapsed）和 context.md、shared-context.md 的路径引用，帮助 agent 快速定位断点并回顾上下文
- **超时重试上限**: `max_retry_count` 配置（默认 10，可设 0 表示无限），防止死循环任务永远不停
- **Audit redo limit**: `max_redo_count` defaults to 200. Redo/session behavior follows config: reuse session first, then request isolation at configured thresholds; Claude Code CLI uses fork-session, Codex CLI degrades to a new session. Feedback is overwritten in `current_feedback.md` and truncated at MAX_PROMPT_CHARS when needed.
- **Summary resume retry**: after a summary timeout, retry preserves `session_id` through the active CLI adapter (Claude resumes; Codex follows adapter semantics) so completed first-attempt work is not wasted.
- **Codex transient capacity lossless retry**: `Selected model is at capacity` is detected by the adapter as a transient error. Worker returns to `PENDING`; audit returns to `COMPLETED`; both back off via `lossless_retry_backoff_seconds` and reserve one same task/role quota credit so the next relaunch does not count against `max_total_agent_runs`. Summary restarts the runner with the same backoff but is capped by `summary_lossless_retry_max_count`, then writes fallback summary. All paths preserve existing session, do not consume redo/audit_retry, and do not trigger global cooldown.
- **归纳总结兜底透明化**: summary agent 两次失败后兜底写入的 summary.md 带有明确警告标记，输出 JSON 包含 `summary_quality: "fallback"` 字段
- **归纳总结 rate limit 感知**: summary agent 触发 rate limit 时不盲目重试，直接输出 `rate_limit_shutdown` 状态并退出；非 rate limit 失败才重试一次

## Rate Limit 细节

- **实时 stderr rate limit 检测**: stderr 监控线程通过 threading.Event 实时检测 rate limit 信号，无需等待进程结束即可触发全局中断
- **Rate limit 模式精确匹配**: rate limit 检测模式收紧（如 `" 429 "` 替代 `"429"`，`"over capacity"` 替代 `"capacity"`），避免文件路径或日志中的无关字符串误触发全局中断
- **冷却标记原子写入**: `_trigger_rate_limit_stop` 使用 `os.open(path, O_CREAT|O_EXCL|O_WRONLY)` + 进程内 `threading.Lock` 双重保护，保证并发触发时只有首个写入者成功，后续 rate limit 不会延长已存在的冷却窗口
- **冷却时长上限**: `rate_limit_cooldown_hours` 被 `MAX_RATE_LIMIT_COOLDOWN_HOURS = 168` 截断，防止配置错误导致任务被锁死超过一周
- **冷却标记损坏保护**: `_read_rate_limit_stop` 在 JSON 损坏或缺失 `cooldown_until` 字段时抛出 RuntimeError；`_check_rate_limit_cooldown` 捕获后返回 `rate_limit_cooldown_corrupt` 状态，避免把损坏当成"无冷却"继续刷 API
- **Codex 容量中断排除**: `Selected model is at capacity` 不进入 `detect_rate_limit` / `_trigger_rate_limit_stop` 路径，避免把短暂模型容量波动误判成全局 rate limit。
- **AUDITING 任务 shutdown 修正**: `_audit_task` 检测 shutdown 时先读取当前任务状态，按触发原因写入 `RATE_LIMITED`（rate limit）或 `COMPLETED`（普通 shutdown），并用 `current != 目标` 守卫防止触发 COMPLETED→COMPLETED 的非法状态转移
- **COMPLETED→RATE_LIMITED 合法化**: `state_manager` 在 COMPLETED 的允许转移列表中加入 `RATE_LIMITED`，支持审计结束前被 rate limit 中断的场景

## CLI 适配层

- **Adapter abstraction**: `scripts/cli_adapter.py` keeps CLI-specific behavior behind `CliAdapter`: command construction (`build_command`), stream readers (`create_reader`), text/tool/result parsing (`extract_text` / `extract_tool_uses` / `is_result_event`), session hints (`extract_resume_hint`), rate-limit detection (`detect_rate_limit`), and lossless transient-retry detection (`detect_lossless_retryable_error`).
- **注册表**: `_ADAPTER_REGISTRY` 以 `cli_type` 字符串为 key 注册具体实现，目前包含 `ClaudeCliAdapter` 与 `CodexCliAdapter`；新增其它 CLI 时只需实现子类并注册，`AgentRunner` / `Auditor` / `Orchestrator` / `agent_window.py` 应继续只依赖 adapter 抽象
- **CLI 路径别名**: `cli_path` fallback 顺序为 `SIMPLE_HARNESS_CLI_PATH`（多 CLI 通用，推荐）→ 当前 adapter 专属环境变量（Claude: `CLAUDE_CLI_PATH`；Codex: `CODEX_CLI_PATH`）→ adapter 默认命令（Claude: `"claude"`；Codex: `"codex"`）
- **macOS 启动诊断**: AgentRunner 在 Popen 抛 FileNotFoundError / PermissionError 时调用 `_diagnose_launch_failure`，自动识别 Gatekeeper 隔离属性、权限缺失并给出 `xattr -d com.apple.quarantine ...` 之类可执行提示

## 监控与日志细节

- **stderr monitoring**: a background thread reads stderr from the active adapter CLI subprocess and records auth/network/rate-limit diagnostics into transcript output.
- **心跳文件**: 每次工具调用后原子写入 heartbeat.json，可外部监控 agent 是否存活
- **NDJSON transcript 持久化**: 每个 agent 的完整事件流实时写入 transcript.ndjson，保留全部过程信息（含 stderr）
- **Monitor verbose 模式**: `--verbose` 标志显示更多 transcript 文本（5 行，120 字符截断），便于实时观察 agent 工作细节

## 线程与进程管理细节

- **NDJSON reader 线程清理**: stop() 方法增加 thread.join(timeout=10)，确保后台读取线程正确退出
- **stderr 线程安全**: stderr 输出使用 `collections.deque(maxlen=200)` 替代普通 list，自动淘汰旧元素，避免多线程下 list 操作竞争
- **total_timeout 窗口模式兜底**: FileTailReader 的 total_timeout 在窗口模式下也始终生效，防止 agent 进程卡死但不退出时无法兜底
- **Windows process-tree kill**: when a CLI subprocess is launched through `shell=True` on Windows, `taskkill /F /T /PID` terminates the full process tree instead of only the cmd.exe shell.

## Resume 与清理细节

- **Hook fallback 机制**: SessionStart hook 除检查 active_mission.json 外，还 fallback 检查 .simple-harness/mission.json，确保 Phase 1-3 崩溃后也能提示恢复
- **Resume 增强**: 恢复时自动清理残留 lock 文件、更新 hook 状态、清理非 RUNNING 任务的残留 tempdir、worktree 模式下清理残留 worktrees
- **智能清理**: cleanup.py 支持 `--mode auto`，根据 mission.json phase 智能决定清理策略（DONE→清 transcript+lock，活跃→只清 lock）
- **系统临时目录清理**: cleanup.py 支持 `--mode clean-tempdirs`，扫描系统临时目录删除残留的 lm-* 目录；DONE 阶段 auto_cleanup 自动执行
- **执行阶段自动检测残留状态**: `_phase_execute` 启动时检测 RUNNING/RATE_LIMITED/TIMEOUT 任务，自动路由到 resume，无需手动指定 `--phase resume`

## Windows 独立窗口细节

- **Windows 独立窗口模式**: Windows 下所有 agent（worker/audit/summary）自动在独立 console 窗口中运行（通过 `agent_window.py` 桥接），窗口中显示人类可读的实时进度（时间戳、Turn、工具调用、文本摘要），同时通过文件 IPC 将 NDJSON 事件流传递给编排器
- **窗口关闭检测**: 用户手动关闭某个 agent 窗口时，编排器通过 `process.poll()` + sentinel 文件缺失检测到，标记该任务为 FAILED

## tempdir 隔离细节

- **tempdir 回写原子性**: 回写过程使用带时间戳的 staging 目录（`.simple-harness-staging-{task_id}-{timestamp}`），避免重做时 staging 目录名冲突导致残留文件混入。创建前自动清理同一 task 的旧 staging 残留
- **tempdir 回写日志**: 回写结果记录到 writeback_log.json，任何文件回写失败时保留 tempdir 不清理，供手动恢复
- **tempdir marker 二次校验**: cleanup.py 清理残留 tempdir 时，读取 `.simple-harness-marker` 文件内容校验 task_id 格式合法性，如有 mission.json 还会校验 task_id 是否存在于任务列表中

## 安全性细节

- **task_id 白名单校验**: 所有 task_id 在 `add_tasks` 和 `AgentRunner.__init__` 中双重校验，只允许 `[a-zA-Z0-9_-]`，防止 `shell=True` 下的命令注入（task_id 会出现在 `--name` 参数中）
- **shell=True risk mitigation**: on Windows, resolve the active adapter CLI executable with `shutil.which()` and launch with `shell=False` when possible; fall back to `shell=True` only when resolution fails (for example a .cmd shim is not on PATH).
- **output_files 冲突检测**: `add_tasks` 时检查并发任务之间的 output_files 是否有交集（排除有依赖关系的任务对）；并发冲突直接抛出 `ValueError` 拒绝任务注册，串行依赖任务共享产物仍允许
- **文件锁 seek(0)**: Windows 下 msvcrt.locking 在加锁/解锁前先 `f.seek(0)`，确保锁定文件头部而非 append 模式下的末尾位置
- **文件锁超时 retry**: `_atomic_write` 锁超时时先 retry 3 次（每次 sleep 0.1），全部失败才走无锁降级，减少并发写入的 lost update 风险
- **Lock 文件安全清理**: `_cleanup_stale_lock` 删除前检查 lock 文件的 mtime（60 秒阈值）和文件中记录的 PID 是否存活，避免误删正在运行的 orchestrator 的锁

## 全局 agent 启动保底

- **max_total_agent_runs 保底上限**: 全局计数器跟踪所有 agent 子进程启动次数（worker + audit 合计），持久化到 mission.json 的 `total_agent_runs` 字段，跨 resume 累计。超限时打印每个任务的详细状态表（status/attempt/redo/audit_retry/error）和消耗 Top 5 排名，然后触发 shutdown。默认 150，设 0 取消限制

## 分级升级机制

- **四级渐进式升级**: 基于单任务 `attempt` 数（总 worker 运行次数），在审计失败（redo）和超时重试（retry）两条路径统一触发升级。两条路径共用模块级 `get_escalation_level(attempt, config)` 函数
- **Tier 1 — WARN（默认 attempt≥10）**: 在正常 redo 流程基础上追加方向性警告到 context.md，提示 worker 停下来重新审视方案方向。不改变 session 策略
- **Tier 2 — RESET（默认 attempt≥20）**: 清除 session_id（丢弃所有对话历史和 tool-use 结果），剥离 context.md 中所有历史反馈，只保留原始任务描述 + 换思路指令。等价于"去掉所有 tool-use 结果"——对话历史在 session 里不在 context.md 里，清 session 即清对话
- **Tier 3 / DEEP_RESET**: after RESET, `_build_error_summary` reads current `audit_verdict.json` plus archived `attempts/*/audit_verdict.json`, dedupes historical issues / failed criteria, and injects a compact common-failure summary into context.md.
- **Tier 4 — NUCLEAR（默认 attempt≥100）**: 在 DEEP_RESET 基础上，提取全量历史错误（不限最近 5 条），注入"所有历次失败的根本原因"汇总，指令措辞为"从需求的第一原则出发重新推导"。绝不说"用最简单方式"以避免 LLM 偷懒
- **Error-summary construction**: `_build_error_summary` scans `attempts/*/audit_verdict.json` and the current `audit_verdict.json`, reads business `issues[]`, `criteria_results[].passed=false`, and separately labeled `harness_diagnostics[]`, then normalizes/dedupes them into a compact recent/frequent summary.
- **`_extract_original_context` 增强**: 除识别 `AUDIT_FEEDBACK_SEPARATOR` 和 `[COMPACT]` 标记外，还识别升级指令标题（方向性警告/强制换思路/深度重置/紧急重置），确保高级别升级能正确剥离低级别写入的指令
- **timeout 路径统一**: orchestrator 的 `_handle_task_result` TIMEOUT 分支在决定重试后，调用 `get_escalation_level` 检查升级级别，reset/deep_reset/nuclear 时构造 Auditor 调用 `_apply_hard_escalation` 重写 context.md 并清 session。`_build_resume_prompt` 不再注入升级文本（升级后 session 已清，走 `_load_task_prompt` 全量 prompt）

## 归档与清理细节

- **Phase 6 自动归档**: 归纳总结完成后，自动将 `.simple-harness/` 重命名为 `.simple-harness-archive-{yyyyMMdd_HHmmss}/`，保留所有产出文档（result.md、audit.md、transcript.ndjson、heartbeat.json 等）供人工审计
- **不再自动清理产出**: Phase 6 完成后不再调用 `auto_cleanup`，所有 agent 产出文档完整保留在归档目录中
- **手动清理**: 如需清理归档目录，可手动删除 `.simple-harness-archive-*` 目录，或使用 `cleanup.py --mission-dir <archive-dir> --mode clean`

## 新增配置项

- **chaos_mode**: `"strict"` (默认) 或 `"polite"`，控制审计反馈中的语气。strict 使用攻击性语言训斥 worker agent，polite 使用严厉但专业的语言
- **priority**: 任务级别字段（int，默认 0），越大越优先执行。`get_runnable_tasks` 按 priority 降序返回可执行任务
