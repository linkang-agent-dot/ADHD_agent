#!/usr/bin/env python3
"""
Simple-Harness Orchestrator — 主编排器

管理 Phase 4-6 的完整生命周期:
  execute   - 并发执行任务 + 自动审计
  audit     - 手动触发审计
  summarize - 归纳总结
  resume    - 重入恢复
  status    - 查看状态

用法:
  python orchestrator.py --mission-dir .simple-harness --phase execute --work-dir <cwd>
  python orchestrator.py --mission-dir .simple-harness --phase resume --work-dir <cwd>
  python orchestrator.py --mission-dir .simple-harness --phase summarize --work-dir <cwd>
  python orchestrator.py --mission-dir .simple-harness --phase status
"""

import argparse
import json
import os
import re
import shutil
import signal
import subprocess as _subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed, wait, FIRST_COMPLETED
from typing import Dict, List, Optional

# 运行时 Python 版本检查：依赖 shutil.copytree(dirs_exist_ok=True)（Python 3.8+）。
# 早 fail 比让用户在 worker 启动后才碰到 TypeError 强。
if sys.version_info < (3, 8):
    sys.stderr.write(
        "[orchestrator] FATAL: Python 3.8+ required (shutil.copytree dirs_exist_ok), "
        "current: {}.{}.{}\n".format(*sys.version_info[:3]))
    sys.exit(2)

# 同目录导入
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from state_manager import MissionState, resolve_role_model_effort, effective_attempt_for_escalation
from agent_runner import AgentRunner, AgentResult
from auditor import Auditor, AuditResult, get_escalation_level, load_pending_discovered_prompt_items
from cleanup import auto_cleanup  # Fix 7: 显式顶层导入，避免动态 import 在非标准 sys.path 下失败
from schema_validator import validate_audit_verdict
from output_validator import validate_worker_output
from summary_aggregator import write_aggregated_data, format_summary_prompt_data, aggregate_mission_data
from pre_launch_checker import check_task_ready
from cli_adapter import CliAdapter, build_adapter, CLAUDE_RATE_LIMIT_PATTERNS
from io_utils import write_json_atomic, write_json_exclusive
from redo_guard import (
    RedoGuardDecision,
    build_guard_prompt,
    cleanup_guard_tmp_files,
    find_persisted_guard_decision,
    parse_guard_decision,
    persist_guard_decision,
)
from fingerprint import (
    compute_fingerprint,
    diff_fingerprints,
    serialize_fingerprint,
    deserialize_fingerprint,
)


RATE_LIMIT_STOP_FILENAME = "rate-limit-stop.json"
REDO_GUARD_STOP_FILENAME = "redo-guard-stop.json"
DEFAULT_RATE_LIMIT_COOLDOWN_HOURS = 4

_SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load_skill_reference(filename: str) -> str:
    """Load a reference file from the skill's references directory."""
    path = os.path.join(_SKILL_DIR, "references", filename)
    if os.path.isfile(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read().strip()
    return ""
# 冷却时长硬上限（1 周），防止误配置把 mission 锁死。
MAX_RATE_LIMIT_COOLDOWN_HOURS = 168


def _resolve_max_redo(task: Optional[dict], config: dict) -> int:
    """解析 task / config 中的 max_redo_count 配置,支持显式 0 表示无限制。

    Fix 8.1: 旧实现用 `or` 链导致显式设 max_redo_count=0(无限语义)被当 falsy 跳过,
    被 config 层覆盖,违背用户意图。改用 is None 判断,显式 0 直接返回。
    """
    t = task or {}
    v = t.get("max_redo_count")
    if v is not None:
        return v
    v = config.get("max_redo_count")
    if v is not None:
        return v
    return 500


class MissionOrchestrator:
    """主编排器，管理 Phase 4-6 生命周期。"""

    def __init__(self, mission_dir: str, work_dir: str) -> None:
        self.mission_dir = os.path.abspath(mission_dir)
        self.work_dir = os.path.abspath(work_dir)
        self.state = MissionState(self.mission_dir)
        self.config: dict = {}
        self._shutdown_event = threading.Event()
        self._rate_limit_triggered = False
        self._redo_guard_triggered = False
        self._rate_limit_lock = threading.Lock()
        self._active_runners: Dict[str, AgentRunner] = {}
        self._runners_lock = threading.Lock()
        self._monitor_proc: Optional[_subprocess.Popen] = None
        # macOS Terminal.app 通过 osascript 启动后 osascript 立即退出，
        # 此时不能用 _monitor_proc.poll() 判断"窗口是否关闭"；置位此标记
        # 后，_check_monitor_closed 退化为 no-op 避免误判全局停止。
        self._monitor_proc_unreliable: bool = False
        self._wt_path: Optional[str] = None
        self._wt_window_name: Optional[str] = None
        self._terminal_launcher = None
        self._adapter: Optional[CliAdapter] = None
        self._audit_adapter: Optional[CliAdapter] = None
        # P-ORCH-1.10: max_runs=0 时用进程内计数器减少文件锁竞争
        self._in_proc_run_counter: int = 0
        self._in_proc_run_lock = threading.Lock()
        self._in_proc_run_by_role: Dict[str, int] = {}
        self._lossless_retry_quota_credit_by_key: Dict[str, int] = {}

    @property
    def adapter(self) -> CliAdapter:
        """CLI adapter used by worker and summary agents."""
        if self._adapter is None:
            self._adapter = build_adapter(
                cli_type=self._effective_main_cli_type(),
                cli_path=self.config.get("cli_path"),
            )
        return self._adapter

    def _effective_main_cli_type(self) -> str:
        """Return the main worker/summarize CLI type.

        Config remains authoritative. The environment fallback preserves the
        documented SIMPLE_HARNESS_CLI_TYPE launch path when mission config does
        not pin a CLI.
        """
        return (self.config.get("cli_type")
                or os.environ.get("SIMPLE_HARNESS_CLI_TYPE")
                or "claude").lower()

    def _effective_audit_cli_type(self) -> str:
        explicit = self.config.get("audit_cli_type")
        if explicit:
            return str(explicit).lower()
        main_cli = self._effective_main_cli_type()
        if self.config.get("cross_audit_cli"):
            if main_cli == "claude":
                return "codex"
            if main_cli == "codex":
                return "claude"
        return main_cli

    @property
    def audit_adapter(self) -> CliAdapter:
        """CLI adapter used only by audit/checker agents."""
        if self._audit_adapter is None:
            audit_cli_type = self._effective_audit_cli_type()
            audit_cli_path = self.config.get("audit_cli_path")
            if audit_cli_path is None and audit_cli_type == self._effective_main_cli_type():
                audit_cli_path = self.config.get("cli_path")
            elif audit_cli_path is None:
                audit_cli_path = (
                    os.environ.get("CLAUDE_CLI_PATH")
                    if audit_cli_type == "claude"
                    else os.environ.get("CODEX_CLI_PATH")
                ) or audit_cli_type
            self._audit_adapter = build_adapter(
                cli_type=audit_cli_type,
                cli_path=audit_cli_path,
            )
        return self._audit_adapter

    def _is_windowed(self) -> bool:
        """判断是否使用窗口模式。C1: silent 模式下强制 False。"""
        if self.config.get("silent_mode", False):
            return False
        cfg = self.config.get("windowed")
        if cfg is not None:
            return bool(cfg)
        return sys.platform in ("win32", "darwin")

    def _resolve_config(self, specific_key: str, fallback_key: str):
        """从 config 中解析配置值，支持 specific → fallback 两级 fallback。
        使用 is None 判断而非 or 运算符，避免空字符串被错误跳过。"""
        val = self.config.get(specific_key)
        if val is not None:
            return val
        return self.config.get(fallback_key)

    def _resolve_tier(self, role: str, task_id: Optional[str] = None):
        """按 role 查 tier 抽象层，返回 (model, effort, tier_name)。

        统一所有 worker / summarize 的 model + effort 解析入口，避免各处散落
        `_resolve_config("xxx_model", "model")` / `_resolve_config("xxx_effort", "effort")`
        导致 tier 层被绕过。audit 仍走 auditor.py 内部单独解析。

        当 task_id 指定且该任务设置了 model_tier_override 时（Tier 5 升档），
        该角色会被强制解析到 override tier（默认升到 `advanced`）。
        """
        override_tier = None
        if task_id:
            task = self.state.get_task(task_id)
            if task:
                override_tier = task.get("model_tier_override") or None

        if override_tier and role == "worker":
            # 升档仅影响 worker；audit/summarize 维持原 tier
            tiers = self.config.get("tiers", {}) or {}
            tier_def = tiers.get(override_tier)
            if tier_def:
                model = tier_def.get("model")
                effort = tier_def.get("effort")
                if model or effort:
                    return model, effort, override_tier
            # override tier 未定义时回落到默认解析（避免把任务锁死）
            self._log("警告: task {} model_tier_override={} 未在 tiers 中定义，回落默认".format(
                task_id, override_tier))

        return resolve_role_model_effort(self.config, role)

    def _lossless_retry_credit_key(self, role: str,
                                    task_id: Optional[str] = None) -> str:
        """Build a stable key for task-scoped lossless retry quota credits."""
        return "{}:{}".format(role, task_id or "*")

    def _reserve_lossless_retry_credit(self, role: str,
                                       task_id: Optional[str] = None) -> None:
        """Reserve one free relaunch slot for a lossless retry of the same task/role."""
        key = self._lossless_retry_credit_key(role, task_id)
        with self._in_proc_run_lock:
            self._lossless_retry_quota_credit_by_key[key] = (
                self._lossless_retry_quota_credit_by_key.get(key, 0) + 1)

    def _consume_lossless_retry_credit(self, role: str,
                                       task_id: Optional[str] = None) -> bool:
        """Consume one reserved lossless retry credit if present."""
        key = self._lossless_retry_credit_key(role, task_id)
        with self._in_proc_run_lock:
            remaining = self._lossless_retry_quota_credit_by_key.get(key, 0)
            if remaining <= 0:
                return False
            if remaining == 1:
                self._lossless_retry_quota_credit_by_key.pop(key, None)
            else:
                self._lossless_retry_quota_credit_by_key[key] = remaining - 1
            return True

    def _lossless_retry_backoff_seconds(self) -> float:
        """Backoff applied before immediate lossless retries."""
        raw = self.config.get("lossless_retry_backoff_seconds", 5)
        try:
            value = float(raw)
        except (TypeError, ValueError):
            return 5.0
        return max(0.0, value)

    def _summary_lossless_retry_max_count(self) -> int:
        """Maximum direct lossless retries for the summary runner."""
        raw = self.config.get("summary_lossless_retry_max_count", 12)
        try:
            value = int(raw)
        except (TypeError, ValueError):
            return 12
        return max(1, value)

    def _check_global_agent_limit(self, role: str,
                                  task_id: Optional[str] = None) -> bool:
        """检查全局 agent 启动次数是否超限。超限时打印详细报告并触发 shutdown。
        返回 True 表示已超限，调用方应跳过本次启动。

        Fix 8.2: 先 get 预判,通过才递增,避免被拒绝的那次也被计数(旧行为
        让 total_agent_runs 比实际启动数多 1)。
        多线程下有微小 race(并发预判都通过都 increment),最多偏差 +max_concurrent_workers,
        作为兜底机制可接受。

        Lossless capacity retries reserve a task-scoped credit so the matching
        relaunch does not consume max_total_agent_runs or in-proc launch stats.
        """
        if self._consume_lossless_retry_credit(role, task_id):
            return False

        max_runs = self.config.get("max_total_agent_runs", 0)
        if max_runs <= 0:
            # P-ORCH-1.10: 0 = 不限制，用进程内计数器避免高并发时文件锁竞争
            with self._in_proc_run_lock:
                self._in_proc_run_counter += 1
                self._in_proc_run_by_role[role] = (
                    self._in_proc_run_by_role.get(role, 0) + 1)
            return False

        state = self.state.load() or {}
        current_before = state.get("total_agent_runs", 0)
        if current_before < max_runs:
            # 未超限:递增并通过
            self.state.increment_agent_runs(role)
            return False

        # 已超限:不递增,触发超限报告(让 total_agent_runs 精确等于 max_runs)
        current = current_before

        # 超限 — 生成详细报告
        self._log("=" * 70)
        self._log("全局 agent 启动次数已达上限 ({}/{})，强制中断".format(
            current, max_runs))
        self._log("=" * 70)

        state = self.state.load()
        if state:
            by_role = state.get("agent_runs_by_role", {})
            self._log("  Worker 启动: {} 次, Audit 启动: {} 次".format(
                by_role.get("worker", 0), by_role.get("audit", 0)))
            self._log("-" * 70)
            self._log("{:<12} {:<14} {:>7} {:>5} {:>5} {}".format(
                "Task", "Status", "Attempt", "Redo", "AuRty", "Error"))
            self._log("-" * 70)

            tasks_dir = os.path.join(self.mission_dir, "tasks")
            non_pass_tasks = []

            for t in state.get("tasks", []):
                err = (t.get("error") or "")[:40]
                self._log("{:<12} {:<14} {:>7} {:>5} {:>5} {}".format(
                    t["id"],
                    t["status"],
                    t.get("attempt", 1),
                    t.get("redo_count", 0),
                    t.get("audit_retry_count", 0),
                    err,
                ))
                if t["status"] != "AUDIT_PASS":
                    non_pass_tasks.append(t)

            self._log("-" * 70)

            # 找出消耗最多的任务
            top = sorted(state.get("tasks", []),
                         key=lambda t: t.get("attempt", 1) + t.get("redo_count", 0),
                         reverse=True)[:5]
            if top:
                self._log("消耗最多的任务 (attempt+redo):")
                for t in top:
                    total = t.get("attempt", 1) + t.get("redo_count", 0)
                    self._log("  {} = {} 次 (attempt={}, redo={}, status={})".format(
                        t["id"], total, t.get("attempt", 1),
                        t.get("redo_count", 0), t["status"]))

            # 人工审核文件路径报表
            if non_pass_tasks:
                self._log("")
                self._log("=" * 70)
                self._log("以下未通过任务的文件可供人工审核:")
                self._log("=" * 70)
                for t in non_pass_tasks:
                    tid = t["id"]
                    td = os.path.join(tasks_dir, tid)
                    self._log("")
                    self._log("[{}] status={}, attempt={}, redo={}".format(
                        tid, t["status"], t.get("attempt", 1), t.get("redo_count", 0)))

                    # 列出有审核价值的文件
                    review_files = [
                        ("context.md", "任务 prompt 和审计反馈"),
                        ("transcript.ndjson", "Worker agent 完整执行记录"),
                        ("audit_transcript.ndjson", "Audit agent 完整执行记录"),
                        ("result.md", "Worker 最终产出"),
                        ("audit.md", "审计报告"),
                        ("audit_verdict.json", "审计判定结果"),
                        ("incomplete_hint.md", "INCOMPLETE 缺失信息"),
                        ("heartbeat.json", "最后心跳状态"),
                    ]
                    for fname, desc in review_files:
                        fpath = os.path.join(td, fname)
                        if os.path.isfile(fpath):
                            size_kb = os.path.getsize(fpath) / 1024
                            self._log("  {:<30} ({:.0f}KB) {}".format(
                                fname, size_kb, desc))

                    # 检查 tempdir 是否残留
                    tempdir = t.get("tempdir_path")
                    if tempdir and os.path.isdir(tempdir):
                        self._log("  [tempdir] {}".format(tempdir))

                self._log("")

        self._log("提示: 可通过 config 调大 max_total_agent_runs (当前={}) 或设为 0 取消限制".format(
            max_runs))
        self._log("=" * 70)

        self.state.append_audit_log({
            "event": "global_agent_limit_reached",
            "total_agent_runs": current,
            "max_total_agent_runs": max_runs,
        })
        self._shutdown_event.set()
        return True

    def _is_lossless_retryable_result(self, adapter: Optional[CliAdapter], *texts: Optional[str]) -> bool:
        """是否命中可直接无损重试的瞬时错误。"""
        if adapter is None:
            return False
        detector = getattr(adapter, "detect_lossless_retryable_error", None)
        if not callable(detector):
            return False
        return any(bool(text) and detector(text) for text in texts)

    def _extract_lossless_retryable_message(self, adapter: Optional[CliAdapter],
                                            *texts: Optional[str]) -> Optional[str]:
        """抽取瞬时错误代表文案，便于日志与状态留痕。"""
        if adapter is None:
            return None
        extractor = getattr(adapter, "extract_lossless_retryable_line", None)
        if callable(extractor):
            for text in texts:
                if not text:
                    continue
                message = extractor(text)
                if message:
                    return message
        for text in texts:
            if text:
                return text.strip().splitlines()[0]
        return None

    def _cleanup_stale_lock(self) -> None:
        """清理残留的 lock 文件（进程异常退出时可能残留）。

        Fix 3.1: 安全策略改为「PID 存活则始终保留」，无论 mtime 多老。
        旧行为对 age >= 60s 直接删除而不验证 PID,在 orchestrator 长时间空转
        (等 agent / rate-limit 冷却) 时会误删正在使用的锁,引入并发写入风险。
        新行为:
          - 锁文件含合法 PID 且 PID 存活 → 始终保留(无论年龄)
          - PID 不存活或文件无 PID → 删除残留
          - 防御时钟回拨: age < 0 时也按"较新"处理
        """
        lock_file = os.path.join(self.mission_dir, "mission.json.lock")
        if not os.path.isfile(lock_file):
            return
        try:
            mtime = os.path.getmtime(lock_file)
            age = time.time() - mtime
            # 防御时钟回拨:age 为负时仍走 PID 检查路径
            age_for_log = max(age, 0.0)

            # 始终读 PID 校验存活性,而不只在 age < 60 时校验
            pid = None
            try:
                with open(lock_file, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                if content:
                    pid = int(content)
            except (ValueError, IOError):
                pid = None

            if pid is not None and self._is_pid_alive(pid):
                self._log(
                    "lock 文件持有者 PID {} 存活 (age: {:.0f}s)，跳过清理".format(
                        pid, age_for_log)
                )
                return

            os.remove(lock_file)
            reason = "PID 不存活" if pid is not None else "文件无 PID"
            self._log("清理残留 lock 文件 (age: {:.0f}s, 原因: {})".format(
                age_for_log, reason))
        except OSError:
            pass

    def _check_stop_files(self) -> Optional[str]:
        """检查停止文件。返回 'global' / task_id / None。"""
        # 全局停止
        global_stop = os.path.join(self.mission_dir, "stop")
        if os.path.isfile(global_stop):
            try:
                os.remove(global_stop)
            except OSError:
                pass
            return "global"
        # 单任务停止（快照迭代，避免其他线程修改 dict 时的竞态）
        with self._runners_lock:
            runners_snapshot = dict(self._active_runners)
        for tid, runner in runners_snapshot.items():
            stop_file = os.path.join(self.mission_dir, "stop-{}".format(tid))
            if os.path.isfile(stop_file):
                try:
                    os.remove(stop_file)
                except OSError:
                    pass
                return tid
        return None

    def _check_monitor_closed(self) -> bool:
        """检查 monitor 窗口是否被用户关闭。
        静默模式下 monitor 是唯一可见窗口，关闭它意味着用户要中止全流程。
        非静默模式下不检查（monitor 关闭不影响 agent 窗口）。

        macOS 下走 osascript+Terminal.app 启动时，osascript 本身启动后
        立刻退出（它的工作就是投递 AppleScript 命令），实际 monitor 运行
        在 Terminal.app 新窗口里。此时 _monitor_proc.poll() 很快就返回
        非 None，不能据此判断用户是否关闭窗口；标记为 unreliable 时直接
        跳过该检查。"""
        if not self.config.get("silent_mode", False):
            return False
        if self._monitor_proc_unreliable:
            return False
        if self._monitor_proc is None:
            return False
        if self._monitor_proc.poll() is not None:
            self._monitor_proc = None
            return True
        return False

    def execute_phase(self, phase: str, task_id: Optional[str] = None,
                      task_ids: Optional[List[str]] = None,
                      all_passed: bool = False,
                      skip_doc_validation: bool = False) -> None:
        """执行指定阶段。"""
        state = self.state.load()
        if state is None and phase not in (
                "status", "clear-rate-limit", "clear-redo-guard"):
            self._output({"error": "未找到 mission.json", "path": self.mission_dir})
            sys.exit(1)

        if state:
            self.config = state.get("config", {})

        # 1.8: --skip-doc-validation 写入临时 config 标志供 _validate_prerequisites 读取
        if skip_doc_validation:
            self.config["_skip_doc_validation"] = True

        # Fix 1.10: advisory lock — 只有 execute/resume/summarize 可能长时间独占 mission，
        # 其他阶段（status/clear-rate-limit/audit）为只读或单步，不需锁。
        # Fix 6.2: reaudit 也加入 advisory lock — 它会 spawn 多 audit 线程并修改任务状态
        # (AUDIT_PASS → COMPLETED),实际执行可能很久。并发触发(人工 reaudit + monitor
        # auto-resume)若不互斥,会让两 orchestrator 同时改 mission.json。
        if phase in ("execute", "resume", "summarize", "reaudit"):
            if not self._acquire_orch_lock():
                print("Another orchestrator is running on this mission_dir: {}".format(
                    self.mission_dir))
                sys.exit(1)

        handlers = {
            "execute": self._phase_execute,
            "audit": self._phase_audit,
            "summarize": self._phase_summarize,
            "resume": self._phase_resume,
            "status": self._phase_status,
            "clear-rate-limit": self._phase_clear_rate_limit,
            "clear-redo-guard": self._phase_clear_redo_guard,
            "reaudit": self._phase_reaudit,
        }
        handler = handlers.get(phase)
        if not handler:
            self._output({"error": "未知阶段: {}".format(phase)})
            sys.exit(2)

        if phase == "reaudit":
            handler(task_id=task_id, task_ids=task_ids, all_passed=all_passed)
        else:
            handler(task_id=task_id)

    # ------------------------------------------------------------------
    # Phase 4: 并发执行
    # ------------------------------------------------------------------

    def _phase_execute(self, task_id: Optional[str] = None) -> None:
        """并发执行任务，每个完成后自动审计。支持审计重入循环。"""

        tmp_removed = cleanup_guard_tmp_files(self.mission_dir)
        if tmp_removed > 0:
            self._log("清理 redo guard 临时文件: {}".format(tmp_removed))

        # Rate limit 全局冷却检查（先于所有其他逻辑）
        cooldown = self._check_rate_limit_cooldown()
        if cooldown:
            self._log(cooldown["message"])
            self._output({"phase": "execute", **cooldown})
            return

        # P0: work_dir 存在性校验（警告，不阻塞——agent 子进程会自行报错）
        if not os.path.isdir(self.work_dir):
            self._log("警告: 工作目录不存在: {}，agent 子进程可能会失败".format(self.work_dir))

        # P0: 自动检测残留状态，路由到 resume
        # Fix 2.2: 加 WRITEBACK_PENDING — crash 后任务可能停留在该状态，否则 execute 进循环
        # 但 get_runnable_tasks 不会返回该状态任务,会空转直到 idle_spin_limit_reached。
        # Fix 2.2': 加 AUDITING — crash 时若任务在审计中（cancel_futures 或进程退出），
        # 该状态会让 execute 也无法处理，必须路由到 resume 重新审计。
        state = self.state.load()
        if state and not task_id:
            # R2 3.2 / 3.4: PLANNING + tasks 非空时自动推进到 EXECUTING，
            # 解决"Phase 3 写文档+注册任务后崩溃，下次 resume 卡死"的恢复痛点。
            # 用户按 SKILL.md 恢复表手动 add_tasks 后无需再额外 advance_phase。
            current_phase = state.get("phase")
            if current_phase == "PLANNING" and state.get("tasks"):
                self._log("检测到 PLANNING + tasks 非空，自动推进到 EXECUTING")
                try:
                    self.state.advance_phase("EXECUTING")
                except Exception as e:
                    self._log("自动推进到 EXECUTING 失败: {}".format(e))
                state = self.state.load()  # reload after advance

            stale_statuses = {"RUNNING", "RATE_LIMITED", "TIMEOUT",
                              "WRITEBACK_PENDING", "AUDITING"}
            stale_tasks = [t for t in state.get("tasks", [])
                           if t.get("status") in stale_statuses]
            if stale_tasks:
                self._log("检测到 {} 个残留任务 ({}), 自动路由到 resume".format(
                    len(stale_tasks),
                    ", ".join(t["id"] + ":" + t["status"] for t in stale_tasks[:3])))
                self._phase_resume()
                return

        # P0: 清理上次残留的 lock 文件（进程异常退出时可能残留）
        self._cleanup_stale_lock()

        # P1: 前置校验 — Phase 1-3 文档必须存在且非空
        validation_errors = self._validate_prerequisites()
        if validation_errors:
            self._output({
                "error": "前置校验失败，拒绝执行",
                "validation_errors": validation_errors,
            })
            sys.exit(3)

        # P3: 上下文大小校验（警告，不阻塞）
        self._validate_context_sizes()

        max_concurrent = self.config.get("max_concurrent_workers", 3)

        # 更新 hook 状态
        self._update_hook_state()

        # Fix 27: bypassPermissions 启动警告
        if self.config.get("bypass_permissions") or self.config.get("permission_mode") == "bypass":
            self._log("⚠ 注意: bypass_permissions 已启用，agent 子进程将拥有完整文件系统和 shell 权限")

        self._log("开始执行任务 (最大并发: {})".format(max_concurrent))

        # 启动实时监控窗口
        self._start_monitor()

        # 注册信号处理器，优雅停止
        self._shutdown_event.clear()
        prev_sigint = signal.getsignal(signal.SIGINT)
        signal.signal(signal.SIGINT, self._signal_handler)
        # Windows 不支持 SIGTERM，仅在 Unix 上注册
        prev_sigterm = None
        if hasattr(signal, "SIGTERM"):
            prev_sigterm = signal.getsignal(signal.SIGTERM)
            signal.signal(signal.SIGTERM, self._signal_handler)

        # P1: 审计使用独立线程池，不占用 worker 槽位
        max_audit = self.config.get("max_audit_concurrency", 3)
        audit_executor = ThreadPoolExecutor(max_workers=max_audit, thread_name_prefix="audit")
        audit_futures: List = []

        try:
            self._run_execution_loop(max_concurrent, audit_executor, audit_futures, task_id)
        finally:
            # 恢复信号处理器
            signal.signal(signal.SIGINT, prev_sigint)
            if prev_sigterm is not None and hasattr(signal, "SIGTERM"):
                signal.signal(signal.SIGTERM, prev_sigterm)
            # P2: 确保 audit_executor 在异常时也能正确关闭
            if self._shutdown_event.is_set():
                # rate-limit/Ctrl-C 路径：先取消未启动的 futures，并尽量
                # 让已运行的 audit 进程感知 shutdown_event 后自行退出。
                # cancel_futures（Python 3.9+）让 shutdown 主动取消队列中的任务，
                # 避免最坏情况下要等 30 分钟 audit timeout。
                for af in audit_futures:
                    af.cancel()
                if sys.version_info >= (3, 9):
                    audit_executor.shutdown(wait=True, cancel_futures=True)
                else:
                    audit_executor.shutdown(wait=True)
                # Fix 2.3: shutdown 后显式扫描所有 AUDITING 任务，根据触发原因回退状态。
                # cancel_futures 取消的 audit future 可能让任务停留在 AUDITING,
                # 不显式回退则下次 resume 会因状态机不允许 AUDITING→PENDING 直接走而走重审路径。
                self._reconcile_auditing_after_shutdown()
            else:
                audit_executor.shutdown(wait=True)

        self._post_execution()

    def _reconcile_auditing_after_shutdown(self) -> None:
        """Fix 2.3: shutdown 后扫描 AUDITING 任务，按触发原因回退状态。

        - rate-limit 触发: AUDITING → RATE_LIMITED (保留 session_id, 冷却到期 resume)
        - 普通 Ctrl-C / 异常: AUDITING → COMPLETED (下次 resume 重新审计)

        合法转移由 VALID_TASK_TRANSITIONS["AUDITING"] 保证。
        失败转移会被 update_task 捕获 ValueError，此处 best-effort。
        """
        try:
            state = self.state.load()
        except Exception:
            return
        if not state:
            return
        # 检查 rate-limit stop 文件是否存在(原子写入,只看存在性即可)
        stop_path = os.path.join(self.mission_dir, "rate-limit-stop.json")
        is_rate_limited = os.path.isfile(stop_path)
        is_guard_stopped = bool(self._redo_guard_triggered or self._read_redo_guard_stop())
        if is_rate_limited:
            target_status = "RATE_LIMITED"
            reason = "Rate limit shutdown (audit cancelled)"
        elif is_guard_stopped:
            target_status = "PENDING"
            reason = "Redo guard shutdown (audit cancelled)"
        else:
            target_status = "COMPLETED"
            reason = "Audit interrupted"
        for task in state.get("tasks", []):
            if task.get("status") == "AUDITING":
                try:
                    self.state.update_task(
                        task["id"], status=target_status, error=reason)
                    self._log("Fix 2.3: 任务 {} AUDITING → {}".format(
                        task["id"], target_status))
                except ValueError as e:
                    self._log("reconcile: 状态已被其他路径处理: {}".format(e))

    def _run_execution_loop(self, max_concurrent: int, audit_executor: ThreadPoolExecutor, audit_futures: List, task_id: Optional[str] = None) -> None:
        """执行+审计重入循环的核心逻辑。"""
        # P0#2: 保存原始 task_id，单任务模式下持续只调度该任务
        original_task_id = task_id
        # P0: 审计重入循环 — 审计可能将任务打回 PENDING，需要重新执行
        max_cycles = self.config.get("max_execute_audit_cycles", 0)
        cycle_count = 0
        while True:
            cycle_count += 1
            if max_cycles > 0 and cycle_count > max_cycles:
                self._log("执行-审计循环已达上限 ({})，强制退出".format(max_cycles))
                break
            cycle_label = "{}/{}".format(cycle_count, max_cycles) if max_cycles > 0 else str(cycle_count)
            self._log("进入执行+审计循环 (第 {} 轮)".format(cycle_label))

            with ThreadPoolExecutor(max_workers=max_concurrent) as executor:
                futures: Dict = {}  # future -> task_id
                idle_spins = 0  # 空转计数器：无任务可调度且无运行中任务时递增
                max_idle_spins = self.config.get("max_idle_spins", 60)  # 默认 60 次 * 5s = 5 分钟

                while not self._shutdown_event.is_set():
                    # 获取可执行任务
                    available_slots = max_concurrent - len(futures)
                    if available_slots > 0:
                        if original_task_id:
                            # P0#2: 单任务模式 — 持续只调度指定任务
                            task_obj = self.state.get_task(original_task_id)
                            if task_obj and task_obj["status"] == "PENDING":
                                deps = task_obj.get("depends_on", [])
                                state_snap = self.state.load()
                                status_map = {t["id"]: t["status"] for t in state_snap.get("tasks", [])} if state_snap else {}
                                unmet = [d for d in deps if status_map.get(d) != "AUDIT_PASS"]
                                if unmet:
                                    self._log("任务 {} 的依赖未满足: {}，跳过".format(original_task_id, unmet))
                                    runnable = []
                                else:
                                    runnable = [task_obj]
                            else:
                                runnable = []
                        else:
                            runnable = self.state.get_runnable_tasks(available_slots)

                        for task in runnable:
                            tid = task["id"]
                            self._log("启动任务: {} ({})".format(tid, task.get("name", "")))
                            self.state.update_task(tid, status="RUNNING",
                                                   started_at=MissionState._now_iso())
                            self.state.append_audit_log({
                                "event": "task_started",
                                "task_id": tid,
                                "attempt": task.get("attempt", 1),
                            })

                            future = executor.submit(self._run_single_task, tid)
                            futures[future] = tid
                            idle_spins = 0  # 成功调度任务，重置空转计数

                    if not futures:
                        # 没有运行中的任务，也没有可执行的任务
                        if self.state.all_tasks_done():
                            break
                        # 死锁检测：检查是否有 PENDING 任务因依赖 FAILED 而永远不可达
                        current_state = self.state.load()
                        deadlocked = self._detect_and_fail_blocked_tasks(state=current_state)
                        if deadlocked:
                            idle_spins = 0  # 死锁检测有进展，重置
                            continue  # 重新检查，可能有新的可执行任务
                        # 可能有任务在等待依赖（依赖还在运行中）
                        pending = self.state.get_pending_tasks()
                        if not pending:
                            break
                        # 空转保护：防止依赖永远无法满足时无限循环
                        idle_spins += 1
                        if idle_spins >= max_idle_spins and not audit_futures:
                            self._log(
                                "空转保护触发: 已连续 {} 次（约 {} 秒）无法调度任务，"
                                "可能存在无法满足的依赖关系，强制退出执行循环".format(
                                    idle_spins, idle_spins * 5))
                            self.state.append_audit_log({
                                "event": "idle_spin_limit_reached",
                                "idle_spins": idle_spins,
                                "pending_tasks": [t["id"] for t in pending],
                            })
                            break
                        # 等一下再检查
                        time.sleep(5)
                        continue

                    # 等待任意任务完成
                    done, _ = wait(futures.keys(), timeout=10, return_when=FIRST_COMPLETED)

                    # 检查停止文件
                    stop_target = self._check_stop_files()
                    if stop_target == "global":
                        self._log("检测到全局停止文件，请求停止...")
                        self._shutdown_event.set()
                        continue
                    elif stop_target:
                        with self._runners_lock:
                            target_runner = self._active_runners.get(stop_target)
                        if target_runner:
                            self._log("检测到停止文件，中断任务: {}".format(stop_target))
                            try:
                                target_runner.terminate()
                            except Exception as e:
                                self._log("中断任务 {} 失败: {}".format(stop_target, str(e)))

                    # 静默模式: monitor 关闭 → 中止全流程
                    if self._check_monitor_closed():
                        self._log("monitor 窗口已关闭，请求停止所有任务...")
                        self._shutdown_event.set()
                        continue

                    if not done:
                        # 超时未完成，继续循环（检查 shutdown 标志）
                        continue

                    for future in done:
                        tid = futures.pop(future)
                        try:
                            result = future.result()
                            self._handle_task_result(tid, result, audit_executor, audit_futures)
                        except Exception as e:
                            self._log("任务 {} 异常: {}".format(tid, str(e)))
                            # 防御：若 task 已处于终态或后处理态（审计中/审计过/已失败/限流），
                            # 强行写 FAILED 会触发状态机二次异常把整个事件循环拉下马。
                            # 终态任务已经有结论，跳过写入即可。
                            cur = self.state.get_task(tid)
                            cur_status = cur.get("status") if cur else None
                            if cur_status in {"AUDIT_PASS", "FAILED", "AUDIT_ERROR",
                                              "AUDIT_FAIL", "AUDITING", "RATE_LIMITED"}:
                                self._log(
                                    "任务 {} 已处于 {} 状态，跳过 FAILED 写入".format(
                                        tid, cur_status))
                                continue
                            try:
                                self.state.update_task(tid, status="FAILED",
                                                       error=str(e))
                            except ValueError as ve:
                                self._log(
                                    "任务 {} 无法转为 FAILED ({})，保持现状".format(
                                        tid, ve))

                # 如果收到 shutdown 信号，标记运行中的任务
                if self._shutdown_event.is_set():
                    self._log("收到停止信号，正在清理...")
                    # 立即 kill 所有正在运行的 agent
                    self._kill_all_running_agents()
                    # 标记所有 RUNNING 任务
                    if self._redo_guard_triggered or self._read_redo_guard_stop():
                        self._mark_running_tasks_as_guard_stopped()
                    else:
                        self._mark_running_tasks_as_rate_limited()
                    for future in futures:
                        future.cancel()
                    break  # 退出 while True 重入循环

            # 如果 shutdown，取消所有审计
            if self._shutdown_event.is_set():
                for af in audit_futures:
                    af.cancel()
                audit_futures.clear()
                break

            # 等待本轮所有审计完成
            if audit_futures:
                self._log("等待 {} 个审计任务完成...".format(len(audit_futures)))
                for af in audit_futures:
                    try:
                        af.result(timeout=1800)
                    except Exception as e:
                        self._log("审计异常: {}".format(str(e)))
                audit_futures.clear()

            # P0: 检查审计后是否有任务被打回 PENDING
            pending_after_audit = self.state.get_pending_tasks()
            if pending_after_audit:
                self._log("审计后仍有 {} 个 PENDING 任务，重新进入执行循环".format(
                    len(pending_after_audit)))
                continue  # 重新进入 while True 循环
            else:
                break  # 所有任务已完成或失败，退出循环

    def _post_execution(self) -> None:
        """执行阶段的后处理：清理、输出结果、触发归纳总结。"""
        # 清理 worktrees（如果使用了 worktree 隔离模式）
        if self.config.get("isolation_mode") == "worktree":
            self._cleanup_worktrees()

        guard_stop = self._read_redo_guard_stop()
        if self._redo_guard_triggered or guard_stop:
            self._stop_monitor()
            summary = self.state.get_summary()
            self._log("Redo guard 中止流程: {}".format(
                (guard_stop or {}).get("message", "redo guard stop")))
            self._output({
                "phase": "execute",
                "status": "redo_guard_shutdown",
                "message": (guard_stop or {}).get(
                    "message",
                    "Redo guard stopped the mission after repeated redo failures."),
                "guard": guard_stop,
                "summary": summary,
            })
            return

        # Rate limit 中断: 短冷却期内等待后自动恢复，长冷却期交给 monitor
        if self._rate_limit_triggered:
            summary = self.state.get_summary()
            data = self._read_rate_limit_stop()
            cooldown_until = float(data.get("cooldown_until", 0)) if data else 0
            remaining = max(0, cooldown_until - time.time())

            # 短冷却（<= 60s）：原地等待后自动恢复
            if remaining <= 60:
                # 清除 rate limit 触发的 shutdown 标志，进入等待模式
                self._shutdown_event.clear()
                if remaining > 0:
                    self._log("冷却剩余 {:.0f}s，等待后自动恢复".format(remaining))
                    deadline = time.time() + remaining
                    while time.time() < deadline:
                        if self._shutdown_event.is_set():
                            break
                        time.sleep(min(1.0, deadline - time.time()))
                if not self._shutdown_event.is_set():
                    self._log("冷却已过期，自动清理标记并恢复")
                    stop_path = self._rate_limit_stop_path()
                    try:
                        os.remove(stop_path)
                    except OSError:
                        pass
                    self._rate_limit_triggered = False
                    self._shutdown_event.clear()
                    self._phase_resume()
                    return

            # 长冷却：输出状态，交给 monitor 定时恢复
            self._log("Rate limit 中断，orchestrator 退出，monitor 将在冷却期后自动恢复")
            self._output({
                "phase": "execute",
                "status": "rate_limit_shutdown",
                "message": "检测到 rate limit，orchestrator 已退出。monitor 将在 {:.0f} 秒后自动恢复。".format(remaining),
                "remaining_seconds": int(remaining),
                "summary": summary,
            })
            return

        self._stop_monitor()

        # 执行完毕
        summary = self.state.get_summary()
        self._log("执行完毕: {}".format(json.dumps(summary, ensure_ascii=False)))
        self._output({
            "phase": "execute",
            "status": "completed",
            "summary": summary,
        })

        # P-ORCH-1.10: max_runs=0 时将进程内计数器一次性写回 mission.json
        max_runs = self.config.get("max_total_agent_runs", 0)
        if max_runs <= 0 and self._in_proc_run_counter > 0:
            with self._in_proc_run_lock:
                total = self._in_proc_run_counter
                by_role = dict(self._in_proc_run_by_role)
            try:
                def _writeback_runs(state):
                    state["total_agent_runs"] = state.get("total_agent_runs", 0) + total
                    r = state.setdefault("agent_runs_by_role", {})
                    for _role, _cnt in by_role.items():
                        r[_role] = r.get(_role, 0) + _cnt
                    return state
                self.state._read_modify_write(_writeback_runs)
                self._in_proc_run_counter = 0
                self._in_proc_run_by_role.clear()
            except Exception as e:
                self._log("写回进程内 agent runs 计数失败: {}".format(e))

        # 清理 hook 状态（如果全部完成）
        if self.state.all_tasks_done():
            self._clear_hook_state()
            self.state.advance_phase('SUMMARIZING')
            self._log("所有任务完成，自动启动归纳总结")
            self._phase_summarize()

    def _run_single_task(self, task_id: str) -> AgentResult:
        """在线程中执行单个任务。支持 resume 模式和工作目录隔离。"""

        # 全局 agent 启动次数保底检查
        if self._check_global_agent_limit("worker", task_id=task_id):
            self.state.update_task(task_id, status="FAILED",
                                   error="全局 agent 启动次数超限")
            return AgentResult(status="FAILED", error="全局 agent 启动次数超限", task_id=task_id)

        # B1: Worker 启动前文件齐全性检查（非 resume 模式）
        task = self.state.get_task(task_id)
        session_id = task.get("session_id") if task else None
        if not session_id:
            launch_check = check_task_ready(self.mission_dir, task_id, self.work_dir)
            if not launch_check.ready:
                error_msg = "启动前检查失败: {}".format("; ".join(launch_check.errors))
                self._log("任务 {} {}".format(task_id, error_msg))
                self.state.update_task(task_id, status="FAILED", error=error_msg)
                self.state.append_audit_log({
                    "event": "pre_launch_check_failed",
                    "task_id": task_id,
                    "errors": launch_check.errors,
                })
                return AgentResult(status="FAILED", error=error_msg, task_id=task_id)
            if launch_check.warnings:
                for w in launch_check.warnings:
                    self._log("启动前警告 ({}): {}".format(task_id, w))

        # P0: NDJSON transcript 持久化路径
        transcript_path = os.path.join(
            self.mission_dir, "tasks", task_id, "transcript.ndjson"
        )
        # P2: 心跳文件路径
        heartbeat_path = os.path.join(
            self.mission_dir, "tasks", task_id, "heartbeat.json"
        )

        if session_id:
            # resume 模式：读取心跳信息构建更丰富的 resume prompt
            self._log("任务 {} 使用 resume 模式 (session: {})".format(task_id, session_id))
            prompt = self._build_resume_prompt(task_id, heartbeat_path)
        else:
            prompt = self._load_task_prompt(task_id)
            # 记录 git baseline commit（非 resume 模式，非 tempdir 隔离时）
            self._record_baseline_commit(task_id)
            # 记录 output_files 内容指纹：为审计阶段提供"不依赖 git 跟踪"的变更检测基线
            # 仅在首次执行时录入（baseline_fingerprint 为空）；redo 时保留原始 baseline，
            # 避免"前一轮已修改文件 → 重录 baseline → 本轮 any_change=false"的死循环。
            task_obj = self.state.get_task(task_id) or {}
            if not task_obj.get("baseline_fingerprint"):
                self._record_baseline_fingerprint(task_id)

        # 工作目录隔离
        task_work_dir = self.work_dir
        isolation = self.config.get("isolation_mode", "tempdir")
        worktree_path = None
        tempdir_path = None

        if isolation == "worktree" and not session_id:
            worktree_path = self._create_worktree(task_id)
            if worktree_path:
                task_work_dir = worktree_path
                self._log("任务 {} 使用隔离 worktree: {}".format(task_id, worktree_path))
        elif isolation == "tempdir" and not session_id:
            tempdir_path = self._create_tempdir(task_id)
            if tempdir_path:
                task_work_dir = tempdir_path
                self._log("任务 {} 使用隔离 tempdir: {}".format(task_id, tempdir_path))

        worker_model, worker_effort, worker_tier = self._resolve_tier("worker", task_id=task_id)
        # v5: 读取 next_run_fork 一次性标志，决定是否给本次启动加 --fork-session
        worker_fork = bool((task or {}).get("next_run_fork", False)) and bool(session_id)
        runner = AgentRunner(
            task_id=task_id,
            prompt=prompt,
            work_dir=task_work_dir,
            allowed_tools=self.config.get("worker_tools", ["Bash", "Read", "Write", "Edit", "Glob", "Grep", "Agent"]),
            model=worker_model,
            effort=worker_effort,
            startup_timeout_minutes=self.config.get("startup_timeout_minutes", 3),
            idle_timeout_minutes=self.config.get("idle_timeout_minutes", 10),
            timeout_minutes=self.config.get("timeout_minutes", 60),
            session_id=session_id,
            fork_session=worker_fork,
            name="simple-harness-{}".format(task_id),
            permission_mode="bypassPermissions",
            transcript_path=transcript_path,
            heartbeat_path=heartbeat_path,
            cli_path=self.config.get("cli_path"),
            windowed=self._is_windowed(),
            wt_window_name=self._wt_window_name,
            terminal_launcher=self._terminal_launcher,
            adapter=self.adapter,
            role="worker",
            tier=worker_tier,
            loop_detection_threshold=self.config.get("loop_detection_threshold", 10),
        )

        # v5: 启动后清一次性 fork 标志 + 写日志
        if worker_fork:
            self.state.update_task(task_id, next_run_fork=False)
            self.state.append_audit_log({
                "event": "fork_session_executed",
                "task_id": task_id,
                "old_session": session_id,
                "trigger": "redo_threshold",
            })

        state_guard = self._snapshot_worker_state_guard(task_id)
        with self._runners_lock:
            self._active_runners[task_id] = runner
        try:
            result = runner.run()
        finally:
            with self._runners_lock:
                self._active_runners.pop(task_id, None)
        self._restore_worker_state_if_mutated(task_id, state_guard)

        # ResultCollector: 从事件流采集的推理日志写入 result.md（替代 result_writer.py）
        if runner._result_collector and runner._result_collector.turn_count > 0:
            result_path = os.path.join(
                self.mission_dir, "tasks", task_id, "result.md"
            )
            runner._result_collector.flush(result_path)
            # 清洗 worker 产出中的审计关键字，防止触发 prompt injection 误报
            self._sanitize_worker_output(task_id)
        self._quarantine_worker_forbidden_artifacts(task_id)

        # Fix 1.11: worker 完成且结果为 SUCCESS 时，先写 WRITEBACK_PENDING 中间状态，
        # 避免 writeback 期间 crash 导致任务永远停在 RUNNING（resume 会重做 worker）。
        # 仅在有 tempdir（需要回写）且真正成功时才进入此状态；
        # TIMEOUT/FAILED/RATE_LIMITED 由 _handle_task_result 负责，不走此路径。
        writeback_pending_set = False
        if (tempdir_path
                and result.status == "SUCCESS"
                and not result.is_rate_limited):
            try:
                self.state.update_task(task_id, status="WRITEBACK_PENDING")
                writeback_pending_set = True
            except Exception as _wp_err:
                self._log("写 WRITEBACK_PENDING 失败 ({}): {}，继续回写".format(
                    task_id, _wp_err))

        # tempdir 模式：回写产出文件到 work_dir，然后清理
        writeback_ok = True
        writeback_err = ""
        if tempdir_path:
            writeback_ok, writeback_err = self._writeback_and_cleanup_tempdir(task_id, tempdir_path)

        # 记录 worktree 路径供后续清理
        if worktree_path:
            self.state.update_task(task_id, worktree_path=worktree_path)

        # 采集 worker 完成后的产物指纹 + 生成 change_report.json（审计用）
        if writeback_ok:
            self._record_last_fingerprint(task_id)
        else:
            report_path = os.path.join(self.mission_dir, "tasks", task_id, "change_report.json")
            write_json_atomic(
                report_path,
                {"any_change": None, "writeback_failed": True, "error": writeback_err},
            )
            return AgentResult(
                task_id=task_id,
                status="FAILED",
                session_id=result.session_id,
                output_text=result.output_text,
                tool_uses=result.tool_uses,
                events=result.events,
                duration_seconds=result.duration_seconds,
                error="tempdir writeback failed: {}".format(writeback_err),
                num_turns=result.num_turns,
                total_cost_usd=result.total_cost_usd,
                stderr_output=result.stderr_output,
                is_rate_limited=result.is_rate_limited,
                rate_limit_message=result.rate_limit_message,
            )

        return result

    def _snapshot_worker_state_guard(self, task_id: str) -> dict:
        """Capture orchestrator-owned state before handing control to a worker agent.

        Workers are allowed to edit task output files, not the harness state machine.
        Codex CLI workers can be more proactive than Claude workers and may try to
        "complete" audit/summary themselves if acceptance text mentions those phases.
        This snapshot lets the orchestrator restore its authoritative state before
        handling the real worker result.
        """
        try:
            state = self.state.load() or {}
        except Exception:
            return {}
        task_snapshot = None
        for task in state.get("tasks", []):
            if task.get("id") == task_id:
                task_snapshot = json.loads(json.dumps(task, ensure_ascii=False))
                break
        with self._runners_lock:
            active_items = [
                (key, getattr(runner, "_role", None))
                for key, runner in self._active_runners.items()
            ]
        active_task_ids = sorted(key for key, _role in active_items)
        active_worker_task_ids = sorted(
            key for key, role in active_items if role == "worker")
        return {
            "phase": state.get("phase"),
            "phase_history": json.loads(json.dumps(state.get("phase_history", []), ensure_ascii=False)),
            "task": task_snapshot,
            "tasks": json.loads(json.dumps(state.get("tasks", []), ensure_ascii=False)),
            "config": json.loads(json.dumps(state.get("config", {}), ensure_ascii=False)),
            "active_task_ids": active_task_ids,
            "active_worker_task_ids": active_worker_task_ids,
        }

    def _restore_worker_state_if_mutated(self, task_id: str, guard: dict) -> None:
        """Undo worker edits to mission phase/task status while preserving output files."""
        task_snapshot = (guard or {}).get("task")
        if not task_snapshot:
            return
        expected_status = task_snapshot.get("status")
        expected_phase = guard.get("phase")
        try:
            current = self.state.load() or {}
        except Exception:
            return
        current_task = None
        for task in current.get("tasks", []):
            if task.get("id") == task_id:
                current_task = task
                break
        if not current_task:
            return
        phase_mutated = expected_phase and current.get("phase") != expected_phase
        task_mutated = current_task.get("status") != expected_status
        config_mutated = current.get("config", {}) != (guard or {}).get("config", {})
        guarded_tasks = {t.get("id"): t for t in (guard or {}).get("tasks", [])}
        active_worker_at_snapshot = set((guard or {}).get("active_worker_task_ids", []))
        try:
            max_concurrent_workers = int(
                ((guard or {}).get("config", {}) or {}).get("max_concurrent_workers", 1)
            )
        except (TypeError, ValueError):
            max_concurrent_workers = 1
        serial_guard = (
            max_concurrent_workers <= 1
            and active_worker_at_snapshot.issubset({task_id})
        )
        other_task_mutations = []
        if serial_guard:
            for task in current.get("tasks", []):
                tid = task.get("id")
                if tid != task_id and tid in guarded_tasks and task != guarded_tasks[tid]:
                    other_task_mutations.append(tid)
        if not (phase_mutated or task_mutated or config_mutated or other_task_mutations):
            return

        def _restore(state):
            if phase_mutated:
                state["phase"] = expected_phase
                state["phase_history"] = json.loads(json.dumps(
                    guard.get("phase_history", []), ensure_ascii=False))
            if config_mutated:
                state["config"] = json.loads(json.dumps(
                    guard.get("config", {}), ensure_ascii=False))
            for idx, task in enumerate(state.get("tasks", [])):
                tid = task.get("id")
                if tid == task_id:
                    state["tasks"][idx] = json.loads(json.dumps(task_snapshot, ensure_ascii=False))
                elif tid in other_task_mutations:
                    state["tasks"][idx] = json.loads(json.dumps(guarded_tasks[tid], ensure_ascii=False))
            return state

        try:
            self.state._read_modify_write(_restore)
            self._log(
                "检测到 worker 修改编排状态，已恢复任务 {}: phase {}→{}, status {}→{}".format(
                    task_id,
                    current.get("phase"),
                    expected_phase,
                    current_task.get("status"),
                    expected_status,
                )
            )
            self.state.append_audit_log({
                "event": "worker_state_mutation_reverted",
                "task_id": task_id,
                "phase_before": current.get("phase"),
                "phase_after": expected_phase,
                "status_before": current_task.get("status"),
                "status_after": expected_status,
                "config_mutated": config_mutated,
                "other_task_mutations": other_task_mutations,
            })
        except Exception as e:
            self._log("恢复 worker 状态污染失败 ({}): {}".format(task_id, e))

    def _quarantine_worker_forbidden_artifacts(self, task_id: str) -> None:
        """Move artifacts that only audit/summary agents may create out of the active paths."""
        ts = time.strftime("%Y%m%d-%H%M%S")
        candidates = [
            os.path.join(self.mission_dir, "tasks", task_id, "audit.md"),
            os.path.join(self.mission_dir, "tasks", task_id, "audit_verdict.json"),
            os.path.join(self.mission_dir, "summary", "summary.md"),
        ]
        for path in candidates:
            if not os.path.isfile(path):
                continue
            quarantine_path = "{}.worker-quarantine-{}".format(path, ts)
            try:
                os.replace(path, quarantine_path)
                self._log("隔离 worker 提前写出的保留产物: {} -> {}".format(path, quarantine_path))
            except OSError as e:
                self._log("隔离 worker 保留产物失败 {}: {}".format(path, e))

    def _build_resume_prompt(self, task_id: str, heartbeat_path: str) -> str:
        """构建 resume 模式的 prompt，包含上次执行进度信息。

        策略：CLI --resume 会恢复完整对话历史，context 已在其中。但服务端 session
        可能因 TTL 过期被丢弃（隔夜 resume 常见），此时若 prompt 仅有一句话，worker
        将完全不知道在做什么。因此追加一组"轻量锚点"（任务名 / result.md 路径 /
        简短目标），即使 session 失效也能让 worker 自行 Read context.md 续作。
        """
        MAX_PROMPT_CHARS = 100000
        iron_rules = self._read_file("acceptance/iron-rules.md")

        iron_head = ("\n## 铁律\n\n" + iron_rules) if iron_rules else ""
        iron_tail = ("\n## 铁律（最后再次重申）\n\n" + iron_rules) if iron_rules else ""

        heartbeat_text = "继续执行之前未完成的任务。"
        try:
            if os.path.isfile(heartbeat_path):
                with open(heartbeat_path, "r", encoding="utf-8") as f:
                    hb = json.load(f)
                turn = hb.get("turn", "?")
                last_tool = hb.get("last_tool", "未知")
                elapsed = hb.get("elapsed_sec", 0)
                heartbeat_text = (
                    "继续执行之前未完成的任务。"
                    "上次执行到第 {} 轮，最后操作: {}，已耗时: {}秒".format(
                        turn, last_tool, int(elapsed))
                )
        except Exception as e:
            self._log("警告: 读取心跳文件失败 ({}): {}".format(heartbeat_path, e))

        # 轻量锚点：即使 session 过期，worker 也能根据任务名和 context.md 路径自我续作
        task = self.state.get_task(task_id)
        anchor = ""
        if task:
            task_name = task.get("name", "") or task_id
            context_path = os.path.join(
                self.mission_dir, "tasks", task_id, "context.md")
            result_path = os.path.join(
                self.mission_dir, "tasks", task_id, "result.md")
            anchor = (
                "\n\n## 任务锚点（防止 session 失效后丢失上下文）\n\n"
                "- 任务 ID: {}\n"
                "- 任务名: {}\n"
                "- 任务上下文: {}（如不记得任务详情，请 Read 此文件）\n"
                "- 结果文件: 写入 {}\n"
            ).format(task_id, task_name, context_path, result_path)

        hint_text = ""
        hint_path = os.path.join(
            self.mission_dir, "tasks", task_id, "incomplete_hint.md"
        )
        if os.path.isfile(hint_path):
            try:
                with open(hint_path, "r", encoding="utf-8") as f:
                    _h = f.read().strip()
                if _h:
                    hint_text = "\n\n## 上次审计发现以下工作尚未完成，请优先补全:\n\n" + _h + "\n"
            except IOError:
                pass

        feedback_text = ""
        feedback_path = os.path.join(
            self.mission_dir, "tasks", task_id, "current_feedback.md"
        )
        if os.path.isfile(feedback_path):
            try:
                with open(feedback_path, "r", encoding="utf-8") as f:
                    _fb = f.read().strip()
                if _fb:
                    feedback_text = "\n\n## 上次审计反馈\n\n" + _fb + "\n"
            except IOError:
                pass

        # 构建 prompt：铁律（头）+ heartbeat + 锚点 + hint + feedback + 铁律（尾）
        # 保留铁律头尾和任务锚点；超长时裁剪 heartbeat/feedback/hint
        # R2 2.4：用截断标记的实际长度替代经验值 200，确保最终 prompt ≤ MAX_PROMPT_CHARS
        TRUNC_NOTE_RESUME = "\n\n[... 中间内容已截断，请聚焦铁律和任务锚点 ...]"
        fixed_len = len(iron_head) + len(anchor) + len(iron_tail)
        variable_budget = MAX_PROMPT_CHARS - fixed_len - len(TRUNC_NOTE_RESUME)

        variable = heartbeat_text + hint_text + feedback_text
        if len(variable) > variable_budget > 0:
            variable = variable[:variable_budget] + TRUNC_NOTE_RESUME

        result_prompt = iron_head + variable + anchor + iron_tail
        # 终极兜底：iron_head/iron_tail/anchor 加起来若已超 MAX，硬截但保 iron_tail
        if len(result_prompt) > MAX_PROMPT_CHARS:
            if iron_tail and len(iron_tail) < MAX_PROMPT_CHARS - 200:
                head_only = result_prompt[:MAX_PROMPT_CHARS - len(iron_tail) - 50]
                result_prompt = head_only + "\n[truncated]" + iron_tail
            else:
                result_prompt = result_prompt[:MAX_PROMPT_CHARS]
        return result_prompt

    # 已经完成过一次状态推进的任务，再次收到 worker 完成事件时视为重复/过期
    _POST_COMPLETION_STATUSES = frozenset({
        "COMPLETED", "AUDITING", "AUDIT_PASS", "AUDIT_FAIL",
        "AUDIT_ERROR", "FAILED", "RATE_LIMITED",
    })

    def _handle_task_result(self, task_id: str, result: AgentResult, audit_executor: Optional[ThreadPoolExecutor] = None, audit_futures: Optional[List] = None) -> None:
        """处理任务完成：保存结果，触发审计（在独立线程池中）。"""
        # 防御：若 task 已被其它流程推进到 COMPLETED 之后的状态（例如 resume 阶段
        # 的 audit 和 execute 阶段的 worker 接力场景下，audit 已给出 AUDIT_PASS），
        # 本次 worker 完成事件视为重复/过期——跳过所有 update_task，避免状态机
        # 因 `AUDIT_PASS → COMPLETED/FAILED/...` 非法转换而抛 ValueError 打断事件循环。
        current_task = self.state.get_task(task_id)
        current_status = current_task.get("status") if current_task else None
        if current_status in self._POST_COMPLETION_STATUSES:
            self._log(
                "任务 {} 当前状态 {}，忽略 worker 完成事件（已被并发流程推进）".format(
                    task_id, current_status))
            return

        # result.md 已由 ResultCollector 在 _run_single_task 中写入
        # 兜底: 若 collector 未采集到数据（非 worker 角色或无事件），用旧方式写入
        result_path = os.path.join(
            self.mission_dir, "tasks", task_id, "result.md"
        )
        if not os.path.isfile(result_path):
            from result_writer import write_result_md as _legacy_write
            _legacy_write(result, result_path)

        # 保存 session_id
        if result.session_id:
            self.state.save_session(task_id, result.session_id)

        if self._is_lossless_retryable_result(
                self.adapter, result.error, result.stderr_output):
            retry_msg = self._extract_lossless_retryable_message(
                self.adapter, result.error, result.stderr_output)
            self._log("任务 {} 命中瞬时容量中断，直接无损重试{}".format(
                task_id,
                ": {}".format(retry_msg) if retry_msg else "",
            ))
            backoff_seconds = self._lossless_retry_backoff_seconds()
            self._reserve_lossless_retry_credit("worker", task_id=task_id)
            update_kwargs = {"status": "PENDING", "error": None}
            if result.session_id:
                update_kwargs["session_id"] = result.session_id
            self.state.update_task(task_id, **update_kwargs)
            self.state.append_audit_log({
                "event": "task_lossless_retry",
                "task_id": task_id,
                "session_id": result.session_id,
                "backoff_seconds": backoff_seconds,
                "message": retry_msg,
            })
            if backoff_seconds > 0:
                time.sleep(backoff_seconds)
            return

        if result.is_rate_limited:
            self._log("任务 {} 触发 rate limit，中断所有任务并进入全局冷却".format(task_id))
            # 2.1: 记录 session_set_at，供 resume 判断 session 是否已过期
            self.state.update_task(task_id, status="RATE_LIMITED",
                                   error="Rate limited, shutdown requested",
                                   session_set_at=MissionState._now_iso())
            self.state.append_audit_log({
                "event": "task_rate_limited",
                "task_id": task_id,
                "session_id": result.session_id,
                "action": "global_shutdown",
                "cooldown_hours": self._cooldown_hours(),
            })
            try:
                self._trigger_rate_limit_stop(
                    "execute", task_id, "worker",
                    rate_limit_message=getattr(result, "rate_limit_message", None),
                )
            except OSError as e:
                # Fix 1.13: 磁盘满时无法写冷却标记 — 任务已标记 RATE_LIMITED，
                # 不全局 shutdown（_rate_limit_triggered 未 set），继续其他任务
                self._log("rate limit stop 文件写入失败 (disk full?): {}".format(e))
            return

        # 死循环检测：worker 因反复调用相同工具被 agent_runner 主动 kill。
        # 升档策略：第一次命中 → 升 sonnet→opus 并清 session 重试一次（opus 比 sonnet
        # 更不容易掉进 Agent-轮询坑）；第二次仍命中（含 opus 自己也死循环） → 直接 FAILED。
        # 升档时清空所有反馈/历史尝试索引/incomplete hint，让 opus 拿到"原生任务信息"
        # （context.md + iron-rules + criteria）从零思考，避免被 sonnet 残留的错误方向带歪。
        if result.status == "LOOP_DETECTED":
            task = self.state.get_task(task_id) or {}
            already_upgraded = task.get("model_tier_override") == "advanced"
            attempt = task.get("attempt", 1)

            self._log("任务 {} 检测到死循环：{}（已升档={}）".format(
                task_id, result.error, already_upgraded))
            self.state.append_audit_log({
                "event": "task_loop_detected",
                "task_id": task_id,
                "session_id": result.session_id,
                "error": result.error,
                "already_upgraded": already_upgraded,
                "attempt": attempt,
            })

            # 一律先经过 LOOP_DETECTED 中间态，便于 attempts_index 留痕。
            self.state.update_task(task_id, status="LOOP_DETECTED",
                                   error=result.error or "loop detected")

            if already_upgraded:
                # opus 也死循环 → 真的没救了，FAILED
                self.state.update_task(
                    task_id, status="FAILED",
                    error=(result.error or "loop detected") + "（opus 升档后仍死循环）")
                return

            # 第一次：升档到 opus，清 session，重试
            new_attempt = attempt + 1
            upgrade_base = max(0, new_attempt - 1)
            # 清空所有反馈/历史尝试痕迹，让 opus 用原生任务信息从零开始。
            # karpathy-guidelines.md（含 Task/Agent 同步语义、loop 自检规则）由 _load_task_prompt
            # 持久化注入到 worker prompt，opus 仍然可见，不需要单独 feedback 文件。
            self._clear_feedback_files(task_id)
            self.state.update_task(
                task_id,
                status="PENDING",
                session_id=None,                  # 清 session，opus 全新开始
                attempt=new_attempt,
                model_tier_override="advanced",   # sonnet → opus
                upgrade_attempt_base=upgrade_base,
                stagnant_redo_count=0,
                error=None,
            )
            self.state.append_audit_log({
                "event": "tier_upgrade_on_loop",
                "task_id": task_id,
                "next_attempt": new_attempt,
                "upgrade_attempt_base": upgrade_base,
                "new_tier": "advanced",
            })
            self._log("任务 {} 死循环后升档 sonnet→opus，attempt #{} 待重跑".format(
                task_id, new_attempt))
            return

        if result.status == "TIMEOUT":
            task = self.state.get_task(task_id)
            attempt = task.get("attempt", 1) if task else 1
            retry_count = task.get("retry_count", 0) if task else 0

            self._log("任务 {} 超时 (session: {}, timeout_type: {}, retry #{})".format(
                task_id, result.session_id, result.timeout_type, retry_count))
            self.state.update_task(task_id, status="TIMEOUT",
                                   error="超时({}): {}".format(
                                       result.timeout_type or "unknown",
                                       self.config.get("timeout_minutes", 60)))
            self.state.append_audit_log({
                "event": "task_timeout",
                "task_id": task_id,
                "session_id": result.session_id,
                "attempt": attempt,
                "retry_count": retry_count,
                "timeout_type": result.timeout_type,
            })

            # 重试上限检查
            max_retry = self.config.get("max_retry_count", 0)
            if max_retry > 0 and retry_count >= max_retry:
                self._log("任务 {} 超时重试已达上限 ({})，标记为 FAILED".format(
                    task_id, max_retry))
                self.state.update_task(task_id, status="FAILED",
                                       error="超时重试 {} 次后放弃".format(retry_count))
                self.state.append_audit_log({
                    "event": "task_retry_exhausted",
                    "task_id": task_id,
                    "retry_count": retry_count,
                    "max_retry_count": max_retry,
                })
                return

            # 重试(retry): 无限 resume，直到人为中断
            new_retry = retry_count + 1
            new_attempt = attempt + 1

            # Tier 5 升档：优先于其它 escalation 分支。升档后清 session + 硬重置 context，直接返回。
            auditor = Auditor(self.mission_dir, self.state, self.config, adapter=self.audit_adapter)
            if auditor.maybe_upgrade_tier(task_id, new_attempt):
                self._log("任务 {} 超时重试触发 Tier 5 升档 (attempt #{})".format(
                    task_id, new_attempt))
                self.state.update_task(task_id, status="PENDING",
                                       session_id=None,
                                       attempt=new_attempt,
                                       retry_count=new_retry)
                return

            # 分级升级：timeout 路径也走统一升级逻辑。升档后使用 effective_attempt，
            # 让 advanced tier 从头跑 warn→reset→… 而不是直接落进 nuclear。
            refreshed_task = self.state.get_task(task_id) or task
            effective_attempt = effective_attempt_for_escalation(refreshed_task, new_attempt)
            escalation = get_escalation_level(effective_attempt, self.config)
            if escalation in ("reset", "deep_reset", "nuclear"):
                # 硬重置：重写 context.md + 清 session
                self._log("任务 {} 超时重试触发升级 [{}] (attempt #{}, effective #{})".format(
                    task_id, escalation, new_attempt, effective_attempt))
                auditor._apply_hard_escalation(task_id, escalation, new_attempt)
                self.state.update_task(task_id, status="PENDING",
                                       session_id=None,
                                       attempt=new_attempt,
                                       retry_count=new_retry)
                return
            elif escalation == "warn":
                self._log("任务 {} 超时重试触发升级 [warn] (attempt #{}, effective #{})".format(
                    task_id, new_attempt, effective_attempt))
                auditor._append_escalation_to_context(task_id, new_attempt)

            if result.timeout_type == "startup":
                # startup 超时：CLI 根本没启动成功，清除 session 重新开始
                self._log("任务 {} startup 超时，清除 session 重试 (retry #{})".format(
                    task_id, new_retry))
                self.state.clear_session(task_id)
            else:
                # idle/total 超时：保留 session，走 resume
                self._log("任务 {} 超时，保留 session 无限重试 (retry #{})".format(
                    task_id, new_retry))

            self.state.update_task(task_id, status="PENDING",
                                   attempt=new_attempt,
                                   retry_count=new_retry)
            return

        if result.status == "FAILED":
            self._log("任务 {} 失败: {}".format(task_id, result.error))
            self.state.update_task(task_id, status="FAILED",
                                   error=result.error)
            self.state.append_audit_log({
                "event": "task_failed",
                "task_id": task_id,
                "error": result.error,
            })
            return

        # 任务完成 → 触发审计（在独立线程池中，不占 worker 槽位）
        self._log("任务 {} 完成，提交审计".format(task_id))
        self.state.update_task(task_id, status="COMPLETED",
                               completed_at=MissionState._now_iso())
        self.state.append_audit_log({
            "event": "task_completed",
            "task_id": task_id,
            "duration_sec": result.duration_seconds,
        })

        if audit_executor and audit_futures is not None:
            af = audit_executor.submit(self._audit_task, task_id)
            audit_futures.append(af)
        else:
            # 兜底：无独立线程池时同步审计
            self._audit_task(task_id)

    def _quarantine_audit_artifacts(self, task_id: str, reason: str) -> None:
        """audit 终态失败（死循环 / cap 耗尽）后隔离审计产物，避免被 kill 的 agent
        滞后 flush 出"幽灵 verdict 文件"误导 summary 阶段。

        策略：
          1. 立即把 audit_verdict.json / audit.md 改名为 .aborted_<reason>_<ts>
          2. 起一个后台 daemon 线程，2 秒内若有新文件再写出（被 kill 进程 IO buffer 滞后 flush），
             同样改名为 .aborted_<reason>_late_<ts>
        """
        task_dir = os.path.join(self.mission_dir, "tasks", task_id)
        ts = int(time.time())
        names = ("audit_verdict.json", "audit.md")

        def _quarantine_once(suffix_tag: str) -> int:
            moved = 0
            for name in names:
                src = os.path.join(task_dir, name)
                if os.path.isfile(src):
                    dst = "{}.aborted_{}_{}".format(src, suffix_tag, ts)
                    try:
                        os.rename(src, dst)
                        moved += 1
                    except OSError:
                        # rename 偶尔被滞后写入占用，再试一次直接删
                        try:
                            os.remove(src)
                            moved += 1
                        except OSError:
                            pass
            return moved

        moved_now = _quarantine_once(reason)
        if moved_now:
            self._log("已隔离任务 {} 的审计产物 ({} 个文件，原因 {})".format(
                task_id, moved_now, reason))

        def _delayed_quarantine():
            time.sleep(2.0)
            late = _quarantine_once(reason + "_late")
            if late:
                self._log("任务 {} 后续又有 {} 个滞后写入的审计产物已隔离".format(
                    task_id, late))

        threading.Thread(
            target=_delayed_quarantine, daemon=True,
            name="quarantine-{}".format(task_id),
        ).start()

    def _audit_task(self, task_id: str) -> None:
        """触发审计。审计失败走重做(redo)流程。
        P0#3: 循环条件统一使用 task 上的持久化 audit_retry_count，
        避免局部变量与持久化状态不同步。
        A2: 审计前 Python 预校验 worker 产出。
        B2: 审计后 Python 检查审计 agent 是否真的产出了结果文件。"""

        # A2: 审计前预校验 worker 产出
        precheck = validate_worker_output(self.mission_dir, task_id, self.work_dir)
        if not precheck.passed:
            from output_validator import format_precheck_feedback
            feedback = format_precheck_feedback(precheck)
            self._log("任务 {} 产出预校验失败，跳过审计: {}".format(task_id, "; ".join(precheck.errors)))
            # 构造一个虚拟 AuditResult 走正常 redo 流程
            # M5: 先推进到 AUDITING，使 handle_audit_failure 的 AUDITING→PENDING 转移合法
            self.state.update_task(task_id, status="AUDITING")
            auditor = Auditor(self.mission_dir, self.state, self.config, adapter=self.audit_adapter)
            fake_result = AuditResult(
                task_id=task_id, passed=False, verdict="FAIL",
                feedback="[Python 预校验] " + feedback,
                issues=precheck.errors,
            )
            current_task = self.state.get_task(task_id) or {}
            if self._shutdown_event.is_set():
                return
            if self._maybe_run_redo_guard(
                    task_id,
                    int(current_task.get("redo_count", 0) or 0) + 1,
                    fake_result):
                return
            auditor.handle_audit_failure(task_id, fake_result)
            self.state.append_audit_log({
                "event": "precheck_fail",
                "task_id": task_id,
                "errors": precheck.errors,
            })
            return
        if precheck.warnings:
            for w in precheck.warnings:
                self._log("产出预校验警告 ({}): {}".format(task_id, w))

        while True:
            # 每次循环从 task 状态读取最新的 audit_retry_count
            task = self.state.get_task(task_id)
            audit_retry_count = task.get("audit_retry_count", 0) if task else 0

            # 检查停止信号。rate limit 触发的 shutdown 要标记 RATE_LIMITED，
            # 让 resume 能正确识别并重入；其他 shutdown（人工停止、全局停止文件）
            # 回落为 COMPLETED 等待下轮审计。注意：进入本函数时任务可能已经是
            # COMPLETED（首轮审计未 set AUDITING 就被打断），此时重复写同一
            # 状态会触发 state_manager 的转换校验报错，所以先读当前状态再决定。
            if self._shutdown_event.is_set():
                current = task.get("status") if task else None
                if self._rate_limit_triggered:
                    self._log("审计 {} 因 rate limit shutdown 中断".format(task_id))
                    if current != "RATE_LIMITED":
                        self.state.update_task(task_id, status="RATE_LIMITED",
                                               error="Shutdown by rate limit")
                elif self._redo_guard_triggered or self._read_redo_guard_stop():
                    self._log("审计 {} 因 redo guard shutdown 中断".format(task_id))
                    if current == "AUDITING":
                        self.state.update_task(task_id, status="PENDING",
                                               audit_retry_count=0,
                                               error="Shutdown by redo guard")
                    elif current == "PENDING":
                        self.state.update_task(task_id, audit_retry_count=0,
                                               error="Shutdown by redo guard")
                else:
                    self._log("审计 {} 被 shutdown 信号中断".format(task_id))
                    if current != "COMPLETED":
                        self.state.update_task(task_id, status="COMPLETED",
                                               audit_retry_count=0)
                    else:
                        # P-ORCH-1.1: 已是 COMPLETED 时仍需重置 audit_retry_count
                        self.state.update_task(task_id, audit_retry_count=0)
                return
            stop_target = self._check_stop_files()
            if stop_target == "global":
                self._log("审计 {} 被全局停止文件中断".format(task_id))
                self._shutdown_event.set()
                current = task.get("status") if task else None
                if self._rate_limit_triggered:
                    if current != "RATE_LIMITED":
                        self.state.update_task(task_id, status="RATE_LIMITED",
                                               error="Shutdown by rate limit")
                elif self._redo_guard_triggered or self._read_redo_guard_stop():
                    if current == "AUDITING":
                        self.state.update_task(task_id, status="PENDING",
                                               audit_retry_count=0,
                                               error="Shutdown by redo guard")
                    elif current == "PENDING":
                        self.state.update_task(task_id, audit_retry_count=0,
                                               error="Shutdown by redo guard")
                elif current != "COMPLETED":
                    self.state.update_task(task_id, status="COMPLETED",
                                           audit_retry_count=0)
                else:
                    # P-ORCH-1.1: 已是 COMPLETED 时仍需重置 audit_retry_count
                    self.state.update_task(task_id, audit_retry_count=0)
                return
            elif stop_target == task_id:
                self._log("审计 {} 被单任务停止文件中断".format(task_id))
                current = task.get("status") if task else None
                if current != "COMPLETED":
                    self.state.update_task(task_id, status="COMPLETED",
                                           audit_retry_count=0)
                else:
                    # P-ORCH-1.1: 已是 COMPLETED 时仍需重置 audit_retry_count
                    self.state.update_task(task_id, audit_retry_count=0)
                return

            # 全局 agent 启动次数保底检查
            if self._check_global_agent_limit("audit", task_id=task_id):
                self.state.update_task(task_id, status="FAILED",
                                       error="全局 agent 启动次数超限")
                return

            self.state.update_task(task_id, status="AUDITING")
            # P-ORCH-1.2: 写 AUDITING 后二次检查 shutdown，填补 shutdown 检查与写入之间的窗口
            if self._shutdown_event.is_set():
                current = self.state.get_task(task_id)
                cur_status = current.get("status") if current else None
                if self._rate_limit_triggered:
                    if cur_status != "RATE_LIMITED":
                        self.state.update_task(task_id, status="RATE_LIMITED",
                                               error="Shutdown by rate limit (post-AUDITING write)")
                elif self._redo_guard_triggered or self._read_redo_guard_stop():
                    if cur_status == "AUDITING":
                        self.state.update_task(task_id, status="PENDING",
                                               audit_retry_count=0,
                                               error="Shutdown by redo guard")
                else:
                    if cur_status == "AUDITING":
                        self.state.update_task(task_id, status="COMPLETED",
                                               audit_retry_count=0)
                return
            auditor = Auditor(self.mission_dir, self.state, self.config, adapter=self.audit_adapter)

            # 注册审计 runner 到 _active_runners（用于全局 kill）
            audit_runner_key = "{}-audit".format(task_id)
            audit_result = auditor.audit_task(task_id, windowed=self._is_windowed(),
                                               active_runners=self._active_runners,
                                               runner_key=audit_runner_key)

            if self._is_lossless_retryable_result(
                    self.audit_adapter, audit_result.feedback):
                retry_msg = self._extract_lossless_retryable_message(
                    self.audit_adapter, audit_result.feedback)
                self._log("审计 agent {} 命中瞬时容量中断，直接无损重试{}".format(
                    task_id,
                    ": {}".format(retry_msg) if retry_msg else "",
                ))
                backoff_seconds = self._lossless_retry_backoff_seconds()
                self._reserve_lossless_retry_credit("audit", task_id=task_id)
                self.state.update_task(task_id, status="COMPLETED", error=None)
                self.state.append_audit_log({
                    "event": "audit_lossless_retry",
                    "task_id": task_id,
                    "backoff_seconds": backoff_seconds,
                    "message": retry_msg,
                })
                if backoff_seconds > 0:
                    time.sleep(backoff_seconds)
                continue

            # B2: 审计产出监控 — 检查审计 agent 是否真的产出了结果文件
            # 仅在审计结果非 ERROR 且有有效 verdict 时检查（避免与 ERROR retry 逻辑冲突）
            verdict_json_path = os.path.join(
                self.mission_dir, "tasks", task_id, "audit_verdict.json")
            audit_md_path = os.path.join(
                self.mission_dir, "tasks", task_id, "audit.md")
            if (audit_result.verdict not in ("ERROR", "")
                    and not audit_result.is_rate_limited
                    and not os.path.isfile(verdict_json_path)
                    and not os.path.isfile(audit_md_path)
                    and not audit_result.feedback):  # feedback 非空说明从 stdout 解析到了内容
                # 审计 agent 正常完成但没有写入任何结果文件 → 无限重试
                self._log(
                    "审计 agent {} 未产出 audit_verdict.json 和 audit.md，"
                    "重新审计并注入提示 (retry #{})".format(
                        task_id, audit_retry_count + 1))
                hint_path = os.path.join(
                    self.mission_dir, "tasks", task_id, "audit_output_hint.md")
                try:
                    with open(hint_path, "w", encoding="utf-8") as f:
                        f.write(
                            "# 重要提醒\n\n"
                            "你上次审计时没有输出可解析的 audit verdict JSON 和 audit.md 文本。\n"
                            "这次审计你必须：\n"
                            "1. 最终回复先输出合法 audit_verdict.json 形状的 JSON\n"
                            "2. 随后输出 audit.md 风格文本\n"
                            "3. 最终文本回复第一行必须是 VERDICT: PASS/FAIL/INCOMPLETE\n")
                except IOError:
                    pass
                max_audit_errors = self.config.get("max_audit_error_retries", 5)
                max_audit_errors_advanced = self.config.get(
                    "max_audit_error_retries_advanced", 50)
                audit_upgraded = bool(task.get("audit_tier_upgraded")) if task else False
                effective_cap = (max_audit_errors_advanced if audit_upgraded
                                 else max_audit_errors)
                if effective_cap > 0 and audit_retry_count >= effective_cap:
                    tier_label = "opus" if audit_upgraded else "sonnet"
                    self._log("审计 agent ({}) {} 连续 {} 次未产出结果文件，放弃".format(
                        tier_label, task_id, audit_retry_count))
                    # Fix 1.3: 任务当前在 AUDITING 状态，必须先经 AUDIT_FAIL 再到 FAILED
                    self.state.update_task(task_id, status="AUDIT_FAIL")
                    self.state.update_task(task_id, status="FAILED",
                                           error="审计 agent ({}) 连续 {} 次未产出结果文件".format(
                                               tier_label, audit_retry_count))
                    self.state.append_audit_log({
                        "event": "audit_no_output_exhausted",
                        "task_id": task_id,
                        "audit_retry": audit_retry_count,
                        "tier": tier_label,
                    })
                    # 隔离任何滞后写出的产物，防止 summary 阶段读到幽灵 verdict
                    self._quarantine_audit_artifacts(task_id, "no_output_cap")
                    return
                # R2 5.2：shutdown 检查放到 update_task 之前，避免瞬态 COMPLETED→RATE_LIMITED
                # 中间窗口被 monitor 误读为"任务已完成"。FAIL 路径已经如此，B2 这里对齐。
                if self._shutdown_event.is_set():
                    if self._rate_limit_triggered:
                        # AUDITING → RATE_LIMITED 直转（合法转移），不经 COMPLETED
                        self.state.update_task(task_id, status="RATE_LIMITED",
                                               error="Shutdown by rate limit")
                    elif self._redo_guard_triggered or self._read_redo_guard_stop():
                        self.state.update_task(task_id, status="PENDING",
                                               error="Shutdown by redo guard")
                    return
                self.state.update_task(task_id, status="COMPLETED",
                            audit_retry_count=audit_retry_count + 1)
                self.state.append_audit_log({
                    "event": "audit_no_output_retry",
                    "task_id": task_id,
                    "audit_retry": audit_retry_count + 1,
                })
                continue

            # 审计 agent rate limit → 全局中断并进入冷却
            if audit_result.is_rate_limited:
                self._log("审计 agent {} 触发 rate limit，中断所有任务并进入全局冷却".format(task_id))
                self.state.update_task(task_id, status="RATE_LIMITED",
                                       error="Audit agent rate limited")
                self.state.append_audit_log({
                    "event": "audit_rate_limited",
                    "task_id": task_id,
                    "action": "global_shutdown",
                    "cooldown_hours": self._cooldown_hours(),
                })
                try:
                    self._trigger_rate_limit_stop(
                        "execute", task_id, "audit",
                        rate_limit_message=getattr(audit_result, "rate_limit_message", None),
                        parse_adapter=self.audit_adapter,
                    )
                except OSError as e:
                    self._log("rate limit stop 文件写入失败 (disk full?): {}".format(e))
                return

            if audit_result.passed:
                # 2.6: shutdown 检查后写 RATE_LIMITED 再 return，
                # 避免任务留在 AUDITING 状态（任务已在 AUDITING，需合法转换）。
                if self._shutdown_event.is_set():
                    self._log("审计 {} 通过但 shutdown 已触发，标记 RATE_LIMITED".format(task_id))
                    if self._rate_limit_triggered:
                        self.state.update_task(task_id, status="RATE_LIMITED",
                                               error="Shutdown by rate limit")
                    elif self._redo_guard_triggered or self._read_redo_guard_stop():
                        self.state.update_task(task_id, status="PENDING",
                                               error="Shutdown by redo guard")
                    else:
                        # 非 rate-limit shutdown：回到 COMPLETED 等待下轮
                        self.state.update_task(task_id, status="COMPLETED")
                    return
                self._log("任务 {} 审计通过 (score: {})".format(
                    task_id, audit_result.score))
                # 2.4: 写入 last_audit_at，供 resume 判断是否已审计（替代 audit.md 文件存在性检查）
                self.state.update_task(task_id, status="AUDIT_PASS",
                                       last_audit_at=MissionState._now_iso())
                self.state.append_audit_log({
                    "event": "audit_pass",
                    "task_id": task_id,
                    "score": audit_result.score,
                })
                return

            if audit_result.verdict == "ERROR":
                # 死循环触发的 audit ERROR：立即 FAILED，不允许重试（即使已升档 opus）。
                # 因为 loop 意味着 audit agent 已被 agent_runner kill，再启同一 prompt 大概率仍 loop。
                if getattr(audit_result, "is_loop", False):
                    self._log("审计 agent 死循环命中，任务 {} 立即 FAILED（不重试）".format(task_id))
                    self.state.update_task(task_id, status="AUDIT_FAIL")
                    # v5: LOOP 时清 audit_session_id（防止 resume 路径复活后又用同一 loop session）
                    self.state.update_task(
                        task_id, audit_session_id=None, next_audit_run_fork=False)
                    self.state.update_task(task_id, status="FAILED",
                                           error="审计 agent 死循环: {}".format(audit_result.feedback[:200]))
                    self.state.append_audit_log({
                        "event": "audit_loop_detected_failed",
                        "task_id": task_id,
                        "audit_retry": audit_retry_count,
                        "error": audit_result.feedback[:200],
                    })
                    # 隔离任何已写出 / 滞后写出的 audit 产物，防止 summary 阶段读到幽灵 verdict
                    self._quarantine_audit_artifacts(task_id, "loop")
                    return

                max_audit_errors = self.config.get("max_audit_error_retries", 5)
                # 升档 opus 后的 ERROR 重试上限。0 表示无限（旧行为）。
                # opus 撞 quota 503 时旧逻辑会刷 API 数千次，给个保底 cap。
                max_audit_errors_advanced = self.config.get(
                    "max_audit_error_retries_advanced", 50)
                audit_upgraded = bool(task.get("audit_tier_upgraded")) if task else False
                # 普通 tier 走 max_audit_errors，advanced tier 走更宽松的 cap（默认 50，0=无限）
                effective_cap = (max_audit_errors_advanced if audit_upgraded
                                 else max_audit_errors)
                if effective_cap > 0 and audit_retry_count >= effective_cap:
                    tier_label = "opus" if audit_upgraded else "sonnet"
                    self._log("审计 agent ({}) 连续失败 {} 次，放弃任务 {}".format(
                        tier_label, audit_retry_count, task_id))
                    # Fix 1.3: 任务当前在 AUDITING 状态，必须先经 AUDIT_FAIL 再到 FAILED
                    self.state.update_task(task_id, status="AUDIT_FAIL")
                    self.state.update_task(task_id, status="FAILED",
                                           error="审计 agent ({}) 连续失败 {} 次".format(
                                               tier_label, audit_retry_count))
                    self.state.append_audit_log({
                        "event": "audit_error_exhausted",
                        "task_id": task_id,
                        "audit_retry": audit_retry_count,
                        "tier": tier_label,
                        "error": audit_result.feedback[:200],
                    })
                    # 隔离任何滞后写出的产物，防止 summary 阶段读到幽灵 verdict
                    self._quarantine_audit_artifacts(task_id, "error_cap")
                    return
                if audit_upgraded:
                    cap_label = "no cap" if effective_cap == 0 else str(effective_cap)
                    self._log("审计 agent 执行失败但已升档 opus，重试 (retry #{}/{})".format(
                        audit_retry_count + 1, cap_label))
                else:
                    self._log("审计 agent 执行失败，重新审计 (retry #{}/{})".format(
                        audit_retry_count + 1, max_audit_errors))

                # v5: audit ERROR 第 N 次时给下次启动加 --fork-session（与 worker 段对称）
                # 仅 sonnet 阶段触发；升档到 opus 后清 audit_session_id 重新起步
                next_retry = audit_retry_count + 1
                fork_at = self.config.get("audit_fork_at_retry", 0)
                update_extra = {"audit_retry_count": next_retry}
                if (not audit_upgraded
                        and fork_at and fork_at > 0
                        and next_retry == fork_at
                        and (task or {}).get("audit_session_id")):
                    update_extra["next_audit_run_fork"] = True
                    self.state.append_audit_log({
                        "event": "audit_fork_session_scheduled",
                        "task_id": task_id,
                        "audit_retry": next_retry,
                        "current_audit_session": (task or {}).get("audit_session_id"),
                    })

                self.state.update_task(task_id, status="COMPLETED", **update_extra)
                self.state.append_audit_log({
                    "event": "audit_error_retry",
                    "task_id": task_id,
                    "audit_retry": next_retry,
                    "error": audit_result.feedback[:200],
                })
                continue
            elif audit_result.verdict == "INCOMPLETE":
                # 工作未完成但方向正确 → 保留 session 直接 resume，不追加反馈
                task = self.state.get_task(task_id)
                redo_count = task.get("redo_count", 0) if task else 0
                max_redo = _resolve_max_redo(task, self.config)

                if max_redo > 0 and redo_count >= max_redo:
                    # Fix 6.1: 达 redo 上限时先检查 shutdown,避免 rate-limit 期间
                    # 把本应 RATE_LIMITED 的任务错误终态成 FAILED(无法 resume)。
                    # 与下方 FAIL 路径的 shutdown 守卫对齐。
                    if self._shutdown_event.is_set():
                        self._log(
                            "任务 {} INCOMPLETE 达 redo 上限,但 shutdown 已触发,延迟到 resume".format(
                                task_id))
                        return
                    self._log("任务 {} 工作未完成，已达最大重做次数 ({})".format(
                        task_id, max_redo))
                    self.state.update_task(task_id, status="FAILED",
                                           error="工作未完成，重做 {} 次后放弃".format(redo_count))
                else:
                    self._log("任务 {} 工作未完成 (redo #{})，保留 session resume 继续".format(
                        task_id, redo_count + 1))
                    if self._shutdown_event.is_set():
                        return
                    if self._maybe_run_redo_guard(task_id, redo_count + 1, audit_result):
                        return
                    auditor.handle_audit_incomplete(task_id, audit_result)

                self.state.append_audit_log({
                    "event": "audit_incomplete",
                    "task_id": task_id,
                    "redo_count": redo_count,
                    "feedback": audit_result.feedback[:500],
                })
                return

            else:
                # 审计结果 FAIL → 走重做(redo)流程
                task = self.state.get_task(task_id)
                redo_count = task.get("redo_count", 0)
                max_redo = _resolve_max_redo(task, self.config)

                if max_redo > 0 and redo_count >= max_redo:
                    self._log("任务 {} 审计失败，已达最大重做次数 ({})".format(
                        task_id, max_redo))
                    if self._shutdown_event.is_set():
                        return
                    self.state.update_task(task_id, status="FAILED",
                                           error="审计重做 {} 次后放弃".format(redo_count))
                else:
                    self._log("任务 {} 审计失败 (redo #{})，将重做".format(
                        task_id, redo_count + 1))
                    if self._shutdown_event.is_set():
                        return
                    if self._maybe_run_redo_guard(task_id, redo_count + 1, audit_result):
                        return
                    auditor.handle_audit_failure(task_id, audit_result)

                self.state.append_audit_log({
                    "event": "audit_fail",
                    "task_id": task_id,
                    "redo_count": redo_count,
                    "feedback": audit_result.feedback[:500],
                })
                return

    # ------------------------------------------------------------------
    # Phase 5: 手动审计
    # ------------------------------------------------------------------

    def _phase_audit(self, task_id: Optional[str] = None) -> None:
        """手动触发审计。"""
        state = self.state.load()
        tasks = state.get("tasks", [])

        audited = 0
        for task in tasks:
            if task_id and task["id"] != task_id:
                continue
            if task["status"] == "COMPLETED":
                self._audit_task(task["id"])
                audited += 1

        self._output({"phase": "audit", "audited_count": audited})

    # ------------------------------------------------------------------
    # Phase 6: 归纳总结
    # ------------------------------------------------------------------

    def _phase_summarize(self, task_id: Optional[str] = None) -> None:
        """启动归纳总结 agent。A3: 使用预聚合数据减少 agent 文件读取量。"""
        # A3: 预聚合数据
        try:
            agg_path = write_aggregated_data(self.mission_dir)
            aggregated = aggregate_mission_data(self.mission_dir)
            agg_text = format_summary_prompt_data(aggregated)
            self._log("已生成预聚合数据: {}".format(agg_path))
        except Exception as e:
            self._log("预聚合数据生成失败 ({}), 降级为原始模式".format(str(e)))
            agg_text = ""

        # 收集所有结果
        state = self.state.load()
        tasks = state.get("tasks", [])

        result_paths = []
        audit_paths = []
        audit_verdict_paths = []
        audit_fail_paths = []
        for task in tasks:
            tid = task["id"]
            rp = "tasks/{}/result.md".format(tid)
            ap = "tasks/{}/audit.md".format(tid)
            vp = "tasks/{}/audit_verdict.json".format(tid)
            if os.path.isfile(os.path.join(self.mission_dir, rp)):
                result_paths.append(rp)
            if (task.get("status", "") == "AUDIT_PASS"
                    and os.path.isfile(os.path.join(self.mission_dir, vp))):
                audit_verdict_paths.append(vp)
            if os.path.isfile(os.path.join(self.mission_dir, ap)):
                status = task.get("status", "")
                if status not in ("AUDIT_PASS",):
                    audit_fail_paths.append(ap)

        # 构建 summary prompt
        requirement_path = os.path.join(self.mission_dir, "requirements", "requirement.md")
        criteria_path = os.path.join(self.mission_dir, "acceptance", "criteria.md")

        summary_parts = [
            "你是一个归纳总结 agent。汇总整个长任务的执行成果。",
            "",
            "## 需要阅读的文件",
            "",
            "请依次使用 Read 工具阅读以下文件:",
            "",
            "1. 需求文档: {}".format(requirement_path),
            "2. 验收标准: {}".format(criteria_path),
            "",
        ]

        # A3: 注入预聚合统计数据（减少 agent 需要读取的文件数量）
        if agg_text:
            summary_parts.extend([
                "## 预聚合统计数据（Python 自动生成，可信赖）",
                "",
                agg_text,
                "",
            ])

        summary_parts.append("## 任务状态")
        summary_parts.append("")

        summary_data = self.state.get_summary()
        summary_parts.append(json.dumps(summary_data, ensure_ascii=False, indent=2))
        summary_parts.append("")

        # 让 agent 自己读文件（只读摘要段，不读完整步骤）
        summary_parts.append("## 各任务执行结果")
        summary_parts.append("")
        summary_parts.append("每个 result.md 只需阅读前 50 行（执行摘要段），不需要阅读完整的执行步骤细节。")
        summary_parts.append("")
        for rp in result_paths:
            full = os.path.join(self.mission_dir, rp)
            summary_parts.append("请阅读（前 50 行）: {}".format(full))
        summary_parts.append("")

        summary_parts.append("## 各任务审计结果")
        summary_parts.append("")
        if audit_verdict_paths:
            summary_parts.append("PASS 任务只需阅读精简的 verdict JSON:")
            summary_parts.append("")
            for vp in audit_verdict_paths:
                full = os.path.join(self.mission_dir, vp)
                summary_parts.append("请阅读: {}".format(full))
            summary_parts.append("")
        if audit_fail_paths:
            summary_parts.append("非 PASS 任务需阅读完整审计报告:")
            summary_parts.append("")
            for ap in audit_fail_paths:
                full = os.path.join(self.mission_dir, ap)
                summary_parts.append("请阅读: {}".format(full))
            summary_parts.append("")

        summary_path = os.path.join(self.mission_dir, "summary", "summary.md")
        summary_parts.extend([
            "## 输出要求",
            "",
            "将总结写入: {}".format(summary_path),
            "",
            "总结必须包含: 任务完成情况、主要成果、遗留问题、经验教训。",
            "",
            "重要：不要使用 AskUserQuestion。",
        ])

        prompt = "\n".join(summary_parts)

        summarize_model, summarize_effort, summarize_tier = self._resolve_tier("summarize")

        def _make_summary_runner(session_id: Optional[str] = None,
                                 name: str = "simple-harness-summary") -> AgentRunner:
            return AgentRunner(
                task_id="summary",
                prompt=prompt,
                work_dir=self.work_dir,
                allowed_tools=self.config.get("summary_tools", ["Read", "Glob", "Grep", "Write", "Bash"]),
                model=summarize_model,
                effort=summarize_effort,
                max_turns=20,
                timeout_minutes=15,
                session_id=session_id,
                name=name,
                permission_mode="bypassPermissions",
                windowed=self._is_windowed(),
                cli_path=self.config.get("cli_path"),
                adapter=self.adapter,
                role="summarize",
                tier=summarize_tier,
                loop_detection_threshold=self.config.get("loop_detection_threshold", 10),
            )

        self._log("启动归纳总结 agent")
        result = None
        summary_retry_count = 0
        summary_retry_limit = self._summary_lossless_retry_max_count()
        summary_retry_backoff_seconds = self._lossless_retry_backoff_seconds()
        summary_session_id = None
        summary_lossless_retry_exhausted = False
        while True:
            runner = _make_summary_runner(
                session_id=summary_session_id,
                name=("simple-harness-summary"
                      if summary_retry_count == 0
                      else "simple-harness-summary-retry"),
            )
            self._active_runners["summary"] = runner
            result = runner.run()
            self._active_runners.pop("summary", None)
            if not self._is_lossless_retryable_result(
                    self.adapter, result.error, result.stderr_output):
                break
            retry_msg = self._extract_lossless_retryable_message(
                self.adapter, result.error, result.stderr_output)
            summary_session_id = result.session_id or summary_session_id
            next_retry_index = summary_retry_count + 1
            if next_retry_index > summary_retry_limit:
                summary_lossless_retry_exhausted = True
                self._log(
                    "归纳总结 agent 已耗尽瞬时容量无损重试上限 ({})，转入失败兜底{}".format(
                        summary_retry_limit,
                        ": {}".format(retry_msg) if retry_msg else "",
                    ))
                self.state.append_audit_log({
                    "event": "summary_lossless_retry_exhausted",
                    "retry_count": summary_retry_count,
                    "max_retry_count": summary_retry_limit,
                    "message": retry_msg,
                })
                break

            summary_retry_count = next_retry_index
            self._log(
                "归纳总结 agent 命中瞬时容量中断，{}s 后无损重试 (#{}/{}){}".format(
                    "{:g}".format(summary_retry_backoff_seconds),
                    summary_retry_count,
                    summary_retry_limit,
                    ": {}".format(retry_msg) if retry_msg else "",
                ))
            self.state.append_audit_log({
                "event": "summary_lossless_retry",
                "retry_index": summary_retry_count,
                "max_retry_count": summary_retry_limit,
                "backoff_seconds": summary_retry_backoff_seconds,
                "message": retry_msg,
            })
            if summary_retry_backoff_seconds > 0:
                time.sleep(summary_retry_backoff_seconds)

        assert result is not None

        # Rate limit 检查：不重试，直接中断并进入全局冷却
        if result.is_rate_limited:
            self._log("归纳总结 agent 触发 rate limit，中断并进入全局冷却")
            try:
                self._trigger_rate_limit_stop(
                    "summarize", "summary", "summary",
                    rate_limit_message=getattr(result, "rate_limit_message", None),
                )
            except OSError as e:
                self._log("rate limit stop 文件写入失败 (disk full?): {}".format(e))
            self._output({
                "phase": "summarize",
                "status": "rate_limit_shutdown",
                "message": "归纳总结 agent 触发 rate limit，已中断并写入全局冷却标记。",
                "cooldown_hours": self._cooldown_hours(),
                "stop_file": self._rate_limit_stop_path(),
            })
            return

        summary_is_fallback = False

        # 失败时重试一次（非 rate limit）
        if result.status in ("TIMEOUT", "FAILED") and not summary_lossless_retry_exhausted:
            self._log("归纳总结 agent 失败 ({}), 重试一次".format(result.status))
            # Fix 5: 超时保留 session 走 resume，FAILED 全新开始
            retry_session_id = result.session_id if result.status == "TIMEOUT" else None
            runner2 = AgentRunner(
                task_id="summary-retry",
                prompt=prompt,
                work_dir=self.work_dir,
                allowed_tools=self.config.get("summary_tools", ["Read", "Glob", "Grep", "Write", "Bash"]),
                model=summarize_model,
                effort=summarize_effort,
                max_turns=20,
                timeout_minutes=15,
                session_id=retry_session_id,
                name="simple-harness-summary-retry",
                permission_mode="bypassPermissions",
                windowed=self._is_windowed(),
                cli_path=self.config.get("cli_path"),
                adapter=self.adapter,
                role="summarize",
                tier=summarize_tier,
                loop_detection_threshold=self.config.get("loop_detection_threshold", 10),
            )
            self._active_runners["summary"] = runner2
            result = runner2.run()
            self._active_runners.pop("summary", None)

            # 重试后再次检查 rate limit
            if result.is_rate_limited:
                self._log("归纳总结 agent 重试后仍触发 rate limit，中断并进入全局冷却")
                try:
                    self._trigger_rate_limit_stop(
                        "summarize", "summary-retry", "summary",
                        rate_limit_message=getattr(result, "rate_limit_message", None),
                    )
                except OSError as e:
                    self._log("rate limit stop 文件写入失败 (disk full?): {}".format(e))
                self._output({
                    "phase": "summarize",
                    "status": "rate_limit_shutdown",
                    "message": "归纳总结 agent 重试后仍触发 rate limit，已写入全局冷却标记。",
                    "cooldown_hours": self._cooldown_hours(),
                    "stop_file": self._rate_limit_stop_path(),
                })
                return

        # 如果 agent 最终失败，或没写 summary.md，用 agent 输出兜底。
        if result.status in ("TIMEOUT", "FAILED") or summary_lossless_retry_exhausted:
            summary_is_fallback = True
            os.makedirs(os.path.dirname(summary_path), exist_ok=True)
            with open(summary_path, "w", encoding="utf-8") as f:
                f.write("# 长任务归纳总结\n\n")
                f.write("> 本总结为兜底版本，归纳总结 agent 执行失败。\n\n")
                f.write(result.output_text or result.error or "（总结 agent 未产出内容）")
        elif not os.path.isfile(summary_path):
            summary_is_fallback = True
            os.makedirs(os.path.dirname(summary_path), exist_ok=True)
            with open(summary_path, "w", encoding="utf-8") as f:
                f.write("# 长任务归纳总结\n\n")
                f.write("> 本总结为兜底版本，归纳总结 agent 执行失败。\n\n")
                f.write(result.output_text or "（总结 agent 未产出内容）")

        self.state.append_audit_log({
            "event": "mission_completed",
            "summary": json.dumps(summary_data, ensure_ascii=False),
        })

        # 清理 hook 状态
        self._clear_hook_state()

        # 推进 phase 到 DONE。
        # - 正常链式路径：_phase_execute 已经把 phase 推到了 SUMMARIZING，这里直接 SUMMARIZING→DONE
        # - CLI 直接调用 `--phase summarize` 路径：phase 仍是 EXECUTING，需要先补一次 EXECUTING→SUMMARIZING
        # - 若 phase 已经是 DONE（重复调用/恢复），保持幂等不抛异常
        current_phase = self.state.get_phase()
        if current_phase == "EXECUTING":
            self.state.advance_phase('SUMMARIZING')
            current_phase = "SUMMARIZING"
        if current_phase == "SUMMARIZING":
            self.state.advance_phase('DONE')
        elif current_phase != "DONE":
            self._log(
                "警告：归纳总结完成时 phase 为 {}，不推进到 DONE（可能是异常状态）".format(
                    current_phase))

        # P-ORCH-1.5: 归档前幂等检查，防止 summary_path 已被其他进程归档
        if not os.path.isfile(summary_path):
            self._log("WARNING: summary.md 不存在，可能已被并发进程归档，跳过归档")
            self._output({"phase": "summarize", "status": "already_archived"})
            return
        archive_path = self._archive_mission()
        cleanup_result = self._auto_clean_old_archives(keep=2)

        output = {
            "phase": "summarize",
            "status": "completed",
            "summary_path": summary_path,
            "summary_quality": "fallback" if summary_is_fallback else "normal",
            "archive_path": archive_path,
        }
        if cleanup_result["removed"] > 0:
            output["archive_cleanup"] = cleanup_result

        self._output(output)

    # ------------------------------------------------------------------
    # 重入恢复
    # ------------------------------------------------------------------

    def _phase_resume(self, task_id: Optional[str] = None) -> None:
        """重入：恢复未完成的任务。"""
        state = self.state.load()
        if not state:
            self._output({"status": "no_mission"})
            return

        tmp_removed = cleanup_guard_tmp_files(self.mission_dir)
        if tmp_removed > 0:
            self._log("清理 redo guard 临时文件: {}".format(tmp_removed))

        # Rate limit 全局冷却检查
        cooldown = self._check_rate_limit_cooldown()
        if cooldown:
            self._log(cooldown["message"])
            self._output({"phase": "resume", **cooldown})
            return

        # P1: 清理残留 lock 文件
        self._cleanup_stale_lock()

        # P1: 更新 hook 状态
        self._update_hook_state()

        # P3: 残留 tempdir 清理。
        # WRITEBACK_PENDING 代表 worker 已成功、但产物可能只在 tempdir/staging 中；
        # 该状态必须由下方恢复逻辑处理，不能在这里提前删除 tempdir。
        for task in state.get("tasks", []):
            tempdir = task.get("tempdir_path")
            if (tempdir and os.path.isdir(tempdir)
                    and task["status"] not in ("RUNNING", "WRITEBACK_PENDING")):
                try:
                    shutil.rmtree(tempdir, ignore_errors=True)
                    self._log("清理残留 tempdir: {}".format(tempdir))
                except Exception:
                    pass

        # P1: worktree 模式下清理残留 worktrees
        if self.config.get("isolation_mode") == "worktree":
            self._cleanup_worktrees()

        # Fix 8: 根据当前 phase 路由到正确的处理器
        current_phase = state.get("phase", "DONE")
        if current_phase == "DONE":
            self._output({"status": "mission_already_done"})
            return
        if current_phase == "SUMMARIZING":
            self._log("恢复 SUMMARIZING 阶段")
            self._phase_summarize()
            return
        if current_phase in ("INIT", "REQUIREMENTS", "ACCEPTANCE", "PLANNING"):
            self._output({
                "status": "cannot_resume",
                "phase": current_phase,
                "message": "任务尚在 {} 阶段，需手动推进到 EXECUTING".format(current_phase),
            })
            return

        # R3 备注：P-PLAN-3.2/3.4 的"resume 绕过 _validate_prerequisites/_validate_context_sizes"
        # 在实际代码中是误判 — `_phase_resume` 末尾会调 `self._phase_execute()`（line 2001），
        # `_phase_execute` 入口已做校验。此处不再重复以保留向后兼容（残留任务全 AUDIT_PASS
        # 仅做 manifest 续做的合法路径不受文档缺失影响）。
        # 真正的 resume-only 文档校验需求由 P-CFG-3.1 通过文档同步解决。

        # Fix 1.12: 检测并续做残留 writeback-manifest（跨文件原子提交中途 crash）
        manifest_path = os.path.join(self.mission_dir, "writeback-manifest.json")
        if os.path.isfile(manifest_path):
            self._resume_writeback_manifest(manifest_path)

        tasks = state.get("tasks", [])
        resumed = 0
        needs_audit: List[str] = []  # Fix 5: 需要重新审计的任务 ID

        for task in tasks:
            tid = task["id"]

            if task["status"] == "TIMEOUT":
                sid = task.get("session_id")
                if sid:
                    self._log("恢复超时任务 {} (session: {})".format(tid, sid))
                    # 超时任务用 resume 模式
                    self.state.update_task(tid, status="PENDING")
                    # 保留 session_id 供 resume 使用
                    resumed += 1
                else:
                    self._log("重启超时任务 {} (无 session)".format(tid))
                    self.state.update_task(tid, status="PENDING")
                    resumed += 1

            elif task["status"] == "RUNNING":
                # 孤儿任务 — 检查 heartbeat 新鲜度决定是否保留 session
                hb_path = os.path.join(
                    self.mission_dir, "tasks", tid, "heartbeat.json")
                if self._is_recent_heartbeat(hb_path):
                    self._log("恢复孤儿任务 {} (heartbeat 较新，保留 session)".format(tid))
                    self.state.update_task(tid, status="PENDING")
                    resumed += 1
                else:
                    self._log("重置孤儿任务 {} (heartbeat 过期，清除 session)".format(tid))
                    self.state.update_task(tid, status="PENDING")
                    self.state.clear_session(tid)
                    resumed += 1

            elif task["status"] == "WRITEBACK_PENDING":
                # Fix 1.11: WRITEBACK_PENDING — worker 完成但 writeback/crash 中断。
                # 检查是否有残留 staging / tempdir：
                #   - 有 staging → 重新执行 writeback 阶段（不重做 worker）
                #   - 无 staging 但 work_dir 已有全部产物 → 推进到 COMPLETED
                #   - 无 staging 且 tempdir 仍有产物 → 重新执行 tempdir writeback
                #   - 都没有 → 回退 PENDING，避免把未回写产物误审计
                import glob as _glob_resume
                staging_pattern = os.path.join(
                    self.work_dir, ".simple-harness-staging-{}-*".format(tid))
                staging_dirs = [d for d in _glob_resume.glob(staging_pattern)
                                if os.path.isdir(d)]
                if staging_dirs:
                    self._log("WRITEBACK_PENDING 任务 {} 发现残留 staging，重新执行回写".format(tid))
                    # 从最新的 staging 重新执行回写
                    staging_dir = sorted(staging_dirs)[-1]
                    writeback_ok = self._resume_writeback_from_staging(tid, staging_dir)
                    if writeback_ok:
                        self.state.update_task(tid, status="COMPLETED",
                                               completed_at=MissionState._now_iso())
                        needs_audit.append(tid)
                    else:
                        self._log("WRITEBACK_PENDING 任务 {} 回写仍失败，回退为 PENDING 重做".format(tid))
                        self.state.update_task(tid, status="PENDING")
                        self.state.clear_session(tid)
                else:
                    raw_output_files = task.get("output_files")
                    if raw_output_files is None:
                        self._log(
                            "WRITEBACK_PENDING 任务 {} 缺少 output_files 字段，"
                            "无法区分无产物任务与状态文件损坏，回退为 PENDING 重做".format(tid))
                        self.state.update_task(tid, status="PENDING")
                        self.state.clear_session(tid)
                        resumed += 1
                        continue
                    if not isinstance(raw_output_files, list):
                        self._log(
                            "WRITEBACK_PENDING 任务 {} output_files 字段类型异常({})，回退为 PENDING 重做".format(
                                tid, type(raw_output_files).__name__))
                        self.state.update_task(tid, status="PENDING")
                        self.state.clear_session(tid)
                        resumed += 1
                        continue
                    output_files = [p for p in raw_output_files if p]
                    outputs_present = all(
                        os.path.exists(os.path.join(self.work_dir, rel))
                        for rel in output_files
                    ) if output_files else True
                    tempdir = task.get("tempdir_path")
                    if outputs_present:
                        self._log("WRITEBACK_PENDING 任务 {} 无残留 staging，work_dir 产物已存在，推进到 COMPLETED".format(tid))
                        self.state.update_task(tid, status="COMPLETED",
                                               completed_at=MissionState._now_iso())
                        needs_audit.append(tid)
                    elif tempdir and os.path.isdir(tempdir):
                        self._log("WRITEBACK_PENDING 任务 {} 无 staging 但 tempdir 仍存在，重新执行回写".format(tid))
                        writeback_ok, writeback_err = self._writeback_and_cleanup_tempdir(tid, tempdir)
                        if writeback_ok:
                            self.state.update_task(tid, status="COMPLETED",
                                                   completed_at=MissionState._now_iso())
                            needs_audit.append(tid)
                        else:
                            self._log("WRITEBACK_PENDING 任务 {} tempdir 回写失败: {}，回退为 PENDING 重做".format(tid, writeback_err))
                            self.state.update_task(tid, status="PENDING")
                            self.state.clear_session(tid)
                    else:
                        self._log("WRITEBACK_PENDING 任务 {} 缺少 staging/tempdir 且 work_dir 产物不完整，回退为 PENDING 重做".format(tid))
                        self.state.update_task(tid, status="PENDING")
                        self.state.clear_session(tid)
                resumed += 1

            elif task["status"] == "AUDITING":
                # Fix 5: 审计中断 — 重置为 COMPLETED 并重新审计
                # 同时清理上次审计的残留文件（audit_verdict.json / audit.md）。
                # 残留文件可能是半截写入或旧 verdict，新审计 agent Read 时会被诱导。
                self._log("重置审计中任务 {} (crashed during audit)".format(tid))
                task_dir = os.path.join(self.mission_dir, "tasks", tid)
                for stale_name in ("audit_verdict.json", "audit.md"):
                    stale_path = os.path.join(task_dir, stale_name)
                    try:
                        if os.path.isfile(stale_path):
                            os.remove(stale_path)
                            self._log("清理审计残留文件 {}/{}".format(tid, stale_name))
                    except OSError as _e:
                        self._log("清理审计残留文件失败 {}: {}".format(stale_path, _e))
                self.state.update_task(tid, status="COMPLETED")
                needs_audit.append(tid)
                resumed += 1

            elif task["status"] in ("AUDIT_FAIL", "AUDIT_ERROR"):
                # 区分 INCOMPLETE vs FAIL：
                # - INCOMPLETE 是"工作还没做完，方向是对的"，应保留 session continue
                # - FAIL 是"方案有问题"，必须清 session 全新执行（H3 设计意图）
                # 这里看 last_audit_verdict 而不是文件里 audit_verdict.json，
                # 因为崩溃路径下 audit_verdict.json 可能已被归档移走。
                last_verdict = task.get("last_audit_verdict")
                if last_verdict == "INCOMPLETE":
                    self._log("恢复 INCOMPLETE 任务 {}（保留 session continue）".format(tid))
                    self.state.update_task(tid, status="PENDING")
                    # 不清 session，让 resume 走 --resume 模式
                else:
                    self._log("重置审计失败任务 {}".format(tid))
                    self.state.update_task(tid, status="PENDING")
                    # H3: AUDIT_FAIL 任务清除 session，强制全新执行以避免 resume 丢失审计反馈
                    self.state.clear_session(tid)
                resumed += 1

            elif task["status"] == "RATE_LIMITED":
                # 2.1: 检查 session 是否过期。
                # rate limit 触发后冷却数小时，原 session 早已失效。
                # 若 session_set_at 距今超过 session_max_age_hours（默认 24h），清 session 走全新 prompt。
                sid = task.get("session_id")
                session_set_at = task.get("session_set_at")
                session_expired = False
                if sid and session_set_at:
                    try:
                        from datetime import datetime as _dt2, timezone as _tz2
                        set_time = _dt2.fromisoformat(
                            session_set_at.replace("Z", "+00:00"))
                        now_utc = _dt2.now(_tz2.utc)
                        age_hours = (now_utc - set_time).total_seconds() / 3600
                        max_age = self.config.get("session_max_age_hours", 24)
                        if age_hours > max_age:
                            session_expired = True
                            self._log(
                                "恢复 rate limited 任务 {} (session 已过期 {:.1f}h > {}h，清除 session)".format(
                                    tid, age_hours, max_age))
                    except (ValueError, TypeError) as _e:
                        # 解析失败则保守处理：清除 session
                        session_expired = True
                        self._log("恢复 rate limited 任务 {} (session_set_at 解析失败，清除 session)".format(tid))

                if session_expired:
                    self.state.update_task(tid, status="PENDING")
                    self.state.clear_session(tid)
                else:
                    self._log("恢复 rate limited 任务 {}".format(tid))
                    self.state.update_task(tid, status="PENDING")
                resumed += 1

            elif task["status"] == "FAILED":
                # FAILED 默认是终态，但 rate-limit / quota 类错误 _错误地_ 把任务终态成 FAILED 的
                # 情况（见 line 1614 注释）下应允许 resume 重做。判定：error 文本含 rate-limit
                # 关键字（"hit your limit"/"resets"/"rate limit" 等）→ 视为可恢复，否则保留 FAILED。
                err = (task.get("error") or "").lower()
                if err and self._is_lossless_retryable_result(self.adapter, err):
                    self._log("恢复 FAILED 任务 {}（瞬时容量中断，重置为 PENDING）".format(tid))
                    raw = self.state.load() or {}
                    for _t in raw.get("tasks", []):
                        if _t["id"] == tid:
                            _t["status"] = "PENDING"
                            _t["error"] = None
                            break
                    with open(self.state.state_file, "w", encoding="utf-8") as _f:
                        json.dump(raw, _f, indent=2, ensure_ascii=False)
                    resumed += 1
                elif err and any(p in err for p in CLAUDE_RATE_LIMIT_PATTERNS):
                    self._log("恢复 FAILED 任务 {}（rate-limit 类错误，重置为 PENDING）".format(tid))
                    # 直接写 mission.json 绕过 state_manager 的 FAILED 终态校验
                    raw = self.state.load() or {}
                    for _t in raw.get("tasks", []):
                        if _t["id"] == tid:
                            _t["status"] = "PENDING"
                            _t["error"] = None
                            _t["session_id"] = None
                            _t["audit_session_id"] = None
                            # 重置 audit 升档标记，让审计重新从 sonnet 起步
                            _t["audit_tier_upgraded"] = False
                            _t["audit_retry_count"] = 0
                            break
                    with open(self.state.state_file, "w", encoding="utf-8") as _f:
                        json.dump(raw, _f, indent=2, ensure_ascii=False)
                    resumed += 1
                else:
                    # 非 rate-limit 类 FAILED（重试上限/死循环/真实错误）保持终态
                    pass

            elif task["status"] == "COMPLETED":
                # 2.4: 改用 last_audit_at 时间戳判断是否已审计，而非 audit.md 文件存在性。
                # audit.md 在审计失败路径可能被清除，导致误判为"未审计"。
                # last_audit_at 由审计流程在 AUDIT_PASS 后写入，不受文件清理影响。
                if not task.get("last_audit_at"):
                    self._log("恢复未审计的 COMPLETED 任务 {}".format(tid))
                    needs_audit.append(tid)
                    resumed += 1

        self._log("恢复了 {} 个任务，开始执行".format(resumed))

        # Fix 5: 重新审计在审计阶段中断的任务
        if needs_audit:
            max_audit = self.config.get("max_audit_concurrency", 3)
            audit_executor = ThreadPoolExecutor(
                max_workers=max_audit, thread_name_prefix="resume-audit")
            audit_futures: List = []
            for tid in needs_audit:
                af = audit_executor.submit(self._audit_task, tid)
                audit_futures.append(af)
            for af in audit_futures:
                try:
                    af.result(timeout=1800)
                except Exception as e:
                    self._log("恢复审计异常: {}".format(str(e)))
            audit_executor.shutdown(wait=True)

        if resumed > 0 or self.state.get_pending_tasks():
            # P-ORCH-1.3: 审计等待期间可能触发 rate-limit，execute 前再做一次检查
            if not self._check_rate_limit_cooldown():
                self._phase_execute()
            else:
                self._output({"status": "rate_limit_still_active_after_resume"})
        else:
            self._output({"status": "nothing_to_resume"})

    # ------------------------------------------------------------------
    # 状态查看
    # ------------------------------------------------------------------

    def _phase_status(self, task_id: Optional[str] = None) -> None:
        """输出当前状态，附带 rate limit 冷却信息以便人工决策何时 resume。"""
        state = self.state.load()
        if not state:
            self._output({"status": "no_mission", "mission_dir": self.mission_dir})
            return

        summary = self.state.get_summary()
        tasks_info = []
        for t in state.get("tasks", []):
            tasks_info.append({
                "id": t["id"],
                "name": t["name"],
                "status": t["status"],
                "attempt": t.get("attempt", 1),
                "retry_count": t.get("retry_count", 0),
                "redo_count": t.get("redo_count", 0),
                "session_id": t.get("session_id"),
                "error": t.get("error"),
            })

        # rate limit 冷却状态（只读；不自动清理过期标记，避免 status 产生副作用）
        rate_limit_info: dict = {"active": False}
        path = self._rate_limit_stop_path()
        if os.path.isfile(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                cooldown_until = float(data.get("cooldown_until", 0) or 0)
                now = time.time()
                remaining = int(max(0, cooldown_until - now))
                rate_limit_info = {
                    "active": remaining > 0,
                    "remaining_seconds": remaining,
                    "cooldown_hours": data.get("cooldown_hours"),
                    "triggered_at_iso": data.get("triggered_at_iso"),
                    "source_phase": data.get("source_phase"),
                    "source_task_id": data.get("source_task_id"),
                    "agent_role": data.get("agent_role"),
                    "stop_file": path,
                }
            except (OSError, json.JSONDecodeError, ValueError, TypeError) as e:
                rate_limit_info = {
                    "active": True,
                    "corrupt": True,
                    "error": str(e),
                    "stop_file": path,
                }

        self._output({
            "phase": state.get("phase"),
            "mission_id": state.get("mission_id"),
            "summary": summary,
            "tasks": tasks_info,
            "rate_limit": rate_limit_info,
        })

    # ------------------------------------------------------------------
    # 辅助方法
    # ------------------------------------------------------------------

    def _record_baseline_commit(self, task_id: str) -> None:
        """记录 worker 启动前的 git commit hash，供审计时精确 diff。
        tempdir / worktree 模式下跳过（产出在隔离目录，git diff 主仓库无法体现）。
        失败时静默（不阻塞执行）。

        R2 2.1：原实现 docstring 写「跳过」但代码没有跳过分支，对所有模式都跑
          `git rev-parse HEAD` 写入 baseline_commit。审计 agent 据此 git diff
          看不到 tempdir 产出 → 误判「无变更」→ FAIL 假阳性 redo 循环。
          现在以 isolation_mode 显式守卫。
        """
        isolation = self.config.get("isolation_mode", "tempdir")
        if isolation in ("tempdir", "worktree"):
            return
        try:
            result = _subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=self.work_dir,
                capture_output=True, timeout=10,
            )
            if result.returncode == 0:
                commit_hash = result.stdout.decode("utf-8", errors="replace").strip()
                if commit_hash:
                    self.state.update_task(task_id, baseline_commit=commit_hash)
                    self._log("任务 {} baseline commit: {}".format(task_id, commit_hash[:8]))
        except Exception as e:
            self._log("记录 baseline commit 失败 ({}): {}".format(task_id, str(e)))

    def _get_task_output_files(self, task_id: str) -> List[str]:
        """从 state 读取任务声明的 output_files；不存在时返回空列表。"""
        task = self.state.get_task(task_id)
        if not task:
            return []
        files = task.get("output_files") or []
        return [p for p in files if p]

    def _clear_feedback_files(self, task_id: str) -> None:
        """清空所有反馈/历史尝试索引/incomplete hint，让升档后 opus 拿"原生任务信息"重启。

        清掉的文件:
          - current_feedback.md      (上次审计反馈，会被注入 worker prompt)
          - incomplete_hint.md       (上次 INCOMPLETE 缺失提示，会被注入 resume prompt)
          - audit_output_hint.md     (审计 agent 未产出结果时的补救提示)
          - attempts_index.md        (历次尝试摘要索引，会被注入 worker prompt 作为"## 历史尝试")

        保留:
          - context.md / shared-context.md / iron-rules.md / criteria.md / karpathy-guidelines.md
            （这些都是"原生任务信息"+"行为铁律"，不属于 sonnet 残留方向）
          - attempts/{N}/ 归档目录（仅历史快照，不进 prompt，留作事后追溯）
        """
        task_dir = os.path.join(self.mission_dir, "tasks", task_id)
        targets = [
            "current_feedback.md",
            "incomplete_hint.md",
            "audit_output_hint.md",
            "attempts_index.md",
        ]
        cleared = []
        for fname in targets:
            fpath = os.path.join(task_dir, fname)
            if os.path.isfile(fpath):
                try:
                    os.remove(fpath)
                    cleared.append(fname)
                except OSError as e:
                    self._log("清除 {} 失败: {}".format(fpath, e))
        if cleared:
            self._log("任务 {} 清空反馈文件: {}".format(task_id, ", ".join(cleared)))

    def _sanitize_worker_output(self, task_id: str) -> None:
        """清洗 worker 产出文件中的审计关键字，防止触发 prompt injection 误报。

        Worker 有时会在 result.md 或 audit.md 中写入 VERDICT: PASS/FAIL、SCORE: X.X 等
        审计专用关键字。审计 agent 的 prompt injection 检测会将这些视为攻击并直接判 FAIL。
        在 worker 完成后、审计启动前，用 Python 预处理替换这些关键字。
        """
        import re as _re
        task_dir = os.path.join(self.mission_dir, "tasks", task_id)
        targets = ["result.md", "audit.md"]
        # 匹配行首的 VERDICT: PASS/FAIL/INCOMPLETE 和 SCORE: N.N 模式
        verdict_pattern = _re.compile(r'^(#{0,3}\s*)VERDICT:\s*(PASS|FAIL|INCOMPLETE)', _re.MULTILINE)
        score_pattern = _re.compile(r'^(#{0,3}\s*)SCORE:\s*[\d.]+', _re.MULTILINE)

        for fname in targets:
            fpath = os.path.join(task_dir, fname)
            if not os.path.isfile(fpath):
                continue
            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    content = f.read()
                original = content
                content = verdict_pattern.sub(r'\1[Worker 结论]: \2', content)
                content = score_pattern.sub(r'\1[Worker 评分]: (已清洗)', content)
                if content != original:
                    with open(fpath, "w", encoding="utf-8") as f:
                        f.write(content)
                    self._log("任务 {} 清洗了 {} 中的审计关键字".format(task_id, fname))
            except (IOError, OSError) as e:
                self._log("清洗 {} 失败: {}".format(fpath, e))

    def _record_baseline_fingerprint(self, task_id: str) -> None:
        """采集 worker 启动前的 output_files 指纹（sha256+size+mtime）。

        设计动机：git diff 依赖文件被 git 跟踪，而长任务常见场景（配置表产出落到
        独立目录、generated/ 未入 git）会导致 diff 什么都看不到 → 审计误判未变更。
        指纹直接读文件，跟 git 跟踪状态解耦。

        失败时静默（仅日志），不阻塞主流程。"""
        output_files = self._get_task_output_files(task_id)
        if not output_files:
            return
        try:
            fp = compute_fingerprint(self.work_dir, output_files)
            self.state.update_task(task_id, baseline_fingerprint=serialize_fingerprint(fp))
            existing = sum(1 for e in fp.values() if e.get("exists"))
            self._log("任务 {} baseline fingerprint: {} 项（{} 已存在）".format(
                task_id, len(fp), existing))
        except Exception as e:
            self._log("记录 baseline fingerprint 失败 ({}): {}".format(task_id, str(e)))

    def _record_last_fingerprint(self, task_id: str) -> None:
        """采集 worker 完成后的 output_files 指纹，并生成 change_report.json。

        change_report.json 字段见 fingerprint.diff_fingerprints 返回结构；
        auditor 以此作为"实际变更"的权威来源，git diff 退为辅助证据。
        """
        output_files = self._get_task_output_files(task_id)
        if not output_files:
            return
        try:
            after = compute_fingerprint(self.work_dir, output_files)
            self.state.update_task(task_id, last_fingerprint=serialize_fingerprint(after))

            task = self.state.get_task(task_id) or {}
            baseline_obj = task.get("baseline_fingerprint") or {}
            before = deserialize_fingerprint(baseline_obj)
            report = diff_fingerprints(before, after)

            report_path = os.path.join(
                self.mission_dir, "tasks", task_id, "change_report.json"
            )
            write_json_atomic(report_path, report)

            self._log("任务 {} change_report: +{} -{} ~{} (any_change={})".format(
                task_id,
                len(report.get("added", [])),
                len(report.get("removed", [])),
                len(report.get("modified", [])),
                report.get("any_change"),
            ))
        except Exception as e:
            self._log("记录 last fingerprint / change_report 失败 ({}): {}".format(task_id, str(e)))

    def _load_task_prompt(self, task_id: str) -> str:
        """加载任务 prompt: shared-context + 铁律 + frozen context + history + feedback + 输出要求。

        新架构:
        - context.md 冻结，永不修改
        - 历史尝试通过 attempts_index.md 注入（每次 1 行，极轻量）
        - 当前审计反馈通过 current_feedback.md 注入（每次 overwrite，不累积）
        - 不再注入 prev_parts（heartbeat + result.md 截断）
        """
        shared = self._read_file("tasks/shared-context.md")
        task_ctx = self._read_file("tasks/{}/context.md".format(task_id))
        iron_rules = self._read_file("acceptance/iron-rules.md")

        parts = []
        if shared:
            parts.append(shared)
        if iron_rules:
            parts.append("\n## 铁律\n\n" + iron_rules)

        guidelines = _load_skill_reference("karpathy-guidelines.md")
        if guidelines:
            parts.append("\n## 行为准则\n\n" + guidelines)

        if task_ctx:
            parts.append(task_ctx)

        # 历史尝试索引（轻量，每次 ~100 字）
        attempts_index_path = os.path.join(
            self.mission_dir, "tasks", task_id, "attempts_index.md"
        )
        if os.path.isfile(attempts_index_path):
            try:
                with open(attempts_index_path, "r", encoding="utf-8") as f:
                    index_content = f.read().strip()
                if index_content:
                    # C2: 只保留最近 10 行，防止 attempts_index.md 无限增长撑爆 context
                    lines = index_content.strip().split("\n")
                    index_content = "\n".join(lines[-10:])
                    attempts_dir = os.path.join(
                        self.mission_dir, "tasks", task_id, "attempts"
                    )
                    parts.append(
                        "\n## 历史尝试\n\n"
                        + index_content
                        + "\n\n如需了解某次尝试的详细推理过程，可 Read 对应的 {}/{{N}}/result.md".format(
                            attempts_dir)
                    )
            except IOError:
                pass

        # 当前仍 pending 的 discovered findings / promoted criteria。
        # 注意：这只是结构化必修项注入，不改写、不压缩 current_feedback.md 原文。
        try:
            pending_items = load_pending_discovered_prompt_items(
                self.mission_dir, self.config)
            if pending_items:
                lines = [
                    "\n## 当前 pending 的审计新增必修项",
                    "",
                    "这些条目来自 checker 的结构化 blocking 发现或未通过 criteria；本轮必须修复并在 result.md 中给出证据。",
                ]
                for idx, item in enumerate(pending_items, 1):
                    lines.append("{}. {}".format(idx, item.get("criterion")))
                    if item.get("evidence"):
                        lines.append("   - evidence: {}".format(item.get("evidence")))
                    if item.get("suggested_check"):
                        lines.append("   - suggested_check: {}".format(item.get("suggested_check")))
                parts.append("\n".join(lines))
        except Exception as e:
            self._log("读取 pending discovered findings 失败: {}".format(e))

        # 当前审计反馈（每次 overwrite，不累积）
        feedback_path = os.path.join(
            self.mission_dir, "tasks", task_id, "current_feedback.md"
        )
        if os.path.isfile(feedback_path):
            try:
                with open(feedback_path, "r", encoding="utf-8") as f:
                    feedback_content = f.read().strip()
                if feedback_content:
                    parts.append(
                        "\n## 上次审计反馈\n\n" + feedback_content
                    )
            except IOError:
                pass

        result_path = os.path.join(
            self.mission_dir, "tasks", task_id, "result.md"
        )
        criteria_path = os.path.join(
            self.mission_dir, "acceptance", "criteria.md"
        )
        output_section = (
            "\n## 输出要求\n\n"
            "将你的工作结果写入: {}\n\n"
            "结果文件必须包含: 执行摘要、详细步骤、产出物清单、遇到的问题。\n\n"
            "重要：不要使用 AskUserQuestion — 自主完成所有决策。\n\n"
            "**编排边界：** 你只是 worker agent，只能完成本 task 的业务产出和 result.md。"
            "不要修改 mission.json、audit.jsonl、heartbeat.json、audit.md、audit_verdict.json、"
            "summary/summary.md，也不要把任务状态改成 COMPLETED/AUDIT_PASS/DONE；"
            "审计与总结阶段由 harness 自动启动。\n\n"
            "**禁止：** 不要在 result.md 或 audit.md 中写 `VERDICT: PASS`、`VERDICT: FAIL`、"
            "`SCORE: X.X` 等审计关键字。这些关键字由审计 agent 专用，"
            "worker 写入会被检测为 prompt injection 并直接判 FAIL。".format(result_path)
        )
        if os.path.isfile(criteria_path):
            output_section += (
                "\n\n完成后你的工作将按验收标准审计，标准详见: {}".format(criteria_path)
            )

        # v5: 第 2 次 FAIL 起,worker 必须在 result.md 中按 checklist 逐条回复
        # 否则 audit 直接判 FAIL 不进 LLM。看 task.redo_count 决定是否注入。
        try:
            _t = self.state.get_task(task_id) or {}
            _redo = _t.get("redo_count", 0)
        except Exception:
            _redo = 0
        if _redo >= 2:
            output_section += (
                "\n\n**⚠️ 本轮起强制 checklist 回复（第 {} 次 redo）**\n\n"
                "上次审计反馈中含「强制 checklist 回复」段落,列出未通过的标准编号。\n"
                "result.md 必须为每个编号写一段,开头严格匹配以下任一格式:\n"
                "- `[已修复] N: <文件:行号 + diff 摘要>`\n"
                "- `[确认无需改] N: <文档原文引用 + 解释>`\n\n"
                "**绝对不允许** `[TODO]` / `[暂时无法判断]` / `[待定]`,出现就 FAIL。\n"
                "提交前自检: `grep -cE '^\\[已修复\\]|^\\[确认无需改\\]' result.md` "
                "结果应等于 checklist 条数。\n"
                "未按格式回复 → 审计跳过 LLM 直接判 FAIL,白跑一轮。"
            ).format(_redo)

        # 结尾再注入一次铁律（与 prompt-templates.md 模板一致：开头 + 结尾双重强化）。
        # 经验：worker 在最后一步写文件前容易忽略铁律，结尾重申能显著提升合规率。
        tail_iron_rules = ""
        if iron_rules:
            tail_iron_rules = "\n## 铁律（最后再次重申，不要遗忘）\n\n" + iron_rules

        # 工作目录说明（tempdir 隔离模式下注入）
        # 当 worker 运行在 tempdir 中时，告知它项目根目录的绝对路径，
        # 使其能用绝对路径读取文档/TSV/脚本等项目文件，避免死循环。
        isolation = self.config.get("isolation_mode", "tempdir")
        task_state = self.state.get_task(task_id)
        has_input_files = bool(task_state.get("input_files")) if task_state else False

        if isolation == "tempdir" and has_input_files:
            work_dir_normalized = self.work_dir.replace("\\", "/")
            workdir_section = (
                "\n## 工作目录说明\n\n"
                "你的当前工作目录（CWD）是一个隔离的临时目录，其中只包含任务声明的输出文件副本。\n\n"
                "**读取项目文件**：使用绝对路径 `{wd}/...` 访问项目中的任何文件（文档、TSV、脚本等）。\n"
                "例如：\n"
                "- 读取文档：`{wd}/.config-analyzer/docs/client/tables/CBuilding.md`\n"
                "- 读取 TSV：`{wd}/fo/config/building.tsv`\n"
                "- 运行脚本：`python {wd}/.claude/skills/config-validation/scripts/validator_runner.py ...`\n\n"
                "**写入输出文件**：直接写入你的 CWD 中对应的相对路径。\n"
                "例如：修改 validator 时写入 `.config-validation/validators/validate_building.py`（相对路径）。\n"
                "框架会自动将 CWD 中的产出文件回写到项目目录。\n\n"
                "**重要**：如果你发现某个文件在 CWD 中不存在，不要反复尝试——改用 `{wd}/` 前缀的绝对路径读取。"
            ).format(wd=work_dir_normalized)
            parts.append(workdir_section)

        parts.append(output_section)

        # C2: prompt 总长度保护，防止 context 爆炸
        # 截断策略：永远保留 output_section + 结尾铁律 + 任务上下文（task_ctx）；
        # 当超长时仅从 shared_context 中间裁剪，确保 worker 始终知道：
        #   - 自己要做什么（task_ctx）
        #   - 结果写哪里（output_section）
        #   - 铁律是什么（结尾段）
        MAX_PROMPT_CHARS = 100000
        SEP = "\n\n---\n\n"

        def _join(parts_list, tail_block=""):
            joined = SEP.join(parts_list)
            if tail_block:
                joined = joined + SEP + tail_block
            return joined

        full_prompt = _join(parts, tail_iron_rules)
        if len(full_prompt) > MAX_PROMPT_CHARS:
            sys.stderr.write(
                "[orchestrator] WARNING: prompt 长度 {} 超过 {} 字符上限，"
                "保留 task_ctx + output_section + 铁律，从 shared_context 截断中...\n".format(
                    len(full_prompt), MAX_PROMPT_CHARS))
            sys.stderr.flush()

            # 计算"必保部分"的长度：除 shared 之外的 parts + tail_iron_rules
            # parts 的第一段如果是 shared 则跳过；其余全保留。
            critical_parts = parts[1:] if shared and parts and parts[0] == shared else list(parts)
            critical_prompt = _join(critical_parts, tail_iron_rules)
            critical_len = len(critical_prompt)

            # 给 shared_context 留下的预算 = 上限 - critical - 截断标记和分隔符开销
            TRUNC_NOTE = "\n\n[... shared_context 已截断，已保留任务上下文/输出要求/铁律 ...]\n"
            overhead = len(SEP) + len(TRUNC_NOTE)
            shared_budget = MAX_PROMPT_CHARS - critical_len - overhead

            if shared_budget < 1000:
                # critical 部分自身就超长，按字符截断 critical 但保证 tail_iron_rules 完整
                if tail_iron_rules and len(tail_iron_rules) < MAX_PROMPT_CHARS - 500:
                    head_budget = MAX_PROMPT_CHARS - len(tail_iron_rules) - len(SEP) - 200
                    head = critical_prompt[:max(head_budget, 0)]
                    full_prompt = head + "\n\n[... 中间内容已截断，请聚焦铁律和输出要求 ...]\n" \
                                  + SEP + tail_iron_rules
                else:
                    full_prompt = critical_prompt[:MAX_PROMPT_CHARS] \
                                  + "\n\n[... prompt 已截断，请聚焦核心任务 ...]"
            else:
                # 从 shared_context 头尾各取一段，中间标注截断
                shared_head_chars = shared_budget // 2
                shared_tail_chars = shared_budget - shared_head_chars
                truncated_shared = (
                    shared[:shared_head_chars]
                    + "\n\n[... shared_context 中间已截断 ...]\n\n"
                    + shared[-shared_tail_chars:] if shared else ""
                )
                rebuilt_parts = [truncated_shared] + critical_parts
                full_prompt = _join(rebuilt_parts, tail_iron_rules)
                # 二次保险：若仍超长（极端情况），按字符硬截断但保留尾段
                # R2 2.2：原实现只减去 truncated_shared 的 overflow，但 critical_parts +
                #   tail_iron_rules 可能本身就接近 MAX_PROMPT_CHARS，最终拼接仍超限。
                #   现在精确计算：tail 和 SEP 总长固定，把 critical_joined 截到剩余预算，
                #   保证 tail_iron_rules 完整且总长 ≤ MAX_PROMPT_CHARS。
                if len(full_prompt) > MAX_PROMPT_CHARS:
                    tail_block = (SEP + tail_iron_rules) if tail_iron_rules else ""
                    tail_len = len(tail_block)
                    critical_joined = SEP.join(critical_parts)
                    # 头部预算 = 总上限 - tail - 至少一个 SEP - 100 字符截断标记开销
                    head_budget = MAX_PROMPT_CHARS - tail_len - len(SEP) - 100
                    if head_budget < 500:
                        # P-WORK-3.1: 先保留 task_ctx + output_section + tail，再截其他部分
                        # task_ctx 在 parts 中位于 shared 之后，critical_parts[0] 起始处可能不是它
                        # 保守策略：把 output_section 和 task_ctx 拼成必保块，其余弹性截断
                        must_keep_parts = []
                        if task_ctx:
                            must_keep_parts.append(task_ctx)
                        must_keep_parts.append(output_section)
                        must_keep_block = SEP.join(must_keep_parts)
                        must_keep_total = len(must_keep_block) + len(tail_block) + len(SEP) * 2 + 100
                        flex_budget = max(0, MAX_PROMPT_CHARS - must_keep_total)
                        # 从 critical_parts 中过滤掉 task_ctx / output_section（已在 must_keep）
                        flex_parts = [p for p in critical_parts
                                      if p is not task_ctx and p is not output_section]
                        flex_joined = SEP.join(flex_parts)[:flex_budget] if flex_parts else ""
                        full_prompt = (
                            (flex_joined + SEP) if flex_joined else ""
                        ) + must_keep_block + "\n\n[... critical parts 二次截断，task_ctx 保持完整 ...]" + tail_block
                    else:
                        # 按头部预算重新分配 truncated_shared 与 critical_joined
                        # 让 truncated_shared 占 1/3 预算，critical_joined 占 2/3
                        shared_budget_2nd = max(0, head_budget // 3 - len(SEP) - 50)
                        truncated_shared_2nd = truncated_shared[:shared_budget_2nd] if shared_budget_2nd > 0 else ""
                        critical_budget = head_budget - len(truncated_shared_2nd) - len(SEP)
                        truncated_critical = critical_joined[:max(0, critical_budget)]
                        full_prompt = (
                            (truncated_shared_2nd + SEP) if truncated_shared_2nd else ""
                        ) + truncated_critical + tail_block
                    # 终极兜底（防止上面逻辑算错）：硬截
                    if len(full_prompt) > MAX_PROMPT_CHARS:
                        # 优先保住 tail_block 完整
                        if tail_block and len(tail_block) < MAX_PROMPT_CHARS - 100:
                            head_only = full_prompt[:MAX_PROMPT_CHARS - len(tail_block) - 50]
                            full_prompt = head_only + "\n[truncated]" + tail_block
                        else:
                            full_prompt = full_prompt[:MAX_PROMPT_CHARS]
        return full_prompt

    def _read_file(self, rel_path: str) -> str:
        """读取 mission_dir 下的文件。"""
        full_path = os.path.join(self.mission_dir, rel_path)
        if not os.path.isfile(full_path):
            return ""
        with open(full_path, "r", encoding="utf-8") as f:
            return f.read()

    # ------------------------------------------------------------------
    # 工作目录隔离 — Git Worktree（保留向后兼容）
    # ------------------------------------------------------------------

    def _create_worktree(self, task_id: str) -> Optional[str]:
        """为任务创建 detached git worktree。返回 worktree 路径，失败返回 None。"""
        worktree_dir = os.path.join(self.mission_dir, "worktrees")
        worktree_path = os.path.join(worktree_dir, task_id)

        if os.path.isdir(worktree_path):
            self._remove_worktree(worktree_path)

        try:
            os.makedirs(worktree_dir, exist_ok=True)
            result = _subprocess.run(
                ["git", "worktree", "add", "--detach", worktree_path, "HEAD"],
                cwd=self.work_dir,
                capture_output=True, timeout=60,
            )
            if result.returncode != 0:
                self._log("创建 worktree 失败 ({}): {}".format(
                    task_id, result.stderr.decode("utf-8", errors="replace")[:200]))
                return None
            return worktree_path
        except Exception as e:
            self._log("创建 worktree 异常 ({}): {}".format(task_id, str(e)))
            return None

    def _remove_worktree(self, worktree_path: str) -> None:
        """移除 git worktree。"""
        try:
            _subprocess.run(
                ["git", "worktree", "remove", "--force", worktree_path],
                cwd=self.work_dir,
                capture_output=True, timeout=30,
            )
        except Exception:
            pass

    def _cleanup_worktrees(self) -> None:
        """清理所有任务的 worktree。"""
        worktree_dir = os.path.join(self.mission_dir, "worktrees")
        if not os.path.isdir(worktree_dir):
            return
        state = self.state.load()
        if not state:
            return
        for task in state.get("tasks", []):
            wt = task.get("worktree_path")
            if wt and os.path.isdir(wt):
                self._remove_worktree(wt)
        try:
            _subprocess.run(
                ["git", "worktree", "prune"],
                cwd=self.work_dir,
                capture_output=True, timeout=30,
            )
        except Exception:
            pass

    def _start_monitor(self) -> None:
        """启动实时监控窗口。
        优先用 TerminalLauncher（wt / Terminal.app / iTerm2）创建命名窗口，
        agent 后续以 tab 方式加入同一窗口。"""
        try:
            monitor_script = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "monitor.py"
            )
            if not os.path.isfile(monitor_script):
                return

            monitor_cmd = [
                sys.executable, monitor_script,
                "--mission-dir", self.mission_dir,
                "--follow",
                "--work-dir", self.work_dir,
            ]

            if self.config.get("silent_mode", False):
                monitor_cmd.append("--silent")

            from terminal_launcher import TerminalLauncher
            self._terminal_launcher = TerminalLauncher.detect(
                silent_mode=self.config.get("silent_mode", False))

            if self._terminal_launcher:
                # 显式传 cwd=self.work_dir：wt 默认用 profile 的 startingDirectory
                # （通常是家目录），会让 monitor/agent 里的相对路径解析到错位。
                self._monitor_proc = self._terminal_launcher.create_window(
                    "simple-harness", "Simple-Harness Monitor", monitor_cmd,
                    cwd=self.work_dir)
                self.config["_terminal_launcher"] = self._terminal_launcher
                self._monitor_proc_unreliable = self._terminal_launcher.is_fire_and_forget
                # backward compat: wt 模式下也设置 _wt_window_name
                if hasattr(self._terminal_launcher, "_window_name"):
                    self._wt_window_name = self._terminal_launcher._window_name
                    self.config["_wt_window_name"] = self._wt_window_name
                time.sleep(1.5)
                self._log("已启动 monitor ({} tab 模式)".format(
                    self._terminal_launcher.platform_name))
            elif sys.platform == "win32":
                # Win11 ConPTY 偶发 0x800700E8 (winerror 232) — 重试可恢复
                _new_console = getattr(_subprocess, "CREATE_NEW_CONSOLE", 0)
                _no_window = getattr(_subprocess, "CREATE_NO_WINDOW", 0x08000000)
                self._monitor_proc = None
                for _attempt in range(3):
                    try:
                        self._monitor_proc = _subprocess.Popen(
                            monitor_cmd, creationflags=_new_console)
                        break
                    except OSError as _e:
                        if getattr(_e, "winerror", 0) == 232 and _attempt < 2:
                            time.sleep(0.5 * (_attempt + 1))
                            continue
                        self._log("monitor CREATE_NEW_CONSOLE 失败 (winerror={}), 降级无窗口模式".format(
                            getattr(_e, "winerror", "?")))
                        self._monitor_proc = _subprocess.Popen(
                            monitor_cmd, creationflags=_no_window,
                            stdout=_subprocess.DEVNULL, stderr=_subprocess.DEVNULL)
                        break
                self._log("已启动 monitor (独立窗口, PID: {})".format(
                    self._monitor_proc.pid))
            else:
                self._monitor_proc = _subprocess.Popen(
                    monitor_cmd,
                    stdout=_subprocess.DEVNULL,
                    stderr=_subprocess.DEVNULL,
                )
                self._log("已启动 monitor (后台模式, PID: {})".format(
                    self._monitor_proc.pid))
        except Exception as e:
            self._log("启动 monitor 失败: {}".format(str(e)))

    def _stop_monitor(self) -> None:
        """停止监控窗口。wt 模式下 agent tab 已自动关闭，monitor 也会在
        检测到全部完成后 10 秒自行退出，此处做最后兜底终止。"""
        if self._monitor_proc is not None:
            try:
                self._monitor_proc.terminate()
                self._monitor_proc.wait(timeout=5)
            except Exception:
                try:
                    self._monitor_proc.kill()
                except Exception:
                    pass
            self._monitor_proc = None

    # ------------------------------------------------------------------
    # 工作目录隔离 — Tempdir（轻量级，适合大仓库）
    # ------------------------------------------------------------------

    def _create_tempdir(self, task_id: str) -> Optional[str]:
        """为任务创建临时工作目录，只复制声明的输入文件。返回临时目录路径。
        如果 input_files 为空，返回 None（调用方将使用 work_dir）。"""
        task = self.state.get_task(task_id)
        input_files = task.get("input_files", []) if task else []

        if not input_files:
            self._log("任务 {} 无 input_files 声明，跳过 tempdir 创建，使用 work_dir".format(
                task_id))
            return None

        try:
            # Fix 25: 优先在 mission_dir/tmp/ 下创建 tempdir（避免系统 /tmp 重启清理），
            # 失败时降级到系统临时目录。
            local_tmp = os.path.join(self.mission_dir, "tmp")
            try:
                os.makedirs(local_tmp, exist_ok=True)
                temp_dir = tempfile.mkdtemp(prefix="lm-{}-".format(task_id), dir=local_tmp)
            except OSError:
                temp_dir = tempfile.mkdtemp(prefix="lm-{}-".format(task_id))

            # 复制声明的输入文件到临时目录（保持相对路径结构）
            # 安全：symlinks=True 保留软链而非解引用——避免目录内含指向祖先的软链
            # 导致 copytree 无限递归撑爆磁盘。
            # 上限：单任务 input 总大小不超过 max_input_total_bytes（默认 2GB），
            # 超出时拒绝复制并记 FAIL，防止异常配置打挂硬盘。
            max_total_bytes = int(self.config.get("max_input_total_bytes", 2 * 1024 * 1024 * 1024))
            total_bytes = 0

            def _safe_copytree(_src, _dst):
                """带 symlinks=True 和大小上限的 copytree。"""
                nonlocal total_bytes
                # 先估算 src 大小，超限直接抛
                local_total = 0
                for root, dirs, files in os.walk(_src, followlinks=False):
                    for fn in files:
                        try:
                            local_total += os.path.getsize(os.path.join(root, fn))
                        except OSError:
                            pass
                        if total_bytes + local_total > max_total_bytes:
                            raise OSError(
                                "input_files 累计大小超过上限 {} 字节".format(max_total_bytes))
                shutil.copytree(_src, _dst, dirs_exist_ok=True, symlinks=True)
                total_bytes += local_total

            copied = 0
            allowed_work_dir = os.path.realpath(self.work_dir)
            for rel_path in input_files:
                # 规范化路径分隔符
                rel_path = rel_path.replace("\\", "/")
                src = os.path.join(self.work_dir, rel_path)
                # 1.1: realpath 二次防御 — 确保 src 在 work_dir 边界内
                src_resolved = os.path.realpath(src)
                if not (src_resolved.startswith(allowed_work_dir + os.sep) or
                        src_resolved == allowed_work_dir):
                    raise ValueError("path traversal blocked: {}".format(rel_path))
                dst = os.path.join(temp_dir, rel_path)
                if os.path.isfile(src):
                    try:
                        size = os.path.getsize(src)
                    except OSError:
                        size = 0
                    if total_bytes + size > max_total_bytes:
                        raise OSError(
                            "input_files 累计大小超过上限 {} 字节".format(max_total_bytes))
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    shutil.copy2(src, dst, follow_symlinks=False)
                    total_bytes += size
                    copied += 1
                elif os.path.isdir(src):
                    # 支持目录级别的输入声明
                    _safe_copytree(src, dst)
                    copied += 1
                else:
                    self._log("警告: 任务 {} 声明的输入文件不存在: {}".format(
                        task_id, rel_path))

            self._log("任务 {} tempdir 已创建，复制了 {} 个输入项".format(
                task_id, copied))
            # 写入 marker 文件，供 cleanup.py 精确识别 simple-harness 创建的 tempdir
            try:
                with open(os.path.join(temp_dir, ".simple-harness-marker"), "w") as f:
                    f.write(task_id)
            except OSError:
                pass
            self.state.update_task(task_id, tempdir_path=temp_dir)
            return temp_dir

        except Exception as e:
            self._log("创建 tempdir 失败 ({}): {}".format(task_id, str(e)))
            return None

    def _writeback_and_cleanup_tempdir(self, task_id: str, tempdir_path: str):
        """将临时目录中的产出文件回写到 work_dir，然后清理临时目录。

        原子性保证：先回写到 staging 目录，全部成功后再 rename 到最终位置。
        任何文件回写失败则保留 tempdir 和 staging 供手动恢复。

        返回 (success: bool, error_msg: str)。
        """
        task = self.state.get_task(task_id)
        output_files = task.get("output_files", []) if task else []

        if not output_files:
            self._log("任务 {} 无 output_files 声明，跳过回写".format(task_id))
            self._safe_rmtree(tempdir_path, task_id)
            return True, ""

        # Phase 1: 回写到 staging 目录（work_dir 下的临时子目录）
        # 使用时间戳后缀避免重做时 staging 目录名冲突
        from datetime import datetime as _dt, timezone as _tz
        ts = _dt.now(_tz.utc).astimezone().strftime("%Y%m%d%H%M%S")
        staging_dir = os.path.join(
            self.work_dir, ".simple-harness-staging-{}-{}".format(task_id, ts))
        # 清理同一 task 的残留 staging 目录
        import glob as _glob_mod
        for old_staging in _glob_mod.glob(os.path.join(
                self.work_dir, ".simple-harness-staging-{}-*".format(task_id))):
            if os.path.isdir(old_staging) and old_staging != staging_dir:
                shutil.rmtree(old_staging, ignore_errors=True)
        try:
            os.makedirs(staging_dir, exist_ok=True)
        except Exception as e:
            self._log("创建 staging 目录失败 ({}): {}，降级为直接回写".format(task_id, e))
            if self._writeback_direct(task_id, tempdir_path, output_files):
                return True, ""
            return False, "direct writeback failed after staging creation failure"

        successful_writebacks: List[dict] = []
        has_failure = False

        allowed_work_dir = os.path.realpath(self.work_dir)
        for rel_path in output_files:
            rel_path = rel_path.replace("\\", "/")
            src = os.path.join(tempdir_path, rel_path)
            dst = os.path.join(staging_dir, rel_path)
            # 1.1: realpath 二次防御 — 确保目标写入在 work_dir 边界内
            dst_final = os.path.join(self.work_dir, rel_path)
            dst_resolved = os.path.realpath(dst_final)
            if not (dst_resolved.startswith(allowed_work_dir + os.sep) or
                    dst_resolved == allowed_work_dir):
                self._log("path traversal blocked in staging ({}): {}".format(
                    task_id, rel_path))
                has_failure = True
                continue
            try:
                if os.path.isfile(src):
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    shutil.copy2(src, dst)
                    successful_writebacks.append({
                        "rel_path": rel_path, "src": src, "dst": dst, "type": "file"
                    })
                elif os.path.isdir(src):
                    if os.path.isdir(dst):
                        shutil.copytree(src, dst, dirs_exist_ok=True, symlinks=True)
                    else:
                        shutil.copytree(src, dst, symlinks=True)
                    successful_writebacks.append({
                        "rel_path": rel_path, "src": src, "dst": dst, "type": "dir"
                    })
                else:
                    self._log("警告: 任务 {} 声明的输出文件未产出: {}".format(
                        task_id, rel_path))
            except Exception as e:
                self._log("回写到 staging 失败 ({} -> {}): {}".format(src, dst, str(e)))
                has_failure = True

        # Phase 2: staging 全部成功后，从 staging 两阶段提交到 work_dir
        if has_failure:
            err_msg = "staging 阶段有文件回写失败，保留 tempdir 和 staging 供手动恢复"
            self._log("任务 {} {}".format(task_id, err_msg))
            self._write_writeback_log(task_id, tempdir_path, successful_writebacks, has_failure)
            self.state.update_task(task_id, tempdir_path=None)
            self._log("任务 {} 已从 state 解绑 tempdir 路径，残留文件留在 OS temp 待人工处理".format(task_id))
            return False, err_msg

        # Fix 1.12: 两阶段跨文件原子提交
        # 阶段 2a: 所有 staging 文件 copy2 到 work_dir/<rel>.swh-new-<sid>
        import uuid as _uuid
        sid = _uuid.uuid4().hex[:12]
        prep_items: List[dict] = []  # {"rel_path", "prep_path", "final_path"}
        prep_failure = False
        for wb in successful_writebacks:
            rel_path = wb["rel_path"]
            staged = os.path.join(staging_dir, rel_path)
            final = os.path.join(self.work_dir, rel_path)
            prep_name = rel_path + ".swh-new-" + sid
            prep_path = os.path.join(self.work_dir, prep_name)
            try:
                if os.path.isfile(staged):
                    os.makedirs(os.path.dirname(prep_path), exist_ok=True)
                    shutil.copy2(staged, prep_path)
                    prep_items.append({"rel_path": rel_path,
                                       "prep_path": prep_path,
                                       "final_path": final})
                elif os.path.isdir(staged):
                    # 目录无法用 os.replace 原子移动，直接覆盖
                    if os.path.isdir(final):
                        shutil.copytree(staged, final, dirs_exist_ok=True, symlinks=True)
                    else:
                        shutil.copytree(staged, final, symlinks=True)
                    prep_items.append({"rel_path": rel_path,
                                       "prep_path": None,  # 目录已直接写入
                                       "final_path": final})
            except Exception as e:
                self._log("准备隐藏临时文件失败 ({}): {}".format(rel_path, str(e)))
                prep_failure = True

        if prep_failure:
            # 清理所有准备好的隐藏临时文件
            for item in prep_items:
                if item.get("prep_path") and os.path.exists(item["prep_path"]):
                    try:
                        os.remove(item["prep_path"])
                    except OSError:
                        pass
            err_msg = "两阶段提交准备阶段失败，保留 tempdir 和 staging 供手动恢复"
            self._log("任务 {} {}".format(task_id, err_msg))
            self._write_writeback_log(task_id, tempdir_path, successful_writebacks, True)
            self.state.update_task(task_id, tempdir_path=None)
            return False, err_msg

        # 阶段 2b: 写 writeback-manifest.json（提交点），然后批量 os.replace
        manifest_path = os.path.join(self.mission_dir, "writeback-manifest.json")
        manifest_data = {
            "sid": sid,
            "task_id": task_id,
            "files": [{"rel_path": it["rel_path"],
                       "prep_path": it.get("prep_path"),
                       "final_path": it["final_path"]}
                      for it in prep_items],
        }
        try:
            write_json_atomic(manifest_path, manifest_data)
        except Exception as e:
            self._log("写 writeback-manifest.json 失败 ({}): {}".format(task_id, str(e)))
            # 清理隐藏临时文件
            for item in prep_items:
                if item.get("prep_path") and os.path.exists(item["prep_path"]):
                    try:
                        os.remove(item["prep_path"])
                    except OSError:
                        pass
            err_msg = "写 writeback manifest 失败，保留 tempdir 供手动恢复"
            self._write_writeback_log(task_id, tempdir_path, successful_writebacks, True)
            self.state.update_task(task_id, tempdir_path=None)
            return False, err_msg

        # 批量 os.replace：逐文件原子替换（manifest 存在 → crash 后 resume 可续做）
        # R2 5.1：Windows 跨盘符 os.replace 抛 OSError(EXDEV)，fallback 到 copy2 + remove。
        move_failure = False
        import errno as _errno
        import shutil as _shutil_xv
        for item in prep_items:
            if item.get("prep_path") is None:
                continue  # 目录已直接写入
            try:
                os.makedirs(os.path.dirname(item["final_path"]), exist_ok=True)
                try:
                    os.replace(item["prep_path"], item["final_path"])
                except OSError as e_replace:
                    # EXDEV (跨设备/卷) 在 Windows / Linux 下都用同一 errno 编号
                    is_cross_device = getattr(e_replace, "errno", None) == _errno.EXDEV
                    if not is_cross_device:
                        raise
                    # 跨卷：copy2 保元数据 + 写后删源；非原子但语义等价
                    self._log(
                        "os.replace 跨卷失败，回退到 copy2 + remove: {} -> {}".format(
                            item["prep_path"], item["final_path"]))
                    _shutil_xv.copy2(item["prep_path"], item["final_path"])
                    try:
                        os.remove(item["prep_path"])
                    except OSError:
                        # 源文件无法删不致命（已经成功复制），仅日志
                        self._log("跨卷 fallback 后无法删除源 {}（已成功复制）".format(item["prep_path"]))
            except Exception as e:
                self._log("os.replace 失败 ({} -> {}): {}".format(
                    item["prep_path"], item["final_path"], str(e)))
                move_failure = True

        self._log("任务 {} 回写了 {} 个输出项".format(task_id, len(successful_writebacks)))
        self._write_writeback_log(task_id, tempdir_path, successful_writebacks, move_failure)

        # Phase 3: 清理 staging 和 tempdir
        if move_failure:
            # manifest 保留：resume 时可据此续做剩余 os.replace
            err_msg = "从 staging 移动到最终位置失败，manifest 保留供 resume 续做"
            self._log("任务 {} {}".format(task_id, err_msg))
            self.state.update_task(task_id, tempdir_path=None)
            self._log("任务 {} 已从 state 解绑 tempdir 路径，残留文件留在 OS temp 待人工处理".format(task_id))
            return False, err_msg
        else:
            # 阶段 3: 全部成功 → 删除 manifest（提交完成标志）
            try:
                os.remove(manifest_path)
            except OSError:
                pass
            shutil.rmtree(staging_dir, ignore_errors=True)
            self._safe_rmtree(tempdir_path, task_id)
        return True, ""

    def _resume_writeback_manifest(self, manifest_path: str) -> None:
        """Fix 1.12: resume 时如发现 writeback-manifest.json，续做剩余 os.replace 后删 manifest。

        manifest 内 files 列表的每条记录：
          - prep_path 存在 → 尚未 os.replace，执行之
          - prep_path 不存在 → 已完成（replace 成功 prep_path 被消耗），跳过
          - prep_path 为 None → 目录型，已直接写入，跳过
        """
        try:
            with open(manifest_path, "r", encoding="utf-8") as f:
                manifest = json.load(f)
        except Exception as e:
            self._log("读取 writeback-manifest.json 失败: {}，跳过".format(e))
            return

        sid = manifest.get("sid", "?")
        task_id = manifest.get("task_id", "?")
        files = manifest.get("files", [])
        self._log("发现 writeback-manifest (sid={}, task={}), 续做剩余 {} 个文件".format(
            sid, task_id, len(files)))

        failure_count = manifest.get("_resume_failure_count", 0)
        item_failures = 0
        for item in files:
            prep_path = item.get("prep_path")
            final_path = item.get("final_path")
            if not prep_path or not final_path:
                continue  # 目录型或已完成
            if os.path.exists(prep_path):
                try:
                    os.makedirs(os.path.dirname(final_path), exist_ok=True)
                    os.replace(prep_path, final_path)
                    self._log("manifest resume: {} → {}".format(prep_path, final_path))
                except Exception as e:
                    self._log("manifest resume 替换失败 ({} → {}): {}".format(
                        prep_path, final_path, e))
                    item_failures += 1
            # 若 prep_path 不存在，说明 os.replace 已完成，跳过

        if item_failures > 0:
            # 累计失败次数写回 manifest；超过 3 次重命名为 .corrupt 告警
            failure_count += 1
            if failure_count >= 3:
                corrupt_path = manifest_path + ".corrupt"
                try:
                    os.rename(manifest_path, corrupt_path)
                    self._log(
                        "WARNING: writeback-manifest 连续 {} 次失败，"
                        "已重命名为 .corrupt: {}".format(failure_count, corrupt_path))
                except OSError as rename_err:
                    self._log("重命名 manifest 到 .corrupt 失败: {}".format(rename_err))
                return
            else:
                # 更新失败计数写回 manifest
                try:
                    manifest["_resume_failure_count"] = failure_count
                    with open(manifest_path, "w", encoding="utf-8") as _mf:
                        json.dump(manifest, _mf, ensure_ascii=False)
                    self._log("manifest resume 有失败项，已更新失败计数 ({}/3)".format(
                        failure_count))
                except Exception as write_err:
                    self._log("更新 manifest 失败计数失败: {}".format(write_err))
            return

        try:
            os.remove(manifest_path)
            self._log("writeback-manifest.json 已删除（提交完成）")
        except OSError as e:
            self._log("删除 writeback-manifest.json 失败: {}".format(e))

    def _resume_writeback_from_staging(self, task_id: str, staging_dir: str) -> bool:
        """Fix 1.11: resume 时从残留 staging 目录完成回写到 work_dir。

        遍历 staging_dir 下所有文件，用 os.replace 原子写到 work_dir。
        返回 True 表示全部成功，False 表示有失败。
        """
        has_failure = False
        moved_count = 0
        for root, dirs, files in os.walk(staging_dir):
            for fname in files:
                staged = os.path.join(root, fname)
                try:
                    rel = os.path.relpath(staged, staging_dir)
                except ValueError:
                    # P-ORCH-1.9: Windows 跨盘符时 os.relpath 抛 ValueError，降级用文件名
                    rel = fname
                final = os.path.join(self.work_dir, rel)
                try:
                    os.makedirs(os.path.dirname(final), exist_ok=True)
                    tmp_final = final + ".tmp"
                    shutil.copy2(staged, tmp_final)
                    os.replace(tmp_final, final)
                    moved_count += 1
                except Exception as e:
                    self._log("resume writeback 失败 ({} -> {}): {}".format(
                        staged, final, str(e)))
                    has_failure = True

        if not has_failure:
            shutil.rmtree(staging_dir, ignore_errors=True)
            self._log("任务 {} resume writeback 完成 {} 个文件，staging 已清理".format(
                task_id, moved_count))
        else:
            self._log("任务 {} resume writeback 有 {} 个文件成功，但有失败".format(
                task_id, moved_count))
        return not has_failure

    def _writeback_direct(self, task_id: str, tempdir_path: str, output_files: List[str]) -> bool:
        """降级：直接从 tempdir 回写到 work_dir（staging 创建失败时使用）。

        Fix 1.12: 文件型用 .dst.tmp + os.replace 保证单文件原子性。
        """
        successful_writebacks: List[dict] = []
        has_failure = False

        allowed_work_dir = os.path.realpath(self.work_dir)
        for rel_path in output_files:
            rel_path = rel_path.replace("\\", "/")
            src = os.path.join(tempdir_path, rel_path)
            dst = os.path.join(self.work_dir, rel_path)
            # 1.1: realpath 二次防御 — 确保写入在 work_dir 边界内
            dst_resolved = os.path.realpath(dst)
            if not (dst_resolved.startswith(allowed_work_dir + os.sep) or
                    dst_resolved == allowed_work_dir):
                self._log("path traversal blocked in direct writeback ({}): {}".format(
                    task_id, rel_path))
                has_failure = True
                continue
            try:
                if os.path.isfile(src):
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    # Fix 1.12: 原子写回 — 先写 .tmp 再 os.replace
                    dst_tmp = dst + ".tmp"
                    shutil.copy2(src, dst_tmp)
                    os.replace(dst_tmp, dst)
                    successful_writebacks.append({
                        "rel_path": rel_path, "src": src, "dst": dst, "type": "file"
                    })
                elif os.path.isdir(src):
                    if os.path.isdir(dst):
                        shutil.copytree(src, dst, dirs_exist_ok=True, symlinks=True)
                    else:
                        shutil.copytree(src, dst, symlinks=True)
                    successful_writebacks.append({
                        "rel_path": rel_path, "src": src, "dst": dst, "type": "dir"
                    })
                else:
                    self._log("警告: 任务 {} 声明的输出文件未产出: {}".format(
                        task_id, rel_path))
            except Exception as e:
                self._log("直接回写失败 ({} -> {}): {}".format(src, dst, str(e)))
                has_failure = True

        self._log("任务 {} 直接回写了 {} 个输出项".format(task_id, len(successful_writebacks)))
        self._write_writeback_log(task_id, tempdir_path, successful_writebacks, has_failure)

        if has_failure:
            self._log("任务 {} 有文件回写失败，保留 tempdir: {}".format(task_id, tempdir_path))
        else:
            self._safe_rmtree(tempdir_path, task_id)
        return not has_failure

    def _write_writeback_log(self, task_id: str, tempdir_path: str,
                              successful: List[dict], has_failure: bool) -> None:
        """写入 writeback_log.json 记录回写结果。"""
        try:
            task_dir = os.path.join(self.mission_dir, "tasks", task_id)
            os.makedirs(task_dir, exist_ok=True)
            log_path = os.path.join(task_dir, "writeback_log.json")
            with open(log_path, "w", encoding="utf-8") as f:
                json.dump({
                    "task_id": task_id,
                    "tempdir_path": tempdir_path,
                    "successful": successful,
                    "has_failure": has_failure,
                }, f, ensure_ascii=False, indent=2)
        except Exception as e:
            self._log("写入 writeback_log.json 失败: {}".format(str(e)))

    def _safe_rmtree(self, path: str, task_id: str) -> None:
        """安全删除目录树，失败时仅记录警告。"""
        import stat

        def _handle_remove_readonly(func, fpath, _exc_info_or_exc):
            """Fix 24: 权限不足时尝试 chmod 后重试（处理 Mac .DS_Store 等竞态文件）。"""
            try:
                os.chmod(fpath, stat.S_IRUSR | stat.S_IWUSR | stat.S_IXUSR)
                func(fpath)
            except Exception:
                failed_removals.append(fpath)

        try:
            failed_removals: List[str] = []

            # Python 3.12+ 废弃 onerror，改用 onexc
            if sys.version_info >= (3, 12):
                shutil.rmtree(path, onexc=_handle_remove_readonly)
            else:
                shutil.rmtree(path, onerror=lambda f, p, e: _handle_remove_readonly(f, p, e))

            if failed_removals:
                self._log("警告: 任务 {} 目录有 {} 个文件无法删除".format(
                    task_id, len(failed_removals)))
            else:
                self._log("任务 {} 临时目录已清理".format(task_id))
        except Exception as e:
            self._log("清理目录失败 ({}): {}".format(task_id, str(e)))

    # ------------------------------------------------------------------
    # 死锁检测
    # ------------------------------------------------------------------

    def _detect_and_fail_blocked_tasks(self, state=None) -> int:
        """检测因依赖 FAILED 任务而永远不可达的 PENDING 任务，将其标记为 FAILED。
        返回本次标记的任务数。"""
        if state is None:
            state = self.state.load()
        if not state:
            return 0

        tasks = state.get("tasks", [])
        status_map = {t["id"]: t["status"] for t in tasks}
        failed_count = 0

        for task in tasks:
            if task["status"] != "PENDING":
                continue
            deps = task.get("depends_on", [])
            if not deps:
                continue
            # 检查是否有任何依赖处于 FAILED 状态
            failed_deps = [d for d in deps if status_map.get(d) == "FAILED"]
            if failed_deps:
                tid = task["id"]
                error_msg = "依赖任务已失败: {}".format(", ".join(failed_deps))
                self._log("死锁检测: 任务 {} 因 {} 标记为 FAILED".format(
                    tid, error_msg))
                self.state.update_task(tid, status="FAILED", error=error_msg)
                self.state.append_audit_log({
                    "event": "task_blocked_failed",
                    "task_id": tid,
                    "failed_deps": failed_deps,
                })
                status_map[tid] = "FAILED"  # 更新本地缓存，支持级联检测
                failed_count += 1

        return failed_count

    # ------------------------------------------------------------------
    # Redo guard: independent review of repeated audit -> redo loops
    # ------------------------------------------------------------------

    def _redo_guard_stop_path(self) -> str:
        return os.path.join(self.mission_dir, REDO_GUARD_STOP_FILENAME)

    def _read_redo_guard_stop(self) -> Optional[dict]:
        path = self._redo_guard_stop_path()
        if not os.path.isfile(path):
            return None
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else None
        except (OSError, json.JSONDecodeError):
            return {
                "status": "corrupt",
                "stop_file": path,
                "message": "redo guard stop file exists but cannot be parsed",
            }

    def _should_run_redo_guard(self, task: dict, next_redo_count: int) -> bool:
        if not self.config.get("redo_guard_enabled", True):
            return False
        review_after = int(self.config.get("redo_guard_review_after", 6) or 0)
        detailed_after = int(self.config.get("redo_guard_detailed_after", 10) or 0)
        if review_after <= 0 or next_redo_count <= review_after:
            return False
        if detailed_after > 0 and next_redo_count > detailed_after:
            return True
        last_guard = int(task.get("last_redo_guard_at_count", 0) or 0)
        return last_guard <= review_after

    def _redo_guard_model_effort(self, detailed: bool):
        if detailed:
            tier_def = (self.config.get("tiers", {}) or {}).get("advanced", {}) or {}
            model = tier_def.get("model")
            effort = tier_def.get("effort")
            if model or effort:
                return model, effort, "advanced"
        model, effort, tier = resolve_role_model_effort(self.config, "audit")
        return model, effort, tier

    def _maybe_run_redo_guard(self, task_id: str, next_redo_count: int,
                              audit_result: AuditResult) -> bool:
        """Run redo guard when thresholds are crossed.

        Returns True when the guard stopped the mission and the caller should
        skip normal redo handling.
        """
        task = self.state.get_task(task_id) or {}
        if not self._should_run_redo_guard(task, next_redo_count):
            return False
        if self._shutdown_event.is_set():
            current = self.state.get_task(task_id) or {}
            if current.get("status") == "AUDITING":
                if self._rate_limit_triggered:
                    self.state.update_task(
                        task_id, status="RATE_LIMITED",
                        error="Shutdown by rate limit")
                elif self._redo_guard_triggered or self._read_redo_guard_stop():
                    self.state.update_task(
                        task_id, status="PENDING",
                        error="Shutdown by redo guard")
                else:
                    self.state.update_task(task_id, status="COMPLETED")
            return True

        detailed_after = int(self.config.get("redo_guard_detailed_after", 10) or 0)
        detailed = detailed_after > 0 and next_redo_count > detailed_after
        existing_decision = find_persisted_guard_decision(
            self.mission_dir, task_id, next_redo_count,
            require_completed=False)
        if existing_decision is not None:
            already_counted = int(task.get("last_redo_guard_at_count", 0) or 0) >= next_redo_count
            guard_review_completed = existing_decision.parse_error is None
            if guard_review_completed and not already_counted:
                self.state.update_task(
                    task_id,
                    last_redo_guard_at_count=next_redo_count,
                    redo_guard_review_count=int(task.get("redo_guard_review_count", 0) or 0) + 1,
                )
            self.state.append_audit_log({
                "event": "redo_guard_review_reused",
                "task_id": task_id,
                "redo_count": next_redo_count,
                "detailed": detailed,
                "verdict": existing_decision.verdict,
                "classification": existing_decision.classification,
                "is_blocking_stop": existing_decision.is_blocking_stop,
                "parse_error": existing_decision.parse_error,
                "counted_as_completed": guard_review_completed,
                "artifact_path": existing_decision.artifact_path,
            })
            if existing_decision.is_blocking_stop:
                self._trigger_redo_guard_stop(task_id, existing_decision)
                current = self.state.get_task(task_id) or {}
                if current.get("status") not in ("FAILED", "AUDIT_PASS"):
                    self.state.update_task(
                        task_id,
                        status="FAILED",
                        error="Redo guard stopped mission: {} ({})".format(
                            existing_decision.classification,
                            existing_decision.summary[:200]),
                    )
                return True
            return False

        model, effort, tier = self._redo_guard_model_effort(detailed)
        base_prompt = build_guard_prompt(
            self.mission_dir, self.work_dir, task,
            next_redo_count, audit_result, detailed)
        try:
            max_retries = int(self.config.get("redo_guard_max_retries", 1) or 0)
        except (TypeError, ValueError):
            max_retries = 1
        max_retries = max(0, max_retries)

        guard_dir = os.path.join(self.mission_dir, "guard")
        os.makedirs(guard_dir, exist_ok=True)
        decision = None
        last_result = None
        guard_rate_limited = False
        failure_note = ""
        attempts_used = 0

        for retry_index in range(max_retries + 1):
            attempts_used = retry_index + 1
            if self._shutdown_event.is_set():
                decision = RedoGuardDecision(
                    task_id=task_id,
                    redo_count=next_redo_count,
                    detailed=detailed,
                    verdict="CONTINUE",
                    classification="unclear",
                    summary="Redo guard interrupted by shutdown; normal redo flow is not advanced.",
                    evidence=["shutdown_event set before guard attempt {}".format(attempts_used)],
                    recommended_fix="Resume the mission after the shutdown cause is cleared.",
                    raw_output=(last_result.output_text if last_result else ""),
                    parse_error="interrupted_by_shutdown",
                )
                break
            if self._check_global_agent_limit("audit", task_id=task_id):
                current = self.state.get_task(task_id) or {}
                if current.get("status") == "AUDITING":
                    self.state.update_task(
                        task_id, status="PENDING",
                        error="Global agent run limit reached (redo guard)")
                return True

            retry_suffix = "" if retry_index == 0 else "-retry{}".format(retry_index)
            runner_key = "{}-redo-guard-{}{}".format(
                task_id, next_redo_count, retry_suffix)
            transcript_path = os.path.join(guard_dir, runner_key + ".ndjson")
            heartbeat_path = os.path.join(guard_dir, runner_key + "-heartbeat.json")
            prompt = base_prompt
            if retry_index > 0:
                prompt = (
                    base_prompt
                    + "\n\nPrevious redo guard attempt failed before producing a usable "
                    + "guard verdict. Retry reason: {0}\n".format(failure_note)
                    + "Return exactly one final JSON object matching the schema; "
                    + "do not include examples or prose after it.\n"
                )
            runner = AgentRunner(
                task_id=runner_key,
                prompt=prompt,
                work_dir=self.work_dir,
                allowed_tools=self.config.get("redo_guard_tools", ["Read", "Glob", "Grep"]),
                model=model,
                effort=effort,
                startup_timeout_minutes=self.config.get("startup_timeout_minutes", 3),
                idle_timeout_minutes=self.config.get("idle_timeout_minutes", 10),
                timeout_minutes=self.config.get("redo_guard_timeout_minutes", 30),
                session_id=None,
                fork_session=False,
                name="simple-harness-{}".format(runner_key),
                permission_mode="bypassPermissions",
                transcript_path=transcript_path,
                heartbeat_path=heartbeat_path,
                windowed=self._is_windowed(),
                wt_window_name=self._wt_window_name,
                terminal_launcher=self._terminal_launcher,
                adapter=self.audit_adapter,
                role="audit",
                tier=tier,
                loop_detection_threshold=self.config.get("loop_detection_threshold", 10),
            )

            self.state.append_audit_log({
                "event": "redo_guard_start",
                "task_id": task_id,
                "redo_count": next_redo_count,
                "detailed": detailed,
                "attempt": attempts_used,
                "runner_key": runner_key,
            })
            with self._runners_lock:
                self._active_runners[runner_key] = runner
            try:
                result = runner.run()
            except Exception as exc:
                result = AgentResult(
                    task_id=runner_key,
                    status="FAILED",
                    error="redo guard runner exception: {}".format(exc),
                )
            finally:
                with self._runners_lock:
                    self._active_runners.pop(runner_key, None)
            last_result = result

            guard_rate_limited = bool(getattr(result, "is_rate_limited", False))
            if guard_rate_limited:
                decision = RedoGuardDecision(
                    task_id=task_id,
                    redo_count=next_redo_count,
                    detailed=detailed,
                    verdict="CONTINUE",
                    classification="unclear",
                    summary="Redo guard agent hit rate limit; global cooldown triggered.",
                    evidence=[str(result.rate_limit_message or result.error or result.status)],
                    recommended_fix="Wait for rate-limit cooldown, then resume the mission.",
                    raw_output=result.output_text or "",
                    parse_error="rate_limited",
                )
                break

            if self._shutdown_event.is_set():
                decision = RedoGuardDecision(
                    task_id=task_id,
                    redo_count=next_redo_count,
                    detailed=detailed,
                    verdict="CONTINUE",
                    classification="unclear",
                    summary="Redo guard interrupted by shutdown after agent exit.",
                    evidence=[str(result.error or result.status)],
                    recommended_fix="Resume the mission after the shutdown cause is cleared.",
                    raw_output=result.output_text or "",
                    parse_error="interrupted_by_shutdown",
                )
                break

            if result.status == "SUCCESS":
                parsed = parse_guard_decision(
                    result.output_text or "", task_id, next_redo_count, detailed)
                if not parsed.parse_error:
                    decision = parsed
                    break
                failure_note = parsed.parse_error or "guard verdict parse_error"
                self.state.append_audit_log({
                    "event": "redo_guard_warning",
                    "warning_type": "parse_error",
                    "task_id": task_id,
                    "redo_count": next_redo_count,
                    "attempt": attempts_used,
                    "max_retries": max_retries,
                    "will_retry": retry_index < max_retries,
                    "parse_error": failure_note,
                    "output_excerpt": (result.output_text or "")[:1000],
                })
                if retry_index < max_retries:
                    continue
                parsed.summary = (
                    parsed.summary
                    or "Redo guard output could not be parsed after retries; keep normal redo flow.")
                parsed.evidence = parsed.evidence or [failure_note]
                parsed.recommended_fix = (
                    parsed.recommended_fix
                    or "Review guard transcript and retry after fixing guard output formatting.")
                decision = parsed
                break

            failure_note = str(result.error or result.status)
            self.state.append_audit_log({
                "event": "redo_guard_warning",
                "warning_type": "agent_failure",
                "task_id": task_id,
                "redo_count": next_redo_count,
                "attempt": attempts_used,
                "max_retries": max_retries,
                "will_retry": retry_index < max_retries,
                "status": result.status,
                "error": result.error,
                "stderr_excerpt": (getattr(result, "stderr_output", "") or "")[:1000],
            })
            if retry_index < max_retries:
                continue
            decision = RedoGuardDecision(
                task_id=task_id,
                redo_count=next_redo_count,
                detailed=detailed,
                verdict="CONTINUE",
                classification="unclear",
                summary="Redo guard agent failed after retries; keep normal redo flow.",
                evidence=[failure_note],
                recommended_fix="Review guard transcript and rerun if needed.",
                raw_output=result.output_text or "",
                parse_error=failure_note,
            )
            break

        if decision is None:
            decision = RedoGuardDecision(
                task_id=task_id,
                redo_count=next_redo_count,
                detailed=detailed,
                verdict="CONTINUE",
                classification="unclear",
                summary="Redo guard ended without a decision; keep normal redo flow.",
                evidence=[failure_note or "unknown redo guard failure"],
                recommended_fix="Review guard logs before relying on this guard result.",
                raw_output=(last_result.output_text if last_result else ""),
                parse_error=failure_note or "missing_decision",
            )

        artifact_path = persist_guard_decision(self.mission_dir, decision)
        guard_review_completed = decision.parse_error is None
        if guard_review_completed:
            self.state.update_task(
                task_id,
                last_redo_guard_at_count=next_redo_count,
                redo_guard_review_count=int(task.get("redo_guard_review_count", 0) or 0) + 1,
            )
        self.state.append_audit_log({
            "event": "redo_guard_review",
            "task_id": task_id,
            "redo_count": next_redo_count,
            "detailed": detailed,
            "verdict": decision.verdict,
            "classification": decision.classification,
            "is_blocking_stop": decision.is_blocking_stop,
            "is_rate_limited": guard_rate_limited,
            "attempts_used": attempts_used,
            "max_retries": max_retries,
            "parse_error": decision.parse_error,
            "artifact_path": artifact_path,
        })

        if guard_rate_limited:
            current = self.state.get_task(task_id) or {}
            if current.get("status") == "AUDITING":
                self.state.update_task(
                    task_id,
                    status="RATE_LIMITED",
                    error="Redo guard hit rate limit")
            self._trigger_rate_limit_stop(
                "redo_guard",
                task_id,
                "audit",
                last_result.rate_limit_message if last_result else None,
                parse_adapter=self.audit_adapter,
            )
            return True

        if decision.parse_error == "interrupted_by_shutdown":
            current = self.state.get_task(task_id) or {}
            if current.get("status") == "AUDITING":
                self.state.update_task(
                    task_id,
                    status="COMPLETED",
                    error="Shutdown during redo guard")
            return True

        if decision.is_blocking_stop:
            self._trigger_redo_guard_stop(task_id, decision)
            current = self.state.get_task(task_id) or {}
            if current.get("status") not in ("FAILED", "AUDIT_PASS"):
                self.state.update_task(
                    task_id,
                    status="FAILED",
                    error="Redo guard stopped mission: {} ({})".format(
                        decision.classification, decision.summary[:200]),
                )
            return True
        return False

    def _trigger_redo_guard_stop(self, task_id: str,
                                 decision: RedoGuardDecision) -> None:
        """Persist guard stop details and request global shutdown."""
        path = self._redo_guard_stop_path()
        payload = {
            "triggered_at": time.time(),
            "triggered_at_iso": MissionState._now_iso(),
            "source_task_id": task_id,
            "reason": "redo_guard",
            "decision": decision.to_dict(),
            "message": (
                "Redo guard found an evidence-backed {} and stopped all tasks. "
                "See guard artifacts for the proposed fix."
            ).format(decision.classification),
        }
        try:
            write_json_exclusive(path, payload)
        except OSError as e:
            self._log("写入 redo guard stop 文件失败: {}".format(e))
            self.state.append_audit_log({
                "event": "redo_guard_stop_write_failed",
                "task_id": task_id,
                "classification": decision.classification,
                "artifact_path": decision.artifact_path,
                "error": str(e),
            })
            raise
        self._redo_guard_triggered = True
        self._shutdown_event.set()
        self.state.append_audit_log({
            "event": "redo_guard_abort",
            "task_id": task_id,
            "classification": decision.classification,
            "artifact_path": decision.artifact_path,
            "recommended_fix": decision.recommended_fix,
        })

    # ------------------------------------------------------------------
    # Rate Limit 全局冷却
    # ------------------------------------------------------------------

    def _rate_limit_stop_path(self) -> str:
        return os.path.join(self.mission_dir, RATE_LIMIT_STOP_FILENAME)

    def _cooldown_hours(self) -> float:
        """读取 config.rate_limit_cooldown_hours；支持 int/float/数字字符串。
        非法值或 <=0 回退默认；超过 MAX 上限则截断。上限用来避免误配置把
        mission 锁死（例如手误写成 10000 小时）。"""
        raw = self.config.get("rate_limit_cooldown_hours",
                              DEFAULT_RATE_LIMIT_COOLDOWN_HOURS)
        try:
            hours = float(raw)
        except (TypeError, ValueError):
            hours = float(DEFAULT_RATE_LIMIT_COOLDOWN_HOURS)
        if hours <= 0:
            hours = float(DEFAULT_RATE_LIMIT_COOLDOWN_HOURS)
        if hours > MAX_RATE_LIMIT_COOLDOWN_HOURS:
            self._log(
                "rate_limit_cooldown_hours={} 超出上限 {}h，已截断".format(
                    hours, MAX_RATE_LIMIT_COOLDOWN_HOURS))
            hours = float(MAX_RATE_LIMIT_COOLDOWN_HOURS)
        return hours

    def _trigger_rate_limit_stop(self, source_phase: str,
                                  source_task_id: Optional[str],
                                  agent_role: str,
                                  rate_limit_message: Optional[str] = None,
                                  parse_adapter: Optional[CliAdapter] = None) -> None:
        """任一 agent 触发 rate limit 时原子化写入全局冷却文件并立即 shutdown。
        使用 O_CREAT|O_EXCL 保证首位写入者胜出，避免多线程/多进程竞争时
        冷却起点被后续触发者刷新延长。

        若 `rate_limit_message` 含可解析的重置时刻（如 "resets 12:50pm (Asia/Shanghai)"），
        则 `cooldown_until` 取解析值 + 安全缓冲；否则回退到 `cooldown_hours` 计算。
        """
        # 进程内先拿锁，避免同一进程中的多个线程同时走到 os.open。
        with self._rate_limit_lock:
            # Fix 1.13: 幂等短路 — 已触发则直接返回（文件已存在，shutdown 已 set）
            if self._rate_limit_triggered:
                return

            path = self._rate_limit_stop_path()
            hours = self._cooldown_hours()
            now = time.time()

            parsed_reset: Optional[float] = None
            if rate_limit_message:
                try:
                    reset_adapter = parse_adapter or self.adapter
                    parsed_reset = reset_adapter.parse_rate_limit_reset(
                        rate_limit_message, now=now)
                except Exception as e:  # adapter 未实现或解析异常：降级到时长冷却
                    self._log("parse_rate_limit_reset 异常: {}".format(e))
                    parsed_reset = None

            # 安全缓冲：服务器时钟/客户端时钟偏差 + 过渡时间；默认 120 秒。
            buffer_sec = float(self.config.get(
                "rate_limit_reset_buffer_sec", 120))

            if parsed_reset and parsed_reset > now:
                cooldown_until = parsed_reset + buffer_sec
                reset_source = "parsed"
                # 保险：对极端长度的 parsed 值做上限截断（防止脑残输入锁死 mission）
                max_until = now + MAX_RATE_LIMIT_COOLDOWN_HOURS * 3600
                if cooldown_until > max_until:
                    cooldown_until = max_until
                    reset_source = "parsed_clamped"
            else:
                cooldown_until = now + hours * 3600
                reset_source = "config_fallback"

            payload = {
                "triggered_at": now,
                "triggered_at_iso": MissionState._now_iso(),
                "cooldown_hours": hours,
                "cooldown_until": cooldown_until,
                "source_phase": source_phase,
                "source_task_id": source_task_id,
                "agent_role": agent_role,
                "rate_limit_message": (rate_limit_message or "")[:500],
                "reset_source": reset_source,
                "reset_buffer_sec": buffer_sec if reset_source.startswith("parsed") else 0,
                "resume_count": 0,
            }
            try:
                created = write_json_exclusive(path, payload)
            except OSError as e:
                # Fix 1.13: 磁盘失败 — 不 set shutdown（冷却标记不存在）
                # 让上层任务走 RATE_LIMITED 但 _post_execution 不会误判为短冷却
                self._log("创建 rate limit 冷却标记失败: {}".format(str(e)))
                raise

            if not created:
                self._rate_limit_triggered = True
                self._shutdown_event.set()
                return

            # Fix 1.13: 文件写成功后才设 shutdown 标志，避免磁盘失败时误判已有冷却
            self._rate_limit_triggered = True
            self._shutdown_event.set()
            remaining = max(0, cooldown_until - now)
            self._log(
                "已写入全局 rate limit 冷却标记 [{}]: 剩余 {:.0f}s ({})".format(
                    reset_source, remaining, path))

    def _read_rate_limit_stop(self) -> Optional[dict]:
        """读取冷却标记文件。
        - 文件不存在 → 返回 None（无冷却）。
        - 文件损坏或字段非法 → 抛出 RuntimeError 让调用方拒绝执行。
          这里不能静默忽略：忽略意味着 cooldown_until 读取失败后冷却期
          被跳过，相当于 rate limit 保护形同虚设。"""
        path = self._rate_limit_stop_path()
        if not os.path.isfile(path):
            return None
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            raise RuntimeError(
                "rate limit 冷却标记文件损坏: {} ({}). "
                "请人工检查文件内容并在确认安全后使用 --phase clear-rate-limit 清除。"
                .format(path, str(e)))
        if not isinstance(data, dict) or "cooldown_until" not in data:
            raise RuntimeError(
                "rate limit 冷却标记文件字段缺失或类型异常: {}。"
                "请人工检查并使用 --phase clear-rate-limit 清除后重试。"
                .format(path))
        try:
            float(data.get("cooldown_until"))
        except (TypeError, ValueError):
            raise RuntimeError(
                "rate limit 冷却标记 cooldown_until 非数字: {}"
                .format(path))
        return data

    def _check_rate_limit_cooldown(self) -> Optional[dict]:
        """供 execute/resume 开始时调用：
          - 返回 dict 表示仍在冷却期或标记文件损坏，调用方应立即 _output 并退出
          - 返回 None 表示无冷却或冷却已过期（过期时顺便清理标记文件）
        """
        try:
            data = self._read_rate_limit_stop()
        except RuntimeError as e:
            # 标记文件损坏：绝不能当作"无冷却"继续执行，否则 rate limit 保护失效
            return {
                "status": "rate_limit_cooldown_corrupt",
                "message": str(e),
                "stop_file": self._rate_limit_stop_path(),
            }
        if not data:
            return None
        now = time.time()
        cooldown_until = float(data.get("cooldown_until", 0) or 0)
        if now < cooldown_until:
            remaining = int(cooldown_until - now)
            return {
                "status": "rate_limit_cooldown",
                "message": (
                    "检测到 rate limit 冷却期，拒绝执行；还需等待 {} 秒后重试，"
                    "或使用 --phase clear-rate-limit 强制清除。"
                ).format(remaining),
                "remaining_seconds": remaining,
                "cooldown_hours": data.get("cooldown_hours"),
                "triggered_at_iso": data.get("triggered_at_iso"),
                "source_phase": data.get("source_phase"),
                "source_task_id": data.get("source_task_id"),
                "agent_role": data.get("agent_role"),
                "stop_file": self._rate_limit_stop_path(),
            }
        # 冷却期已过，清理标记文件
        try:
            os.remove(self._rate_limit_stop_path())
            self._log("rate limit 冷却期已过，清理标记文件")
        except OSError:
            pass
        return None

    def _phase_clear_rate_limit(self, task_id: Optional[str] = None) -> None:
        """人工后门：强制清除 rate limit 冷却标记。"""
        path = self._rate_limit_stop_path()
        existed = os.path.isfile(path)
        if existed:
            try:
                os.remove(path)
                self._log("已强制清除 rate limit 冷却标记: {}".format(path))
            except OSError as e:
                self._output({
                    "phase": "clear-rate-limit",
                    "status": "error",
                    "message": "删除冷却标记失败: {}".format(str(e)),
                    "stop_file": path,
                })
                return
        self._output({
            "phase": "clear-rate-limit",
            "status": "cleared" if existed else "no_cooldown",
            "stop_file": path,
        })

    def _phase_clear_redo_guard(self, task_id: Optional[str] = None) -> None:
        """Manual recovery after the operator has reviewed/fixed a redo guard stop."""
        path = self._redo_guard_stop_path()
        data = self._read_redo_guard_stop()
        existed = os.path.isfile(path)
        source_task_id = task_id or ((data or {}).get("source_task_id")
                                     if isinstance(data, dict) else None)
        reset_task = False

        if existed:
            try:
                os.remove(path)
                self._log("已清除 redo guard stop 文件: {}".format(path))
            except OSError as e:
                self._output({
                    "phase": "clear-redo-guard",
                    "status": "error",
                    "message": "删除 redo guard stop 文件失败: {}".format(str(e)),
                    "stop_file": path,
                })
                return

        tmp_removed = cleanup_guard_tmp_files(self.mission_dir)

        if source_task_id and self.state.load():
            task = self.state.get_task(source_task_id)
            if (task and task.get("status") == "FAILED"
                    and "Redo guard stopped mission" in (task.get("error") or "")):
                self.state.reset_task_to_pending(source_task_id)
                reset_task = True
                self._log("已将 redo guard 源任务 {} 重置为 PENDING".format(source_task_id))

        self._redo_guard_triggered = False
        self._output({
            "phase": "clear-redo-guard",
            "status": "cleared" if existed else "no_guard_stop",
            "stop_file": path,
            "source_task_id": source_task_id,
            "source_task_reset": reset_task,
            "tmp_removed": tmp_removed,
        })

    # ------------------------------------------------------------------
    # 1.4: Phase reaudit — 已通过任务用新标准重审
    # ------------------------------------------------------------------

    def _phase_reaudit(self, task_id: Optional[str] = None,
                       task_ids: Optional[List[str]] = None,
                       all_passed: bool = False) -> None:
        """重审入口：将 AUDIT_PASS 任务归档旧 verdict 后重新触发审计。

        支持三种筛选方式（互斥，优先级 task_id > task_ids > all_passed）：
          --task-id <id>         单任务
          --task-ids id1,id2,…   批量
          --all-passed           全部 AUDIT_PASS 任务

        流程：
          1. 收集目标任务列表（必须是 AUDIT_PASS 状态）
          2. 对每个任务：归档旧审计文件 → 转为 COMPLETED → 清 audit_retry_count
          3. 批量触发审计（与 _phase_resume 的审计路径相同）
        """
        state = self.state.load()
        if not state:
            self._output({"error": "未找到 mission.json", "path": self.mission_dir})
            sys.exit(1)

        all_tasks = state.get("tasks", [])

        # --- 收集目标任务 ---
        target_ids: List[str] = []
        if task_id:
            target_ids = [task_id]
        elif task_ids:
            target_ids = task_ids
        elif all_passed:
            target_ids = [t["id"] for t in all_tasks if t.get("status") == "AUDIT_PASS"]
        else:
            self._output({
                "error": "reaudit 需要指定 --task-id / --task-ids / --all-passed 之一",
            })
            sys.exit(2)

        if not target_ids:
            self._output({"phase": "reaudit", "status": "nothing_to_reaudit"})
            return

        # --- 验证任务存在且均为 AUDIT_PASS ---
        task_map = {t["id"]: t for t in all_tasks}
        invalid = []
        for tid in target_ids:
            t = task_map.get(tid)
            if t is None:
                invalid.append("{}: 不存在".format(tid))
            elif t.get("status") != "AUDIT_PASS":
                invalid.append("{}: 状态为 {}（非 AUDIT_PASS）".format(tid, t.get("status")))
        if invalid:
            self._output({
                "error": "reaudit 目标任务不合法",
                "invalid": invalid,
            })
            sys.exit(3)

        # --- 归档旧审计文件并重置状态 ---
        import datetime as _dt_mod
        archived: List[str] = []
        for tid in target_ids:
            task_dir = os.path.join(self.mission_dir, "tasks", tid)
            attempts_dir = os.path.join(task_dir, "attempts")
            os.makedirs(attempts_dir, exist_ok=True)

            # 找下一个归档序号
            ts = _dt_mod.datetime.now().strftime("%Y%m%dT%H%M%S")
            existing = [d for d in os.listdir(attempts_dir)
                        if os.path.isdir(os.path.join(attempts_dir, d))]
            n = len(existing) + 1
            archive_name = "{:03d}-reaudit-{}".format(n, ts)
            archive_path = os.path.join(attempts_dir, archive_name)
            os.makedirs(archive_path, exist_ok=True)

            # 将旧 audit_verdict.json / audit.md 移入归档
            for fname in ("audit_verdict.json", "audit.md"):
                src = os.path.join(task_dir, fname)
                if os.path.isfile(src):
                    try:
                        shutil.move(src, os.path.join(archive_path, fname))
                        self._log("已归档 {}/{} → {}".format(tid, fname, archive_name))
                    except OSError as e:
                        self._log("归档 {}/{} 失败: {}".format(tid, fname, e))

            # 同时清除 current_feedback.md（旧反馈不应污染新审计）
            fb_path = os.path.join(task_dir, "current_feedback.md")
            if os.path.isfile(fb_path):
                try:
                    os.remove(fb_path)
                except OSError:
                    pass

            # 状态 AUDIT_PASS → COMPLETED，清 audit_retry_count
            try:
                self.state.update_task(tid, status="COMPLETED",
                                       audit_retry_count=0)
                archived.append(tid)
                self.state.append_audit_log({
                    "event": "reaudit_reset",
                    "task_id": tid,
                    "archive": archive_name,
                })
                self._log("任务 {} 已重置为 COMPLETED，等待重审".format(tid))
            except (ValueError, KeyError) as e:
                self._log("重置任务 {} 失败: {}".format(tid, e))

        if not archived:
            self._output({"phase": "reaudit", "status": "no_tasks_reset"})
            return

        self._output({"phase": "reaudit", "status": "queued", "tasks": archived})

        # --- 启动审计 ---
        max_audit = self.config.get("max_audit_concurrency", 3)
        audit_executor = ThreadPoolExecutor(
            max_workers=max_audit, thread_name_prefix="reaudit")
        audit_futures = []
        self._shutdown_event.clear()
        for tid in archived:
            af = audit_executor.submit(self._audit_task, tid)
            audit_futures.append(af)
        for af in audit_futures:
            try:
                af.result(timeout=1800)
            except Exception as e:
                self._log("重审异常: {}".format(str(e)))
        audit_executor.shutdown(wait=True)

        # 输出结果摘要
        results = {}
        for tid in archived:
            t = self.state.get_task(tid)
            results[tid] = t.get("status") if t else "UNKNOWN"
        self._output({"phase": "reaudit", "status": "done", "results": results})

    # ------------------------------------------------------------------
    # 信号处理
    # ------------------------------------------------------------------

    def _signal_handler(self, signum: int, frame) -> None:
        """SIGINT/SIGTERM 处理器，设置 shutdown 标志。"""
        self._log("收到信号 {}，请求停止...".format(signum))
        self._shutdown_event.set()

    def _kill_all_running_agents(self) -> None:
        """立即终止所有正在运行的 agent 子进程（用于 rate limit 全局中断）。"""
        with self._runners_lock:
            runners_snapshot = list(self._active_runners.items())
            self._active_runners.clear()
        for tid, runner in runners_snapshot:
            self._log("终止 agent: {}".format(tid))
            try:
                runner.terminate()
            except Exception as e:
                self._log("终止 agent {} 失败: {}".format(tid, str(e)))

    def _mark_running_tasks_as_rate_limited(self) -> None:
        """将所有 RUNNING / AUDITING / WRITEBACK_PENDING 状态的任务标记为 RATE_LIMITED（保留 session_id）。
        2.3: 同时处理 AUDITING，避免 rate-limit 期间任务留在 AUDITING 导致 resume 走重审路径。
        Fix 2.1: 同时处理 WRITEBACK_PENDING — 否则 rate-limit 触发时若任务正处于回写阶段，
        任务会卡在 WRITEBACK_PENDING，后续 resume 被冷却检查直接 return,无法恢复。"""
        state = self.state.load()
        if not state:
            return
        for task in state.get("tasks", []):
            if task["status"] in ("RUNNING", "AUDITING", "WRITEBACK_PENDING"):
                try:
                    self.state.update_task(
                        task["id"], status="RATE_LIMITED",
                        error="Rate limited (global shutdown)")
                except ValueError:
                    pass  # 状态转换可能已经发生

    def _mark_running_tasks_as_guard_stopped(self) -> None:
        """Guard stop preserves progress by returning active tasks to PENDING.

        The task that produced the blocking guard finding is marked FAILED by
        _maybe_run_redo_guard. Other active tasks were killed mid-run, so they
        are left resumable instead of being mislabeled RATE_LIMITED.
        """
        state = self.state.load()
        if not state:
            return
        for task in state.get("tasks", []):
            if task["status"] in ("RUNNING", "AUDITING", "WRITEBACK_PENDING"):
                try:
                    self.state.update_task(
                        task["id"], status="PENDING",
                        error="Stopped by redo guard; progress preserved for review")
                except ValueError:
                    pass

    # ------------------------------------------------------------------
    # P1: 前置校验 — Phase 1-3 文档必须存在且非空
    # ------------------------------------------------------------------

    def _validate_prerequisites(self) -> List[str]:
        """校验 Phase 1-3 的前置文档。返回错误列表，空列表表示通过。"""
        errors: List[str] = []

        required_files = [
            ("requirements/requirement.md", "Phase 1 需求文档"),
            ("acceptance/criteria.md", "Phase 2 验收标准"),
            ("acceptance/iron-rules.md", "Phase 2 铁律文档"),
            ("tasks/shared-context.md", "Phase 3 公共上下文"),
        ]

        for rel_path, desc in required_files:
            full_path = os.path.join(self.mission_dir, rel_path)
            if not os.path.isfile(full_path):
                errors.append("{} 不存在: {}".format(desc, rel_path))
            else:
                try:
                    with open(full_path, "r", encoding="utf-8") as f:
                        content = f.read().strip()
                    if not content:
                        # 1.9: iron-rules.md 为空时自动写入占位符
                        if rel_path == "acceptance/iron-rules.md":
                            allow_empty = self.config.get("allow_empty_iron_rules", True)
                            if allow_empty:
                                _placeholder = (
                                    "# 铁律\n"
                                    "无额外铁律。审计仅依据 criteria.md 与 objectives.md（如有）。\n"
                                )
                                try:
                                    with open(full_path, "w", encoding="utf-8") as _wf:
                                        _wf.write(_placeholder)
                                    self._log(
                                        "iron-rules.md 为空，已自动写入占位符内容")
                                except IOError as _ie:
                                    errors.append("iron-rules.md 写入占位符失败: {}".format(_ie))
                            else:
                                errors.append("{} 为空: {}".format(desc, rel_path))
                        elif rel_path == "tasks/shared-context.md":
                            # P-PLAN-1.3: shared-context.md 存在即可，允许为空
                            pass
                        else:
                            errors.append("{} 为空: {}".format(desc, rel_path))
                except IOError as e:
                    errors.append("{} 读取失败: {}".format(desc, str(e)))

        # 检查至少有一个 task 的 context.md
        state = self.state.load()
        if state:
            tasks = state.get("tasks", [])
            if not tasks:
                errors.append("Phase 3 任务列表为空，没有注册任何任务")
            else:
                for task in tasks:
                    tid = task["id"]
                    ctx_path = os.path.join(
                        self.mission_dir, "tasks", tid, "context.md"
                    )
                    if not os.path.isfile(ctx_path):
                        errors.append("任务 {} 缺少 context.md".format(tid))
                    else:
                        try:
                            with open(ctx_path, "r", encoding="utf-8") as f:
                                content = f.read().strip()
                            if not content:
                                errors.append("任务 {} 的 context.md 为空".format(tid))
                        except IOError:
                            errors.append("任务 {} 的 context.md 读取失败".format(tid))

        # 1.8: 强化文档内容校验（除非调试模式绕过）
        if not self.config.get("_skip_doc_validation", False):
            doc_errors = self._validate_documents()
            errors.extend(doc_errors)

        if errors:
            for e in errors:
                self._log("校验失败: {}".format(e))
        else:
            self._log("前置校验通过")

        # A4: 文档内容结构校验（warning 级别，不阻塞执行）
        self._validate_doc_structure()

        return errors

    # 1.8: 占位符黑名单
    _PLACEHOLDER_TOKENS = frozenset([
        "TODO", "待补充", "待确认", "todo", "FIXME", "xxx", "...",
    ])
    # 1.8: 验收方式关键词（criteria 每条必须含其一）
    # "验证" 是常用动词（"验证 X 通过"、"验证字段非空"等），单独形式必须收录，
    # 否则用户写 "验证 ..." 开头的 bullet 会全军覆没——之前因此被卡过。
    _CRITERIA_VERIFY_KEYWORDS = frozenset([
        "验证", "验证方式", "如何验证", "检查点", "通过条件", "verify",
        "验收", "校验", "检查", "测试", "断言",
    ])

    def _validate_documents(self) -> List[str]:
        """1.8: 强化前置文档内容校验。返回错误列表（空=通过）。

        校验项：
          1. criteria.md 必须 ≥ N 条标准（默认 N=2）
          2. criteria.md 每条标准必须含验证关键词之一
          3. requirement.md 必须含 ## 目标 与 ## 范围 两个非空 section
          4. 任意文件中占位符词出现率 > 30% 时拒绝
        """
        errors: List[str] = []

        # --- helper: 统计占位符占比 ---
        def _placeholder_ratio(text: str) -> float:
            words = re.findall(r'\S+', text)
            if not words:
                return 0.0
            # R3 P-PLAN-3.6: 按“非字母/数字/下划线/中文”边界命中占位符，覆盖
            # `（TODO）实现` `*待确认*` `TODO:` 等形式，同时避免 `xxx_model`
            # / `TODOING` / `待确认事项` 这类普通词被子串匹配误判。
            boundary = r"(?<![A-Za-z0-9_\u4e00-\u9fff]){}(?![A-Za-z0-9_\u4e00-\u9fff])"
            token_patterns = [
                re.compile(boundary.format(re.escape(t)))
                for t in self._PLACEHOLDER_TOKENS
                if t != "..."
            ]
            count = sum(
                1 for w in words
                if (any(p.search(w) for p in token_patterns)
                    or re.fullmatch(r"[.。…]{3,}", w.strip()))
            )
            return count / len(words)

        def _markdown_section(text: str, heading: str) -> Optional[str]:
            """Return a level-2 markdown section body without consuming next heading."""
            match = re.search(
                r'(?ms)^##\s+{}\s*$\n?(.*?)(?=^##\s+|\Z)'.format(
                    re.escape(heading)),
                text,
            )
            return match.group(1) if match else None

        def _criteria_text_for_items(text: str) -> str:
            """Exclude non-criteria bookkeeping sections from item validation."""
            return re.sub(
                r'(?ms)^##\s+确认记录\s*$\n?.*?(?=^##\s+|\Z)',
                '',
                text,
            )

        # --- 1.8a: criteria.md 内容校验 ---
        criteria_path = os.path.join(self.mission_dir, "acceptance", "criteria.md")
        if os.path.isfile(criteria_path):
            try:
                with open(criteria_path, "r", encoding="utf-8") as f:
                    criteria_text = f.read()
            except IOError:
                criteria_text = ""

            if criteria_text.strip():
                # 占位符检测
                ratio = _placeholder_ratio(criteria_text)
                if ratio > 0.30:
                    errors.append(
                        "criteria.md 占位符词（TODO/待补充/...等）出现率 {:.0f}% 超过 30%，"
                        "请补全具体验收标准（修复建议：将 TODO/待补充 替换为实际标准内容）".format(
                            ratio * 100))

                criteria_items_text = _criteria_text_for_items(criteria_text)
                # 提取列表条目（编号或 bullet）
                items = re.findall(
                    r'(?:^|\n)\s*(?:\d+[.)]\s+|[-*]\s+)(.+)', criteria_items_text)
                min_count = self.config.get("criteria_min_count", 2)
                if len(items) < min_count:
                    errors.append(
                        "criteria.md 仅有 {} 条可识别的标准（要求 ≥ {} 条）。"
                        "每条标准应以数字序号或 - / * 开头".format(len(items), min_count))
                else:
                    # 每条必须含验证关键词
                    missing_verify: List[str] = []
                    for item in items:
                        has_kw = any(kw in item for kw in self._CRITERIA_VERIFY_KEYWORDS)
                        if not has_kw:
                            missing_verify.append(item.strip()[:60])
                    if missing_verify:
                        errors.append(
                            "criteria.md 以下标准缺少验证方式描述"
                            "（需含[验证方式/如何验证/检查点/通过条件/verify/验收/校验/检查/测试/断言]之一）：\n"
                            + "\n".join("  - {}".format(s) for s in missing_verify[:5]))

        # --- 1.8b: requirement.md 结构校验（阻塞级） ---
        req_path = os.path.join(self.mission_dir, "requirements", "requirement.md")
        if os.path.isfile(req_path):
            try:
                with open(req_path, "r", encoding="utf-8") as f:
                    req_text = f.read()
            except IOError:
                req_text = ""

            if req_text.strip():
                ratio = _placeholder_ratio(req_text)
                if ratio > 0.30:
                    errors.append(
                        "requirement.md 占位符词出现率 {:.0f}% 超过 30%，"
                        "请补全需求内容（修复建议：完善 ## 目标 和 ## 范围 两个 section）".format(
                            ratio * 100))

                goal_body = _markdown_section(req_text, "目标")
                scope_body = _markdown_section(req_text, "范围")
                has_goal = goal_body is not None
                has_scope = scope_body is not None

                # 检查 section 存在且非空
                if not has_goal:
                    errors.append(
                        "requirement.md 缺少 '## 目标' section（修复建议：添加 ## 目标 标题及具体内容）")
                elif not goal_body.strip():
                    errors.append("requirement.md 中 '## 目标' section 内容为空")

                if not has_scope:
                    errors.append(
                        "requirement.md 缺少 '## 范围' section（修复建议：添加 ## 范围 标题及具体内容）")
                elif not scope_body.strip():
                    errors.append("requirement.md 中 '## 范围' section 内容为空")

        # --- P-PLAN-1.4: iron-rules.md 占位符密度检测 ---
        _IRON_RULES_PLACEHOLDER = (
            "# 铁律\n"
            "无额外铁律。审计仅依据 criteria.md 与 objectives.md（如有）。\n"
        )
        iron_path = os.path.join(self.mission_dir, "acceptance", "iron-rules.md")
        if os.path.isfile(iron_path):
            try:
                with open(iron_path, "r", encoding="utf-8") as f:
                    iron_text = f.read()
            except IOError:
                iron_text = ""
            if iron_text.strip() and iron_text.strip() != _IRON_RULES_PLACEHOLDER.strip():
                # 非自动模板内容，做占位符密度检测
                ratio = _placeholder_ratio(iron_text)
                allow_empty = self.config.get("allow_empty_iron_rules", True)
                if ratio > 0.30:
                    if not allow_empty:
                        errors.append(
                            "iron-rules.md 占位符词出现率 {:.0f}% 超过 30%，"
                            "请补全铁律内容（修复建议：将 TODO/待补充 替换为实际铁律）".format(
                                ratio * 100))
                    else:
                        sys.stderr.write(
                            "[orchestrator] WARNING: iron-rules.md 占位符词出现率 {:.0f}%，"
                            "铁律质量存疑\n".format(ratio * 100))
                        sys.stderr.flush()
                        # 记录质量存疑标记到 mission.json
                        try:
                            def _set_iq(state):
                                state["iron_rules_quality"] = "questionable"
                                return state
                            self.state._read_modify_write(_set_iq)
                        except Exception:
                            pass

        return errors

    def _validate_doc_structure(self) -> None:
        """A4: 校验 Phase 1-3 文档的内容结构（warning 级别）。
        检查关键 section 是否存在，帮助发现 LLM 生成的不完整文档。"""

        # requirement.md: 应包含 ## 目标 和 ## 范围
        req_content = self._read_file("requirements/requirement.md")
        if req_content:
            has_goal = bool(re.search(r'^##\s+目标', req_content, re.MULTILINE))
            has_scope = bool(re.search(r'^##\s+范围', req_content, re.MULTILINE))
            if not has_goal:
                self._log("格式警告: requirement.md 缺少 '## 目标' section")
            if not has_scope:
                self._log("格式警告: requirement.md 缺少 '## 范围' section")

        # criteria.md: 应包含编号列表
        criteria_content = self._read_file("acceptance/criteria.md")
        if criteria_content:
            has_numbered = bool(re.search(r'^\d+[.)]\s+', criteria_content, re.MULTILINE))
            has_bullet = bool(re.search(r'^[-*]\s+', criteria_content, re.MULTILINE))
            if not has_numbered and not has_bullet:
                self._log("格式警告: criteria.md 缺少编号或列表项，验收标准应以列表形式呈现")

        # context.md: 应包含 ## 目标 和 ## 预期产出
        state = self.state.load()
        if state:
            for task in state.get("tasks", []):
                tid = task["id"]
                ctx_content = self._read_file("tasks/{}/context.md".format(tid))
                if ctx_content:
                    has_goal = bool(re.search(r'^##\s+目标', ctx_content, re.MULTILINE))
                    has_output = bool(re.search(
                        r'^##\s+(预期产出|输出|产出|Output)', ctx_content, re.MULTILINE))
                    if not has_goal:
                        self._log("格式警告: 任务 {} 的 context.md 缺少 '## 目标' section".format(tid))
                    if not has_output:
                        self._log("格式警告: 任务 {} 的 context.md 缺少 '## 预期产出' section".format(tid))

    # ------------------------------------------------------------------
    # P3: 上下文大小校验
    # ------------------------------------------------------------------

    def _validate_context_sizes(self) -> None:
        """检查每个 task 的上下文大小，超过阈值输出警告。

        R2 4.3：除 worker prompt 的 shared+task context 外，再统计审计 prompt 的潜在体积
          （iron-rules + criteria + objectives + custom-criteria + discovered-criteria），
          这些文件在 audit prompt 中均被引用，超大时会触发审计 prompt 截断丢失结构。
        R2 6.1：默认阈值 30000 = MAX_PROMPT_CHARS(100000) 的 30%，避免 5000 触发率过高
          产生告警疲劳；上限 ≥30000 才有实际拆分价值。
        """
        state = self.state.load()
        if not state:
            return

        shared_ctx = self._read_file("tasks/shared-context.md")
        shared_size = len(shared_ctx)

        # R2 4.3：审计 prompt 共享文件的体积
        audit_files = {
            "iron-rules.md": "acceptance/iron-rules.md",
            "criteria.md": "acceptance/criteria.md",
            "objectives.md": "acceptance/objectives.md",
            "custom-criteria.md": "acceptance/custom-criteria.md",
            "discovered-criteria.md": "acceptance/discovered-criteria.md",
        }
        audit_total = 0
        audit_breakdown = {}
        for label, rel in audit_files.items():
            sz = len(self._read_file(rel))
            if sz > 0:
                audit_breakdown[label] = sz
                audit_total += sz

        # R2 4.3：discovered-criteria.md 单独警戒线，超过 20000 字符提示治理
        dc_size = audit_breakdown.get("discovered-criteria.md", 0)
        if dc_size > 20000:
            self._log(
                "警告: discovered-criteria.md 已达 {} 字符，建议人工归并到 criteria.md "
                "以避免 audit prompt 触发截断（详见 R2 4.1）".format(dc_size)
            )

        warn_threshold = self.config.get("context_size_warn_threshold", 30000)

        for task in state.get("tasks", []):
            tid = task["id"]
            task_ctx = self._read_file("tasks/{}/context.md".format(tid))
            ac_size = len(task.get("acceptance_criteria", "") or "")
            total_size = shared_size + len(task_ctx)
            # P-PLAN-1.8: 审计 prompt 预估体积含 acceptance_criteria
            audit_estimate = total_size + audit_total + ac_size

            if total_size > warn_threshold:
                self._log(
                    "警告: 任务 {} 的 worker 上下文总大小 {} 字符 "
                    "(shared: {} + task: {})，超过 {} 阈值。"
                    "考虑进一步拆分以避免 agent 效率下降。".format(
                        tid, total_size, shared_size, len(task_ctx),
                        warn_threshold,
                    )
                )
            # R2 4.3：audit prompt 预估体积超 80% MAX_AUDIT_PROMPT_CHARS（约 64000）
            audit_warn = int(self.config.get("audit_context_size_warn_threshold", 64000))
            if audit_estimate > audit_warn:
                self._log(
                    "警告: 任务 {} 的 audit prompt 预估体积 {} 字符（含 {} 字符审计共享文件）"
                    "超过 {} 字符阈值，可能触发结构感知截断。".format(
                        tid, audit_estimate, audit_total, audit_warn)
                )

    def _update_hook_state(self) -> None:
        """更新 SessionStart hook 状态。"""
        try:
            hook_script = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "hooks", "mission_state.py"
            )
            if os.path.isfile(hook_script):
                incomplete = self.state.get_incomplete_tasks()
                phase = self.state.get_phase() or "UNKNOWN"
                _subprocess.run(
                    [sys.executable, hook_script, "create",
                     "--mission-dir", self.mission_dir,
                     "--phase", phase,
                     "--incomplete-count", str(len(incomplete)),
                     "--git-dir", self.work_dir],
                    capture_output=True, timeout=10,
                )
        except Exception:
            pass  # hook 更新失败不阻塞主流程

    def _clear_hook_state(self) -> None:
        """清除 SessionStart hook 状态和残留 .lock 文件。"""
        try:
            # 清理 .lock 文件
            self._cleanup_stale_lock()

            hook_script = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "hooks", "mission_state.py"
            )
            if os.path.isfile(hook_script):
                _subprocess.run(
                    [sys.executable, hook_script, "clear",
                     "--git-dir", self.work_dir],
                    capture_output=True, timeout=10,
                )
        except Exception:
            pass

    @staticmethod
    def _log(msg: str) -> None:
        """输出日志到 stderr。"""
        sys.stderr.write("[orchestrator] {}\n".format(msg))
        sys.stderr.flush()

    def _is_recent_heartbeat(self, heartbeat_path: str, threshold_sec=None) -> bool:
        """检查 heartbeat 文件是否在 threshold_sec 秒内更新过，且记录的 PID 仍然存活。"""
        if threshold_sec is None:
            threshold_sec = self.config.get("heartbeat_stale_threshold_sec", 300)
        if not os.path.isfile(heartbeat_path):
            return False
        try:
            mtime = os.path.getmtime(heartbeat_path)
            if (time.time() - mtime) >= threshold_sec:
                return False
            # P1#7: 额外检查 PID 是否存活
            with open(heartbeat_path, "r", encoding="utf-8") as f:
                hb = json.load(f)
            pid = hb.get("pid")
            if pid and not self._is_pid_alive(pid):
                return False
            return True
        except (OSError, json.JSONDecodeError, IOError, KeyError):
            return False

    # ------------------------------------------------------------------
    # Fix 1.10: advisory lock — 防止双重 orchestrator 竞争
    # ------------------------------------------------------------------

    def _orch_lock_path(self) -> str:
        """返回 advisory lock 文件路径（同 mission_dir 下）。"""
        return os.path.join(self.mission_dir, "orchestrator-running.lock")

    def _acquire_orch_lock(self) -> bool:
        """尝试获取 advisory lock。
        返回 True 表示成功获取；False 表示另一个 orchestrator 正在运行（调用方应退出）。

        lock 文件格式：JSON {"pid": <int>, "start_time": <float>}
        使用 O_CREAT|O_EXCL 保证只有一个进程能写入（文件不存在时）。
        如果文件已存在且 PID 存活，则拒绝启动。
        """
        import atexit
        lock_path = self._orch_lock_path()
        os.makedirs(self.mission_dir, exist_ok=True)
        payload = json.dumps({"pid": os.getpid(), "start_time": time.time()})

        # 尝试 O_CREAT|O_EXCL 原子创建
        try:
            flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
            fd = os.open(lock_path, flags, 0o644)
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(payload)
            atexit.register(self._release_orch_lock)
            return True
        except FileExistsError:
            pass
        except OSError:
            # 无法创建文件（权限等）：退化为允许（不阻塞业务）
            return True

        # 文件已存在 — 读取并检查 PID 是否仍存活
        try:
            with open(lock_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            existing_pid = int(data.get("pid", 0))
            if existing_pid and self._is_pid_alive(existing_pid):
                return False  # 另一个 orchestrator 正在运行
        except (OSError, json.JSONDecodeError, ValueError):
            pass

        # lock 文件残留但持有者已死 — 覆盖写入
        try:
            with open(lock_path, "w", encoding="utf-8") as f:
                f.write(payload)
            atexit.register(self._release_orch_lock)
            return True
        except OSError:
            return True  # 写不了也不阻塞业务

    def _release_orch_lock(self) -> None:
        """释放 advisory lock（只有当文件记录的是自己的 PID 时才删除）。"""
        lock_path = self._orch_lock_path()
        try:
            with open(lock_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if int(data.get("pid", 0)) == os.getpid():
                os.remove(lock_path)
        except (OSError, json.JSONDecodeError, ValueError):
            pass

    @staticmethod
    def _is_pid_alive(pid: int) -> bool:
        """跨平台检查 PID 是否存活。"""
        if sys.platform == "win32":
            try:
                import ctypes
                kernel32 = ctypes.windll.kernel32
                # PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
                handle = kernel32.OpenProcess(0x1000, False, pid)
                if handle:
                    kernel32.CloseHandle(handle)
                    return True
                return False
            except Exception:
                return False
        else:
            try:
                os.kill(pid, 0)
                return True
            except OSError:
                return False

    def _archive_mission(self) -> Optional[str]:
        """Phase 6 完成后，将任务目录按时间戳重命名归档。
        返回归档后的目录路径，失败返回 None。"""
        from datetime import datetime as _dt, timezone as _tz
        # 2.5: 使用 UTC 格式（Z 后缀），保证字母序 == 时间序，跨时区部署不乱序。
        ts = _dt.now(_tz.utc).strftime("%Y%m%d_%H%M%SZ")
        parent = os.path.dirname(self.mission_dir)
        base_name = os.path.basename(self.mission_dir)
        archive_name = "{}-archive-{}".format(base_name, ts)
        archive_path = os.path.join(parent, archive_name)

        # P-ORCH-1.8: 归档前在原路径写 tombstone，让 monitor 优雅退出
        tombstone_path = os.path.join(self.mission_dir, "monitor-done.json")
        try:
            with open(tombstone_path, "w", encoding="utf-8") as _tf:
                json.dump({"archived": True, "archive_path": archive_path,
                           "ts": ts}, _tf)
        except OSError:
            pass

        try:
            os.rename(self.mission_dir, archive_path)
            self._log("任务已归档: {}".format(archive_path))
            self.mission_dir = archive_path
            self.state = MissionState(archive_path)
            self._active_runners.clear()
            return archive_path
        except OSError as e:
            try:
                shutil.move(self.mission_dir, archive_path)
                self._log("任务已归档(move): {}".format(archive_path))
                self.mission_dir = archive_path
                self.state = MissionState(archive_path)
                self._active_runners.clear()
                return archive_path
            except Exception as e2:
                self._log("归档失败: rename={}, move={}".format(str(e), str(e2)))
                return None

    def _find_old_archives(self) -> list:
        """扫描项目目录中的归档文件夹，按解析后的 datetime 倒序排列（最新在前）。
        2.5: 兼容新 UTC Z 格式（20260501_120000Z）和旧本地时区格式（20260501_120000）；
        按解析后的 datetime 排序而非字符串字母序，跨时区部署不乱序。"""
        from datetime import datetime as _dt, timezone as _tz
        parent = os.path.dirname(self.mission_dir) or "."
        current = os.path.basename(self.mission_dir)
        archives = []
        # 两种时间戳格式：新 UTC Z 格式和旧本地格式
        _re_ts_utc = re.compile(r"-archive-(\d{8}_\d{6})Z$")
        _re_ts_local = re.compile(r"-archive-(\d{8}_\d{6})$")
        _ts_fmt = "%Y%m%d_%H%M%S"
        for name in os.listdir(parent):
            full = os.path.join(parent, name)
            if not os.path.isdir(full):
                continue
            if name == current:
                continue
            if ("-archive-" in name or name.endswith("-cq")) and (
                name.startswith(".long-mission") or name.startswith(".simple-harness")
            ):
                # 解析时间戳用于排序
                sort_key = None
                m = _re_ts_utc.search(name)
                if m:
                    try:
                        sort_key = _dt.strptime(m.group(1), _ts_fmt).replace(
                            tzinfo=_tz.utc)
                    except ValueError:
                        pass
                if sort_key is None:
                    m = _re_ts_local.search(name)
                    if m:
                        try:
                            # 旧本地时间格式：当作 UTC 处理（近似，跨时区有 ±若干小时误差，但总比字母序好）
                            sort_key = _dt.strptime(m.group(1), _ts_fmt).replace(
                                tzinfo=_tz.utc)
                        except ValueError:
                            pass
                if sort_key is None:
                    # 无法解析时间戳：用固定最小值，排在最后
                    sort_key = _dt.min.replace(tzinfo=_tz.utc)
                archives.append({"name": name, "path": full, "_sort_key": sort_key})
        archives.sort(key=lambda x: x["_sort_key"], reverse=True)
        return archives

    def _auto_clean_old_archives(self, keep: int = 2) -> dict:
        """自动清理旧归档，保留最新 keep 个，删除其余。返回清理结果摘要。"""
        archives = self._find_old_archives()
        if len(archives) <= keep:
            return {"kept": len(archives), "removed": 0, "removed_dirs": []}

        to_keep = archives[:keep]
        to_remove = archives[keep:]
        removed = []
        for arc in to_remove:
            try:
                shutil.rmtree(arc["path"], ignore_errors=True)
                removed.append(arc["name"])
                self._log("已清理旧归档: {}".format(arc["name"]))
            except Exception as e:
                self._log("清理旧归档失败: {} — {}".format(arc["name"], str(e)))

        return {
            "kept": len(to_keep),
            "kept_dirs": [a["name"] for a in to_keep],
            "removed": len(removed),
            "removed_dirs": removed,
        }

    @staticmethod
    def _output(data: dict) -> None:
        """输出结构化 JSON 到 stdout。"""
        print(json.dumps(data, ensure_ascii=False, indent=2))


# ---------------------------------------------------------------------------
# CLI 入口
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Simple-Harness Orchestrator")
    parser.add_argument("--mission-dir", default=".simple-harness",
                        help="任务数据目录 (默认: .simple-harness，向后兼容自动检测 .long-mission)")
    parser.add_argument("--work-dir", default=os.getcwd(),
                        help="工作目录 (默认: 当前目录)")
    parser.add_argument("--phase", required=True,
                        choices=["execute", "audit", "summarize", "resume", "status",
                                 "clear-rate-limit", "clear-redo-guard", "reaudit"],
                        help="执行阶段")
    parser.add_argument("--task-id",
                        help="指定单个任务 ID")
    parser.add_argument("--task-ids",
                        help="批量任务 ID，逗号分隔（reaudit 专用）")
    parser.add_argument("--all-passed", action="store_true",
                        help="处理所有 AUDIT_PASS 任务（reaudit 专用）")
    parser.add_argument("--skip-doc-validation", action="store_true",
                        help="跳过文档内容校验（仅供调试，不建议在生产使用）")
    parser.add_argument("--silent", action="store_true",
                        help="静默模式: agent 不弹窗，仅 monitor 窗口可见")

    args = parser.parse_args()

    # 向后兼容：若 --mission-dir 未被用户显式指定（仍是默认值 .simple-harness），
    # 且 .simple-harness 不存在但 .long-mission 存在，则自动使用旧目录名。
    mission_dir = args.mission_dir
    if mission_dir == ".simple-harness":
        primary = os.path.join(args.work_dir, ".simple-harness")
        legacy = os.path.join(args.work_dir, ".long-mission")
        if not os.path.isdir(primary) and os.path.isdir(legacy):
            mission_dir = legacy

    orch = MissionOrchestrator(mission_dir, args.work_dir)
    # C1: --silent CLI 参数覆盖 config
    if args.silent:
        state = orch.state.load()
        if state:
            config = state.get("config", {})
            config["silent_mode"] = True
            orch.config = config

    # 解析 --task-ids（逗号分隔字符串 → list）
    task_ids = None
    if args.task_ids:
        task_ids = [tid.strip() for tid in args.task_ids.split(",") if tid.strip()]

    orch.execute_phase(
        args.phase,
        task_id=args.task_id,
        task_ids=task_ids,
        all_passed=args.all_passed,
        skip_doc_validation=args.skip_doc_validation,
    )


if __name__ == "__main__":
    main()
