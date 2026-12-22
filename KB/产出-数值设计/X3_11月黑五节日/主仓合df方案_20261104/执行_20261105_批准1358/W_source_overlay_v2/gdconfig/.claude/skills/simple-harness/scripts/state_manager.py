#!/usr/bin/env python3
"""
Simple-Harness 任务状态管理器

管理 .simple-harness/mission.json 的读写与状态转换。
线程安全，原子写入（含跨进程文件锁），Windows 兼容。

Mission 状态机:
  INIT -> REQUIREMENTS -> ACCEPTANCE -> PLANNING -> EXECUTING -> SUMMARIZING -> DONE

Task 状态机:
  PENDING -> RUNNING -> COMPLETED -> AUDITING -> AUDIT_PASS
               |                      |
               +-> TIMEOUT            +-> AUDIT_FAIL -> PENDING
               +-> FAILED             +-> AUDIT_ERROR -> AUDITING
"""

import copy
import errno
import json
import os
import re
import sys
import threading
import time
import uuid
from datetime import datetime, timezone
from typing import Dict, Iterator, List, Optional, Tuple

from io_utils import write_json_atomic


# task_id 白名单正则：只允许字母、数字、下划线、连字符
_VALID_TASK_ID_RE = re.compile(r'^[a-zA-Z0-9_-]+$')

# Windows 盘符正则：C:\ 或 C:/
_DRIVE_LETTER_RE = re.compile(r'^[a-zA-Z]:[/\\]')


def _validate_relative_path(rel_path: str, *, base_label: str) -> str:
    """校验 rel_path 是合法的相对路径，防止路径穿越攻击。

    拒绝条件：
    - 绝对路径（os.path.isabs 或以 /、\\ 开头）
    - Windows 盘符（C:/、D:\\）
    - 含 '..' 的任意路径段
    - 以 '~' 开头
    - 含 null 字节
    - 空字符串

    合法时统一返回 POSIX 风格（/ 分隔）的相对路径。
    非法时抛 ValueError（含 base_label 提示来源）。
    """
    if not isinstance(rel_path, str):
        raise ValueError(
            "{}: 路径必须是字符串，得到 {}".format(base_label, type(rel_path).__name__))
    if not rel_path:
        raise ValueError("{}: 路径不能为空字符串".format(base_label))
    if '\x00' in rel_path:
        raise ValueError("{}: 路径含非法 null 字节: {!r}".format(base_label, rel_path))
    if rel_path.startswith('~'):
        raise ValueError("{}: 路径不能以 '~' 开头: {!r}".format(base_label, rel_path))
    if os.path.isabs(rel_path):
        raise ValueError("{}: 不允许绝对路径: {!r}".format(base_label, rel_path))
    if _DRIVE_LETTER_RE.match(rel_path):
        raise ValueError("{}: 不允许 Windows 盘符路径: {!r}".format(base_label, rel_path))
    # 规范化分隔符后检查各 segment
    normalized = rel_path.replace('\\', '/')
    for segment in normalized.split('/'):
        if segment == '..':
            raise ValueError(
                "{}: 路径不允许包含 '..' 段: {!r}".format(base_label, rel_path))
    return normalized


# ---------------------------------------------------------------------------
# 跨平台文件锁
# ---------------------------------------------------------------------------

class LockTimeoutError(OSError):
    """文件锁获取超时。"""
    pass


def _lock_file(f, timeout=10.0):
    """对已打开的文件对象加排他锁。超时抛 LockTimeoutError。"""
    if sys.platform == "win32":
        import msvcrt
        lock_size = 1  # 固定值，避免文件大小变化导致 lock/unlock 不匹配
        deadline = time.monotonic() + timeout
        while True:
            try:
                # Fix 1: 确保从文件头部加锁，避免 append 模式下指针在末尾导致锁不生效
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, lock_size)
                return
            except (IOError, OSError):
                if time.monotonic() >= deadline:
                    raise LockTimeoutError(
                        "文件锁获取超时 ({:.1f}s)".format(timeout))
                time.sleep(0.05)
    else:
        # Fix 22: 改用非阻塞模式 + 重试循环（与 Windows msvcrt.LK_NBLCK 方案对称），
        # 消除旧方案中后台线程在 NFS/APFS 上可能永久阻塞导致的线程泄漏风险。
        import fcntl
        deadline = time.monotonic() + timeout
        while True:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return
            except (IOError, OSError):
                if time.monotonic() >= deadline:
                    raise LockTimeoutError(
                        "文件锁获取超时 ({:.1f}s)".format(timeout))
                time.sleep(0.05)


def _unlock_file(f):
    """释放文件锁。失败时静默。"""
    try:
        if sys.platform == "win32":
            import msvcrt
            try:
                lock_size = 1  # 与 _lock_file 保持一致
                # Fix 1: 与 _lock_file 对称，从文件头部解锁
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, lock_size)
            except Exception:
                pass
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_UN)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# 状态机定义
# ---------------------------------------------------------------------------

VALID_PHASE_TRANSITIONS = {
    "INIT": ["REQUIREMENTS"],
    "REQUIREMENTS": ["ACCEPTANCE"],
    "ACCEPTANCE": ["PLANNING"],
    "PLANNING": ["EXECUTING"],
    "EXECUTING": ["SUMMARIZING"],
    "SUMMARIZING": ["DONE"],
}

VALID_TASK_TRANSITIONS = {
    "PENDING": ["RUNNING", "FAILED"],  # FAILED: 依赖任务失败时级联标记
    "RUNNING": ["COMPLETED", "TIMEOUT", "FAILED", "PENDING", "RATE_LIMITED",
                "WRITEBACK_PENDING", "LOOP_DETECTED"],  # Fix 1.11: worker 完成后先进 WRITEBACK_PENDING
    # 2.1: 加 RATE_LIMITED — 允许 rate-limit 期间被中断回写的任务回退到 RATE_LIMITED 等冷却到期 resume
    "WRITEBACK_PENDING": ["COMPLETED", "FAILED", "PENDING", "RATE_LIMITED"],  # Fix 1.11: 回写中间状态
    "COMPLETED": ["AUDITING", "RATE_LIMITED"],
    "AUDITING": ["AUDIT_PASS", "AUDIT_FAIL", "AUDIT_ERROR", "COMPLETED", "RATE_LIMITED", "FAILED", "PENDING"],
    "AUDIT_FAIL": ["PENDING", "FAILED"],
    "AUDIT_ERROR": ["AUDITING", "FAILED"],
    "TIMEOUT": ["PENDING", "FAILED"],
    "RATE_LIMITED": ["PENDING"],
    # 死循环检测：worker 反复调用相同工具被 agent_runner 中断后到达此态。
    # PENDING：第一次命中时，orchestrator 升档 sonnet→opus 后重试一次（清 session）。
    # FAILED：已经在 opus 上仍命中（或不允许升档时），彻底放弃。
    "LOOP_DETECTED": ["PENDING", "FAILED"],
    # 1.4: reaudit 入口专用路径 — 将 AUDIT_PASS 归档并重新触发审计
    "AUDIT_PASS": ["COMPLETED"],
}

TERMINAL_TASK_STATUSES = {"AUDIT_PASS", "FAILED"}

DEFAULT_CONFIG = {
    "max_concurrent_workers": 3,
    "max_audit_concurrency": 3,
    "startup_timeout_minutes": 3,
    "idle_timeout_minutes": 10,
    "timeout_minutes": 60,
    "max_redo_count": 200,  # 审计重做上限（0=无限）
    # 超时重试上限：永远超时的任务必须有总闸，避免无限烧 token。
    # 与 max_redo_count 对齐为 200；触达后任务标记 FAILED。设 0 表示无限（不推荐）。
    "max_retry_count": 200,
    # 统一升档语义：sonnet 失败这么多次后升 opus（worker 段和 audit 段对称）。
    # init_mission 时把这个值展开成 escalation_upgrade_at = N+1（worker）和
    # max_audit_retries = N+1（audit）。用户若手工显式设置那两个字段则尊重显式值。
    # 含义：sonnet 跑 N 次都失败，第 N+1 次启动用 claude-opus-4-6[1m]。
    "tier_upgrade_after_failures": 5,
    # 审计 agent 升档阈值（派生字段，建议通过 tier_upgrade_after_failures 间接设置）：
    # audit_retry_count >= max_audit_retries-1 时升档到 advanced（claude-opus-4-6[1m]）。
    # 设 0 禁用升档。
    "max_audit_retries": 6,  # 即 sonnet 5 次 ERROR 后第 6 次用 opus
    # Fix 4.3: max_audit_error_retries 也加入 DEFAULT_CONFIG（之前只在 orchestrator.py
    # 用 hardcoded fallback 5,导致用户无法通过 config 覆盖）
    # 语义:审计 agent 连续 ERROR/no_output 达此值时放弃任务(标 FAILED),
    # 与 max_audit_retries(升档阈值)不同。
    # v5: 调到 10 确保 max_audit_retries(6) <= max_audit_error_retries(10)，
    # 保持"升档阈值 ≤ 放弃阈值"的不变量。
    "max_audit_error_retries": 10,
    # 升档到 advanced (opus) 后 ERROR 重试的硬上限。
    # 旧实现：opus 享有"无限 ERROR 重试"豁免（仅 LOOP_DETECTED 终止）。
    # 当 opus 撞 quota 503 时会刷 API 数千次。设个保底值，0 表示无限（保留旧行为）。
    "max_audit_error_retries_advanced": 50,
    "max_execute_audit_cycles": 0,  # 执行-审计循环上限（0=无限，仅 rate limit 停止）
    "max_total_agent_runs": 0,  # 全局 agent 启动次数上限（0=无限，仅 rate limit 停止）
    "lossless_retry_backoff_seconds": 5,  # Backoff before Codex transient capacity lossless retries
    "summary_lossless_retry_max_count": 12,  # Summary capacity retry cap before fallback summary
    # 分级升级阈值（基于单任务 attempt 数，0=禁用该级别）
    "escalation_warn_at": 10,      # Tier 1: 方向性警告
    "escalation_reset_at": 20,     # Tier 2: 清 session + 剥离反馈，换思路
    "escalation_deep_reset_at": 50,  # Tier 3: 清 session + 剥离反馈 + 历次错误汇总
    "escalation_nuclear_at": 100,  # Tier 4: 清 session + 原始需求 + 全量错误汇总
    # Tier 5 — 模型升档：attempt 达阈值时将 worker tier 升为 advanced（sonnet→opus），
    # 同时清 session 并以升档点为基准重置 escalation 计数（opus 侧再跑一轮 warn→reset→...）。
    # 每个任务只升档一次；0 表示禁用。
    # 派生字段：默认值由 tier_upgrade_after_failures + 1 计算（升档触发条件是 next_attempt >= 阈值，
    # 即 attempt=N 失败后 next_attempt=N+1 触发升档；要求 sonnet 失败 N 次故阈值 N+1）。
    "escalation_upgrade_at": 6,
    # M3 — 审计 agent 最后一次重试时使用的 tier（当当前 audit tier 不是 advanced 时生效）。
    # 默认行为：audit 以 worker tier（sonnet）起步，连续 ERROR 达阈值后升档到 advanced（opus）。
    # 设为空字符串禁用升档。
    "audit_last_retry_tier": "advanced",
    # 停滞检测：worker 连续 N 次 redo 无实质性改动时加速升级
    "stagnation_threshold": 3,  # 连续无改动次数达到此值时触发加速升级（0=禁用）
    # R2 6.1: 默认调到 30000（MAX_PROMPT_CHARS=100000 的 30%）。
    # 旧默认 5000 在正常 shared-context.md 下持续触发误报，告警疲劳。
    "context_size_warn_threshold": 30000,  # worker prompt 上下文警告阈值（字符数）
    # R2 4.3: audit prompt 预估体积警告阈值（含 acceptance/ 下五类共享文件）。
    # 80% × MAX_AUDIT_PROMPT_CHARS(80000) ≈ 64000，超过该值有触发结构感知截断风险。
    "audit_context_size_warn_threshold": 64000,
    "heartbeat_stale_threshold_sec": 300,  # 心跳文件过期阈值（秒）
    # 死循环检测：worker 反复调用相同 (tool_name, input_fp) 时主动 kill 子进程，
    # 避免 sonnet 等模型在退化 prompt 上烧完 60min total_timeout。
    # 阈值 = 同一指纹累计调用次数；0 禁用。默认 10 比较保守（正常工作流不会反复
    # 调用同一命令 10 次）。命中后任务进 LOOP_DETECTED → FAILED，不重试。
    "loop_detection_threshold": 10,
    # --- 模型 tier 抽象（CLI-neutral） --------------------------------------
    # tiers 定义两个逻辑档位，具体的 model / effort 由 CliAdapter 翻译成当前 CLI 的参数。
    # 抽象 effort 级别: low / medium / high / xhigh（xhigh 在 Claude CLI 上映射为 max）。
    # 角色 → tier 的映射：所有角色默认走 worker tier（sonnet）；
    # 审计 agent 先用 sonnet 审，连续失败达到 max_audit_retries-1 时自动升档到 advanced（opus）。
    "tiers": {
        # 锁定具体版本号（claude-{sonnet|opus}-4-6[1m]）。配置层固定模型,
        # 让代码（setup 脚本/调用方）不再用 worker_model/audit_model 显式覆盖,
        # 走 tiers + role_tier 抽象选档（worker / advanced）即可。
        "worker":   {"model": "claude-sonnet-4-6[1m]", "effort": "high"},
        "advanced": {"model": "claude-opus-4-6[1m]",   "effort": "max"},
    },
    "role_tier": {
        "worker":    "worker",
        "audit":     "worker",
        "summarize": "worker",
    },
    # --- 旧字段（仍然生效作为显式覆盖层，为 None 时回退到 tier 解析） -------
    "model": None,
    "worker_model": None,   # worker agent 模型（None 时由 tiers[role_tier.worker] 决定）
    "audit_model": None,    # audit agent 模型（None 时由 tiers[role_tier.audit] 决定）
    "summarize_model": None,  # summarize agent 模型（None 时由 tiers[role_tier.summarize] 决定）
    "effort": None,              # 通用 effort 覆盖（None 时由 tier 决定）
    "worker_effort": None,       # Worker effort 覆盖
    "audit_effort": None,        # Audit effort 覆盖
    "summarize_effort": None,    # Summarize effort 覆盖
    "isolation_mode": "tempdir",  # "shared", "tempdir" 或 "worktree"
    "windowed": None,  # None=自动(Windows下True), True/False=强制
    "silent_mode": False,  # C1: 静默模式，agent 不弹窗，仅 monitor 可见
    "chaos_mode": "strict",
    # 工具白名单（可覆盖）
    "worker_tools": ["Bash", "Read", "Write", "Edit", "Glob", "Grep"],
    "audit_tools": ["Read", "Glob", "Grep", "Agent"],
    "summary_tools": ["Read", "Glob", "Grep", "Write", "Bash"],
    # CLI 路径（None=由当前 CliAdapter 解析 SIMPLE_HARNESS_CLI_PATH / CLI 专属环境变量 / 默认命令）
    "cli_path": None,
    # CLI 类型（决定使用哪个 CliAdapter；None/"claude"=Claude Code CLI，"codex"=Codex CLI）
    "cli_type": None,
    # Cross-audit mode: keep worker/summary on cli_type, but run audit with the
    # other supported CLI (claude <-> codex). Disabled by default for backward
    # compatibility.
    "cross_audit_cli": False,
    # Optional explicit audit CLI override. When set, this takes precedence over
    # cross_audit_cli. audit_cli_path is intentionally separate from cli_path so
    # the main CLI executable path is not accidentally reused for the audit CLI.
    "audit_cli_type": None,
    "audit_cli_path": None,
    # Rate limit 全局冷却时长（小时）。触发后在此时长内拒绝任何 execute/resume，
    # 直到冷却过期或执行 --phase clear-rate-limit 手动清除。
    "rate_limit_cooldown_hours": 4,
    # 1.9: 是否允许 iron-rules.md 为空（或仅有占位符）。
    # True（默认）: 空 iron-rules.md 时审计跳过铁律层校验，不报 ERROR。
    # False: 空 iron-rules.md 会导致审计 ERROR（旧行为）。
    "allow_empty_iron_rules": True,
    # 1.8: criteria.md 验收标准最少条数（默认 2）。
    "criteria_min_count": 2,
    # 2.1: RATE_LIMITED session 最大有效时长（小时）。
    # resume 时若 now - session_set_at > session_max_age_hours，清 session 走全新 prompt。
    # 默认 24h — rate limit 冷却期（最长 168h）内 session 早已失效，24h 足够保守。
    "session_max_age_hours": 24,
    # R2 1.3: INCOMPLETE 路径的 stagnation / 强制 FAIL 阈值（连续 INCOMPLETE 计数）
    # incomplete_stagnation_at: ≥此值 + _detect_stagnation 命中 → 写入 incomplete_hint.md 警告
    # incomplete_force_fail_at: ≥此值 → 强制翻转为 FAIL 触发 redo 与 escalation 体系（0=禁用）
    "incomplete_stagnation_at": 3,
    "incomplete_force_fail_at": 5,
    # R2 4.1: discovered-criteria.md 内联到 audit prompt 时的最大行数（超长时只保留最后 N 行）
    # 仅在 prompt 触发超限截断时生效；正常路径 audit agent 自己 Read 完整文件
    "discovered_inline_max_lines": 200,
    # R2 4.2: karpathy-guidelines.md 注入到 audit prompt 时的最大字符数（防单一参考撑爆 prompt）
    "karpathy_guidelines_max_chars": 5000,
    # --- 任务粒度铁律（plan 阶段强制约束，违反 add_tasks 直接 ValueError）---
    # 单个 task 的 output_files 上限。让单 worker 的工作量不爆炸，避免"挑 1-2 个文件就交工"。
    # 0 表示禁用此校验。
    "max_output_files_per_task": 3,
    # 单个 task 的 input_files 上限。0 表示禁用。
    "max_input_files_per_task": 10,
    # 总产物数 ≥ outputs_threshold 时强制至少 min_tasks 个 task。
    # 防止"3 个产物塞 1 个 task,9 个产物塞 1 个 task"这种粒度退化。
    # 设为 None 或空 dict 禁用。
    "min_tasks_when_outputs_above": {"outputs_threshold": 6, "min_tasks": 3},
    # --- session 复用 / fork（worker 段）---
    # FAIL 路径默认走 --resume 复用 session，让 cache 命中。
    # 取值: "resume"(默认) | "clear"(每次 FAIL 都清 session,旧行为)
    "fail_session_strategy": "resume",
    # 第 N 次 redo 时给下次启动加 --fork-session（隔离原对话历史，新分支续做）。
    # 设 0 禁用 fork；默认禁用，交由 fail_session_keep_period=6 保证
    # 第 1-5 次 redo 复用 session，第 6 次 fresh session。
    "fail_fork_at_redo": 0,
    # session 保留兜底上限：redo_count 超过此值强制清 session。0 表示无上限。
    "fail_max_session_keep": 0,
    # 周期性 session 重置：当 new_redo_count 为该值的非零倍数时强制清 session。
    # 默认 6 表示「连续 5 次 redo 复用 session，第 6 次 redo 走全新 session」。0 禁用。
    # 与 fail_max_session_keep（一次性兜底）的区别：本字段是周期性触发（6/12/18/...）。
    "fail_session_keep_period": 6,
    # --- session 复用 / fork（audit 段，与 worker 对称）---
    "audit_session_strategy": "resume",
    # 第 N 次 ERROR 时给下次 audit 启动加 --fork-session。0 禁用；
    # 默认禁用，交由 audit_session_keep_period=6 控制周期性 fresh session。
    "audit_fork_at_retry": 0,
    # worker 跑了新一轮（attempt 边界）时是否 fork audit session；默认关闭，
    # 避免第 1-5 次内提前隔离。
    "audit_fork_on_attempt_change": False,
    # audit session 保留兜底：audit_retry_count 超过此值强制清 audit session。0 无上限。
    "audit_max_session_keep": 0,
    # 周期性 audit session 重置：当 audit_total_invocations 为该值的非零倍数时
    # 强制清 audit_session_id。默认 6 表示「连续 5 次 audit 复用 session，第 6 次走全新 session」。0 禁用。
    "audit_session_keep_period": 6,
    # Redo guard: when a task is repeatedly rejected by audit, launch an
    # independent read-only guard review of the worker/checker/redo loop.
    # next redo_count > 6 runs one standard guard review; next redo_count > 10
    # runs a fresh detailed guard review on every redo. Guard may stop the
    # whole mission only for evidence-backed framework bugs or redo dead loops.
    "redo_guard_enabled": True,
    "redo_guard_review_after": 6,
    "redo_guard_detailed_after": 10,
    "redo_guard_timeout_minutes": 30,
    # Retry transient guard runner failures or unparseable guard output once.
    # This value is retry count after the initial guard attempt; 0 disables.
    "redo_guard_max_retries": 1,
    "redo_guard_tools": ["Read", "Glob", "Grep"],
}

MISSION_SUBDIRS = ["requirements", "acceptance", "tasks", "summary"]

# update_task 允许更新的字段白名单
ALLOWED_TASK_UPDATE_FIELDS = {
    "status", "session_id", "audit_session_id", "attempt",
    "max_attempts", "last_output_at", "started_at", "completed_at",
    "depends_on", "error", "worktree_path", "tempdir_path",
    "input_files", "output_files",
    "acceptance_criteria",  # 任务级自定义验收标准（字符串）
    "baseline_commit",  # worker 启动前的 git commit hash，审计时用于精确 diff
    # output_files 内容指纹（sha256+size+mtime），补齐"产物不在 git 跟踪内"时 diff 的盲区
    "baseline_fingerprint",  # worker 启动前对 output_files 采集的指纹快照
    "last_fingerprint",  # worker 完成后对 output_files 采集的指纹快照，审计对比用
    # 模型升档（Tier 5 escalation）：一次性把 worker tier 切到 advanced
    "model_tier_override",    # None 或 "advanced"；设置后 resolve_tier 返回 advanced
    "upgrade_attempt_base",   # 升档发生时的 attempt 数；之后 escalation 按 attempt - base 计算
    # 重试(CLI异常) / 重做(审计失败) 计数
    "retry_count",   # CLI 异常重试次数（仅记录，无上限）
    "redo_count",    # 审计重做次数（策略在第 3 次变化）
    "max_redo_count",  # 审计重做安全上限
    "audit_retry_count",  # 审计 agent 自身失败重试次数（区别于 redo_count）
    "audit_tier_upgraded",  # 审计 agent 是否已升档到 advanced（升档后无限 ERROR 重试，除非 LOOP_DETECTED）
    "stagnant_redo_count",  # 连续无实质性改动的 redo 次数（停滞检测）
    "passed_criteria",  # 跨重试累积的已通过审计标准（增量审计：worker 重做时跳过这些）
    "priority",
    # 最近一次审计的 verdict（FAIL/INCOMPLETE/PASS/ERROR），供 resume 决策是否保留 session
    "last_audit_verdict",
    # 2.1: RATE_LIMITED 时记录 session 保存时间（UTC ISO 字符串），用于 resume 时判断是否过期
    "session_set_at",
    # 2.4: 最近一次审计完成时间（UTC ISO 字符串），用于 resume 时判断是否需要重新审计
    "last_audit_at",
    # R2 1.3: 连续 INCOMPLETE 计数（用于 stagnation 检测和强制 FAIL 阈值）
    "incomplete_count",
    # v5: session 复用与 fork 控制
    "next_run_fork",            # bool — 下次 worker 启动时是否加 --fork-session（一次性标志）
    "next_audit_run_fork",      # bool — 下次 audit 启动时是否加 --fork-session（一次性标志）
    "last_audit_for_attempt",   # int — 上次 audit 跑的是哪个 worker attempt，用于跨 attempt 触发 audit fork
    # 周期性 audit session 重置：累计 audit 调用次数，% audit_session_keep_period == 0 时清 session
    "audit_total_invocations",
    "last_redo_guard_at_count",
    "redo_guard_review_count",
}


# ---------------------------------------------------------------------------
# 模型 tier 解析（CLI-neutral）
# ---------------------------------------------------------------------------

# 合法的角色名，以及角色到旧字段名的映射表（用于向后兼容覆盖层）
_VALID_ROLES = ("worker", "audit", "summarize")
_LEGACY_MODEL_KEY = {
    "worker": "worker_model",
    "audit": "audit_model",
    "summarize": "summarize_model",
}
_LEGACY_EFFORT_KEY = {
    "worker": "worker_effort",
    "audit": "audit_effort",
    "summarize": "summarize_effort",
}


def resolve_role_model_effort(config: dict, role: str):
    """解析指定角色的 (model, effort, tier_name)。

    解析优先级：
      1. 角色专属显式覆盖（旧字段 `{role}_model` / `{role}_effort`）
      2. 通用显式覆盖（`model` / `effort`）
      3. tiers[role_tier[role]] 中的 model/effort
      4. 解析失败返回 None，由调用方决定 fallback 策略（通常是让 CLI 选默认）

    返回: (model, effort, tier_name) — model/effort 可能为 None，tier_name 始终非空。
    """
    if role not in _VALID_ROLES:
        raise ValueError("非法角色: {} (合法: {})".format(role, _VALID_ROLES))

    role_tier_map = config.get("role_tier") or {}
    tier_name = role_tier_map.get(role, role if role != "summarize" else "worker")

    tiers = config.get("tiers") or {}
    tier_def = tiers.get(tier_name) or {}

    def _first_set(*keys):
        """按顺序返回第一个显式存在（不是 None）的值，保留空字符串。
        `or` 会把 "" 错当作未设置并跳到下一个 key，这里必须用 is None 判断。"""
        for key in keys:
            if key is None:
                continue
            val = config.get(key) if isinstance(key, str) else None
            if val is not None:
                return val
        return None

    # 模型解析: 角色专属 > 通用 > tier
    model = _first_set(_LEGACY_MODEL_KEY[role], "model")
    if model is None:
        model = tier_def.get("model")

    effort = _first_set(_LEGACY_EFFORT_KEY[role], "effort")
    if effort is None:
        effort = tier_def.get("effort")

    return model, effort, tier_name


def effective_attempt_for_escalation(task: dict, attempt: int) -> int:
    """计算用于 escalation 判定的"有效 attempt"。

    Tier 5 升档后，escalation 计数应以升档点为基准重置，让 advanced tier 侧也能
    完整跑一轮 warn→reset→deep_reset→nuclear，而不是继承 sonnet 侧已经跑完的
    100 号位直接进 nuclear（那样会浪费 opus 的第一击）。

    基准值:
        - 未升档 或 task 为 None：返回 attempt 原值
        - 已升档：返回 attempt - upgrade_attempt_base（下限 1）
    """
    if task is None:
        return attempt
    base = task.get("upgrade_attempt_base") or 0
    if base <= 0:
        return attempt
    # 升档后第一次 retry 的 effective_attempt 应为 1（与未升档时 attempt=1 对齐）
    effective = attempt - base
    return max(1, effective)


def should_upgrade_tier(task: dict, next_attempt: int, config: dict) -> bool:
    """是否应该在本次 escalation 点触发模型升档。

    触发条件:
        1. 任务尚未升档（model_tier_override 未设）
        2. config.escalation_upgrade_at > 0（未禁用）
        3. next_attempt 达到或超过阈值
    """
    if task is None:
        return False
    if task.get("model_tier_override"):
        return False
    threshold = config.get("escalation_upgrade_at", 0)
    if threshold <= 0:
        return False
    return next_attempt >= threshold


# ---------------------------------------------------------------------------
# MissionState
# ---------------------------------------------------------------------------

class MissionState:
    """线程安全的任务状态管理器，支持原子文件操作和跨进程文件锁。"""

    def __init__(self, mission_dir: str) -> None:
        self.mission_dir = mission_dir
        self.state_file = os.path.join(mission_dir, "mission.json")
        self._lock = threading.RLock()
        self._audit_log_lock = threading.Lock()

    # ------------------------------------------------------------------
    # 原子写入（含跨进程文件锁）
    # ------------------------------------------------------------------

    def _atomic_write(self, data: dict) -> None:
        """原子写入 mission.json（仅用于首次创建）。跨进程文件锁 + Windows PermissionError 降级。
        对于 read-modify-write 场景，请使用 _read_modify_write 以避免并发 lost update。"""
        os.makedirs(self.mission_dir, exist_ok=True)
        self._write_with_lock(data)

    def _write_with_lock(self, data: dict, lock_fh=None) -> None:
        """Write mission.json while caller holds the cross-process lock."""
        try:
            self._write_json_atomic(data)
        except PermissionError as e:
            if sys.platform == "win32" and getattr(e, "errno", None) in (errno.EACCES, errno.EPERM):
                self._write_json_atomic(data)
                return
            raise

    def _write_json_atomic(self, data: dict) -> None:
        """Write mission.json atomically; caller owns locking."""
        mode = None if sys.platform == "win32" else 0o644
        write_json_atomic(self.state_file, data, mode=mode)

    def _read_modify_write(self, modifier_fn) -> dict:
        """在单次文件锁持有期间完成 read→modify→write，防止并发 lost update。

        modifier_fn(state) 应原地修改 state 并返回它。
        返回修改后的 state。

        锁获取失败时降级为 CAS（compare-and-swap）语义：
        读取 updated_at → 修改 → 写入前再次读取确认 updated_at 未变化，
        变化则重试（指数退避，最多 5 次）。
        """
        os.makedirs(self.mission_dir, exist_ok=True)
        lock_path = self.state_file + ".lock"
        lock_fh = None

        try:
            lock_fh = open(lock_path, "a", encoding="utf-8")
            _lock_file(lock_fh)

            # 在锁内读取
            with open(self.state_file, "r", encoding="utf-8") as f:
                state = json.load(f)

            # 修改
            state = modifier_fn(state)
            state["updated_at"] = self._now_iso()
            state["_version"] = state.get("_version", 0) + 1

            # 在锁内写入（复用 _write_with_lock，传入已持有的锁）
            self._write_with_lock(state, lock_fh=lock_fh)
            return state

        except LockTimeoutError as lte:
            # 降级：CAS 语义 read-modify-write + 指数退避重试
            # Fix C3: CAS 路径也在 self._lock 内调用，防止与正常路径并发导致 lost update
            sys.stderr.write(
                "[state_manager] WARNING: _read_modify_write lock failed: {}, "
                "falling back to CAS RMW\n".format(lte))
            sys.stderr.flush()
            with self._lock:
                return self._cas_read_modify_write(modifier_fn)

        except (json.JSONDecodeError, IOError) as e:
            raise FileNotFoundError(
                "mission.json not found or corrupted: {}".format(self.state_file))

        finally:
            if lock_fh:
                _unlock_file(lock_fh)
                try:
                    lock_fh.close()
                except Exception:
                    pass

    def _cas_read_modify_write(self, modifier_fn, max_retries: int = 5) -> dict:
        """CAS（compare-and-swap）语义的 read-modify-write。

        读取 state 并记录 updated_at + _version，修改后尝试获取非阻塞锁，
        锁内二次校验版本未变后写入。如果版本已变化或锁获取失败则重试。
        指数退避，最多 max_retries 次。
        """
        lock_path = self.state_file + ".lock"

        for attempt in range(max_retries):
            try:
                with open(self.state_file, "r", encoding="utf-8") as f:
                    state = json.load(f)
            except (json.JSONDecodeError, IOError):
                raise FileNotFoundError(
                    "mission.json not found or corrupted: {}".format(self.state_file))

            # 记录读取时的版本标记（双重校验：updated_at + _version）
            original_updated_at = state.get("updated_at", "")
            original_version = state.get("_version", 0)

            # 修改（在副本上操作，避免 modifier_fn 有副作用时重试出问题）
            state_copy = copy.deepcopy(state)
            state_copy = modifier_fn(state_copy)
            state_copy["updated_at"] = self._now_iso()
            state_copy["_version"] = original_version + 1

            # 尝试获取非阻塞锁，锁内二次校验 + 写入
            cas_lock_fh = None
            try:
                cas_lock_fh = open(lock_path, "a", encoding="utf-8")
                _lock_file(cas_lock_fh, timeout=1.0)  # 短超时，非阻塞语义

                # 锁内二次校验：确认版本未被其他进程修改
                try:
                    with open(self.state_file, "r", encoding="utf-8") as f:
                        current = json.load(f)
                    current_updated_at = current.get("updated_at", "")
                    current_version = current.get("_version", 0)
                    if (current_updated_at != original_updated_at
                            or current_version != original_version):
                        # 版本已变化，释放锁后重试
                        _unlock_file(cas_lock_fh)
                        cas_lock_fh.close()
                        cas_lock_fh = None
                        if attempt < max_retries - 1:
                            backoff = 0.05 * (2 ** attempt)
                            sys.stderr.write(
                                "[state_manager] CAS conflict in lock "
                                "(attempt {}), retrying in {:.2f}s\n".format(
                                    attempt + 1, backoff))
                            sys.stderr.flush()
                            time.sleep(backoff)
                            continue
                        else:
                            # Fix M1: 重试耗尽时重新读取最新状态并应用 modifier，
                            # 而非写入第一次读取的旧快照，避免覆盖并发更新
                            sys.stderr.write(
                                "[state_manager] WARNING: CAS retries exhausted, "
                                "re-reading latest state before forced write\n")
                            sys.stderr.flush()
                            try:
                                with open(self.state_file, "r", encoding="utf-8") as f:
                                    fresh_state = json.load(f)
                                state_copy = modifier_fn(copy.deepcopy(fresh_state))
                                state_copy["updated_at"] = self._now_iso()
                                state_copy["_version"] = fresh_state.get("_version", 0) + 1
                            except Exception as e:
                                # Fix 3.2: 重新读取失败时不再静默用旧快照写入
                                # (旧行为 `except Exception: pass` 会导致 lost update)。
                                # 改为 raise 让上层感知数据可能不一致,而非静默腐蚀状态文件。
                                sys.stderr.write(
                                    "[state_manager] ERROR: CAS re-read failed at retry exhaust: "
                                    "{}; refusing to write stale snapshot\n".format(e))
                                sys.stderr.flush()
                                raise RuntimeError(
                                    "CAS re-read failed, refusing stale write: {}".format(e)
                                ) from e
                            cas_lock_fh = open(lock_path, "a", encoding="utf-8")
                            try:
                                _lock_file(cas_lock_fh, timeout=1.0)
                            except LockTimeoutError:
                                # R3 P-PLAN-3.10: 与 _write_with_lock 的降级日志格式对齐，
                                # 让运维能区分"正常 CAS 强制写入"和"真正并发问题"。
                                sys.stderr.write(
                                    "[state_manager] WARNING: CAS final lock failed "
                                    "after re-read; writing without lock\n")
                                sys.stderr.flush()
                except (json.JSONDecodeError, IOError):
                    pass  # 读取失败时直接写入

                # 锁内写入
                self._write_json_atomic(state_copy)
                _unlock_file(cas_lock_fh)
                cas_lock_fh.close()
                cas_lock_fh = None  # Fix 5.6: 置 None 防止 finally 双重 unlock
                return state_copy

            except LockTimeoutError:
                # 锁获取失败 → 视为冲突，重试
                if cas_lock_fh:
                    try:
                        cas_lock_fh.close()
                    except Exception:
                        pass
                if attempt < max_retries - 1:
                    backoff = 0.05 * (2 ** attempt)
                    sys.stderr.write(
                        "[state_manager] CAS lock contention "
                        "(attempt {}), retrying in {:.2f}s\n".format(
                            attempt + 1, backoff))
                    sys.stderr.flush()
                    time.sleep(backoff)
                    continue
                else:
                    # Fix M1: 最终兜底也重新读取最新状态
                    sys.stderr.write(
                        "[state_manager] WARNING: CAS lock retries exhausted, "
                        "re-reading latest state before forced write\n")
                    sys.stderr.flush()
                    try:
                        with open(self.state_file, "r", encoding="utf-8") as f:
                            fresh_state = json.load(f)
                        state_copy = modifier_fn(copy.deepcopy(fresh_state))
                        state_copy["updated_at"] = self._now_iso()
                        state_copy["_version"] = fresh_state.get("_version", 0) + 1
                    except Exception as e:
                        # Fix 3.2: 与上面对称 — re-read 失败时拒绝写入旧快照,改为 raise。
                        sys.stderr.write(
                            "[state_manager] ERROR: CAS re-read failed at lock-timeout exhaust: "
                            "{}; refusing to write stale snapshot\n".format(e))
                        sys.stderr.flush()
                        raise RuntimeError(
                            "CAS re-read failed at lock-timeout exhaust, "
                            "refusing stale write: {}".format(e)
                        ) from e
                    self._write_json_atomic(state_copy)
                    return state_copy

            finally:
                if cas_lock_fh:
                    try:
                        _unlock_file(cas_lock_fh)
                        cas_lock_fh.close()
                    except Exception:
                        pass

        # 不应到达这里，但作为安全兜底
        raise RuntimeError("CAS read-modify-write failed after {} retries".format(max_retries))

    # ------------------------------------------------------------------
    # 时间工具
    # ------------------------------------------------------------------

    @staticmethod
    def _now_iso() -> str:
        return datetime.now(timezone.utc).astimezone().isoformat()

    # ------------------------------------------------------------------
    # 初始化
    # ------------------------------------------------------------------

    def init_mission(self, work_dir: str, config: Optional[dict] = None) -> dict:
        """创建初始 mission.json。config 可选覆盖默认配置。返回完整状态。"""
        for sub in MISSION_SUBDIRS:
            os.makedirs(os.path.join(self.mission_dir, sub), exist_ok=True)

        merged_config = dict(DEFAULT_CONFIG)
        if config:
            merged_config.update(config)

        # 展开 tier_upgrade_after_failures 语义：sonnet 失败 N 次后第 N+1 次启动用 opus。
        # worker 段:escalation_upgrade_at = N+1（next_attempt >= 阈值时升档）
        # audit 段:max_audit_retries  = N+1（audit_retry_count >= 阈值-1 时升档）
        # 用户若在 config 中显式覆盖那两个字段则尊重显式值（语义层只是默认值快捷入口）。
        n_fail = merged_config.get("tier_upgrade_after_failures")
        if isinstance(n_fail, int) and n_fail > 0:
            user_supplied_keys = set((config or {}).keys())
            if "escalation_upgrade_at" not in user_supplied_keys:
                merged_config["escalation_upgrade_at"] = n_fail + 1
            if "max_audit_retries" not in user_supplied_keys:
                merged_config["max_audit_retries"] = n_fail + 1

        # 启动时校验：tier_upgrade_after_failures < 4 可能违反"先 sonnet 后 opus"铁律
        # （让 sonnet 至少有 4 次失败机会，不要太早升 opus 烧 token）
        if isinstance(n_fail, int) and 0 < n_fail < 4:
            sys.stderr.write(
                "[state_manager] WARNING: tier_upgrade_after_failures={} < 4 "
                "may upgrade sonnet→opus too eagerly (recommend >= 4)\n".format(n_fail))
            sys.stderr.flush()

        now = self._now_iso()
        state = {
            "version": 2,
            "_version": 0,
            "mission_id": str(uuid.uuid4()),
            "created_at": now,
            "updated_at": now,
            "phase": "INIT",
            "work_dir": work_dir,
            "config": merged_config,
            "tasks": [],
            "phase_history": [],
        }

        with self._lock:
            self._atomic_write(state)
        return state

    # ------------------------------------------------------------------
    # 加载 / 保存
    # ------------------------------------------------------------------

    def load(self) -> Optional[dict]:
        """加载当前状态。文件不存在返回 None。
        无锁读取：写入端使用 tmp+replace 原子写入（_write_json_atomic），
        读取端始终看到完整的 JSON 文件，不需要文件锁保护。

        Fix 3.3: mission.json 损坏时不抛异常，返回 None;字段类型异常或关键字段缺失时
        用合理默认值补全并打 stderr WARNING,避免 caller 因 KeyError / TypeError 崩溃。
        """
        if not os.path.isfile(self.state_file):
            return None
        try:
            with open(self.state_file, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            sys.stderr.write(
                "[state_manager] WARNING: mission.json 解析失败 ({}), 视为不存在\n".format(e))
            sys.stderr.flush()
            return None

        if not isinstance(data, dict):
            sys.stderr.write(
                "[state_manager] WARNING: mission.json 顶层非 dict (实际: {}), 视为不存在\n".format(
                    type(data).__name__))
            sys.stderr.flush()
            return None

        # Fix 3.3: 关键字段缺失/类型异常时补全 + 打 WARNING
        repaired = []
        if data.get("phase") is None or not isinstance(data.get("phase"), str):
            data["phase"] = "INIT"
            repaired.append("phase")
        if not isinstance(data.get("tasks"), list):
            data["tasks"] = []
            repaired.append("tasks")
        if not isinstance(data.get("_version"), int):
            data["_version"] = 0
            repaired.append("_version")
        if not isinstance(data.get("config"), dict):
            data["config"] = dict(DEFAULT_CONFIG)
            repaired.append("config")
        if repaired:
            sys.stderr.write(
                "[state_manager] WARNING: mission.json 字段已修复(用默认值): {}\n".format(
                    ", ".join(repaired)))
            sys.stderr.flush()
        return data

    def _load_or_raise(self) -> dict:
        state = self.load()
        if state is None:
            raise FileNotFoundError(
                "mission.json not found: {}".format(self.state_file)
            )
        return state

    def _save(self, state: dict) -> None:
        state["updated_at"] = self._now_iso()
        self._atomic_write(state)

    # ------------------------------------------------------------------
    # Phase 管理
    # ------------------------------------------------------------------

    def get_phase(self) -> Optional[str]:
        """获取当前阶段。"""
        state = self.load()
        if state is None:
            return None
        return state.get("phase")

    def advance_phase(self, new_phase: str) -> None:
        """转换到下一阶段。非法转换抛 ValueError。
        使用 _read_modify_write 保证原子性。"""
        def _modifier(state):
            current = state["phase"]
            allowed = VALID_PHASE_TRANSITIONS.get(current, [])
            if new_phase not in allowed:
                raise ValueError(
                    "非法阶段转换: {} -> {} (允许: {})".format(current, new_phase, allowed)
                )
            state["phase_history"].append({
                "phase": current,
                "completed_at": self._now_iso(),
            })
            state["phase"] = new_phase
            return state

        with self._lock:
            self._read_modify_write(_modifier)

    # ------------------------------------------------------------------
    # Task 管理
    # ------------------------------------------------------------------

    def add_tasks(self, tasks: List[dict]) -> None:
        """添加任务列表。每个 task 需包含 id；name 可选（默认取 id）；depends_on 可选。
        使用 _read_modify_write 保证原子性。
        Fix C5: 循环依赖检测在 modifier 内部执行，检测失败直接抛异常阻止写入。
        添加后检查 output_files 冲突并输出警告。

        R2 3.1：阶段门控 — 仅允许在 PLANNING / EXECUTING 阶段调用。
          其他阶段（INIT / REQUIREMENTS / ACCEPTANCE / SUMMARIZING / DONE）下的调用
          会引发 ValueError，避免 Phase 1-3 崩溃恢复路径误把任务注入到一个文档不完整
          的 mission，破坏审计依据完整性。EXECUTING 允许是为了 reaudit / 任务追加场景。
        """
        def _modifier(state):
            current_phase = state.get("phase", "INIT")
            if current_phase not in ("PLANNING", "EXECUTING"):
                raise ValueError(
                    "add_tasks 仅允许在 PLANNING / EXECUTING 阶段调用，当前 phase = {}。"
                    "若处于 Phase 1-3 崩溃恢复，请先用 advance_phase 推进到 PLANNING。".format(
                        current_phase))

            existing_ids = {t["id"] for t in state["tasks"]}

            # 1.2 + 5.1: 校验 depends_on 引用合法性（幻依赖检测）
            new_task_ids = {t["id"] for t in tasks}
            all_known_ids = existing_ids | new_task_ids
            for t in tasks:
                for dep in t.get("depends_on", []):
                    if dep not in all_known_ids:
                        raise ValueError(
                            "phantom dependency: {} referenced by {}".format(dep, t["id"]))

            # 5.1: 统一调用静态方法检测循环依赖（删除内部重复 DFS）
            MissionState._check_circular_dependencies(tasks)

            # 任务粒度铁律校验（v5 新增）：单 task 工作量上限 + 总任务数下限。
            # 防止"9 个产物塞 1 个 task"导致 worker 挑 1-2 个文件就交工。
            cfg = state.get("config", {}) or {}
            max_outputs = cfg.get("max_output_files_per_task", 0)
            max_inputs = cfg.get("max_input_files_per_task", 0)
            if max_outputs and max_outputs > 0:
                for t in tasks:
                    n_out = len(t.get("output_files", []))
                    if n_out > max_outputs:
                        raise ValueError(
                            "任务 {} 声明 {} 个 output_files，超过粒度铁律上限 {}。"
                            "请在 plan 阶段拆分（每个 task 应可独立审计、独立通过/失败）。".format(
                                t["id"], n_out, max_outputs))
            if max_inputs and max_inputs > 0:
                for t in tasks:
                    n_in = len(t.get("input_files", []))
                    if n_in > max_inputs:
                        raise ValueError(
                            "任务 {} 声明 {} 个 input_files，超过粒度铁律上限 {}。".format(
                                t["id"], n_in, max_inputs))
            min_rule = cfg.get("min_tasks_when_outputs_above")
            if isinstance(min_rule, dict):
                threshold = min_rule.get("outputs_threshold", 0)
                min_tasks = min_rule.get("min_tasks", 0)
                if threshold > 0 and min_tasks > 0:
                    total_outputs = sum(
                        len(t.get("output_files", []))
                        for t in (list(state["tasks"]) + list(tasks))
                    )
                    total_tasks = len(state["tasks"]) + len(tasks)
                    if total_outputs >= threshold and total_tasks < min_tasks:
                        raise ValueError(
                            "总产物 {} 个 ≥ 阈值 {}，要求至少 {} 个 task，"
                            "当前合计 {} 个。请在 plan 阶段进一步拆分。".format(
                                total_outputs, threshold, min_tasks, total_tasks))

            for t in tasks:
                if t["id"] in existing_ids:
                    raise ValueError("任务 ID 重复: {}".format(t["id"]))
                if not _VALID_TASK_ID_RE.match(t["id"]):
                    raise ValueError(
                        "非法 task_id: '{}' (只允许字母、数字、下划线、连字符)".format(t["id"]))
                # 1.1: 校验 input_files / output_files 防路径穿越
                validated_input_files = [
                    _validate_relative_path(p, base_label="task {}: input_files".format(t["id"]))
                    for p in t.get("input_files", [])
                ]
                validated_output_files = [
                    _validate_relative_path(p, base_label="task {}: output_files".format(t["id"]))
                    for p in t.get("output_files", [])
                ]
                # P-PLAN-1.5: acceptance_criteria 必须是字符串或 None
                ac = t.get("acceptance_criteria", "")
                if ac is not None and not isinstance(ac, str):
                    raise ValueError(
                        "任务 {} 的 acceptance_criteria 必须是字符串，"
                        "当前类型: {}".format(t["id"], type(ac).__name__))
                task_entry = {
                    "id": t["id"],
                    "name": t.get("name", t["id"]),
                    "status": "PENDING",
                    "session_id": None,
                    "audit_session_id": None,
                    "attempt": 1,
                    "max_attempts": t.get("max_attempts", 99),
                    "last_output_at": None,
                    "started_at": None,
                    "completed_at": None,
                    "depends_on": t.get("depends_on", []),
                    "error": None,
                    # tempdir 隔离用
                    "input_files": validated_input_files,
                    "output_files": validated_output_files,
                    # 任务级自定义验收标准（调用方提供，审计时作为额外依据）
                    "acceptance_criteria": t.get("acceptance_criteria", ""),
                    # worker 启动前的 git baseline commit，审计时用于精确 diff
                    "baseline_commit": None,
                    # output_files 内容指纹（补齐产物不在 git 跟踪内时的变更检测盲区）
                    "baseline_fingerprint": None,
                    "last_fingerprint": None,
                    # 模型升档（Tier 5）：默认未升档；触发时置 "advanced" + 记录 attempt
                    "model_tier_override": None,
                    "upgrade_attempt_base": 0,
                    # 重试(CLI异常) / 重做(审计失败) 计数
                    "retry_count": 0,
                    "redo_count": 0,
                    "max_redo_count": t.get("max_redo_count", 200),
                    "audit_retry_count": 0,
                    "audit_tier_upgraded": False,
                    "stagnant_redo_count": 0,
                    "priority": t.get("priority", 0),
                    # R3 P-PLAN-3.7: 显式初始化 ALLOWED_TASK_UPDATE_FIELDS 中
                    # 后续会用 update_task 写入的字段，避免下游 task[key] 取
                    # 不到键时 KeyError。R2 1.3 的 incomplete_count 与
                    # passed_criteria 此前只加在白名单中，未同步在 add_tasks 初始化。
                    "passed_criteria": [],
                    "incomplete_count": 0,
                    # v5: session 复用与 fork 控制
                    "next_run_fork": False,
                    "next_audit_run_fork": False,
                    "last_audit_for_attempt": 0,
                    # 周期性 audit session 重置计数器（每 audit_session_keep_period 次清 session）
                    "audit_total_invocations": 0,
                    "last_redo_guard_at_count": 0,
                    "redo_guard_review_count": 0,
                }
                # P-PLAN-1.6: 在 _modifier 内做冲突检测，对真正并发冲突任务 raise
                if validated_output_files:
                    _of_set = set(
                        f.replace("\\", "/").rstrip("/")
                        for f in validated_output_files
                    )
                    # 构建依赖图（含当前 t），用传递闭包判定是否串行可达
                    _dep_graph: dict = {
                        _et["id"]: set(_et.get("depends_on", []))
                        for _et in state["tasks"]
                    }
                    _dep_graph[t["id"]] = set(t.get("depends_on", []))

                    def _ancestors(node):
                        seen: set = set()
                        stack = list(_dep_graph.get(node, set()))
                        while stack:
                            n = stack.pop()
                            if n in seen:
                                continue
                            seen.add(n)
                            stack.extend(_dep_graph.get(n, set()))
                        return seen

                    _t_ancestors = _ancestors(t["id"])
                    for _et in state["tasks"]:
                        _et_of = set(
                            f.replace("\\", "/").rstrip("/")
                            for f in _et.get("output_files", [])
                        )
                        _overlap = _of_set & _et_of
                        if not _overlap:
                            continue
                        # 串行可达（t→…→_et 或 _et→…→t）则不视为冲突
                        if _et["id"] in _t_ancestors:
                            continue
                        if t["id"] in _ancestors(_et["id"]):
                            continue
                        raise ValueError(
                            "output_files 冲突: 任务 {} 与已有任务 {} "
                            "声明了相同的输出文件 {}，并发执行时会互相覆盖".format(
                                t["id"], _et["id"],
                                ", ".join(sorted(_overlap))))
                state["tasks"].append(task_entry)
                existing_ids.add(t["id"])
            return state

        with self._lock:
            self._read_modify_write(_modifier)

    @staticmethod
    def _check_circular_dependencies(new_tasks: List[dict]) -> None:
        """用 DFS 检测新增任务之间的循环依赖。发现环时抛 ValueError。

        只检测 new_tasks 内部的依赖环（跨批次的依赖在 add_tasks 时已有的任务
        不会形成环，因为已有任务的 depends_on 不会指向新任务）。
        """
        # 构建邻接表：task_id -> depends_on 列表
        task_ids = {t["id"] for t in new_tasks}
        adj: Dict[str, List[str]] = {}
        for t in new_tasks:
            # 只保留指向本批次内任务的依赖边
            deps = [d for d in t.get("depends_on", []) if d in task_ids]
            adj[t["id"]] = deps

        # R3 P-PLAN-3.3: 迭代式三色标记 DFS（显式栈），避免大型任务批次（>200
        # 串联链）下 Python 递归深度限制（默认 1000）抛 RecursionError 导致
        # add_tasks 整体失败、mission 卡在 PLANNING。
        WHITE, GRAY, BLACK = 0, 1, 2
        color: Dict[str, int] = {tid: WHITE for tid in task_ids}

        for start in task_ids:
            if color[start] != WHITE:
                continue
            # 栈帧 = (node, 该 node 的 deps 迭代器)；path 记录当前 DFS 路径，
            # 保留与原递归实现一致的"找到环时返回路径"语义。
            stack: List[Tuple[str, Iterator[str]]] = [
                (start, iter(adj.get(start, [])))
            ]
            color[start] = GRAY
            path: List[str] = [start]
            while stack:
                node, it = stack[-1]
                next_dep = next(it, None)
                if next_dep is None:
                    # 该 node 的所有 deps 处理完，回溯
                    color[node] = BLACK
                    path.pop()
                    stack.pop()
                    continue
                if color[next_dep] == GRAY:
                    # 找到环：从 next_dep 在 path 中的位置截取环路径
                    cycle_start = path.index(next_dep)
                    cycle = path[cycle_start:] + [next_dep]
                    raise ValueError(
                        "检测到循环依赖: {} (任务之间存在环形依赖关系，"
                        "请调整 depends_on 配置)".format(
                            " -> ".join(cycle)))
                if color[next_dep] == WHITE:
                    color[next_dep] = GRAY
                    path.append(next_dep)
                    stack.append((next_dep, iter(adj.get(next_dep, []))))

    def _check_output_file_conflicts(self, new_tasks: List[dict]) -> None:
        """检查新增任务之间以及与已有任务之间的 output_files 是否有交集。
        排除有依赖关系的任务对（串行执行不会冲突）。有冲突时输出警告到 stderr。"""
        state = self.load()
        if not state:
            return

        all_tasks = state.get("tasks", [])

        # 构建邻接表（有向依赖图：tid -> 它直接依赖的任务列表）
        adj: Dict[str, List[str]] = {t["id"]: list(t.get("depends_on", [])) for t in all_tasks}

        # 计算传递闭包：transitive_pairs[(a, b)] 表示 a 可传递可达 b（a 依赖...依赖 b）
        # 串行可达（任一方向）的任务对不会并发执行，排除冲突误报
        transitive_pairs: set = set()
        all_ids = list(adj.keys())
        for start in all_ids:
            visited: set = set()
            stack = list(adj.get(start, []))
            while stack:
                node = stack.pop()
                if node in visited:
                    continue
                visited.add(node)
                transitive_pairs.add((start, node))
                transitive_pairs.add((node, start))
                stack.extend(adj.get(node, []))

        # 构建 task_id -> output_files 映射（规范化路径分隔符）
        output_map = {}
        for t in all_tasks:
            files = set()
            for f in t.get("output_files", []):
                files.add(f.replace("\\", "/").rstrip("/"))
            if files:
                output_map[t["id"]] = files

        # 两两检查冲突
        task_ids = list(output_map.keys())
        for i in range(len(task_ids)):
            for j in range(i + 1, len(task_ids)):
                tid_a, tid_b = task_ids[i], task_ids[j]
                # 传递可达的任务对跳过（串行执行，不会冲突）
                if (tid_a, tid_b) in transitive_pairs:
                    continue
                overlap = output_map[tid_a] & output_map[tid_b]
                if overlap:
                    sys.stderr.write(
                        "[state_manager] WARNING: 任务 {} 和 {} 的 output_files "
                        "存在冲突: {}。并发执行时可能互相覆盖。\n".format(
                            tid_a, tid_b, ", ".join(sorted(overlap))))
                    sys.stderr.flush()

    def get_task(self, task_id: str) -> Optional[dict]:
        """获取单个任务。"""
        state = self.load()
        if state is None:
            return None
        for t in state.get("tasks", []):
            if t["id"] == task_id:
                return dict(t)
        return None

    def get_pending_tasks(self) -> List[dict]:
        """获取所有 PENDING 且依赖已满足的任务。"""
        state = self.load()
        if state is None:
            return []
        tasks = state.get("tasks", [])
        status_map = {t["id"]: t["status"] for t in tasks}

        result = []
        for t in tasks:
            if t["status"] != "PENDING":
                continue
            deps = t.get("depends_on", [])
            # 1.2: 防御——如 dep 不在 status_map，记录 WARNING 并跳过（不让该任务变 pending）
            skip = False
            for dep in deps:
                if dep not in status_map:
                    sys.stderr.write(
                        "[state_manager] WARNING: 任务 {} 依赖的 {} 不存在于 status_map，"
                        "跳过该任务\n".format(t["id"], dep))
                    sys.stderr.flush()
                    skip = True
                    break
            if skip:
                continue
            if all(status_map.get(dep) == "AUDIT_PASS" for dep in deps):
                result.append(dict(t))
        result.sort(key=lambda t: t.get("priority", 0), reverse=True)
        return result

    def get_runnable_tasks(self, max_count: int) -> List[dict]:
        """获取最多 max_count 个可执行任务。"""
        pending = self.get_pending_tasks()
        return pending[:max_count]

    def update_task(self, task_id: str, **kwargs) -> None:
        """原子更新任务字段。线程安全，使用 _read_modify_write 防止并发 lost update。

        常用字段: status, session_id, started_at, completed_at, error, attempt,
                  timeout_retries, audit_retries, last_output_at
        如果更新 status，会校验状态转换合法性。
        非白名单字段会抛 ValueError，防止拼写错误静默写入。

        Fix 6.4: 修改 depends_on 时执行全任务环检测,防止跨批次或事后 update_task
        造成不被 add_tasks 检测到的依赖环(导致 get_runnable_tasks 永远空转)。
        """
        # 字段白名单校验
        invalid_fields = set(kwargs.keys()) - ALLOWED_TASK_UPDATE_FIELDS
        if invalid_fields:
            raise ValueError(
                "不允许更新的字段: {} (允许: {})".format(
                    invalid_fields, ALLOWED_TASK_UPDATE_FIELDS
                )
            )

        # Fix 6.4: depends_on 修改时全任务环检测
        if "depends_on" in kwargs:
            new_deps = kwargs["depends_on"]
            if not isinstance(new_deps, list):
                raise ValueError("depends_on 必须是 list, 实际: {}".format(type(new_deps).__name__))
            current = self.load() or {}
            tasks_snapshot = current.get("tasks", [])
            # 构造修改后的依赖图,执行环检测
            adj: Dict[str, List[str]] = {}
            for t in tasks_snapshot:
                tid = t.get("id")
                if tid == task_id:
                    adj[tid] = list(new_deps)
                else:
                    adj[tid] = list(t.get("depends_on", []))
            # 校验未知依赖
            known_ids = set(adj.keys())
            unknown = [d for d in new_deps if d not in known_ids]
            if unknown:
                raise ValueError(
                    "depends_on 含未知 task_id: {} (现有: {})".format(unknown, sorted(known_ids))
                )
            # DFS 检测环
            WHITE, GRAY, BLACK = 0, 1, 2
            color = {tid: WHITE for tid in adj}

            def _has_cycle(node):
                color[node] = GRAY
                for dep in adj.get(node, []):
                    if dep not in color:
                        continue  # 上面已校验过未知依赖
                    if color[dep] == GRAY:
                        return True
                    if color[dep] == WHITE and _has_cycle(dep):
                        return True
                color[node] = BLACK
                return False

            for tid in adj:
                if color[tid] == WHITE and _has_cycle(tid):
                    raise ValueError(
                        "update_task(depends_on) 会形成依赖环 (起点: {})".format(tid)
                    )

        def _modifier(state):
            target = None
            for t in state["tasks"]:
                if t["id"] == task_id:
                    target = t
                    break
            if target is None:
                raise KeyError("任务不存在: {}".format(task_id))

            # 状态转换校验
            new_status = kwargs.get("status")
            if new_status is not None:
                current_status = target["status"]
                allowed = VALID_TASK_TRANSITIONS.get(current_status, [])
                if new_status not in allowed:
                    raise ValueError(
                        "非法任务状态转换: {} -> {} (任务: {}, 允许: {})".format(
                            current_status, new_status, task_id, allowed
                        )
                    )

            # 设计说明: kwargs 中 value=None 表示"显式设为 None"（如 clear_session），
            # 而非"不更新"。调用方如不想更新某字段，应不传该 key。
            for key, value in kwargs.items():
                target[key] = value

            return state

        with self._lock:
            self._read_modify_write(_modifier)

    # ------------------------------------------------------------------
    # 查询辅助
    # ------------------------------------------------------------------

    def all_tasks_done(self) -> bool:
        """所有任务是否都是 AUDIT_PASS 或 FAILED。"""
        state = self.load()
        if state is None:
            return False
        tasks = state.get("tasks", [])
        if not tasks:
            return False
        return all(t["status"] in TERMINAL_TASK_STATUSES for t in tasks)

    def get_incomplete_tasks(self) -> List[dict]:
        """获取未完成的任务（非 AUDIT_PASS 且非 FAILED）。"""
        state = self.load()
        if state is None:
            return []
        return [
            dict(t) for t in state.get("tasks", [])
            if t["status"] not in TERMINAL_TASK_STATUSES
        ]

    def needs_resume(self) -> bool:
        """是否有未完成工作（用于重入检测）。

        R3 P-PLAN-3.5: 旧实现把 phase==INIT 一律视为"未开始"返回 False，
        但 init_mission() 已创建目录结构并可能已写入 requirement.md，
        Phase 1 中途崩溃（advance_phase('REQUIREMENTS') 之前）会落到这条路径，
        SessionStart hook 不提示恢复，用户可能误建新 mission 覆盖已有工作。

        新语义：
          - mission.json 不存在 → False（真未开始）
          - phase=DONE → False（已完成）
          - phase=INIT 但 requirement.md 已存在 → True（Phase 1 部分完成）
          - 其他活跃 phase → True
        """
        state = self.load()
        if state is None:
            return False
        phase = state.get("phase", "DONE")
        if phase == "DONE":
            return False
        if phase == "INIT":
            requirement_path = os.path.join(
                self.mission_dir, "requirements", "requirement.md")
            if os.path.exists(requirement_path):
                try:
                    with open(requirement_path, "r", encoding="utf-8") as f:
                        if f.read().strip():
                            return True
                except OSError:
                    pass
            return False
        return True

    # ------------------------------------------------------------------
    # Session 管理
    # ------------------------------------------------------------------

    def save_session(self, task_id: str, session_id: str) -> None:
        """保存 session id。"""
        self.update_task(task_id, session_id=session_id)

    def clear_session(self, task_id: str) -> None:
        """清除 session id（失败重试时用，避免污染新 agent）。"""
        self.update_task(task_id, session_id=None)

    def reset_task_to_pending(self, task_id: str, archive: bool = True) -> None:
        """安全重置任务到 PENDING 状态，归档残留产物文件。

        与直接 update_task(status="PENDING") 不同，此方法会：
        1. 归档 task 目录下的 result.md/audit.md/audit_verdict.json/change_report.json
        2. 清除 session_id（防止 resume 继承旧 tempdir 上下文）
        3. 清除 error 字段
        4. 绕过状态机校验（允许从任何状态重置）

        参数:
        - archive: True 时归档到 attempts/ 目录，False 时直接删除
        """
        import shutil as _shutil

        task_dir = os.path.join(self.mission_dir, "tasks", task_id)
        stale_files = [
            "result.md", "audit.md", "audit_verdict.json", "change_report.json",
            "transcript.ndjson", "audit_transcript.ndjson",
            "heartbeat.json", "audit_heartbeat.json",
            "current_feedback.md", "attempts_index.md",
        ]

        if archive:
            # 找到下一个可用的归档编号
            attempts_dir = os.path.join(task_dir, "attempts")
            next_num = 1
            if os.path.isdir(attempts_dir):
                existing = [d for d in os.listdir(attempts_dir)
                            if os.path.isdir(os.path.join(attempts_dir, d))]
                if existing:
                    nums = []
                    for d in existing:
                        try:
                            nums.append(int(d.split("-")[0]))
                        except (ValueError, IndexError):
                            pass
                    if nums:
                        next_num = max(nums) + 1

            archive_dir = os.path.join(attempts_dir, "{:03d}-reset".format(next_num))
            has_files = any(os.path.isfile(os.path.join(task_dir, f)) for f in stale_files)
            if has_files:
                os.makedirs(archive_dir, exist_ok=True)
                for fname in stale_files:
                    src = os.path.join(task_dir, fname)
                    if os.path.isfile(src):
                        _shutil.move(src, os.path.join(archive_dir, fname))
        else:
            for fname in stale_files:
                fpath = os.path.join(task_dir, fname)
                if os.path.isfile(fpath):
                    try:
                        os.remove(fpath)
                    except OSError:
                        pass

        # 绕过状态机校验直接写入 PENDING
        def _modifier(state):
            for t in state["tasks"]:
                if t["id"] == task_id:
                    t["status"] = "PENDING"
                    t["session_id"] = None
                    t["error"] = None
                    return state
            raise KeyError("任务不存在: {}".format(task_id))

        with self._lock:
            self._read_modify_write(_modifier)

    # ------------------------------------------------------------------
    # 审计日志
    # ------------------------------------------------------------------

    def append_audit_log(self, event: dict) -> None:
        """追加事件到 audit.jsonl。每行一个 JSON。自动添加 timestamp 字段。
        使用跨进程文件锁保护，防止多 agent 并发写入时行交错。"""
        log_file = os.path.join(self.mission_dir, "audit.jsonl")
        entry = dict(event)
        entry["timestamp"] = self._now_iso()
        line = json.dumps(entry, ensure_ascii=False) + "\n"

        os.makedirs(self.mission_dir, exist_ok=True)
        lock_path = log_file + ".lock"
        lock_fh = None
        with self._audit_log_lock:
            try:
                lock_fh = open(lock_path, "a", encoding="utf-8")
                _lock_file(lock_fh, timeout=5.0)
                with open(log_file, "a", encoding="utf-8") as f:
                    f.write(line)
            except LockTimeoutError:
                # 降级：无锁写入（与 mission.json 的降级策略一致）
                sys.stderr.write(
                    "[state_manager] WARNING: audit.jsonl lock timeout, "
                    "writing without lock\n")
                sys.stderr.flush()
                with open(log_file, "a", encoding="utf-8") as f:
                    f.write(line)
            finally:
                if lock_fh:
                    _unlock_file(lock_fh)
                    try:
                        lock_fh.close()
                    except Exception:
                        pass

    # ------------------------------------------------------------------
    # 摘要统计
    # ------------------------------------------------------------------

    def get_summary(self) -> dict:
        """获取任务摘要统计。"""
        state = self.load()
        if state is None:
            return {
                "total": 0, "pending": 0, "running": 0, "completed": 0,
                "auditing": 0, "audit_pass": 0, "audit_fail": 0,
                "audit_error": 0, "timeout": 0, "failed": 0,
            }

        counters = {
            "total": 0, "pending": 0, "running": 0, "completed": 0,
            "auditing": 0, "audit_pass": 0, "audit_fail": 0,
            "audit_error": 0, "timeout": 0, "failed": 0,
            "rate_limited": 0,
        }
        status_key_map = {
            "PENDING": "pending",
            "RUNNING": "running",
            "COMPLETED": "completed",
            "AUDITING": "auditing",
            "AUDIT_PASS": "audit_pass",
            "AUDIT_FAIL": "audit_fail",
            "AUDIT_ERROR": "audit_error",
            "TIMEOUT": "timeout",
            "FAILED": "failed",
            "RATE_LIMITED": "rate_limited",
        }

        for t in state.get("tasks", []):
            counters["total"] += 1
            key = status_key_map.get(t["status"])
            if key:
                counters[key] += 1

        return counters

    # ------------------------------------------------------------------
    # 全局 agent 启动计数
    # ------------------------------------------------------------------

    def increment_agent_runs(self, role: str = "worker") -> int:
        """原子递增全局 agent 启动计数器，返回递增后的值。
        role: "worker" 或 "audit"，用于分类统计。"""
        def _inc(state):
            state["total_agent_runs"] = state.get("total_agent_runs", 0) + 1
            by_role = state.get("agent_runs_by_role", {"worker": 0, "audit": 0})
            by_role[role] = by_role.get(role, 0) + 1
            state["agent_runs_by_role"] = by_role
            return state
        updated = self._read_modify_write(_inc)
        return updated.get("total_agent_runs", 0)

    def get_agent_runs(self) -> int:
        """获取当前全局 agent 启动总次数。"""
        state = self.load()
        if state is None:
            return 0
        return state.get("total_agent_runs", 0)
