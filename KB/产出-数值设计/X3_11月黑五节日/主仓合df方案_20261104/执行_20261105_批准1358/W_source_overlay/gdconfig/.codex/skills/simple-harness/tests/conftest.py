# -*- coding: utf-8 -*-
"""Shared fixtures for simple-harness tests."""

import json
import logging
import os
import sys

import pytest

# Ensure scripts/ and hooks/ are importable
_skill_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_skill_root, "scripts"))
sys.path.insert(0, os.path.join(_skill_root, "hooks"))

_conftest_logger = logging.getLogger("simple_harness.test.conftest")


@pytest.fixture
def tmp_mission_dir(tmp_path):
    """Create a bare .simple-harness directory structure."""
    md = tmp_path / ".simple-harness"
    for sub in ("requirements", "acceptance", "tasks", "summary"):
        (md / sub).mkdir(parents=True)
    return str(md)


@pytest.fixture
def sample_state(tmp_mission_dir):
    """A MissionState pointed at tmp_mission_dir, not yet initialized."""
    from state_manager import MissionState
    return MissionState(tmp_mission_dir)


@pytest.fixture
def initialized_state(tmp_mission_dir):
    """A MissionState advanced to EXECUTING with 2 sample tasks."""
    from state_manager import MissionState

    ms = MissionState(tmp_mission_dir)
    ms.init_mission(work_dir="/fake/work")
    ms.advance_phase("REQUIREMENTS")
    ms.advance_phase("ACCEPTANCE")
    ms.advance_phase("PLANNING")
    ms.add_tasks([
        {"id": "t1", "name": "Task 1", "depends_on": []},
        {"id": "t2", "name": "Task 2", "depends_on": ["t1"]},
    ])
    ms.advance_phase("EXECUTING")
    return ms


@pytest.fixture
def populated_mission_dir(tmp_mission_dir, tmp_path):
    """A mission dir with all Phase 1-3 docs populated.

    6.11: teardown explicitly removes *.lock files (including orchestrator-running.lock
    and any CAS locks) to avoid cross-test contamination.  After cleanup a residual
    scan warns (but does not raise) about any leftover .lock / staging /
    writeback-manifest artifacts so that debugging is easier.
    """
    md = tmp_mission_dir

    with open(os.path.join(md, "requirements", "requirement.md"), "w", encoding="utf-8") as f:
        f.write("# 需求\n\n## 目标\n\n测试需求内容\n\n## 范围\n\n- 包含: 测试")

    with open(os.path.join(md, "acceptance", "criteria.md"), "w", encoding="utf-8") as f:
        f.write(
            "# 验收标准\n\n"
            "1. 功能正常运行：验证方式：执行自动化测试脚本，全部用例通过\n"
            "2. 产出文件存在：如何验证：检查 output/ 目录下生成了预期文件\n"
        )

    with open(os.path.join(md, "acceptance", "iron-rules.md"), "w", encoding="utf-8") as f:
        f.write("# 铁律\n\n1. 不许偷懒")

    with open(os.path.join(md, "tasks", "shared-context.md"), "w", encoding="utf-8") as f:
        f.write("# 公共上下文\n\n测试项目背景")

    task_dir = os.path.join(md, "tasks", "t1")
    os.makedirs(task_dir, exist_ok=True)
    with open(os.path.join(task_dir, "context.md"), "w", encoding="utf-8") as f:
        f.write("# 任务 t1\n\n## 目标\n\n做点什么\n\n## 预期产出\n\n产出文件")
    with open(os.path.join(task_dir, "result.md"), "w", encoding="utf-8") as f:
        f.write("# 任务 t1 执行结果\n\n## 执行摘要\n\n任务完成\n\n## 产出物清单\n\n- 无")

    task_dir2 = os.path.join(md, "tasks", "t2")
    os.makedirs(task_dir2, exist_ok=True)
    with open(os.path.join(task_dir2, "context.md"), "w", encoding="utf-8") as f:
        f.write("# 任务 t2\n\n## 目标\n\n做另一件事\n\n## 预期产出\n\n产出文件")
    with open(os.path.join(task_dir2, "result.md"), "w", encoding="utf-8") as f:
        f.write("# 任务 t2 执行结果\n\n## 执行摘要\n\n任务完成\n\n## 产出物清单\n\n- 无")

    yield md

    # ---- teardown: 6.11 explicit lock / staging cleanup ----
    _cleanup_locks_and_staging(md)

    # ---- residual scan: warn (not raise) on any leftover artifacts ----
    _warn_on_residual_artifacts(tmp_path)


def _cleanup_locks_and_staging(mission_dir: str) -> None:
    """Walk mission_dir and forcibly remove *.lock files and staging dirs."""
    for root, dirs, files in os.walk(mission_dir, topdown=False):
        for fname in files:
            if fname.endswith(".lock"):
                fpath = os.path.join(root, fname)
                try:
                    os.remove(fpath)
                except OSError:
                    pass  # best-effort; may already be gone
        # remove staging directories if they exist
        for dname in list(dirs):
            if dname == "staging":
                import shutil
                dpath = os.path.join(root, dname)
                try:
                    shutil.rmtree(dpath, ignore_errors=True)
                except OSError:
                    pass


def _warn_on_residual_artifacts(tmp_path) -> None:
    """Scan tmp_path for leftover .lock / staging / writeback-manifest files
    after teardown and emit logger.warning for each one found.
    Does NOT raise — only aids debugging.
    """
    residuals = []
    try:
        tmp_str = str(tmp_path)
        for root, dirs, files in os.walk(tmp_str):
            for fname in files:
                if (fname.endswith(".lock")
                        or fname == "writeback-manifest.json"
                        or fname.startswith("writeback-manifest")):
                    residuals.append(os.path.join(root, fname))
            for dname in dirs:
                if dname == "staging":
                    residuals.append(os.path.join(root, dname) + os.sep)
    except Exception:
        pass  # best-effort scan

    for path in residuals:
        _conftest_logger.warning(
            "Residual test artifact detected after teardown: %s", path
        )


# ---------------------------------------------------------------------------
# 6.12 — FakeAgentRunner: inherits AgentRunner, only overrides run()
# ---------------------------------------------------------------------------

def _build_fake_agent_runner_class():
    """Build the FakeAgentRunner class after agent_runner is importable.
    Called lazily to avoid import-time side effects.
    """
    from agent_runner import AgentRunner

    class FakeAgentRunner(AgentRunner):
        """True subclass of AgentRunner that calls the real __init__ so that
        future additions to AgentRunner.__init__ are never silently skipped,
        but overrides run() to return a pre-configured result without touching
        the real Claude CLI subprocess.

        Usage in tests:

            def test_something(fake_agent_runner_class, monkeypatch):
                class _FakeRunner(fake_agent_runner_class):
                    def run(self):
                        return AgentResult(task_id=self.task_id,
                                           status="SUCCESS",
                                           output_text="VERDICT: PASS")
                import auditor as _m
                monkeypatch.setattr(_m, "AgentRunner", _FakeRunner)

        Subclasses MUST override ``run()``.  Any constructor kwargs are
        forwarded verbatim to the real ``AgentRunner.__init__``, which means if
        new required fields are added in the future, tests will fail loudly
        rather than silently passing with a hollow fake.

        Captured constructor kwargs are stored in ``self._init_kwargs`` so
        tests can assert on model, effort, tier, etc.
        """

        def __init__(self, **kwargs):
            # Store all kwargs before real __init__ so assertions work even if
            # __init__ raises.
            self._init_kwargs = dict(kwargs)
            # Provide minimal defaults so tests that omit optional fields still
            # call real __init__ without errors.
            kwargs.setdefault("prompt", "fake-prompt")
            kwargs.setdefault("work_dir", "/tmp/fake-work")
            super().__init__(**kwargs)

        @property
        def task_id(self) -> str:
            """Convenience alias for self._task_id (the real field)."""
            return self._task_id

        def run(self):  # pragma: no cover
            raise NotImplementedError(
                "FakeAgentRunner subclass must implement run(). "
                "Did you forget to override it?"
            )

    return FakeAgentRunner


# Lazily-initialized singleton (built on first fixture use)
_FakeAgentRunnerClass = None


def _get_fake_agent_runner_class():
    global _FakeAgentRunnerClass
    if _FakeAgentRunnerClass is None:
        _FakeAgentRunnerClass = _build_fake_agent_runner_class()
    return _FakeAgentRunnerClass


# Module-level name: built eagerly since scripts/ is on sys.path by the time
# conftest.py is loaded (pytest.ini: pythonpath = scripts hooks).
# Falls back to lazy load if import fails for any reason.
try:
    FakeAgentRunner = _build_fake_agent_runner_class()
except Exception:
    FakeAgentRunner = None  # type: ignore[assignment]


@pytest.fixture
def fake_agent_runner_class():
    """Fixture that returns the FakeAgentRunner class itself.

    Useful when a test needs to subclass FakeAgentRunner inline:

        def test_something(fake_agent_runner_class, monkeypatch):
            class _FakeRunner(fake_agent_runner_class):
                def run(self):
                    return AgentResult(...)
            import auditor as _m
            monkeypatch.setattr(_m, "AgentRunner", _FakeRunner)
    """
    return _get_fake_agent_runner_class()


@pytest.fixture
def fake_agent_runner_factory():
    """Factory fixture that creates a FakeAgentRunner subclass with a
    configurable run() return value.

    Usage:
        def test_something(fake_agent_runner_factory, monkeypatch):
            FakeRunner = fake_agent_runner_factory("VERDICT: PASS")
            monkeypatch.setattr("auditor.AgentRunner", FakeRunner)
    """
    from agent_runner import AgentResult
    _base = _get_fake_agent_runner_class()

    def _factory(output_text="VERDICT: PASS", status="SUCCESS",
                 task_id_suffix="-fake", **extra_result_kwargs):
        class _FakeRunner(_base):
            def run(self):
                tid = self._init_kwargs.get("task_id", "unknown") + task_id_suffix
                return AgentResult(
                    task_id=tid,
                    status=status,
                    output_text=output_text,
                    **extra_result_kwargs,
                )
        return _FakeRunner

    return _factory
