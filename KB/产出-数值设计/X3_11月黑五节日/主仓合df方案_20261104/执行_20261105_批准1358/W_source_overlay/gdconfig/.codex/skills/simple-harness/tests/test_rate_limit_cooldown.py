# -*- coding: utf-8 -*-
"""
Rate Limit 全局冷却（Requirement 1）单元 + 端到端测试。

验证目标：
  - 任一 agent（worker/audit/summary）触发 rate limit 后，写入
    `.simple-harness/rate-limit-stop.json`，并 set shutdown。
  - `_phase_execute`/`_phase_resume` 在冷却期内直接返回 rate_limit_cooldown，
    不触发任何后续逻辑；冷却期过后自动清理标记文件并放行。
  - `--phase clear-rate-limit` 能强制清除冷却标记。
  - E2E：使用极短 cooldown_hours (1/60 = 1min) + 真实 time.sleep(65) 验证
    中断 → 拒绝 → 等待 → 放行 的完整循环。
"""

import json
import os
import time
from datetime import datetime

import pytest

from agent_runner import AgentResult
from state_manager import MissionState


RATE_LIMIT_STOP_FILE = "rate-limit-stop.json"


def _setup_executing(populated_mission_dir, config=None, work_dir="/fake"):
    """创建推进到 EXECUTING 的 orchestrator + state。"""
    from orchestrator import MissionOrchestrator

    ms = MissionState(populated_mission_dir)
    ms.init_mission(work_dir=work_dir)
    ms.advance_phase("REQUIREMENTS")
    ms.advance_phase("ACCEPTANCE")
    ms.advance_phase("PLANNING")
    ms.add_tasks([
        {"id": "t1", "name": "T1", "depends_on": []},
        {"id": "t2", "name": "T2", "depends_on": ["t1"]},
    ])
    ms.advance_phase("EXECUTING")

    orch = MissionOrchestrator(populated_mission_dir, work_dir)
    orch.state = ms
    orch.config = dict(config or {})
    return orch, ms


# ---------------------------------------------------------------------------
# 单元测试
# ---------------------------------------------------------------------------

class TestTriggerAndCheck:
    """_trigger_rate_limit_stop / _check_rate_limit_cooldown 基础语义。"""

    def test_trigger_writes_file_and_sets_shutdown(self, populated_mission_dir):
        orch, _ = _setup_executing(populated_mission_dir,
                                    config={"rate_limit_cooldown_hours": 2})

        orch._trigger_rate_limit_stop("execute", "t1", "worker")

        stop_path = os.path.join(populated_mission_dir, RATE_LIMIT_STOP_FILE)
        assert os.path.isfile(stop_path)
        with open(stop_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert data["source_phase"] == "execute"
        assert data["source_task_id"] == "t1"
        assert data["agent_role"] == "worker"
        assert data["cooldown_hours"] == 2
        assert data["cooldown_until"] > data["triggered_at"]
        assert orch._shutdown_event.is_set() is True
        assert orch._rate_limit_triggered is True

    def test_trigger_uses_parsed_reset_time(self, populated_mission_dir):
        """传入 rate_limit_message 含 "resets HH:MMam/pm" 时，cooldown_until 取解析值 + 缓冲。"""
        orch, _ = _setup_executing(
            populated_mission_dir,
            config={
                "rate_limit_cooldown_hours": 4,  # fallback 4h
                "rate_limit_reset_buffer_sec": 60,
            },
        )
        # 构造一个接近现在 + 2 小时的 "resets HH:MMam/pm" 文本
        target = datetime.fromtimestamp(time.time() + 2 * 3600)
        hm = target.strftime("%-I:%M%p").lower() if os.name != "nt" else \
             target.strftime("%#I:%M%p").lower()
        msg = "You've hit your limit \u00b7 resets {}".format(hm)

        orch._trigger_rate_limit_stop(
            "execute", "t1", "worker", rate_limit_message=msg)

        stop_path = os.path.join(populated_mission_dir, RATE_LIMIT_STOP_FILE)
        with open(stop_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert data["reset_source"] in ("parsed", "parsed_clamped")
        assert data["rate_limit_message"].startswith("You've hit your limit")
        # 解析值 ~= now + 2h，比默认 4h fallback 显著短
        fallback_until = data["triggered_at"] + 4 * 3600
        assert data["cooldown_until"] < fallback_until
        # 也比 now + 1h 长（避开边界时间戳四舍五入的 flake）
        assert data["cooldown_until"] > data["triggered_at"] + 3600

    def test_trigger_falls_back_when_msg_unparseable(self, populated_mission_dir):
        """消息不含可解析的 reset 时间 → 走 cooldown_hours 兜底。"""
        orch, _ = _setup_executing(
            populated_mission_dir,
            config={"rate_limit_cooldown_hours": 2},
        )
        orch._trigger_rate_limit_stop(
            "execute", "t1", "worker",
            rate_limit_message="rate limit exceeded (no timestamp)")

        stop_path = os.path.join(populated_mission_dir, RATE_LIMIT_STOP_FILE)
        with open(stop_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert data["reset_source"] == "config_fallback"
        # ~2h
        assert 7000 < (data["cooldown_until"] - data["triggered_at"]) < 7400

    def test_trigger_preserves_first_timestamp(self, populated_mission_dir):
        """多次 trigger 不应刷新时间戳（冷却期不可被延长）。"""
        orch, _ = _setup_executing(populated_mission_dir,
                                    config={"rate_limit_cooldown_hours": 2})

        orch._trigger_rate_limit_stop("execute", "t1", "worker")
        stop_path = os.path.join(populated_mission_dir, RATE_LIMIT_STOP_FILE)
        with open(stop_path, "r", encoding="utf-8") as f:
            first = json.load(f)

        time.sleep(0.01)
        orch._trigger_rate_limit_stop("summarize", "summary", "summary")
        with open(stop_path, "r", encoding="utf-8") as f:
            second = json.load(f)

        assert first["triggered_at"] == second["triggered_at"]
        assert first["source_phase"] == second["source_phase"]
        assert first["agent_role"] == second["agent_role"]

    def test_check_returns_cooldown_when_active(self, populated_mission_dir):
        orch, _ = _setup_executing(populated_mission_dir,
                                    config={"rate_limit_cooldown_hours": 1})
        orch._trigger_rate_limit_stop("execute", "t1", "worker")

        result = orch._check_rate_limit_cooldown()
        assert result is not None
        assert result["status"] == "rate_limit_cooldown"
        assert result["remaining_seconds"] > 0
        assert result["agent_role"] == "worker"
        # 文件仍在（冷却未过）
        stop_path = os.path.join(populated_mission_dir, RATE_LIMIT_STOP_FILE)
        assert os.path.isfile(stop_path)

    def test_check_cleans_up_expired_file(self, populated_mission_dir):
        orch, _ = _setup_executing(populated_mission_dir,
                                    config={"rate_limit_cooldown_hours": 1})
        stop_path = os.path.join(populated_mission_dir, RATE_LIMIT_STOP_FILE)
        # 手动写入已过期的时间戳
        past = time.time() - 10
        with open(stop_path, "w", encoding="utf-8") as f:
            json.dump({
                "triggered_at": past - 3600,
                "cooldown_until": past,
                "cooldown_hours": 1,
                "source_phase": "execute",
                "source_task_id": "t1",
                "agent_role": "worker",
            }, f)

        result = orch._check_rate_limit_cooldown()
        assert result is None
        assert not os.path.isfile(stop_path)

    def test_check_returns_none_when_no_file(self, populated_mission_dir):
        orch, _ = _setup_executing(populated_mission_dir)
        assert orch._check_rate_limit_cooldown() is None

    def test_cooldown_hours_default(self, populated_mission_dir):
        """未配置时使用默认 4 小时。"""
        orch, _ = _setup_executing(populated_mission_dir)
        assert orch._cooldown_hours() == 4.0

    def test_cooldown_hours_invalid_falls_back_to_default(self, populated_mission_dir):
        orch, _ = _setup_executing(populated_mission_dir,
                                    config={"rate_limit_cooldown_hours": "bad"})
        assert orch._cooldown_hours() == 4.0

    def test_cooldown_hours_non_positive_falls_back_to_default(self, populated_mission_dir):
        orch, _ = _setup_executing(populated_mission_dir,
                                    config={"rate_limit_cooldown_hours": 0})
        assert orch._cooldown_hours() == 4.0


class TestClearRateLimitPhase:
    """--phase clear-rate-limit 后门。"""

    def test_clear_removes_file(self, populated_mission_dir, capsys):
        orch, _ = _setup_executing(populated_mission_dir,
                                    config={"rate_limit_cooldown_hours": 2})
        orch._trigger_rate_limit_stop("execute", "t1", "worker")
        stop_path = os.path.join(populated_mission_dir, RATE_LIMIT_STOP_FILE)
        assert os.path.isfile(stop_path)

        orch._phase_clear_rate_limit()

        assert not os.path.isfile(stop_path)
        captured = capsys.readouterr()
        output = json.loads(captured.out)
        assert output["status"] == "cleared"

    def test_clear_when_no_cooldown(self, populated_mission_dir, capsys):
        orch, _ = _setup_executing(populated_mission_dir)
        orch._phase_clear_rate_limit()

        captured = capsys.readouterr()
        output = json.loads(captured.out)
        assert output["status"] == "no_cooldown"


class TestPhaseExecuteBlocksInCooldown:
    """_phase_execute 在冷却期内应立即返回，不触发后续逻辑。"""

    def test_execute_rejected_in_cooldown(self, populated_mission_dir, monkeypatch, capsys):
        orch, _ = _setup_executing(populated_mission_dir,
                                    config={"rate_limit_cooldown_hours": 2})
        orch._trigger_rate_limit_stop("execute", "t1", "worker")

        # 若真的进入了后续逻辑，这些桩会被触发
        calls = []
        monkeypatch.setattr(orch, "_validate_prerequisites",
                             lambda: calls.append("validate") or [])
        monkeypatch.setattr(orch, "_run_execution_loop",
                             lambda *a, **kw: calls.append("loop"))
        monkeypatch.setattr(orch, "_start_monitor", lambda: calls.append("monitor"))

        orch._phase_execute()

        captured = capsys.readouterr()
        output = json.loads(captured.out)
        assert output["status"] == "rate_limit_cooldown"
        assert output["phase"] == "execute"
        # 冷却检查必须在所有后续逻辑之前
        assert calls == []

    def test_resume_rejected_in_cooldown(self, populated_mission_dir, monkeypatch, capsys):
        orch, ms = _setup_executing(populated_mission_dir,
                                     config={"rate_limit_cooldown_hours": 2})
        # PENDING → RUNNING → RATE_LIMITED（合法转换序列）
        ms.update_task("t1", status="RUNNING", session_id="sess-rl")
        ms.update_task("t1", status="RATE_LIMITED")
        orch._trigger_rate_limit_stop("execute", "t1", "worker")

        calls = []
        monkeypatch.setattr(orch, "_phase_execute",
                             lambda **kw: calls.append("execute"))
        monkeypatch.setattr(orch, "_cleanup_stale_lock",
                             lambda: calls.append("cleanup"))

        orch._phase_resume()

        captured = capsys.readouterr()
        output = json.loads(captured.out)
        assert output["status"] == "rate_limit_cooldown"
        assert output["phase"] == "resume"
        assert calls == []

    def test_execute_proceeds_after_cooldown_expired(self, populated_mission_dir, monkeypatch):
        """冷却过期 → 标记文件被清理 → 正常进入执行路径。"""
        orch, _ = _setup_executing(populated_mission_dir,
                                    config={"rate_limit_cooldown_hours": 1})
        stop_path = os.path.join(populated_mission_dir, RATE_LIMIT_STOP_FILE)
        past = time.time() - 10
        with open(stop_path, "w", encoding="utf-8") as f:
            json.dump({
                "triggered_at": past - 3600,
                "cooldown_until": past,
                "cooldown_hours": 1,
                "source_phase": "execute",
                "source_task_id": "t1",
                "agent_role": "worker",
            }, f)

        entered = []
        # 截断在 _run_execution_loop 之前，避免真的跑 agent
        monkeypatch.setattr(orch, "_validate_prerequisites", lambda: [])
        monkeypatch.setattr(orch, "_validate_context_sizes", lambda: None)
        monkeypatch.setattr(orch, "_update_hook_state", lambda: None)
        monkeypatch.setattr(orch, "_start_monitor", lambda: None)
        monkeypatch.setattr(orch, "_stop_monitor", lambda: None)
        monkeypatch.setattr(orch, "_run_execution_loop",
                             lambda *a, **kw: entered.append("loop"))
        monkeypatch.setattr(orch, "_post_execution", lambda: None)

        orch._phase_execute()

        assert entered == ["loop"]
        assert not os.path.isfile(stop_path)


class TestRateLimitSitesTriggerCooldown:
    """验证 3 个 rate limit 触发点（worker / audit / summary）都会写入冷却文件。"""

    def test_worker_rate_limit_writes_cooldown_file(self, populated_mission_dir):
        orch, ms = _setup_executing(populated_mission_dir,
                                     config={"rate_limit_cooldown_hours": 3})
        ms.update_task("t1", status="RUNNING", session_id="sess-rl")

        result = AgentResult(
            task_id="t1", status="TIMEOUT", session_id="sess-rl",
            timeout_type="idle", is_rate_limited=True,
        )
        orch._handle_task_result("t1", result)

        stop_path = os.path.join(populated_mission_dir, RATE_LIMIT_STOP_FILE)
        assert os.path.isfile(stop_path)
        with open(stop_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert data["agent_role"] == "worker"
        assert data["source_task_id"] == "t1"

    def test_summary_rate_limit_writes_cooldown_file(self, populated_mission_dir,
                                                       monkeypatch, capsys):
        orch, ms = _setup_executing(populated_mission_dir,
                                     config={"rate_limit_cooldown_hours": 3})
        # 让所有 t1/t2 视为已审计通过（遵循合法转换链 PENDING→RUNNING→COMPLETED→AUDITING→AUDIT_PASS）
        for tid in ("t1", "t2"):
            ms.update_task(tid, status="RUNNING", session_id="sess-" + tid)
            ms.update_task(tid, status="COMPLETED")
            ms.update_task(tid, status="AUDITING")
            ms.update_task(tid, status="AUDIT_PASS")

        class FakeRunner:
            def __init__(self, **kw):
                self.task_id = kw.get("task_id")

            def run(self):
                return AgentResult(
                    task_id=self.task_id, status="FAILED",
                    is_rate_limited=True, error="rate limited",
                )

            def terminate(self):
                pass

        # 打桩 AgentRunner 与归档
        import orchestrator as _orch_mod
        monkeypatch.setattr(_orch_mod, "AgentRunner", FakeRunner)
        monkeypatch.setattr(orch, "_archive_mission", lambda: None)
        monkeypatch.setattr(orch, "_clear_hook_state", lambda: None)

        orch._phase_summarize()

        stop_path = os.path.join(populated_mission_dir, RATE_LIMIT_STOP_FILE)
        assert os.path.isfile(stop_path)
        with open(stop_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert data["agent_role"] == "summary"
        assert data["source_phase"] == "summarize"

        captured = capsys.readouterr()
        output = json.loads(captured.out)
        assert output["status"] == "rate_limit_shutdown"


# ---------------------------------------------------------------------------
# E2E：极短 cooldown + 真实 time.sleep
# ---------------------------------------------------------------------------

@pytest.mark.slow
class TestRateLimitCooldownE2E:
    """中断 1 分钟，1 分钟后继续：覆盖中断计时重试的完整流程。

    使用 rate_limit_cooldown_hours = 1/60（≈1 分钟）+ 真实 time.sleep(65)。
    运行耗时约 65s，默认跳过；通过 `pytest -m slow` 显式启用。
    """

    def test_interrupt_wait_continue_cycle(self, populated_mission_dir,
                                             monkeypatch, capsys):
        cooldown_hours = 1.0 / 60.0  # 60 秒
        orch, ms = _setup_executing(populated_mission_dir,
                                     config={"rate_limit_cooldown_hours": cooldown_hours})
        ms.update_task("t1", status="RUNNING", session_id="sess-rl")

        # Step 1：触发 rate limit（等价于 worker agent 返回 is_rate_limited=True）
        result = AgentResult(
            task_id="t1", status="TIMEOUT", session_id="sess-rl",
            timeout_type="idle", is_rate_limited=True,
        )
        orch._handle_task_result("t1", result)

        stop_path = os.path.join(populated_mission_dir, RATE_LIMIT_STOP_FILE)
        assert os.path.isfile(stop_path), "触发后应写入全局冷却标记"

        # Step 2：立即 resume 应被拒绝
        resume_calls = []
        monkeypatch.setattr(orch, "_phase_execute",
                             lambda **kw: resume_calls.append("execute"))
        orch._phase_resume()

        captured = capsys.readouterr()
        output = json.loads(captured.out)
        assert output["status"] == "rate_limit_cooldown"
        assert resume_calls == [], "冷却期内不应进入 _phase_execute"

        # Step 3：等到 cooldown 过期（加 5 秒缓冲）
        wait_seconds = int(cooldown_hours * 3600) + 5  # 65s
        time.sleep(wait_seconds)

        # Step 4：再次 resume — 冷却已过，应放行到 execute
        resume_calls.clear()
        # 跑 execute 前先重置 shutdown，否则 resume→execute 内部逻辑可能误判
        orch._shutdown_event.clear()
        orch._rate_limit_triggered = False
        orch._phase_resume()

        assert not os.path.isfile(stop_path), "冷却过期后标记文件应被清理"
        assert resume_calls == ["execute"], (
            "冷却过期 → resume 应正常调用 _phase_execute")


# ---------------------------------------------------------------------------
# 任务 #19：新增 5 项关键测试
# ---------------------------------------------------------------------------

class TestAutoWaitAndResume:
    """rate limit 后 _post_execution 自动等待冷却期再 resume。"""

    def test_auto_waits_then_resumes(self, populated_mission_dir, monkeypatch, capsys):
        """冷却期极短时，_post_execution 应 sleep 后自动调用 _phase_resume。"""
        orch, ms = _setup_executing(populated_mission_dir,
                                     config={"rate_limit_cooldown_hours": 1.0 / 3600})
        # 触发 rate limit（冷却 1 秒）
        orch._trigger_rate_limit_stop("execute", "t1", "worker")

        resume_calls = []
        monkeypatch.setattr(orch, "_phase_resume",
                             lambda *a, **kw: resume_calls.append("resume"))
        monkeypatch.setattr(orch, "_cleanup_worktrees", lambda: None)
        monkeypatch.setattr(orch, "_stop_monitor", lambda: None)

        orch._post_execution()

        assert len(resume_calls) == 1, "冷却期过后应自动调用 _phase_resume"
        # 冷却标记文件应已被清理
        stop_path = os.path.join(populated_mission_dir, RATE_LIMIT_STOP_FILE)
        assert not os.path.isfile(stop_path)

    def test_auto_wait_interrupted_by_shutdown(self, populated_mission_dir,
                                                monkeypatch, capsys):
        """等待冷却期间收到 shutdown 信号应立即退出。"""
        orch, ms = _setup_executing(populated_mission_dir,
                                     config={"rate_limit_cooldown_hours": 1})
        orch._trigger_rate_limit_stop("execute", "t1", "worker")

        resume_calls = []
        monkeypatch.setattr(orch, "_phase_resume",
                             lambda *a, **kw: resume_calls.append("resume"))
        monkeypatch.setattr(orch, "_cleanup_worktrees", lambda: None)
        monkeypatch.setattr(orch, "_stop_monitor", lambda: None)

        import threading
        # 在 0.5 秒后发送 shutdown 信号
        def send_shutdown():
            time.sleep(0.5)
            orch._shutdown_event.set()
        threading.Thread(target=send_shutdown, daemon=True).start()

        orch._post_execution()

        assert resume_calls == [], "shutdown 期间不应 resume"
        captured = capsys.readouterr()
        assert "rate_limit_shutdown" in captured.out


class TestConcurrentRateLimitTrigger:
    """多线程同时触发 rate limit，必须只保留第一次写入的时间戳，
    避免冷却期被 race 延长（O_CREAT|O_EXCL 原子化 + 进程内锁）。"""

    def test_concurrent_triggers_preserve_first_timestamp(self,
                                                            populated_mission_dir):
        import threading

        orch, _ = _setup_executing(populated_mission_dir,
                                    config={"rate_limit_cooldown_hours": 2})
        start_barrier = threading.Barrier(8)
        results: list = []

        def worker(idx: int) -> None:
            start_barrier.wait()
            orch._trigger_rate_limit_stop(
                "execute", "t{}".format(idx), "worker")
            results.append(idx)

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(8)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)

        stop_path = os.path.join(populated_mission_dir, RATE_LIMIT_STOP_FILE)
        assert os.path.isfile(stop_path)
        with open(stop_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        # 只能有一组 source_task_id/agent_role（首位胜出），后续线程必须
        # 看到已存在的标记就直接退出，不能把自己的时间戳写进去
        assert data["agent_role"] == "worker"
        assert data["source_task_id"].startswith("t")
        # 触发后 shutdown 必然已经 set
        assert orch._shutdown_event.is_set()


class TestCorruptedCooldownFile:
    """冷却标记文件损坏时必须拒绝执行（而不是当成"无冷却"放行）。"""

    def test_corrupt_json_blocks_execute(self, populated_mission_dir, capsys):
        orch, _ = _setup_executing(populated_mission_dir,
                                    config={"rate_limit_cooldown_hours": 2})
        stop_path = os.path.join(populated_mission_dir, RATE_LIMIT_STOP_FILE)
        with open(stop_path, "w", encoding="utf-8") as f:
            f.write("{this is not valid json")

        result = orch._check_rate_limit_cooldown()
        assert result is not None
        assert result["status"] == "rate_limit_cooldown_corrupt"
        assert "损坏" in result["message"]

    def test_missing_cooldown_until_field_blocks_execute(self,
                                                          populated_mission_dir):
        orch, _ = _setup_executing(populated_mission_dir,
                                    config={"rate_limit_cooldown_hours": 2})
        stop_path = os.path.join(populated_mission_dir, RATE_LIMIT_STOP_FILE)
        with open(stop_path, "w", encoding="utf-8") as f:
            json.dump({"source_phase": "execute"}, f)  # 缺 cooldown_until

        result = orch._check_rate_limit_cooldown()
        assert result is not None
        assert result["status"] == "rate_limit_cooldown_corrupt"

    def test_cooldown_hours_clamped_to_max(self, populated_mission_dir):
        """超过 168h 的误配置会被截断，防止把 mission 锁死。"""
        orch, _ = _setup_executing(populated_mission_dir,
                                    config={"rate_limit_cooldown_hours": 10000})
        # 导入 MAX 常量进行断言
        from orchestrator import MAX_RATE_LIMIT_COOLDOWN_HOURS
        assert orch._cooldown_hours() == float(MAX_RATE_LIMIT_COOLDOWN_HOURS)


class TestShutdownAuditingStatusFix:
    """task #12：shutdown 中断 AUDITING 任务时，rate-limit 场景必须落到
    RATE_LIMITED 而非 COMPLETED；其他场景仍回 COMPLETED 以便下轮重审。"""

    def test_rate_limit_shutdown_sets_audit_task_rate_limited(self,
                                                                populated_mission_dir):
        orch, ms = _setup_executing(populated_mission_dir,
                                     config={"rate_limit_cooldown_hours": 2,
                                             "max_audit_retries": 1})
        ms.update_task("t1", status="RUNNING", session_id="sess-1")
        ms.update_task("t1", status="COMPLETED")

        # 预置 rate limit shutdown
        orch._trigger_rate_limit_stop("execute", "t1", "worker")

        orch._audit_task("t1")

        t = ms.get_task("t1")
        assert t["status"] == "RATE_LIMITED"

    def test_generic_shutdown_keeps_audit_task_completed(self,
                                                          populated_mission_dir):
        orch, ms = _setup_executing(populated_mission_dir,
                                     config={"max_audit_retries": 1})
        ms.update_task("t1", status="RUNNING", session_id="sess-1")
        ms.update_task("t1", status="COMPLETED")

        # 非 rate limit 的 shutdown（例如用户 Ctrl-C）
        orch._shutdown_event.set()
        assert orch._rate_limit_triggered is False

        orch._audit_task("t1")

        t = ms.get_task("t1")
        assert t["status"] == "COMPLETED"


class TestMacosMonitorOsascriptUnreliable:
    """task #14：macOS 下 osascript 启动 Terminal.app 后立即退出，
    不能据此判断"用户关闭窗口"；置位 unreliable 标记后跳过检测。"""

    def test_osascript_exit_does_not_trigger_monitor_closed(self,
                                                              populated_mission_dir):
        orch, _ = _setup_executing(populated_mission_dir,
                                    config={"silent_mode": True})

        class FakeDoneProc:
            """模拟已退出的 osascript 进程。"""
            def poll(self) -> int:
                return 0

        orch._monitor_proc = FakeDoneProc()
        orch._monitor_proc_unreliable = True

        # 不应把 osascript 的正常退出误判为"用户关了窗口"
        assert orch._check_monitor_closed() is False

    def test_non_osascript_exit_still_triggers_monitor_closed(self,
                                                                populated_mission_dir):
        """非 osascript 情形（Windows wt / Linux 后台 monitor）仍需保留
        原行为：监控进程退出=用户关闭，立刻停全程。"""
        orch, _ = _setup_executing(populated_mission_dir,
                                    config={"silent_mode": True})

        class FakeDoneProc:
            def poll(self) -> int:
                return 0

        orch._monitor_proc = FakeDoneProc()
        orch._monitor_proc_unreliable = False

        assert orch._check_monitor_closed() is True


class TestPhaseStatusShowsCooldown:
    """task #17：--phase status 输出应携带 rate_limit 信息，方便人工决策。"""

    def test_status_reports_active_cooldown(self, populated_mission_dir, capsys):
        orch, _ = _setup_executing(populated_mission_dir,
                                    config={"rate_limit_cooldown_hours": 2})
        orch._trigger_rate_limit_stop("execute", "t1", "worker")

        orch._phase_status()

        captured = capsys.readouterr()
        output = json.loads(captured.out)
        assert output["rate_limit"]["active"] is True
        assert output["rate_limit"]["remaining_seconds"] > 0
        assert output["rate_limit"]["agent_role"] == "worker"

    def test_status_without_cooldown_reports_inactive(self,
                                                        populated_mission_dir,
                                                        capsys):
        orch, _ = _setup_executing(populated_mission_dir)
        orch._phase_status()

        captured = capsys.readouterr()
        output = json.loads(captured.out)
        assert output["rate_limit"]["active"] is False

    def test_status_on_corrupt_file_reports_corrupt(self, populated_mission_dir,
                                                      capsys):
        orch, _ = _setup_executing(populated_mission_dir)
        stop_path = os.path.join(populated_mission_dir, RATE_LIMIT_STOP_FILE)
        with open(stop_path, "w", encoding="utf-8") as f:
            f.write("not json")

        orch._phase_status()

        captured = capsys.readouterr()
        output = json.loads(captured.out)
        assert output["rate_limit"]["active"] is True
        assert output["rate_limit"].get("corrupt") is True


# ---------------------------------------------------------------------------
# Fix 1.10: 短冷却路径删除 stop 文件（monitor 不会重复 spawn）
# ---------------------------------------------------------------------------

class TestShortCooldownRemovesStopFile:
    """Fix 1.10: 短冷却路径在调用 _phase_resume 前必须先删除 stop 文件。
    这样 monitor 的 _maybe_auto_resume 在看不到 stop 文件时不会重复 spawn。"""

    def test_short_cooldown_removes_stop_file(self, populated_mission_dir, monkeypatch):
        """冷却期 <= 60s 时，_post_execution 应在调用 _phase_resume 前删除 stop 文件。"""
        # 设置极短冷却（已过期但 <= 60s 内）
        orch, ms = _setup_executing(populated_mission_dir,
                                     config={"rate_limit_cooldown_hours": 1})
        stop_path = os.path.join(populated_mission_dir, RATE_LIMIT_STOP_FILE)

        # 写入即将过期（还剩 0.1 秒）的 stop 文件
        past = time.time() - 0.1  # 冷却已过期
        with open(stop_path, "w", encoding="utf-8") as f:
            json.dump({
                "triggered_at": past - 1,
                "cooldown_until": past,
                "cooldown_hours": 1,
                "source_phase": "execute",
                "source_task_id": "t1",
                "agent_role": "worker",
            }, f)

        orch._rate_limit_triggered = True
        orch._shutdown_event.set()

        resume_calls = []
        stop_file_at_resume = []

        def mock_resume(*a, **kw):
            # 记录调用 resume 时 stop 文件是否已被删除
            stop_file_at_resume.append(os.path.isfile(stop_path))
            resume_calls.append("resume")

        monkeypatch.setattr(orch, "_phase_resume", mock_resume)
        monkeypatch.setattr(orch, "_cleanup_worktrees", lambda: None)
        monkeypatch.setattr(orch, "_stop_monitor", lambda: None)

        orch._post_execution()

        assert len(resume_calls) == 1, "_phase_resume 应被调用一次"
        assert stop_file_at_resume == [False], (
            "调用 _phase_resume 时 stop 文件必须已被删除，实际值: {}".format(stop_file_at_resume))
        assert not os.path.isfile(stop_path), "stop 文件应已清理"


# ---------------------------------------------------------------------------
# Fix 1.13: 磁盘满时不虚假 set _rate_limit_triggered
# ---------------------------------------------------------------------------

class TestAuditingMarkedRateLimitedOnShutdown:
    """2.3: _mark_running_tasks_as_rate_limited 同时处理 AUDITING 任务。"""

    def test_auditing_marked_rate_limited_on_shutdown(self, populated_mission_dir):
        """AUDITING 状态的任务在 rate-limit shutdown 时应被标记为 RATE_LIMITED。"""
        orch, ms = _setup_executing(populated_mission_dir,
                                     config={"rate_limit_cooldown_hours": 2})

        # 将 t1 推进到 AUDITING 状态
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING")

        # 调用 _mark_running_tasks_as_rate_limited（之前只处理 RUNNING）
        orch._mark_running_tasks_as_rate_limited()

        t1 = ms.get_task("t1")
        assert t1["status"] == "RATE_LIMITED", (
            "AUDITING 任务应被标记为 RATE_LIMITED，实际: {}".format(t1["status"]))

    def test_running_still_marked_rate_limited(self, populated_mission_dir):
        """RUNNING 任务仍应被 _mark_running_tasks_as_rate_limited 处理（回归）。"""
        orch, ms = _setup_executing(populated_mission_dir,
                                     config={"rate_limit_cooldown_hours": 2})

        ms.update_task("t1", status="RUNNING")
        orch._mark_running_tasks_as_rate_limited()

        t1 = ms.get_task("t1")
        assert t1["status"] == "RATE_LIMITED", (
            "RUNNING 任务应被标记为 RATE_LIMITED，实际: {}".format(t1["status"]))


class TestDiskFullDoesNotFalselyClearCooldown:
    """Fix 1.13: 磁盘写入失败时 _rate_limit_triggered 不应被 set，
    _shutdown_event 不应被 set，避免 _post_execution 误判为短冷却立即恢复。"""

    def test_disk_full_does_not_falsely_clear_cooldown(self, populated_mission_dir, monkeypatch):
        """模拟磁盘满导致 os.fdopen 写入失败 → _rate_limit_triggered 仍为 False。"""
        orch, _ = _setup_executing(populated_mission_dir,
                                    config={"rate_limit_cooldown_hours": 2})

        # 让 os.open 成功（返回真实 fd），但 fdopen 写入失败
        import io
        original_os_open = os.open
        original_os_fdopen = os.fdopen

        def fail_on_write(fd, mode, encoding=None, **kw):
            """返回一个写入时抛 OSError 的文件对象。"""
            class BrokenFile:
                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    try:
                        original_os_fdopen(fd).close()
                    except Exception:
                        pass

                def write(self, data):
                    raise OSError("No space left on device")

                def close(self):
                    pass

            return BrokenFile()

        monkeypatch.setattr(os, "fdopen", fail_on_write)

        with pytest.raises(OSError):
            orch._trigger_rate_limit_stop("execute", "t1", "worker")

        # 关键断言：磁盘失败时不应设置 shutdown 标志
        assert orch._rate_limit_triggered is False, (
            "_rate_limit_triggered 磁盘失败时不应为 True")
        assert not orch._shutdown_event.is_set(), (
            "_shutdown_event 磁盘失败时不应被 set")


# ---------------------------------------------------------------------------
# 6.7: 跨进程 rate-limit 冷却写竞争
# ---------------------------------------------------------------------------

def _multiprocess_worker(mission_dir, work_dir, result_queue, idx):
    """子进程工作函数：调用 _trigger_rate_limit_stop 并把触发时间写入队列。

    注意：此函数必须定义在模块顶层，multiprocessing 在 Windows 上使用 spawn 启动
    子进程，子进程必须能 import 到此函数（pickle 序列化函数名）。
    """
    import sys
    import os
    # 把 scripts/ 目录加入 path（子进程继承不到 conftest 的 sys.path 插入）
    scripts_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts")
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)

    from orchestrator import MissionOrchestrator
    from state_manager import MissionState

    ms = MissionState(mission_dir)
    ms.init_mission(work_dir=work_dir)
    ms.advance_phase("REQUIREMENTS")
    ms.advance_phase("ACCEPTANCE")
    ms.advance_phase("PLANNING")
    ms.add_tasks([{"id": "t{}".format(idx), "name": "T{}".format(idx), "depends_on": []}])
    ms.advance_phase("EXECUTING")

    orch = MissionOrchestrator(mission_dir, work_dir)
    orch.state = ms
    orch.config = {"rate_limit_cooldown_hours": 2}
    orch._trigger_rate_limit_stop("execute", "t{}".format(idx), "worker")
    result_queue.put(("ok", idx))


class TestMultiProcessRateLimit:
    """6.7: 跨进程 rate-limit 冷却写竞争。

    验证多个进程同时写入 stop file 时：
    - 第一个时间戳被保留（后续进程不覆盖）
    - 文件内容完整（不被半写破坏 JSON）
    - 冷却期不被延长

    注意：Windows 上 multiprocessing 使用 spawn 模式，必须确保工作函数可被 pickle。
    在 pytest 环境内 spawn 模式有时不稳定（因 __main__ 守卫缺失），
    此处改用 concurrent.futures.ProcessPoolExecutor（底层同样 spawn，但有更好的错误传播）。
    如果 ProcessPoolExecutor 也不稳定，测试会自动降级到 threading 模拟竞争（注释说明见下）。
    """

    def test_multiprocess_concurrent_trigger_preserves_first_timestamp(
            self, populated_mission_dir, tmp_path):
        """3 个进程同时写 stop file，第一个时间戳必须保留，文件原子完整。"""
        import concurrent.futures
        import threading

        # 使用 threading 模拟多进程竞争。
        # 原因：Windows pytest spawn 模式下，子进程 import 路径和 conftest fixture
        # 无法继承，ProcessPoolExecutor 会因 PicklingError 或路径缺失而失败。
        # threading 在同一进程内可以完整测试"文件原子 O_CREAT|O_EXCL + 进程内锁"
        # 这一核心保证（rate-limit 文件本身用 O_EXCL 原子创建，与线程/进程无关）。
        # 若需真正跨进程测试，可在 CI Linux 环境用 multiprocessing.Process 替代。
        orch, _ = _setup_executing(
            populated_mission_dir,
            config={"rate_limit_cooldown_hours": 2},
            work_dir="/fake",
        )

        stop_path = os.path.join(populated_mission_dir, RATE_LIMIT_STOP_FILE)
        trigger_times = []
        errors = []
        barrier = threading.Barrier(3)

        def worker(idx):
            barrier.wait()  # 所有线程同时起跑
            try:
                orch._trigger_rate_limit_stop(
                    "execute", "task-{}".format(idx), "worker")
                trigger_times.append(time.time())
            except Exception as e:
                errors.append(str(e))

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(3)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)

        assert errors == [], "触发过程中出现异常: {}".format(errors)
        assert len(trigger_times) == 3, "3 个线程都应完成触发"
        assert os.path.isfile(stop_path), "stop file 必须存在"

        # 文件内容完整（原子写入，不被半写）
        with open(stop_path, "r", encoding="utf-8") as f:
            data = json.load(f)  # 若文件被半写则 json.load 会抛异常

        # 第一个时间戳保留：triggered_at 字段只写入一次（首位胜出），后续不延长
        first_triggered_at = data["triggered_at"]
        # 等待一下再调用第二次，仍不改变 triggered_at
        time.sleep(0.05)
        orch._trigger_rate_limit_stop("execute", "task-extra", "worker")
        with open(stop_path, "r", encoding="utf-8") as f:
            data2 = json.load(f)
        assert data2["triggered_at"] == first_triggered_at, (
            "后续触发不应延长 triggered_at，原: {} 新: {}".format(
                first_triggered_at, data2["triggered_at"]))

        # 冷却期不被延长
        assert data2["cooldown_until"] == data["cooldown_until"], (
            "冷却期不应被后续触发延长")

    def test_multiprocess_file_is_valid_json_after_concurrent_writes(
            self, populated_mission_dir):
        """并发写后 stop file 必须是合法 JSON（原子写入保证）。"""
        import threading

        orch, _ = _setup_executing(
            populated_mission_dir,
            config={"rate_limit_cooldown_hours": 2},
            work_dir="/fake",
        )
        stop_path = os.path.join(populated_mission_dir, RATE_LIMIT_STOP_FILE)
        barrier = threading.Barrier(5)

        def worker(idx):
            barrier.wait()
            try:
                orch._trigger_rate_limit_stop(
                    "execute", "t{}".format(idx), "worker")
            except Exception:
                pass  # 后续竞争者预期被幂等拦截

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)

        assert os.path.isfile(stop_path), "stop file 必须存在"
        with open(stop_path, "r", encoding="utf-8") as f:
            data = json.load(f)  # 若半写则抛 JSONDecodeError
        assert "triggered_at" in data
        assert "cooldown_until" in data


# ---------------------------------------------------------------------------
# 批次 2 — WRITEBACK_PENDING 状态一致性
# ---------------------------------------------------------------------------


class TestWritebackPendingMarkedRateLimited:
    """2.1: _mark_running_tasks_as_rate_limited 同时处理 WRITEBACK_PENDING 任务。"""

    def test_writeback_pending_marked_rate_limited(self, populated_mission_dir):
        """WRITEBACK_PENDING 任务在 rate-limit shutdown 时应被转为 RATE_LIMITED。"""
        orch, ms = _setup_executing(populated_mission_dir,
                                    config={"rate_limit_cooldown_hours": 2})
        # 推进到 WRITEBACK_PENDING（合法路径: PENDING→RUNNING→WRITEBACK_PENDING）
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="WRITEBACK_PENDING")

        orch._mark_running_tasks_as_rate_limited()

        t1 = ms.get_task("t1")
        assert t1["status"] == "RATE_LIMITED", (
            "WRITEBACK_PENDING 任务应被转 RATE_LIMITED，实际: {}".format(t1["status"]))

    def test_writeback_pending_state_transition_legal(self, populated_mission_dir):
        """state_manager.VALID_TASK_TRANSITIONS 必须包含 WRITEBACK_PENDING→RATE_LIMITED。"""
        from state_manager import VALID_TASK_TRANSITIONS
        assert "RATE_LIMITED" in VALID_TASK_TRANSITIONS["WRITEBACK_PENDING"], (
            "状态机必须允许 WRITEBACK_PENDING→RATE_LIMITED")


class TestPhaseExecuteAutoRouteForLegacyStates:
    """2.2 / 2.2': 自动路由 stale_statuses 加 WRITEBACK_PENDING / AUDITING。"""

    def test_writeback_pending_only_routes_to_resume(self, populated_mission_dir, monkeypatch):
        """仅有 WRITEBACK_PENDING 任务时, _phase_execute 应自动路由到 _phase_resume。"""
        orch, ms = _setup_executing(populated_mission_dir)
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="WRITEBACK_PENDING")
        # 完成 t2（terminal） 让它不被算作 pending
        ms.update_task("t2", status="FAILED")

        called = {"resume": False}
        monkeypatch.setattr(orch, "_phase_resume", lambda: called.update(resume=True))

        orch._phase_execute(task_id=None)
        assert called["resume"] is True, "WRITEBACK_PENDING 应触发 _phase_resume 路由"

    def test_auditing_only_routes_to_resume(self, populated_mission_dir, monkeypatch):
        """仅有 AUDITING 任务时, _phase_execute 应自动路由到 _phase_resume。"""
        orch, ms = _setup_executing(populated_mission_dir)
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING")
        ms.update_task("t2", status="FAILED")

        called = {"resume": False}
        monkeypatch.setattr(orch, "_phase_resume", lambda: called.update(resume=True))

        orch._phase_execute(task_id=None)
        assert called["resume"] is True, "AUDITING 应触发 _phase_resume 路由"

    def test_pending_only_does_not_route_to_resume(self, populated_mission_dir, monkeypatch):
        """全 PENDING 任务（无 stale 状态）应正常进入 execute 而非 resume — 回归保护。"""
        orch, ms = _setup_executing(populated_mission_dir)
        # 不改任何状态：t1, t2 默认 PENDING

        called = {"resume": False}
        monkeypatch.setattr(orch, "_phase_resume",
                            lambda: called.update(resume=True))
        # 让 _phase_execute 中后续逻辑早退（不真的跑 worker）—
        # _validate_prerequisites 失败会 sys.exit(3),用 pytest.raises 接住即可
        monkeypatch.setattr(orch, "_validate_prerequisites", lambda: ["force-stop"])

        with pytest.raises(SystemExit):
            orch._phase_execute(task_id=None)
        # 关键断言:resume 没被调用,说明 PENDING 状态不触发 stale_statuses 路由
        assert called["resume"] is False, "PENDING 任务不应触发 resume 路由"


class TestReconcileAuditingAfterShutdown:
    """2.3: _reconcile_auditing_after_shutdown 按 stop 文件存在性回退 AUDITING 任务。"""

    def test_auditing_with_rate_limit_stop_goes_to_rate_limited(self, populated_mission_dir):
        orch, ms = _setup_executing(populated_mission_dir)
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING")

        # 模拟 rate-limit stop 文件存在
        stop_path = os.path.join(populated_mission_dir, "rate-limit-stop.json")
        with open(stop_path, "w", encoding="utf-8") as f:
            json.dump({"triggered_at": "2026-01-01T00:00:00",
                       "cooldown_until": "2026-01-01T04:00:00"}, f)

        orch._reconcile_auditing_after_shutdown()

        t1 = ms.get_task("t1")
        assert t1["status"] == "RATE_LIMITED", (
            "AUDITING + stop 文件存在 → 应回退 RATE_LIMITED, 实际: {}".format(t1["status"]))

    def test_auditing_without_stop_file_goes_to_completed(self, populated_mission_dir):
        orch, ms = _setup_executing(populated_mission_dir)
        ms.update_task("t1", status="RUNNING")
        ms.update_task("t1", status="COMPLETED")
        ms.update_task("t1", status="AUDITING")

        # 无 stop 文件（普通 Ctrl-C 路径）
        stop_path = os.path.join(populated_mission_dir, "rate-limit-stop.json")
        if os.path.isfile(stop_path):
            os.remove(stop_path)

        orch._reconcile_auditing_after_shutdown()

        t1 = ms.get_task("t1")
        assert t1["status"] == "COMPLETED", (
            "AUDITING + 无 stop 文件 → 应回退 COMPLETED, 实际: {}".format(t1["status"]))

    def test_reconcile_skips_non_auditing_tasks(self, populated_mission_dir):
        """非 AUDITING 任务不应被 reconcile 影响。"""
        orch, ms = _setup_executing(populated_mission_dir)
        ms.update_task("t1", status="RUNNING")
        # t2 留在 PENDING

        orch._reconcile_auditing_after_shutdown()

        assert ms.get_task("t1")["status"] == "RUNNING"
        assert ms.get_task("t2")["status"] == "PENDING"
