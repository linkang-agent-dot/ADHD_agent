# -*- coding: utf-8 -*-
"""Tests for monitor.py 的 rate-limit 自动 resume 功能。

覆盖：
  - read_rate_limit_stop 读取/容错
  - _maybe_auto_resume 在冷却未到期时不触发；到期触发一次；不重复触发
  - spawn_detached_resume 被 monkey-patch 后的交互
"""
from __future__ import annotations

import json
import os
import time

import pytest

import monitor


def _write_stop(mission_dir: str, cooldown_until: float, **extra) -> str:
    path = os.path.join(mission_dir, monitor.RATE_LIMIT_STOP_FILENAME)
    payload = {
        "triggered_at": time.time(),
        "triggered_at_iso": "2026-04-24T00:00:00+08:00",
        "cooldown_hours": 4.0,
        "cooldown_until": cooldown_until,
        "source_phase": "execute",
        "source_task_id": "task-001",
        "agent_role": "worker",
        "reset_source": "parsed",
        "rate_limit_message": "hit your limit · resets 12:50pm",
    }
    payload.update(extra)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f)
    return path


class TestReadRateLimitStop:
    def test_none_when_absent(self, tmp_mission_dir):
        assert monitor.read_rate_limit_stop(tmp_mission_dir) is None

    def test_returns_dict(self, tmp_mission_dir):
        _write_stop(tmp_mission_dir, cooldown_until=time.time() + 3600)
        data = monitor.read_rate_limit_stop(tmp_mission_dir)
        assert data is not None
        assert "cooldown_until" in data
        assert data["agent_role"] == "worker"

    def test_none_on_missing_field(self, tmp_mission_dir):
        """损坏/缺字段的 stop 文件返回 None，交由上层决定（不能当做"已过期"处理）。"""
        path = os.path.join(tmp_mission_dir, monitor.RATE_LIMIT_STOP_FILENAME)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"random": "junk"}, f)
        assert monitor.read_rate_limit_stop(tmp_mission_dir) is None

    def test_none_on_corrupt_json(self, tmp_mission_dir):
        path = os.path.join(tmp_mission_dir, monitor.RATE_LIMIT_STOP_FILENAME)
        with open(path, "w", encoding="utf-8") as f:
            f.write("{not-json")
        assert monitor.read_rate_limit_stop(tmp_mission_dir) is None


class TestMaybeAutoResume:
    def test_noop_when_no_stop_file(self, tmp_mission_dir, monkeypatch):
        spawned = []
        monkeypatch.setattr(monitor, "spawn_detached_resume",
                             lambda *a, **kw: spawned.append(a) or 12345)
        result = monitor._maybe_auto_resume(tmp_mission_dir, ".", 0.0, None)
        assert result == 0.0
        assert spawned == []

    def test_noop_when_cooldown_not_expired(self, tmp_mission_dir, monkeypatch):
        _write_stop(tmp_mission_dir, cooldown_until=time.time() + 600)
        spawned = []
        monkeypatch.setattr(monitor, "spawn_detached_resume",
                             lambda *a, **kw: spawned.append(a) or 12345)
        result = monitor._maybe_auto_resume(tmp_mission_dir, ".", 0.0, None)
        assert result == 0.0
        assert spawned == []

    def test_spawns_after_cooldown_expired(self, tmp_mission_dir, monkeypatch):
        expired = time.time() - 10
        _write_stop(tmp_mission_dir, cooldown_until=expired)
        spawned = []
        monkeypatch.setattr(monitor, "spawn_detached_resume",
                             lambda *a, **kw: spawned.append(a) or 12345)
        result = monitor._maybe_auto_resume(tmp_mission_dir, ".", 0.0, None)
        assert result == expired
        assert len(spawned) == 1  # 触发一次

    def test_does_not_double_spawn(self, tmp_mission_dir, monkeypatch):
        """同一 cooldown 窗口内反复调用不应重复 spawn。"""
        expired = time.time() - 10
        _write_stop(tmp_mission_dir, cooldown_until=expired)
        spawned = []
        monkeypatch.setattr(monitor, "spawn_detached_resume",
                             lambda *a, **kw: spawned.append(a) or 12345)
        # 第一次：触发
        r1 = monitor._maybe_auto_resume(tmp_mission_dir, ".", 0.0, None)
        # 第二次：同窗口，不再触发
        r2 = monitor._maybe_auto_resume(tmp_mission_dir, ".", r1, None)
        assert r1 == r2 == expired
        assert len(spawned) == 1

    def test_spawns_again_for_new_window(self, tmp_mission_dir, monkeypatch):
        """orchestrator 删除老 stop 并写入新 stop 后，新一轮到期应再次触发。"""
        spawned = []
        monkeypatch.setattr(monitor, "spawn_detached_resume",
                             lambda *a, **kw: spawned.append(a) or 12345)

        # 第一个窗口到期 → 触发 → already_spawned_until 被记住
        first_until = time.time() - 10
        _write_stop(tmp_mission_dir, cooldown_until=first_until)
        already = monitor._maybe_auto_resume(tmp_mission_dir, ".", 0.0, None)
        assert already == first_until
        assert len(spawned) == 1

        # 模拟 orchestrator 删旧文件并新建一个窗口
        os.remove(monitor.rate_limit_stop_path(tmp_mission_dir))
        second_until = time.time() - 5  # 也已过期
        _write_stop(tmp_mission_dir, cooldown_until=second_until)
        already2 = monitor._maybe_auto_resume(tmp_mission_dir, ".", already, None)
        assert already2 == second_until
        assert len(spawned) == 2  # 新窗口重新触发


class TestMonitorSkipsWhenNoStopFile:
    """Fix 1.10: monitor 看不到 stop 文件时不 spawn（已删除 = 短冷却后 orchestrator 已恢复）。"""

    def test_monitor_skips_when_no_stop_file(self, tmp_mission_dir, monkeypatch):
        """stop 文件不存在时，_maybe_auto_resume 不应触发 spawn，
        已 spawned_until 不变（与初始值相同）。"""
        spawned = []
        monkeypatch.setattr(monitor, "spawn_detached_resume",
                             lambda *a, **kw: spawned.append(a) or 12345)

        # 确认 stop 文件不存在
        assert not os.path.isfile(monitor.rate_limit_stop_path(tmp_mission_dir))

        # 任意 already_spawned_until 值（例如模拟上次曾经 spawn 过）
        already = 12345.0
        result = monitor._maybe_auto_resume(tmp_mission_dir, ".", already, None)

        assert result == already, "stop 文件不存在时 already_spawned_until 不应变化"
        assert spawned == [], "stop 文件不存在时不应触发 spawn"


class TestSpawnDetachedResume:
    def test_returns_none_when_orchestrator_missing(
            self, tmp_mission_dir, monkeypatch, tmp_path, capsys):
        """orchestrator.py 不存在时返回 None 并打到 stderr，不抛。"""
        # 把 __file__ 指到一个没有 orchestrator.py 的临时目录
        fake_scripts = tmp_path / "fake_scripts"
        fake_scripts.mkdir()
        monkeypatch.setattr(monitor, "__file__",
                             str(fake_scripts / "monitor.py"))
        pid = monitor.spawn_detached_resume(tmp_mission_dir, ".")
        assert pid is None
        err = capsys.readouterr().err
        assert "orchestrator.py" in err

    def test_spawn_succeeds_with_fake_orchestrator(
            self, tmp_mission_dir, tmp_path, monkeypatch):
        """orchestrator.py 存在（即便是 no-op 脚本）时返回合法 PID。"""
        fake_scripts = tmp_path / "scripts"
        fake_scripts.mkdir()
        # 写一个立即退出的假 orchestrator.py
        orch = fake_scripts / "orchestrator.py"
        orch.write_text(
            "import sys\n"
            "print('fake orchestrator args:', sys.argv)\n",
            encoding="utf-8",
        )
        # 让 spawn_detached_resume 以为 monitor.py 与这个 orchestrator 同目录
        monkeypatch.setattr(monitor, "__file__", str(fake_scripts / "monitor.py"))
        pid = monitor.spawn_detached_resume(tmp_mission_dir, str(tmp_path))
        assert pid is not None
        assert isinstance(pid, int) and pid > 0
        # 等待假进程结束（秒级），避免泄漏
        # 不强制 wait，交给 OS 回收；只验证触发成功
