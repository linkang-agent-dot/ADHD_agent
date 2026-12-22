# -*- coding: utf-8 -*-
"""Real Codex CLI coverage for mock-covered Codex orchestration scenarios.

These tests intentionally do not monkeypatch AgentRunner, subprocess, Auditor, or
MissionOrchestrator.  They are the real-environment counterpart to the fast
Codex flow tests that use fakes for deterministic unit coverage.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from cli_adapter import build_adapter
from state_manager import MissionState


pytestmark = pytest.mark.real_cli


def _require_codex_cli() -> str:
    codex = shutil.which("codex")
    if not codex:
        pytest.skip("codex CLI not found in PATH")
    status = subprocess.run(
        [codex, "login", "status"],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=30,
    )
    if status.returncode != 0:
        pytest.skip("codex CLI is not authenticated: {}".format(
            (status.stdout + status.stderr).strip()[:300]))
    return codex


def _read_codex_text(stdout: str, adapter) -> str:
    parts = []
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        text = adapter.extract_text(event)
        if text:
            parts.append(text)
    return "\n".join(parts)


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _make_codex_mission(tmp_path: Path) -> tuple[Path, Path]:
    work_dir = tmp_path / "work"
    mission_dir = work_dir / ".simple-harness"
    (work_dir / "artifacts").mkdir(parents=True, exist_ok=True)
    for subdir in ("requirements", "acceptance", "tasks", "summary"):
        (mission_dir / subdir).mkdir(parents=True, exist_ok=True)

    state = MissionState(str(mission_dir))
    state.init_mission(work_dir=str(work_dir), config={
        "cli_type": "codex",
        "cli_path": "codex",
        "silent_mode": True,
        "windowed": False,
        "isolation_mode": "shared",
        "max_concurrent_workers": 1,
        "max_audit_concurrency": 1,
        "startup_timeout_minutes": 3,
        "idle_timeout_minutes": 5,
        "timeout_minutes": 20,
        "max_retry_count": 1,
        "max_redo_count": 1,
        "max_total_agent_runs": 0,
        "tiers": {
            "worker": {"model": "claude-sonnet-4-6[1m]", "effort": "high"},
            "advanced": {"model": "claude-opus-4-6[1m]", "effort": "max"},
        },
        "role_tier": {
            "worker": "worker",
            "audit": "advanced",
            "summarize": "worker",
        },
    })

    _write(
        mission_dir / "requirements" / "user-input.md",
        "Run a real Codex CLI simple-harness flow. No mocks or fake subprocesses.\n",
    )
    _write(
        mission_dir / "requirements" / "requirement.md",
        "# Requirement\n\n"
        "## 目标\n"
        "Run simple-harness end-to-end with real Codex CLI worker, audit, and summary.\n\n"
        "## 范围\n"
        "Use only this temporary work directory and create one sentinel artifact.\n",
    )
    _write(
        mission_dir / "acceptance" / "criteria.md",
        "# Acceptance Criteria\n\n"
        "- 验证 current task creates `artifacts/codex-real.txt` containing exactly "
        "`SIMPLE_HARNESS_CODEX_REAL_PYTEST`.\n"
        "- verify mission config uses `cli_type: codex` and `cli_path: codex`.\n"
        "- 检查 current task change report only changes its declared artifact under `artifacts/`.\n",
    )
    _write(
        mission_dir / "acceptance" / "iron-rules.md",
        "# Iron Rules\n\n"
        "- Do not edit files outside the temporary work directory.\n"
        "- Do not use mocks, fake subprocesses, or wrapper scripts.\n"
        "- Do not require final summary during per-task audit.\n",
    )
    _write(
        mission_dir / "tasks" / "shared-context.md",
        "# Shared Context\n\n"
        "This is a real Codex CLI validation run. Create only declared artifacts.\n",
    )
    _write(
        mission_dir / "tasks" / "task-001" / "context.md",
        "# Create real Codex sentinel\n\n"
        "## 目标\n"
        "Create `artifacts/codex-real.txt`.\n\n"
        "## 预期产出\n"
        "The file must contain exactly one line:\n\n"
        "SIMPLE_HARNESS_CODEX_REAL_PYTEST\n\n"
        "## 约束\n"
        "Do not modify `.simple-harness/mission.json`, audit files, or summary files.\n",
    )

    state.advance_phase("REQUIREMENTS")
    state.advance_phase("ACCEPTANCE")
    state.advance_phase("PLANNING")
    state.add_tasks([{
        "id": "task-001",
        "name": "Create real Codex sentinel",
        "depends_on": [],
        "input_files": [],
        "output_files": ["artifacts/codex-real.txt"],
        "acceptance_criteria": (
            "验证 `artifacts/codex-real.txt` exists and exact content is "
            "SIMPLE_HARNESS_CODEX_REAL_PYTEST."
        ),
    }])
    state.advance_phase("EXECUTING")
    return mission_dir, work_dir


def test_real_codex_adapter_runs_gpt55_low_and_high() -> None:
    """Real replacement for mocked Codex adapter model/effort coverage."""
    _require_codex_cli()
    adapter = build_adapter("codex", cli_path="codex")
    cases = [
        ("claude-sonnet-4-6[1m]", "high", "gpt-5.5", "low", "REAL_CODEX_PYTEST_GPT55_LOW"),
        ("claude-opus-4-6[1m]", "max", "gpt-5.5", "high", "REAL_CODEX_PYTEST_GPT55_HIGH"),
    ]
    for abstract_model, abstract_effort, expected_model, expected_effort, marker in cases:
        model = adapter.resolve_model(abstract_model)
        effort = adapter.resolve_effort_for_model(abstract_model, abstract_effort)
        assert model.value == expected_model
        assert effort.value == expected_effort

        command = adapter.build_command(model=model.value, effort=effort.value)
        assert "--model" in command
        assert command[command.index("--model") + 1] == expected_model
        assert 'model_reasoning_effort="{}"'.format(expected_effort) in command

        completed = subprocess.run(
            command,
            input="Return exactly this marker and nothing else: {}\n".format(marker),
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=240,
        )
        output_text = _read_codex_text(completed.stdout, adapter)
        assert completed.returncode == 0, completed.stderr[:1000]
        assert marker in output_text


def test_real_codex_simple_harness_worker_audit_summary(tmp_path: Path) -> None:
    """Real replacement for the mocked Codex execute→audit→summary flow test."""
    _require_codex_cli()
    mission_dir, work_dir = _make_codex_mission(tmp_path)
    repo_root = Path(__file__).resolve().parents[4]
    orchestrator = repo_root / ".codex" / "skills" / "simple-harness" / "scripts" / "orchestrator.py"

    completed = subprocess.run(
        [
            sys.executable,
            str(orchestrator),
            "--mission-dir",
            str(mission_dir),
            "--phase",
            "execute",
            "--work-dir",
            str(work_dir),
            "--silent",
        ],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=1200,
    )
    assert completed.returncode == 0, completed.stdout[-2000:] + completed.stderr[-2000:]

    archives = sorted(work_dir.glob(".simple-harness-archive-*"))
    assert archives, "orchestrator should archive the completed mission"
    archive = archives[-1]

    artifact = work_dir / "artifacts" / "codex-real.txt"
    assert artifact.is_file()
    assert artifact.read_text(encoding="utf-8").strip() == "SIMPLE_HARNESS_CODEX_REAL_PYTEST"

    mission = json.loads((archive / "mission.json").read_text(encoding="utf-8"))
    assert mission["phase"] == "DONE"
    assert mission["config"]["cli_type"] == "codex"
    assert mission["config"]["cli_path"] == "codex"
    assert mission["tasks"][0]["status"] == "AUDIT_PASS"

    verdict = json.loads((archive / "tasks" / "task-001" / "audit_verdict.json").read_text(encoding="utf-8"))
    assert verdict["verdict"] == "PASS"
    assert not [c for c in verdict.get("criteria_results", []) if not c.get("passed")]

    summary = archive / "summary" / "summary.md"
    assert summary.is_file()
    assert "AUDIT_PASS" in summary.read_text(encoding="utf-8", errors="replace")
