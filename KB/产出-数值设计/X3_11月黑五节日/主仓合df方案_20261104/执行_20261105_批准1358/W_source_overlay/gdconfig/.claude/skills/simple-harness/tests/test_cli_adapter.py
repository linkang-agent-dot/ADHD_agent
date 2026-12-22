# -*- coding: utf-8 -*-
"""Tests for cli_adapter.ClaudeCliAdapter.parse_rate_limit_reset."""
from __future__ import annotations

import time
from datetime import datetime
from pathlib import Path

import pytest

from cli_adapter import ClaudeCliAdapter, build_adapter, get_default_adapter


@pytest.fixture
def adapter():
    return ClaudeCliAdapter()


class TestParseRateLimitReset:
    """parse_rate_limit_reset 在不同文案下的行为。"""

    def test_none_on_empty(self, adapter):
        assert adapter.parse_rate_limit_reset("") is None
        assert adapter.parse_rate_limit_reset(None) is None  # type: ignore[arg-type]

    def test_none_on_unrelated(self, adapter):
        assert adapter.parse_rate_limit_reset("rate limit exceeded") is None
        assert adapter.parse_rate_limit_reset("http 429 too many requests") is None

    def test_absolute_pm_same_day(self, adapter):
        """当前 9:10 am，消息说 resets 12:50pm → 同日。"""
        now = datetime(2026, 4, 24, 9, 10, 0).timestamp()
        r = adapter.parse_rate_limit_reset(
            "You've hit your limit · resets 12:50pm (Asia/Shanghai)", now=now)
        assert r is not None
        delta = r - now
        # 同日 12:50pm，在有 tzdata 的系统下可能是 shanghai，否则本地；
        # 但此项目 CI 本地时区多为 Asia/Shanghai，两者一致。
        assert 3 * 3600 < delta < 5 * 3600

    def test_absolute_wraps_to_next_day(self, adapter):
        """当前已过 resets 时刻 → 自动加 24 小时。"""
        now = datetime(2026, 4, 24, 15, 0, 0).timestamp()
        r = adapter.parse_rate_limit_reset("resets 12:50pm", now=now)
        assert r is not None
        reset_dt = datetime.fromtimestamp(r)
        assert reset_dt.day == 25
        assert reset_dt.hour == 12 and reset_dt.minute == 50

    def test_absolute_12am_midnight(self, adapter):
        """12:00am = 当日 0 点；若当前已过则跳至次日 0 点。"""
        now = datetime(2026, 4, 24, 22, 0, 0).timestamp()
        r = adapter.parse_rate_limit_reset("resets 12:00am", now=now)
        assert r is not None
        reset_dt = datetime.fromtimestamp(r)
        assert reset_dt.hour == 0 and reset_dt.minute == 0
        assert reset_dt.day == 25

    def test_absolute_am(self, adapter):
        """4:30am 在当前 2:00am 之后，同日返回。"""
        now = datetime(2026, 4, 24, 2, 0, 0).timestamp()
        r = adapter.parse_rate_limit_reset("resets 4:30am", now=now)
        assert r is not None
        delta = r - now
        assert 2 * 3600 < delta < 3 * 3600

    def test_duration_hours_minutes(self, adapter):
        r = adapter.parse_rate_limit_reset("try again in 2h 15m", now=1_000_000)
        assert r == 1_000_000 + 2 * 3600 + 15 * 60

    def test_duration_hours_only(self, adapter):
        r = adapter.parse_rate_limit_reset("retry in 3 hours", now=1_000_000)
        assert r == 1_000_000 + 3 * 3600

    def test_duration_retry_after_seconds(self, adapter):
        r = adapter.parse_rate_limit_reset(
            "HTTP 429: retry-after: 3600", now=1_000_000)
        assert r == 1_000_000 + 3600

    def test_duration_minutes(self, adapter):
        r = adapter.parse_rate_limit_reset("wait in 45 minutes", now=1_000_000)
        assert r == 1_000_000 + 45 * 60

    def test_invalid_hour_rejected(self, adapter):
        assert adapter.parse_rate_limit_reset("resets 25:70pm") is None

    def test_priority_clock_beats_duration(self, adapter):
        """文本同时包含时钟和时长时，时钟优先。"""
        now = datetime(2026, 4, 24, 10, 0, 0).timestamp()
        r = adapter.parse_rate_limit_reset(
            "resets 12:30pm · retry in 1h", now=now)
        assert r is not None
        reset_dt = datetime.fromtimestamp(r)
        assert reset_dt.hour == 12 and reset_dt.minute == 30

    def test_unknown_tz_falls_back_to_local(self, adapter):
        """未知时区名 → 按本地时区解释（不抛异常）。"""
        now = datetime(2026, 4, 24, 2, 0, 0).timestamp()
        r = adapter.parse_rate_limit_reset(
            "resets 4:30am (Pacific/Nowhere)", now=now)
        assert r is not None
        delta = r - now
        assert 2 * 3600 < delta < 3 * 3600


class TestDetectRateLimit:
    """detect_rate_limit 精确匹配行为验证。"""

    def test_rate_limit_keyword_precision(self, adapter):
        """Anthropic CLI 风格的 stderr 应能触发 rate limit 检测。"""
        # 精确正则匹配：429 后跟认可关键字
        assert adapter.detect_rate_limit("Error: 429 Too Many Requests")
        assert adapter.detect_rate_limit("HTTP 429 too many requests")
        assert adapter.detect_rate_limit("API rate limit exceeded")
        assert adapter.detect_rate_limit("rate_limit hit, backing off")
        assert adapter.detect_rate_limit("ratelimit exceeded")
        # 带 error: 前缀的行，裸 429 也应触发（步骤 4 兜底）
        assert adapter.detect_rate_limit("error: status code 429")
        assert adapter.detect_rate_limit("Anthropic: received 429 from API")
        # overloaded / throttl 等非 429 关键字仍应触发
        assert adapter.detect_rate_limit("Claude is overloaded")
        assert adapter.detect_rate_limit("Request throttled by server")

    def test_business_log_with_429_does_not_trigger_rate_limit(self, adapter):
        """业务日志中含 '429' 但不符合 API 错误格式时，不应误触发 rate limit。"""
        # INFO: 前缀不在白名单，且不匹配 429+关键字 精确正则
        assert not adapter.detect_rate_limit(
            "INFO: server returned 429 backoff for upstream")
        assert not adapter.detect_rate_limit(
            "DEBUG: cache key 429abc lookup failed")
        assert not adapter.detect_rate_limit(
            "WARN: quest_id=429 not found in config")
        assert not adapter.detect_rate_limit(
            "server 429 backoff applied")
        # 纯数字上下文，不带任何前缀也不带认可后缀
        assert not adapter.detect_rate_limit("status=429")
        assert not adapter.detect_rate_limit("response code 429 (custom backoff)")


# ===========================================================================
# 批次 5.8 — session_id 白名单校验
# ===========================================================================


class TestBuildCommandSessionIdWhitelist:
    """5.8: build_command 对 resume_token (session_id) 做白名单校验,
    非法字符直接丢弃 --resume,避免 shell=True 路径下命令解析错误。"""

    def test_legal_session_id_passed_through(self, adapter):
        cmd = adapter.build_command(resume_token="abc-123_DEF.456")
        assert "--resume" in cmd
        idx = cmd.index("--resume")
        assert cmd[idx + 1] == "abc-123_DEF.456"

    def test_session_id_with_colon_allowed(self, adapter):
        # 现实场景:某些 CLI 用 prefix:uuid 形式
        cmd = adapter.build_command(resume_token="claude:abc-1234")
        assert "--resume" in cmd

    def test_session_id_with_space_dropped(self, adapter):
        cmd = adapter.build_command(resume_token="abc 123")
        assert "--resume" not in cmd

    def test_session_id_with_quote_dropped(self, adapter):
        cmd = adapter.build_command(resume_token="abc'; rm -rf /")
        assert "--resume" not in cmd

    def test_session_id_with_shell_metachars_dropped(self, adapter):
        for bad in ("$(whoami)", "`id`", "abc|cat", "abc&echo", ">/etc/passwd"):
            cmd = adapter.build_command(resume_token=bad)
            assert "--resume" not in cmd, "bad session_id 不应进入命令: {}".format(bad)

    def test_empty_session_id_skipped(self, adapter):
        cmd = adapter.build_command(resume_token="")
        assert "--resume" not in cmd

    def test_none_session_id_skipped(self, adapter):
        cmd = adapter.build_command(resume_token=None)
        assert "--resume" not in cmd


# ------------------------------------------------------------------
# v5: --fork-session 透传 + 模型 alias 透传
# ------------------------------------------------------------------

class TestForkSessionAndModelAlias:
    """v5: build_command 支持 fork_session 标志，_MODEL_MAP 透传 sonnet[1m]/opus[1m]。"""

    def test_fork_session_with_resume_emits_flag(self, adapter):
        cmd = adapter.build_command(
            resume_token="abc-123", fork_session=True)
        assert "--resume" in cmd
        assert "--fork-session" in cmd

    def test_fork_session_without_resume_skipped(self, adapter):
        # fork-session 必须配合 resume 才有意义；无 resume_token 时不应加
        cmd = adapter.build_command(fork_session=True)
        assert "--fork-session" not in cmd
        assert "--resume" not in cmd

    def test_fork_session_default_false(self, adapter):
        cmd = adapter.build_command(resume_token="abc-123")
        assert "--resume" in cmd
        assert "--fork-session" not in cmd

    def test_fork_session_with_invalid_session_id_drops_both(self, adapter):
        # session_id 非法被丢弃时 fork-session 也不应出现
        cmd = adapter.build_command(
            resume_token="abc 123", fork_session=True)
        assert "--resume" not in cmd
        assert "--fork-session" not in cmd

    def test_sonnet_1m_alias_passes_through(self, adapter):
        rp = adapter.resolve_model("sonnet[1m]")
        assert rp.value == "sonnet[1m]"
        assert rp.warning is None

    def test_opus_1m_alias_passes_through(self, adapter):
        rp = adapter.resolve_model("opus[1m]")
        assert rp.value == "opus[1m]"
        assert rp.warning is None

    def test_full_id_with_1m_passes_through(self, adapter):
        rp = adapter.resolve_model("claude-sonnet-4-6[1m]")
        assert rp.value == "claude-sonnet-4-6[1m]"
        assert rp.warning is None


class TestCodexCliAdapter:
    """Codex CLI adapter parity: same tiers, GPT model mapping."""

    def test_registered(self):
        adapter = build_adapter("codex", cli_path="codex")
        assert adapter.name == "codex"

    @pytest.mark.parametrize("model", [
        "claude-sonnet-4-6",
        "claude-sonnet-4-6[1m]",
        "sonnet",
        "sonnet[1m]",
    ])
    def test_worker_models_map_to_gpt55(self, model):
        adapter = build_adapter("codex", cli_path="codex")
        assert adapter.resolve_model(model).value == "gpt-5.5"

    @pytest.mark.parametrize("model", [
        "claude-opus-4-6",
        "claude-opus-4-6[1m]",
        "claude-opus-4-7",
        "opus",
        "opus[1m]",
    ])
    def test_advanced_models_map_to_gpt55(self, model):
        adapter = build_adapter("codex", cli_path="codex")
        assert adapter.resolve_model(model).value == "gpt-5.5"

    def test_codex_native_models_pass_through(self):
        adapter = build_adapter("codex", cli_path="codex")
        assert adapter.resolve_model("gpt-5.5").value == "gpt-5.5"

    def test_effort_max_maps_to_high(self):
        adapter = build_adapter("codex", cli_path="codex")
        assert adapter.resolve_effort("max").value == "high"
        assert adapter.resolve_effort("high").value == "high"

    def test_sonnet_abstract_tier_uses_low_effort(self):
        adapter = build_adapter("codex", cli_path="codex")
        assert adapter.resolve_effort_for_model("claude-sonnet-4-6[1m]", "high").value == "low"
        assert adapter.resolve_effort_for_model("sonnet", "max").value == "low"

    def test_advanced_abstract_tier_uses_high_effort(self):
        adapter = build_adapter("codex", cli_path="codex")
        assert adapter.resolve_model("advanced").value == "gpt-5.5"
        assert adapter.resolve_effort_for_model("advanced", "low").value == "high"
        assert adapter.resolve_effort_for_model("opus[1m]", "max").value == "high"

    def test_new_session_command_reads_prompt_from_stdin(self):
        adapter = build_adapter("codex", cli_path="codex")
        cmd = adapter.build_command(
            model="gpt-5.5",
            effort="high",
            permission_mode="bypassPermissions",
        )
        assert Path(cmd[0]).stem.lower() == "codex"
        assert cmd[1] == "exec"
        assert "--json" in cmd
        assert cmd[cmd.index("--model") + 1] == "gpt-5.5"
        assert 'model_reasoning_effort="high"' in cmd
        assert "--dangerously-bypass-approvals-and-sandbox" in cmd
        assert "--skip-git-repo-check" in cmd
        assert cmd[-1] == "-"

    def test_audit_role_uses_read_only_sandbox_even_with_bypass_permission(self):
        adapter = build_adapter("codex", cli_path="codex")
        cmd = adapter.build_command(
            model="gpt-5.5",
            effort="high",
            permission_mode="bypassPermissions",
            role="audit",
        )
        assert cmd[1] == "exec"
        assert cmd[cmd.index("--sandbox") + 1] == "read-only"
        assert "--dangerously-bypass-approvals-and-sandbox" not in cmd

    def test_worker_role_keeps_bypass_permission_for_real_work(self):
        adapter = build_adapter("codex", cli_path="codex")
        cmd = adapter.build_command(
            model="gpt-5.5",
            effort="high",
            permission_mode="bypassPermissions",
            role="worker",
        )
        assert "--dangerously-bypass-approvals-and-sandbox" in cmd
        assert "--sandbox" not in cmd

    def test_resume_command_reads_prompt_from_stdin(self):
        adapter = build_adapter("codex", cli_path="codex")
        cmd = adapter.build_command(resume_token="019e06c1-abc", model="gpt-5.5")
        assert Path(cmd[0]).stem.lower() == "codex"
        assert cmd[1:3] == ["exec", "resume"]
        assert cmd[-2:] == ["019e06c1-abc", "-"]

    def test_fork_session_uses_new_session_for_isolation(self):
        adapter = build_adapter("codex", cli_path="codex")
        cmd = adapter.build_command(resume_token="019e06c1-abc", fork_session=True)
        assert cmd[1] == "exec"
        assert "resume" not in cmd
        assert "019e06c1-abc" not in cmd
        assert cmd[-1] == "-"

    def test_codex_json_events_parse_text_and_thread(self):
        adapter = build_adapter("codex", cli_path="codex")
        assert adapter.extract_resume_hint({
            "type": "thread.started",
            "thread_id": "019e06c1-abc",
        }) == "019e06c1-abc"
        event = {
            "type": "item.completed",
            "item": {"type": "agent_message", "text": "OK"},
        }
        assert adapter.extract_text(event) == "OK"
        result = {"type": "turn.completed", "usage": {"input_tokens": 1}}
        assert adapter.is_result_event(result)
        assert adapter.determine_status(adapter.get_result_metadata(result), 0) == "SUCCESS"

    def test_codex_tool_events_parse_command_execution(self):
        adapter = build_adapter("codex", cli_path="codex")
        event = {
            "type": "item.completed",
            "item": {
                "type": "command_execution",
                "command": "python -m pytest",
                "status": "completed",
            },
        }
        tools = adapter.extract_tool_uses(event)
        assert tools == [{
            "name": "command_execution",
            "input": {"command": "python -m pytest", "status": "completed", "exit_code": None},
        }]

    def test_codex_error_event_fails(self):
        adapter = build_adapter("codex", cli_path="codex")
        event = {"type": "turn.failed", "message": "boom"}
        meta = adapter.get_result_metadata(event)
        assert adapter.determine_status(meta, 1) == "FAILED"
        assert "boom" in adapter.extract_error(meta, 1)

    def test_codex_rate_limit_429_business_text_not_false_positive(self):
        adapter = build_adapter("codex", cli_path="codex")
        assert not adapter.detect_rate_limit("INFO status=429 business record")
        assert not adapter.detect_rate_limit("response code 429 (custom backoff)")
        assert adapter.detect_rate_limit("HTTP 429 too many requests")

    def test_codex_selected_model_capacity_is_lossless_retryable(self):
        adapter = build_adapter("codex", cli_path="codex")
        text = "Error: Selected model is at capacity. Please try again later."
        assert adapter.detect_lossless_retryable_error(text) is True
        assert adapter.detect_rate_limit(text) is False
        assert adapter.extract_lossless_retryable_line(text) == text

    def test_default_adapter_uses_codex_cli_path(self, monkeypatch):
        monkeypatch.setenv("SIMPLE_HARNESS_CLI_TYPE", "codex")
        monkeypatch.delenv("SIMPLE_HARNESS_CLI_PATH", raising=False)
        monkeypatch.setenv("CODEX_CLI_PATH", "codex-custom")
        monkeypatch.setenv("CLAUDE_CLI_PATH", "claude-custom")
        adapter = get_default_adapter()
        assert adapter.name == "codex"
        assert adapter.resolved_path == "codex-custom"
