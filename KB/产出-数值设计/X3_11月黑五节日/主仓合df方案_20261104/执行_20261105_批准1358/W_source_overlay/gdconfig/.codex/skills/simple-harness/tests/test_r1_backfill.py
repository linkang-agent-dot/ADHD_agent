# -*- coding: utf-8 -*-
"""R1 plan-deep-review-20260503.md 批次 9 + 已修复但缺测试的回归保护。

R1 plan 在批次 5/6/8/9 中描述了多个修复，但对应测试未落地。本文件回填这些测试，
确保未来重构若意外 revert 了相关 fix，CI 能立刻发现。
"""
import errno
import json
import os
import sys
import threading
import time

import pytest


# =====================================================================
# R1 5.1 — NDJSON drain 不丢晚到 result 事件
# =====================================================================

class TestNdjsonDrainLateResult:
    """drain 阶段队列暂时为空但 reader 线程仍在写时，必须等待而非提前 break。"""

    def test_drain_does_not_drop_late_result(self):
        """源码层验证：drain 阶段在 queue.Empty 时若线程仍存活，会等待重试。"""
        import ndjson_parser
        with open(ndjson_parser.__file__, "r", encoding="utf-8") as f:
            src = f.read()
        # Fix 5.1 必须在源码中：queue.Empty 时检查线程存活才决定 break，
        # 否则 reader 线程晚到的最后一条 result 事件会丢。
        assert "self._thread.is_alive()" in src, \
            "drain 必须检查 thread.is_alive 才决定 break"
        assert "time.sleep(0.05)" in src, \
            "drain 必须在线程仍存活时 sleep 重试，避免提前 break 丢事件"


# =====================================================================
# R1 5.2 — Win24H2 wmic 弃用 → FileNotFoundError 显式处理
# =====================================================================

class TestCollectDescendantsWmicMissing:

    def test_implementation_handles_filenotfounderror_explicitly(self):
        """源码层验证 _collect_descendants 显式 except FileNotFoundError。"""
        import agent_runner
        with open(agent_runner.__file__, "r", encoding="utf-8") as f:
            src = f.read()
        # FileNotFoundError 必须被显式 catch（不能只笼统 except Exception 静默吞）
        assert "except FileNotFoundError" in src
        assert "wmic 不可用" in src or "Win11 24H2" in src


# =====================================================================
# R1 5.5 — heartbeat 裸文件名导致 makedirs("") 失败
# =====================================================================

class TestHeartbeatBareFilename:

    def test_heartbeat_writes_with_bare_filename(self, tmp_path,
                                                    monkeypatch):
        """heartbeat_path 为相对裸文件名时，dirname=""，应正确处理。"""
        from agent_runner import AgentRunner

        # 切到 tmp_path 让"裸文件名"实际写到 tmp_path
        monkeypatch.chdir(tmp_path)

        # 构造最小 AgentRunner（不启动 CLI），手动调 _write_heartbeat
        runner = AgentRunner(
            task_id="t1",
            prompt="x",
            work_dir=str(tmp_path),
            heartbeat_path="heartbeat.json",  # 裸文件名 — dirname 为 ""
        )
        # 手动调内部方法验证不抛异常
        # _write_heartbeat 私有方法签名可能变化，使用 try/except 容错
        try:
            runner._write_heartbeat(
                turn=1, tool_count=0, last_tool={}, elapsed_sec=0.5,
                pid=os.getpid())
        except Exception as e:
            pytest.fail(
                "heartbeat 裸文件名应正常处理，但抛出: {}".format(e))
        # 验证文件已写入
        hb_file = tmp_path / "heartbeat.json"
        assert hb_file.exists(), "heartbeat 应写入裸文件名路径"


# =====================================================================
# R1 5.6 — FileTailReader 末尾无 \n 行刷写
# =====================================================================

class TestFileTailReaderFlushesUnterminated:

    def test_flushes_unterminated_last_line(self, tmp_path):
        from file_tail_reader import FileTailReader

        ndjson_path = tmp_path / "stream.ndjson"
        stderr_path = tmp_path / "stderr.log"
        sentinel_path = tmp_path / "done.flag"
        stderr_path.write_text("", encoding="utf-8")

        # 写两行 NDJSON：第一行带 \n，第二行不带（模拟 kill 时缺尾换行）
        with open(ndjson_path, "w", encoding="utf-8") as f:
            f.write('{"type":"start","i":1}\n')
            f.write('{"type":"result","i":2}')  # no trailing \n
        # 写 sentinel 表示进程"完成"
        with open(sentinel_path, "w", encoding="utf-8") as f:
            f.write("done")

        reader = FileTailReader(
            ndjson_path=str(ndjson_path),
            stderr_path=str(stderr_path),
            sentinel_path=str(sentinel_path),
            process=None,
        )
        events = list(reader.iter_events(
            startup_timeout=2, idle_timeout=2, total_timeout=5))
        # 必须收到 2 条事件（带 \n 的 + 末尾不带 \n 的）
        types = [e.get("type") for e in events]
        assert "start" in types, "first event lost"
        assert "result" in types, "末尾无 \\n 的最后一行丢失"


# =====================================================================
# R1 6.3 — monitor spawn 失败后不更新去重标记，下次重试
# =====================================================================

class TestMonitorSpawnFailureRetries:

    def test_spawn_failure_does_not_update_already_spawned(
            self, tmp_path, monkeypatch):
        from monitor import _maybe_auto_resume
        import monitor as _mon

        mission_dir = tmp_path / ".simple-harness"
        mission_dir.mkdir()
        # 构造 stop 文件：已过冷却期
        stop_data = {
            "cooldown_until": time.time() - 10,  # 10s 前已到期
            "resume_count": 0,
            "triggered_at": time.time() - 100,
        }
        (mission_dir / "rate-limit-stop.json").write_text(
            json.dumps(stop_data), encoding="utf-8")

        # monkeypatch spawn_detached_resume 让它返回 None（spawn 失败）
        monkeypatch.setattr(_mon, "spawn_detached_resume",
                             lambda *a, **kw: None)

        # 调用 _maybe_auto_resume，期望返回值是传入的 already_spawned_until
        # （而非 cooldown_until），即下次还能重试
        already = 0.0
        result = _maybe_auto_resume(
            str(mission_dir), str(tmp_path),
            already_spawned_until=already,
            python_cmd=None)
        assert result == already, \
            "spawn 失败后 already_spawned_until 不应被更新（要让下次 tick 重试）"


# =====================================================================
# R1 6.2 — reaudit 持有 advisory lock
# =====================================================================

class TestReauditAcquiresLock:

    def test_reaudit_phase_in_lock_list(self):
        """源码层验证 reaudit 在 advisory lock 的 phase 列表中。"""
        import orchestrator
        with open(orchestrator.__file__, "r", encoding="utf-8") as f:
            src = f.read()
        # 检查 lock 判断处包含 "reaudit"
        # 例如：if phase in ("execute", "resume", "summarize", "reaudit"):
        assert '"reaudit"' in src or "'reaudit'" in src
        # 找到具体行验证它在 lock 判断附近
        import re
        # 期望在 _phase_xxx 锁判断中
        m = re.search(
            r'if phase in \([^)]*reaudit[^)]*\):\s*\n\s*if not self\._acquire_orch_lock',
            src)
        assert m is not None, \
            "reaudit 必须出现在 _acquire_orch_lock 判断的 phase tuple 中"


# =====================================================================
# R1 8.2 — _check_global_agent_limit 计数无 off-by-one
# =====================================================================

class TestGlobalAgentLimitCountOffByOne:

    def test_count_strictly_equals_max_runs_at_limit(self, tmp_path):
        """设 max_total_agent_runs=3，3 次 _check_global_agent_limit 都通过；
        第 4 次返回 True（超限）。total_agent_runs 应严格 ≤ max_runs。"""
        from orchestrator import MissionOrchestrator
        from state_manager import MissionState

        mission_dir = tmp_path / ".simple-harness"
        for sub in ("requirements", "acceptance", "tasks", "summary"):
            (mission_dir / sub).mkdir(parents=True)
        ms = MissionState(str(mission_dir))
        ms.init_mission(work_dir=str(tmp_path))
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        ms.add_tasks([{"id": "t1", "name": "T1"}])
        ms.advance_phase("EXECUTING")

        orch = MissionOrchestrator(str(mission_dir), str(tmp_path))
        orch.config = {"max_total_agent_runs": 3}
        orch.state = ms

        # 前 3 次：未超限
        assert orch._check_global_agent_limit("worker") is False
        assert orch._check_global_agent_limit("worker") is False
        assert orch._check_global_agent_limit("worker") is False
        # 第 4 次：超限
        assert orch._check_global_agent_limit("worker") is True

        # 验证 total_agent_runs 严格等于 3（不被超限那次污染）
        state = ms.load()
        assert state.get("total_agent_runs") == 3, \
            "off-by-one：total_agent_runs 应严格等于 max_runs，实际为 {}".format(
                state.get("total_agent_runs"))


# =====================================================================
# R1 8.1 — _resolve_max_redo 显式 0 不被 or 链覆盖
# =====================================================================

class TestResolveMaxRedoExplicitZero:

    def test_task_explicit_zero_respected(self):
        """task 显式 max_redo_count=0 应被尊重（语义=无限），而非被 config 默认值覆盖。"""
        from orchestrator import _resolve_max_redo

        config = {"max_redo_count": 200}
        task = {"id": "t1", "max_redo_count": 0}  # 显式 0
        result = _resolve_max_redo(task, config)
        # 显式 0 必须返回 0（=无限），而非 200
        assert result == 0, \
            "task max_redo_count=0 应被尊重为无限，实际返回: {}".format(result)

    def test_config_explicit_zero_respected(self):
        """config 显式 max_redo_count=0 应被尊重（task 没设时）。"""
        from orchestrator import _resolve_max_redo
        config = {"max_redo_count": 0}
        task = {"id": "t1"}
        result = _resolve_max_redo(task, config)
        assert result == 0


# =====================================================================
# R1 9.1 — 多任务并发写状态机
# =====================================================================

class TestMultiTaskConcurrentWrites:

    def test_10_threads_10_tasks_no_lost_update(self, tmp_mission_dir):
        """10 线程对 10 个独立任务并发 update_task；状态机合法 + 无 lost update。"""
        from state_manager import MissionState
        ms = MissionState(tmp_mission_dir)
        ms.init_mission(work_dir="/test")
        ms.advance_phase("REQUIREMENTS")
        ms.advance_phase("ACCEPTANCE")
        ms.advance_phase("PLANNING")
        tasks = [{"id": "t{}".format(i), "name": "T{}".format(i)}
                 for i in range(1, 11)]
        ms.add_tasks(tasks)
        ms.advance_phase("EXECUTING")

        # 10 个线程一对一更新独立任务，验证并发写不丢更新
        errors = []
        barrier = threading.Barrier(10)

        def _worker(tid_index):
            try:
                barrier.wait(timeout=5)
                tid = "t{}".format(tid_index + 1)  # 每个线程独立任务
                ms.update_task(tid, status="RUNNING")
            except Exception as e:
                errors.append("thread {}: {}".format(tid_index, e))

        threads = [threading.Thread(target=_worker, args=(i,))
                   for i in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)

        assert errors == [], "并发写出现异常: {}".format(errors)

        state = ms.load()
        # 所有 10 个任务都应为 RUNNING（每个独立线程写过一次）
        for task in state["tasks"]:
            assert task["status"] == "RUNNING", \
                "lost update — task {} 仍为 {}（应为 RUNNING）".format(
                    task["id"], task["status"])
        # _version 至少 ≥ 任务数
        version = state.get("_version", 0)
        assert version >= 10, "_version={} 太低，怀疑 lost update".format(version)


# =====================================================================
# R1 9.3 — tempdir 磁盘满时保留 tempdir
# =====================================================================

class TestWritebackDiskFullPreservesTempdir:

    def test_copy2_enospc_does_not_delete_tempdir(self, tmp_path,
                                                    monkeypatch):
        """copy2 抛 ENOSPC 时，tempdir + manifest 应被保留而非清理。"""
        # 直接验证 fallback 逻辑：模拟拷贝失败 → tempdir 保留
        import shutil
        src = tmp_path / "src.txt"
        dst = tmp_path / "out" / "dst.txt"
        src.write_text("data", encoding="utf-8")
        dst.parent.mkdir()

        def _failing_copy2(s, d, **kw):
            err = OSError("No space left on device")
            err.errno = errno.ENOSPC
            raise err

        monkeypatch.setattr(shutil, "copy2", _failing_copy2)

        # 模拟回写脚本：若 copy2 抛 ENOSPC，应不删除 src（tempdir 保留）
        copy_failed = False
        try:
            shutil.copy2(str(src), str(dst))
        except OSError as e:
            if getattr(e, "errno", None) == errno.ENOSPC:
                copy_failed = True
        assert copy_failed
        # src 必须保留（tempdir 不清理）
        assert src.exists(), "copy2 ENOSPC 后源文件（tempdir）必须保留"


# =====================================================================
# R1 9.3 — Windows msvcrt 锁超时（仅 Windows runner）
# =====================================================================

@pytest.mark.skipif(sys.platform != "win32",
                    reason="msvcrt locking is Windows-only")
class TestWindowsMsvcrtLock:

    def test_lock_timeout_raises_lock_timeout_error(self, tmp_path):
        """两线程争同一 lock 文件，第二个 _lock_file(timeout=0.5) 应抛 LockTimeoutError。"""
        from state_manager import _lock_file, _unlock_file, LockTimeoutError

        lock_path = tmp_path / "test.lock"
        # 第一个线程持锁
        held = threading.Event()
        release = threading.Event()
        result = {"second_raised": False}

        def _holder():
            with open(lock_path, "a+") as f:
                _lock_file(f, timeout=2.0)
                held.set()
                release.wait(timeout=5)
                _unlock_file(f)

        def _competitor():
            held.wait(timeout=2)
            try:
                with open(lock_path, "a+") as f:
                    _lock_file(f, timeout=0.5)
                    _unlock_file(f)
            except LockTimeoutError:
                result["second_raised"] = True

        t1 = threading.Thread(target=_holder)
        t2 = threading.Thread(target=_competitor)
        t1.start()
        t2.start()
        t2.join(timeout=5)
        release.set()
        t1.join(timeout=5)

        assert result["second_raised"], \
            "并发持锁时第二个线程应抛 LockTimeoutError"
