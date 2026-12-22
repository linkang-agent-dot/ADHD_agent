#!/usr/bin/env python3
"""
CLI Adapter — 隔离具体 CLI（claude/codex/gemini）实现细节的抽象层。

AgentRunner 与 orchestrator 只依赖本文件定义的接口，CLI 专有的命令行 flag、
事件格式、session/resume 语义、rate limit 识别等全部收敛到具体适配器内部。

目前实现 ClaudeCliAdapter 与 CodexCliAdapter；新增其他 CLI 时在本文件追加类并在 build_adapter
工厂中注册，其他代码无需改动。
"""

import os
import re
import shutil
import subprocess
import time
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from ndjson_parser import NdjsonStreamReader

# Fix 5.8: session_id 白名单 pattern (用于 build_command 中的 --resume 参数校验)
_SESSION_ID_PATTERN = re.compile(r'^[a-zA-Z0-9_:.\-]+$')

# 可选依赖：zoneinfo 随 Python 3.9 起内置。
# 在 3.8 或某些精简发行版上不可用时，时区解析降级为 UTC offset fallback。
try:
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError  # type: ignore
except ImportError:  # pragma: no cover — 老 Python 兼容
    ZoneInfo = None  # type: ignore
    ZoneInfoNotFoundError = Exception  # type: ignore


class ResolvedParam:
    """抽象 model / effort 解析结果。

    value: 翻译后可直接传给 CLI 的值，None 表示无法解析（调用方决定是否走 CLI 默认）。
    original: 上层传入的抽象值，用于日志与报错。
    warning: 非空表示发生了非标准映射（如未知 effort 值），调用方应输出警告。
    """
    __slots__ = ("value", "original", "warning")

    def __init__(self, value: Optional[str], original: Optional[str] = None,
                 warning: Optional[str] = None):
        self.value = value
        self.original = original
        self.warning = warning


CLAUDE_RATE_LIMIT_PATTERNS = (
    "rate limit",
    "rate_limit",
    "ratelimit",
    "too many requests",
    # 收紧 "overloaded" / "over capacity" 等关键词：
    # 旧版本只匹配单词，业务日志含 "monster overloaded"、"server feature overloaded"
    # 之类的中性短语会误触发全局 shutdown。改成只匹配具有明确"服务端过载"语义的短语。
    "is overloaded",
    "server overloaded",
    "servers overloaded",
    "server is overloaded",
    "servers are overloaded",
    "system overloaded",
    "api overloaded",
    "model overloaded",
    "claude is overloaded",
    "anthropic is overloaded",
    "service overloaded",
    "currently overloaded",
    "temporarily overloaded",
    "api over capacity",
    "service over capacity",
    "system over capacity",
    "at capacity right now",
    "at capacity. please",
    "at capacity, please",
    "capacity exceeded",
    "throttl",
    "retry after",
    "retry-after",
    # Claude Pro/Max 用量上限 UI 文案。典型消息：
    #   "You've hit your limit · resets 4:30am (Asia/Shanghai)"
    #   "Claude usage limit reached"
    #   "You've reached your 5-hour limit" / "weekly limit"
    "hit your limit",
    "hit the limit",
    "hit your claude",
    "reached your limit",
    "reached the limit",
    "usage limit",
    "5-hour limit",
    "5 hour limit",
    "weekly limit",
)


class CliAdapter:
    """CLI 适配器基类。子类必须实现所有 NotImplementedError 方法。

    设计原则：
      - AgentRunner / Orchestrator / Auditor 只持有 CliAdapter 抽象类型；
      - CLI 专有细节（命令行 flag、事件 schema、session/resume 语义、stderr 关键字、
        需要剥离的环境变量等）全部收敛在本文件的子类内部；
      - 新增 CLI 时只需在本文件追加子类并注册到 _ADAPTER_REGISTRY。

    核心能力分组：
      命令构造: build_command / stream_format / stdin_mode / supports_resume / get_excluded_env_vars
      事件解析: extract_text / extract_tool_uses / is_result_event / is_turn_event /
               extract_resume_hint / get_result_metadata
      状态裁决: determine_status / extract_error
      流读取:   create_reader  (根据 stream_format 组装对应的 reader 实例)
      rate limit: detect_rate_limit
    """

    name: str = "base"

    def __init__(self, cli_path: Optional[str] = None):
        self._cli_path_hint = cli_path
        resolved = shutil.which(cli_path) if cli_path else None
        self._resolved_path = resolved or cli_path or self.name
        self._use_shell = resolved is None and cli_path is not None

    @property
    def resolved_path(self) -> str:
        return self._resolved_path

    @property
    def use_shell_fallback(self) -> bool:
        """Windows 下 shutil.which 解析失败时允许 shell=True 兜底。"""
        return self._use_shell

    # -- 命令构造 --------------------------------------------------------

    def build_command(
        self,
        *,
        resume_token: Optional[str] = None,
        fork_session: bool = False,
        allowed_tools: Optional[List[str]] = None,
        model: Optional[str] = None,
        effort: Optional[str] = None,
        max_turns: Optional[int] = None,
        permission_mode: Optional[str] = None,
        name: Optional[str] = None,
        role: Optional[str] = None,
    ) -> List[str]:
        raise NotImplementedError

    # -- 抽象 → CLI 专属的模型 / effort 映射 ------------------------------
    # 上层传入的是抽象 tier 配置（如 model="claude-opus-4-6"、effort="xhigh"），
    # 不同 CLI 接受的实际值差异大。适配器负责把抽象值翻译成当前 CLI 能识别的参数。
    # 找不到映射时 resolve_* 返回 (None, warning_message)，由 AgentRunner 决定是否继续。

    def resolve_model(self, model: Optional[str]) -> "ResolvedParam":
        """把抽象/友好 model 名翻译为当前 CLI 接受的值。
        默认直接透传；子类可覆盖实现别名表。"""
        return ResolvedParam(value=model, original=model)

    def resolve_effort(self, effort: Optional[str]) -> "ResolvedParam":
        """把抽象 effort（low/medium/high/xhigh）翻译为当前 CLI 接受的值。
        默认直接透传；子类可覆盖实现别名表。"""
        return ResolvedParam(value=effort, original=effort)

    def resolve_effort_for_model(self, model: Optional[str], effort: Optional[str]) -> "ResolvedParam":
        """Resolve effort with optional access to the abstract model/tier input."""
        return self.resolve_effort(effort)

    def stream_format(self) -> str:
        """返回 "ndjson"（stdout NDJSON）或 "file-tailed"（写文件，轮询）。

        AgentRunner 据此决定 reader 类型；具体实例化统一走 create_reader()。"""
        raise NotImplementedError

    def stdin_mode(self) -> str:
        """prompt 投递方式：
          - "file": 通过 stdin 重定向从文件读入（Claude CLI 默认）
          - "arg":  作为 CLI 参数传入
          - "none": 不走 stdin（适配器自行处理）
        """
        return "file"

    def supports_resume(self) -> bool:
        """当前 CLI 是否支持基于 resume_token 的会话恢复。
        返回 False 的 CLI 会被 AgentRunner 忽略 session_id。"""
        return True

    def get_excluded_env_vars(self) -> List[str]:
        """启动子进程前需要从环境中剥离的变量（通常用于避免嵌套检测）。
        子类按需覆盖；默认返回空列表。"""
        return []

    # -- 事件解析 --------------------------------------------------------

    def extract_text(self, event: dict) -> Optional[str]:
        raise NotImplementedError

    def extract_tool_uses(self, event: dict) -> List[dict]:
        raise NotImplementedError

    def is_result_event(self, event: dict) -> bool:
        raise NotImplementedError

    def is_turn_event(self, event: dict) -> bool:
        """判断事件是否代表"一次 agent 回合"，用于 num_turns 计数。"""
        raise NotImplementedError

    def extract_resume_hint(self, event: dict) -> Optional[str]:
        """从事件中提取后续 resume 所需的不透明标识（如 session_id）。
        返回 None 表示本事件不含此类信息。"""
        raise NotImplementedError

    # 向后兼容别名（弃用，保留是为了不破坏外部调用方）
    def extract_session_token(self, event: dict) -> Optional[str]:
        return self.extract_resume_hint(event)

    def get_result_metadata(self, event: dict) -> Dict[str, Any]:
        """从 result 事件提取 {subtype, is_error, total_cost_usd, num_turns, result_text} 等元数据。

        未识别的字段返回合理默认值；非 result 事件返回空 dict。
        """
        raise NotImplementedError

    # -- 状态裁决 --------------------------------------------------------

    def determine_status(
        self,
        result_metadata: Dict[str, Any],
        exit_code: Optional[int],
    ) -> str:
        """根据 result 事件元数据与进程退出码，裁决最终状态。

        返回值：SUCCESS / FAILED（超时 / 外部中断由 AgentRunner 自己覆盖）。
        """
        raise NotImplementedError

    def extract_error(
        self,
        result_metadata: Dict[str, Any],
        exit_code: Optional[int],
        stderr_text: str = "",
    ) -> Optional[str]:
        """组装错误字符串，供日志/result 展示。无错误返回 None。"""
        raise NotImplementedError

    # -- 流读取工厂 -------------------------------------------------------

    def create_reader(self, process: subprocess.Popen, **kwargs: Any) -> Any:
        """基于 stream_format 为 AgentRunner 构造 reader 实例。

        ndjson 模式：返回支持 iter_events(startup_timeout, idle_timeout, total_timeout) / stop() 的对象。
        file-tailed 模式由子类自行返回合适的 reader（通常由调用方在窗口模式下
        直接使用 FileTailReader，不一定走本方法）。
        """
        raise NotImplementedError

    # -- rate limit 识别 -------------------------------------------------

    def detect_rate_limit(self, text: str) -> bool:
        raise NotImplementedError

    def detect_lossless_retryable_error(self, text: str) -> bool:
        """检测可直接无损重试的瞬时中断。默认无匹配。"""
        return False

    def extract_lossless_retryable_line(self, text: str) -> Optional[str]:
        """从多行文本里提取首条可无损重试的命中文案。"""
        if not text:
            return None
        for raw in text.splitlines():
            line = raw.strip()
            if line and self.detect_lossless_retryable_error(line):
                return line
        stripped = text.strip()
        if stripped and self.detect_lossless_retryable_error(stripped):
            return stripped.splitlines()[0]
        return None

    def parse_rate_limit_reset(self, text: str,
                                now: Optional[float] = None) -> Optional[float]:
        """从 rate-limit 文案中解析出"重置时刻"，返回 POSIX 时间戳 (float)。

        解析失败或未命中任何模式时返回 None，调用方应回退到固定 cooldown_hours。
        `now` 参数用于测试时注入当前时间；生产调用留空即可。
        """
        return None


class ClaudeCliAdapter(CliAdapter):
    """Claude CLI 适配器。封装 claude CLI 的全部专有行为。"""

    name = "claude"

    # 抽象 effort → Claude CLI 实际接受的 --effort 值。
    # 找不到 key 时返回原值并 warning（由上层决定是否走 CLI 默认）。
    _EFFORT_MAP = {
        "low": "low",
        "medium": "medium",
        "high": "high",
        "xhigh": "max",
        "max": "max",
    }

    # 抽象 model 名 → Claude CLI 接受的 model id。
    # Claude CLI 本身接受多种写法（"sonnet" / "claude-sonnet-4-6" 等），
    # 这里只维护 tier 层默认用到的值的显式白名单，未命中时透传。
    # [1m] 后缀是 CLI 原生支持的 1M 上下文 alias，sonnet[1m]/opus[1m] 永远解析到当前推荐版本。
    _MODEL_MAP = {
        "claude-sonnet-4-6": "claude-sonnet-4-6",
        "claude-opus-4-6": "claude-opus-4-6",
        "claude-opus-4-7": "claude-opus-4-7",
        "claude-sonnet-4-6[1m]": "claude-sonnet-4-6[1m]",
        "claude-opus-4-6[1m]": "claude-opus-4-6[1m]",
        "claude-opus-4-7[1m]": "claude-opus-4-7[1m]",
        "sonnet": "sonnet",
        "opus": "opus",
        "haiku": "haiku",
        "sonnet[1m]": "sonnet[1m]",
        "opus[1m]": "opus[1m]",
        "haiku[1m]": "haiku[1m]",
    }

    def __init__(self, cli_path: Optional[str] = None):
        # 路径解析优先级：显式参数 > SIMPLE_HARNESS_CLI_PATH > CLAUDE_CLI_PATH > "claude"
        path_hint = (
            cli_path
            or os.environ.get("SIMPLE_HARNESS_CLI_PATH")
            or os.environ.get("CLAUDE_CLI_PATH")
            or "claude"
        )
        super().__init__(path_hint)

    def resolve_model(self, model: Optional[str]) -> "ResolvedParam":
        if not model:
            return ResolvedParam(value=None, original=model)
        mapped = self._MODEL_MAP.get(model)
        if mapped is not None:
            return ResolvedParam(value=mapped, original=model)
        # 未在白名单中；Claude CLI 对陌生值会直接拒绝，保留值并发警告让调用方决定
        return ResolvedParam(
            value=model, original=model,
            warning="model '{}' 未在 ClaudeCliAdapter 白名单中，按原值透传给 CLI".format(model),
        )

    def resolve_effort(self, effort: Optional[str]) -> "ResolvedParam":
        if not effort:
            return ResolvedParam(value=None, original=effort)
        key = effort.lower()
        mapped = self._EFFORT_MAP.get(key)
        if mapped is not None:
            return ResolvedParam(value=mapped, original=effort)
        return ResolvedParam(
            value=None, original=effort,
            warning="effort '{}' 无法映射到 Claude --effort 支持值 (low/medium/high/max)，"
                    "本次启动将不传 --effort".format(effort),
        )

    def build_command(
        self,
        *,
        resume_token: Optional[str] = None,
        fork_session: bool = False,
        allowed_tools: Optional[List[str]] = None,
        model: Optional[str] = None,
        effort: Optional[str] = None,
        max_turns: Optional[int] = None,
        permission_mode: Optional[str] = None,
        name: Optional[str] = None,
        role: Optional[str] = None,
    ) -> List[str]:
        cmd: List[str] = [self._resolved_path]

        if resume_token:
            # Fix 5.8: session_id 白名单校验 — 仅允许 [a-zA-Z0-9_:.-]+
            # 防止服务端异常返回的 session_id 含空格/引号/shell 元字符,
            # shell=True 路径下可能导致命令解析错误甚至注入。
            if not _SESSION_ID_PATTERN.match(resume_token):
                import sys as _sys
                _sys.stderr.write(
                    "[cli_adapter] WARNING: session_id 格式非法,丢弃 --resume: {!r}\n".format(
                        resume_token[:60]))
                _sys.stderr.flush()
            else:
                cmd.extend(["--resume", resume_token])
                # --fork-session：从 resume_token 复制完整对话历史到新 session_id 续做。
                # 用于 FAIL/ERROR 第 N 次时隔离原 session（避免后续轮次污染原对话历史）。
                if fork_session:
                    cmd.append("--fork-session")

        cmd.extend([
            "-p", "--output-format", "stream-json",
            "--verbose", "--include-partial-messages",
        ])

        if allowed_tools:
            cmd.append("--allowedTools")
            cmd.extend(allowed_tools)

        if model:
            cmd.extend(["--model", model])

        if effort:
            cmd.extend(["--effort", effort])

        if max_turns is not None:
            cmd.extend(["--max-turns", str(max_turns)])

        if permission_mode:
            cmd.extend(["--permission-mode", permission_mode])

        if name:
            cmd.extend(["--name", name])

        return cmd

    def stream_format(self) -> str:
        return "ndjson"

    def stdin_mode(self) -> str:
        return "file"

    def supports_resume(self) -> bool:
        return True

    def get_excluded_env_vars(self) -> List[str]:
        # CLAUDECODE 会让 Claude CLI 拒绝在嵌套上下文中启动。
        # CLAUDE_CODE_ENTRYPOINT 等间接变量也会影响嵌套检测，一并剥离更稳妥。
        return ["CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT"]

    # -- 事件解析（委托给 NdjsonStreamReader 的静态方法）-----------------

    def extract_text(self, event: dict) -> Optional[str]:
        return NdjsonStreamReader.extract_text(event)

    def extract_tool_uses(self, event: dict) -> List[dict]:
        return NdjsonStreamReader.extract_tool_uses(event)

    def is_result_event(self, event: dict) -> bool:
        return NdjsonStreamReader.is_result_event(event)

    def is_turn_event(self, event: dict) -> bool:
        return event.get("type") == "assistant"

    def extract_resume_hint(self, event: dict) -> Optional[str]:
        return NdjsonStreamReader.extract_session_id(event)

    def get_result_metadata(self, event: dict) -> Dict[str, Any]:
        if not self.is_result_event(event):
            return {}
        result_text_raw = event.get("result", "")
        return {
            "subtype": event.get("subtype", ""),
            "is_error": bool(event.get("is_error", False)),
            "total_cost_usd": float(event.get("total_cost_usd", 0.0) or 0.0),
            "num_turns": int(event.get("num_turns", 0) or 0),
            "session_id": event.get("session_id"),
            "duration_ms": int(event.get("duration_ms", 0) or 0),
            "result_text": result_text_raw if isinstance(result_text_raw, str) else "",
        }

    # -- 状态裁决 --------------------------------------------------------

    def determine_status(
        self,
        result_metadata: Dict[str, Any],
        exit_code: Optional[int],
    ) -> str:
        if result_metadata:
            subtype = result_metadata.get("subtype", "")
            is_error = result_metadata.get("is_error", False)
            if subtype == "success" and not is_error:
                return "SUCCESS"
            # max_turns 到达也视为正常完成（Claude 在极少数场景下会以 error_max_turns 收尾）
            if subtype == "error_max_turns":
                return "SUCCESS"
            return "FAILED"
        if exit_code == 0:
            return "SUCCESS"
        return "FAILED"

    def extract_error(
        self,
        result_metadata: Dict[str, Any],
        exit_code: Optional[int],
        stderr_text: str = "",
    ) -> Optional[str]:
        parts: List[str] = []
        if result_metadata:
            if result_metadata.get("is_error"):
                parts.append(str(result_metadata.get("result_text", "Unknown error"))[:500])
            subtype = result_metadata.get("subtype", "")
            if subtype and subtype not in ("success", "error_max_turns"):
                parts.append("Exit subtype: {}".format(subtype))
        elif exit_code is not None and exit_code != 0:
            parts.append("Exit code {}".format(exit_code))

        if stderr_text:
            parts.append("stderr: {}".format(stderr_text[:500]))

        if not parts:
            return None
        return " | ".join(parts)

    # -- 流读取工厂 -------------------------------------------------------

    def create_reader(self, process: subprocess.Popen, **kwargs: Any) -> Any:
        """Claude CLI 使用 stdout NDJSON，统一返回 NdjsonStreamReader。"""
        return NdjsonStreamReader(process)

    # -- rate limit 识别 -------------------------------------------------

    # 精确匹配 Anthropic API 风格的 429 响应；避免误匹配业务日志中裸露的 "429"。
    # 例如 "Error: 429 Too Many Requests" 或 "HTTP 429 TooManyRequests" 可命中，
    # 而 "INFO: server returned 429 backoff for upstream" 不能命中。
    _RATE_LIMIT_429_RE = re.compile(
        r"(?i)(rate\s*limit|too\s*many\s*requests|429\s+(?:too|toomany|resource))",
    )

    # stderr 行前缀白名单：只有带此类前缀的行才启用 429 裸数字检测。
    # 覆盖 Claude CLI / Anthropic SDK 的典型错误行格式。
    _RATE_LIMIT_PREFIX_RE = re.compile(
        r"(?i)^(error|fatal|claude|anthropic)\s*:",
    )

    def detect_rate_limit(self, text: str) -> bool:
        """检测 text 是否包含 rate limit 信号。

        策略：
        1. 空文本 → False。
        2. 先用精确正则 _RATE_LIMIT_429_RE 匹配（含 "429 Too…" / "rate limit" /
           "too many requests" 等明确短语）。
        3. 再用关键字列表 CLAUDE_RATE_LIMIT_PATTERNS 匹配非 429 的其他信号
           （overloaded / throttl / usage limit 等）。
        4. 对每一行单独做「是否带 Error:/Fatal:/Claude:/Anthropic: 前缀」检测，
           只有带此前缀的行才允许被步骤 2 的纯 429 数字部分命中
           ——即使 _RATE_LIMIT_429_RE 整体已经足够精确，此逻辑作为额外防护。
        """
        if not text:
            return False
        lower = text.lower()

        # 步骤 2：精确正则（"rate limit"/"too many requests"/"429 Too…" 等）
        if self._RATE_LIMIT_429_RE.search(text):
            return True

        # 步骤 3：关键字列表（不含 429 裸数字，已移至上面的精确正则中）
        if any(p in lower for p in CLAUDE_RATE_LIMIT_PATTERNS):
            return True

        # 步骤 4：逐行检测——只有带 Error:/Fatal:/Claude:/Anthropic: 前缀的行
        # 才继续尝试更宽松的 "429" 检测（作为兜底，捕获 "Error: status code 429" 之类）
        for line in text.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            if self._RATE_LIMIT_PREFIX_RE.match(stripped):
                if "429" in stripped:
                    return True

        return False

    # 用量上限的常见时间表达：
    # 1) 绝对时钟：  "resets 12:50pm (Asia/Shanghai)"  /  "resets at 4:30am"
    # 2) 相对时长：  "try again in 2h 15m"  /  "retry after 3600"  /  "in 45 minutes"
    # 3) ISO / HTTP-Date：少见，不做处理，交回退路径
    _RESET_CLOCK_RE = re.compile(
        r"resets?\s+(?:at\s+)?(\d{1,2}):(\d{2})\s*(am|pm)?"
        r"(?:\s*\(([A-Za-z_][A-Za-z0-9_+\-/]*)\))?",
        re.IGNORECASE,
    )
    _RESET_DURATION_HM_RE = re.compile(
        r"(?:retry|try again|resume)\s+(?:in\s+)?(\d+)\s*(?:h|hr|hour)s?"
        r"(?:\s+(\d+)\s*(?:m|min|minute)s?)?",
        re.IGNORECASE,
    )
    _RESET_DURATION_SEC_RE = re.compile(
        r"(?:retry[\s\-]?after|retry_after)\s*[:=]?\s*(\d+)",
        re.IGNORECASE,
    )
    _RESET_DURATION_MINUTES_RE = re.compile(
        r"(?:in|after|wait)\s+(\d+)\s*(?:min(?:ute)?s?|m\b)",
        re.IGNORECASE,
    )

    def parse_rate_limit_reset(self, text: str,
                                now: Optional[float] = None) -> Optional[float]:
        """从 Claude CLI 的 rate-limit 文案中解析"重置时刻"。

        命中返回 POSIX 时间戳 (float)，否则 None。`now` 仅供测试注入。

        解析优先级（命中即返回，避免同一文本出现多种模式时歧义）：
          1. 绝对时钟 ("resets 12:50pm (Asia/Shanghai)")
          2. 小时+分钟时长 ("retry in 2h 15m")
          3. 秒时长 ("retry-after: 3600")
          4. 分钟时长 ("in 45 minutes")

        时区：有 `(Asia/Shanghai)` 这类 IANA 名时先用 zoneinfo；
              没有时区时按系统本地时区解释。遇到未知时区降级成本地。
        跨日：解析出的时间若早于 now，则视为次日同一时刻 (+24h)。
        """
        if not text:
            return None
        current = float(now) if now is not None else time.time()

        m = self._RESET_CLOCK_RE.search(text)
        if m:
            hour = int(m.group(1))
            minute = int(m.group(2))
            ampm = (m.group(3) or "").lower()
            tz_name = (m.group(4) or "").strip()
            if ampm == "pm" and hour < 12:
                hour += 12
            elif ampm == "am" and hour == 12:
                hour = 0
            if not (0 <= hour < 24 and 0 <= minute < 60):
                return None  # 数字合法但语义越界，放弃
            tz = self._resolve_tz(tz_name)
            now_dt = datetime.fromtimestamp(current, tz=tz)
            candidate = now_dt.replace(hour=hour, minute=minute,
                                        second=0, microsecond=0)
            if candidate <= now_dt:
                candidate = candidate + timedelta(days=1)
            return candidate.timestamp()

        m = self._RESET_DURATION_HM_RE.search(text)
        if m:
            hours = int(m.group(1))
            minutes = int(m.group(2) or 0)
            return current + hours * 3600 + minutes * 60

        m = self._RESET_DURATION_SEC_RE.search(text)
        if m:
            return current + int(m.group(1))

        m = self._RESET_DURATION_MINUTES_RE.search(text)
        if m:
            return current + int(m.group(1)) * 60

        return None

    @staticmethod
    def _resolve_tz(tz_name: str):
        """解析 IANA 时区名。未识别或 zoneinfo 不可用时返回本地时区 (None)。"""
        if not tz_name:
            return None  # 解释为本地时区
        if ZoneInfo is None:
            return None
        try:
            return ZoneInfo(tz_name)
        except ZoneInfoNotFoundError:
            return None
        except Exception:
            return None


class CodexCliAdapter(CliAdapter):
    """Codex CLI 适配器。复用 simple-harness tier 语义，但映射到 GPT 模型。"""

    name = "codex"

    _SONNET_MODEL_ALIASES = {
        "claude-sonnet-4-6",
        "claude-sonnet-4-6[1m]",
        "sonnet",
        "sonnet[1m]",
    }

    _ADVANCED_MODEL_ALIASES = {
        "advanced",
        "claude-opus-4-6",
        "claude-opus-4-6[1m]",
        "claude-opus-4-7",
        "claude-opus-4-7[1m]",
        "opus",
        "opus[1m]",
    }

    _MODEL_MAP = {
        **{alias: "gpt-5.5" for alias in _SONNET_MODEL_ALIASES},
        **{alias: "gpt-5.5" for alias in _ADVANCED_MODEL_ALIASES},
        "gpt-5.5": "gpt-5.5",
    }

    _EFFORT_MAP = {
        "low": "low",
        "medium": "medium",
        "high": "high",
        "max": "high",
        "xhigh": "xhigh",
    }

    _BENIGN_STDERR_LINES = {
        "reading prompt from stdin...",
    }
    _LOSSLESS_RETRYABLE_RE = re.compile(
        r"\b(?:the\s+)?selected model\b.*\bat capacity\b",
        re.IGNORECASE,
    )

    def __init__(self, cli_path: Optional[str] = None):
        # 路径解析优先级：显式参数 > SIMPLE_HARNESS_CLI_PATH > CODEX_CLI_PATH > "codex"
        path_hint = (
            cli_path
            or os.environ.get("SIMPLE_HARNESS_CLI_PATH")
            or os.environ.get("CODEX_CLI_PATH")
            or "codex"
        )
        super().__init__(path_hint)

    def resolve_model(self, model: Optional[str]) -> "ResolvedParam":
        if not model:
            return ResolvedParam(value=None, original=model)
        if model == "gpt-" + "5.4":
            return ResolvedParam(
                value="gpt-5.5",
                original=model,
                warning="model '{}' is deprecated for Codex; using 'gpt-5.5'".format(model),
            )
        mapped = self._MODEL_MAP.get(model)
        if mapped is not None:
            return ResolvedParam(value=mapped, original=model)
        return ResolvedParam(
            value=model,
            original=model,
            warning="model '{}' is not in CodexCliAdapter map; passing through".format(model),
        )

    def resolve_effort(self, effort: Optional[str]) -> "ResolvedParam":
        if not effort:
            return ResolvedParam(value=None, original=effort)
        key = effort.lower()
        mapped = self._EFFORT_MAP.get(key)
        if mapped is not None:
            return ResolvedParam(value=mapped, original=effort)
        return ResolvedParam(
            value=None,
            original=effort,
            warning="effort '{}' cannot be mapped to Codex model_reasoning_effort; omitting effort".format(effort),
        )

    def resolve_effort_for_model(self, model: Optional[str], effort: Optional[str]) -> "ResolvedParam":
        if model in self._SONNET_MODEL_ALIASES:
            return ResolvedParam(value="low", original=effort)
        if model in self._ADVANCED_MODEL_ALIASES:
            return ResolvedParam(value="high", original=effort)
        return self.resolve_effort(effort)

    def build_command(
        self,
        *,
        resume_token: Optional[str] = None,
        fork_session: bool = False,
        allowed_tools: Optional[List[str]] = None,
        model: Optional[str] = None,
        effort: Optional[str] = None,
        max_turns: Optional[int] = None,
        permission_mode: Optional[str] = None,
        name: Optional[str] = None,
        role: Optional[str] = None,
    ) -> List[str]:
        cmd: List[str] = [self._resolved_path, "exec"]
        if resume_token:
            if not _SESSION_ID_PATTERN.match(resume_token):
                import sys as _sys
                _sys.stderr.write(
                    "[cli_adapter] WARNING: codex session_id 格式非法,丢弃 resume: {!r}\n".format(
                        resume_token[:60]))
                _sys.stderr.flush()
                resume_token = None
            else:
                cmd.append("resume")

        cmd.append("--json")
        if model:
            cmd.extend(["--model", model])
        if effort:
            cmd.extend(["-c", 'model_reasoning_effort="{}"'.format(effort)])
        if role == "audit":
            # Codex has no Claude-style --allowedTools. Keep checker/audit independent
            # by enforcing a process-level read-only sandbox and let Python write
            # audit_verdict.json/audit.md after parsing the final response.
            cmd.extend(["--sandbox", "read-only"])
        elif permission_mode:
            cmd.append("--dangerously-bypass-approvals-and-sandbox")
        cmd.append("--skip-git-repo-check")

        # Codex exec 当前没有与 Claude --allowedTools/--max-turns/--name 完全等价的稳定参数。
        # 这些控制继续由 simple-harness prompt / timeout / loop detector 层承担。
        if fork_session:
            import sys as _sys
            _sys.stderr.write(
                "[cli_adapter] WARNING: Codex exec has no non-interactive fork-session equivalent; "
                "dropping resume_token and continuing with a new session for isolation.\n")
            _sys.stderr.flush()
            resume_token = None
            if len(cmd) > 2 and cmd[2] == "resume":
                cmd.pop(2)

        if resume_token:
            cmd.extend([resume_token, "-"])
        else:
            cmd.append("-")
        return cmd

    def stream_format(self) -> str:
        return "ndjson"

    def stdin_mode(self) -> str:
        return "file"

    def supports_resume(self) -> bool:
        return True

    def extract_text(self, event: dict) -> Optional[str]:
        if event.get("type") != "item.completed":
            return None
        item = event.get("item") or {}
        if item.get("type") == "agent_message":
            text = item.get("text")
            return text if isinstance(text, str) else None
        return None

    def extract_tool_uses(self, event: dict) -> List[dict]:
        if event.get("type") != "item.completed":
            return []
        item = event.get("item") or {}
        item_type = item.get("type")
        if item_type in ("command_execution", "tool_call"):
            return [{
                "name": item_type,
                "input": {
                    "command": item.get("command"),
                    "status": item.get("status"),
                    "exit_code": item.get("exit_code"),
                },
            }]
        return []

    def is_result_event(self, event: dict) -> bool:
        return event.get("type") in ("turn.completed", "turn.failed", "error")

    def is_turn_event(self, event: dict) -> bool:
        return event.get("type") in ("turn.started", "turn.completed", "turn.failed")

    def extract_resume_hint(self, event: dict) -> Optional[str]:
        thread_id = event.get("thread_id")
        if isinstance(thread_id, str) and thread_id:
            return thread_id
        return None

    def get_result_metadata(self, event: dict) -> Dict[str, Any]:
        if not self.is_result_event(event):
            return {}
        usage = event.get("usage") or {}
        return {
            "subtype": event.get("type", ""),
            "is_error": event.get("type") in ("turn.failed", "error"),
            "total_cost_usd": 0.0,
            "num_turns": 1 if event.get("type") == "turn.completed" else 0,
            "session_id": event.get("thread_id"),
            "duration_ms": 0,
            "result_text": str(event.get("message") or event.get("error") or ""),
            "usage": usage,
        }

    def determine_status(
        self,
        result_metadata: Dict[str, Any],
        exit_code: Optional[int],
    ) -> str:
        if result_metadata:
            if result_metadata.get("subtype") == "turn.completed" and not result_metadata.get("is_error"):
                return "SUCCESS"
            return "FAILED"
        if exit_code == 0:
            return "SUCCESS"
        return "FAILED"

    def extract_error(
        self,
        result_metadata: Dict[str, Any],
        exit_code: Optional[int],
        stderr_text: str = "",
    ) -> Optional[str]:
        stderr_lines = []
        for line in (stderr_text or "").splitlines():
            if line.strip().lower() not in self._BENIGN_STDERR_LINES:
                stderr_lines.append(line)

        parts: List[str] = []
        if result_metadata and result_metadata.get("is_error"):
            text = result_metadata.get("result_text")
            if text:
                parts.append(str(text)[:500])
        elif exit_code is not None and exit_code != 0:
            parts.append("Exit code {}".format(exit_code))
        if stderr_lines and parts:
            parts.append("stderr: {}".format("\n".join(stderr_lines)[:500]))
        elif stderr_lines and exit_code not in (0, None):
            parts.append("stderr: {}".format("\n".join(stderr_lines)[:500]))
        return " | ".join(parts) if parts else None

    def create_reader(self, process: subprocess.Popen, **kwargs: Any) -> Any:
        return NdjsonStreamReader(process)

    def detect_rate_limit(self, text: str) -> bool:
        if not text:
            return False
        lower = text.lower()
        return any(p in lower for p in (
            "rate limit",
            "rate_limit",
            "too many requests",
            "hit your limit",
            "usage limit",
        )) or bool(re.search(
            r'\b(?:http\s*)?(?:status\s*code\s*)?429\b.*\b(?:too many requests|rate limit|rate_limit|quota|limit)\b',
            lower,
        ))

    def detect_lossless_retryable_error(self, text: str) -> bool:
        if not text:
            return False
        return bool(self._LOSSLESS_RETRYABLE_RE.search(text))


_ADAPTER_REGISTRY: Dict[str, type] = {
    "claude": ClaudeCliAdapter,
    "codex": CodexCliAdapter,
}


def build_adapter(
    cli_type: Optional[str] = None,
    cli_path: Optional[str] = None,
) -> CliAdapter:
    """根据 cli_type（默认 "claude"）构建适配器实例。"""
    key = (cli_type or "claude").lower()
    cls = _ADAPTER_REGISTRY.get(key)
    if cls is None:
        raise ValueError(
            "未知 cli_type: '{}'，已注册: {}".format(
                key, ", ".join(_ADAPTER_REGISTRY.keys())))
    return cls(cli_path=cli_path)


def get_default_adapter() -> CliAdapter:
    """返回默认适配器（供 AgentRunner 等无显式 adapter 参数时使用）。

    cli_type 优先级: SIMPLE_HARNESS_CLI_TYPE 环境变量 > "claude"
    cli_path 优先级: SIMPLE_HARNESS_CLI_PATH > 当前 CLI 专属路径变量
    """
    cli_type = (os.environ.get("SIMPLE_HARNESS_CLI_TYPE") or "claude").lower()
    specific_path = (
        os.environ.get("CODEX_CLI_PATH")
        if cli_type == "codex"
        else os.environ.get("CLAUDE_CLI_PATH")
    )
    cli_path = (
        os.environ.get("SIMPLE_HARNESS_CLI_PATH")
        or specific_path
    )
    return build_adapter(
        cli_type=cli_type,
        cli_path=cli_path,
    )
