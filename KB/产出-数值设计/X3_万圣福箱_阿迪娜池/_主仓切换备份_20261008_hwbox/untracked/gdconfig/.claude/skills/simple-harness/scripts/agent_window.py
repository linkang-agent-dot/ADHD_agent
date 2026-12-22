#!/usr/bin/env python3
"""
Agent Window — 在独立 console 窗口中运行 CLI。

由 AgentRunner 在 windowed 模式下通过 CREATE_NEW_CONSOLE 启动。
内部以 PIPE 方式运行当前适配器对应的 CLI，同时：
  - 将 NDJSON 原始数据写入文件（每行 flush）
  - 将 stderr 写入文件
  - 在窗口中以人类可读格式显示进度
  - 进程退出时写入 sentinel 文件
  - 注册 Windows console handler 处理窗口关闭事件

用法（由 AgentRunner 自动调用，不需要手动运行）:
  python agent_window.py --task-id t1 --cmd '["claude","-p",...]' \
    --work-dir /path --ndjson-path out.jsonl --stderr-path err.log \
    --sentinel-path exit.json --prompt-file prompt.md --window-title "task-001"
"""

import argparse
import ctypes
import json
import os
import shutil
import signal
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from typing import Any, Optional

# 与 agent_runner 共享 CLI 适配器；agent_window 在独立进程启动，
# 因此需要自行构造 adapter（通过 --cli-type CLI 参数传入）。
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cli_adapter import CliAdapter, build_adapter  # noqa: E402
from io_utils import write_json_atomic  # noqa: E402


# ---------------------------------------------------------------------------
# Windows console handler
# ---------------------------------------------------------------------------

# 变量名保留 _claude_process 是为了兼容旧测试/调用方；实际可指向任意 CLI 进程。
_claude_process: Optional[subprocess.Popen] = None


def _terminate_claude_process() -> None:
    """终止当前 CLI 子进程：先 terminate，等 5s，再 kill。"""
    proc = _claude_process
    if proc is None:
        return
    try:
        if proc.poll() is None:
            proc.terminate()
    except Exception:
        pass
    try:
        proc.wait(timeout=5)
    except Exception:
        pass
    try:
        if proc.poll() is None:
            proc.kill()
    except Exception:
        pass


def _setup_console_handler():
    """注册 Windows SetConsoleCtrlHandler，窗口关闭时 kill CLI 子进程。"""
    if sys.platform != "win32":
        return

    try:
        CTRL_C_EVENT = 0
        CTRL_BREAK_EVENT = 1
        CTRL_CLOSE_EVENT = 2

        HANDLER_ROUTINE = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_ulong)

        def _handler(event):
            if event in (CTRL_CLOSE_EVENT, CTRL_C_EVENT, CTRL_BREAK_EVENT):
                _terminate_claude_process()
                return True
            return False

        # 必须保持引用，否则会被 GC 回收
        _handler._prevent_gc = HANDLER_ROUTINE(_handler)
        ctypes.windll.kernel32.SetConsoleCtrlHandler(_handler._prevent_gc, True)
    except Exception:
        pass


def _setup_signal_handlers() -> None:
    """注册 POSIX/Windows 信号处理器，收到终止信号时主动 kill CLI 子进程。

    - POSIX (Linux/macOS): signal.SIGTERM
    - Windows: signal.SIGBREAK（CTRL+BREAK，可被外部 taskkill 触发）
    """
    def _sig_handler(signum, frame):
        _terminate_claude_process()

    try:
        signal.signal(signal.SIGTERM, _sig_handler)
    except (OSError, AttributeError):
        pass  # SIGTERM 在 Windows 主线程外不可用，忽略

    # Windows 专用：SIGBREAK（Ctrl+Break）
    if sys.platform == "win32":
        try:
            signal.signal(signal.SIGBREAK, _sig_handler)  # type: ignore[attr-defined]
        except (OSError, AttributeError):
            pass


# ---------------------------------------------------------------------------
# 格式化输出
# ---------------------------------------------------------------------------

def _timestamp() -> str:
    return datetime.now().strftime("%H:%M:%S")


def _format_elapsed(seconds: float) -> str:
    if seconds < 60:
        return "{:.0f}s".format(seconds)
    if seconds < 3600:
        return "{:.0f}m{:.0f}s".format(seconds // 60, seconds % 60)
    return "{:.0f}h{:.0f}m".format(seconds // 3600, (seconds % 3600) // 60)


def _print_header(title: str) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("=" * 60)
    print("  {}".format(title))
    print("  Started: {}".format(now))
    print("=" * 60)
    print()
    sys.stdout.flush()


def _print_event(
    event: dict,
    turn_count: int,
    adapter: CliAdapter,
    output_file: Any = None,
) -> int:
    """解析事件并打印人类可读格式。同时将文本写入 output_file。

    result 事件使用 adapter 提取元数据，确保 CLI 可插拔；
    其它事件类型暂时按 Claude stream-json 格式渲染（不同 CLI 的 UX 差异留给未来）。
    """
    ts = _timestamp()
    event_type = event.get("type", "")

    if event_type == "stream_event":
        # --include-partial-messages 产生的增量事件
        inner = event.get("event", {})
        inner_type = inner.get("type", "")

        if inner_type == "content_block_delta":
            delta = inner.get("delta", {})
            delta_type = delta.get("type", "")

            if delta_type == "thinking_delta":
                chunk = delta.get("thinking", "")
                if chunk:
                    # 思考过程：灰色显示，不换行（持续追加）
                    sys.stdout.write(chunk)
                    sys.stdout.flush()
                    if output_file:
                        output_file.write(chunk)
                        output_file.flush()

            elif delta_type == "text_delta":
                chunk = delta.get("text", "")
                if chunk:
                    sys.stdout.write(chunk)
                    sys.stdout.flush()
                    if output_file:
                        output_file.write(chunk)
                        output_file.flush()

        elif inner_type == "content_block_start":
            block = inner.get("content_block", {})
            block_type = block.get("type", "")
            if block_type == "thinking":
                print("\n[{}] Thinking...".format(ts))
                sys.stdout.flush()
                if output_file:
                    output_file.write("\n--- thinking ---\n")
                    output_file.flush()
            elif block_type == "text":
                print("\n[{}] Responding...".format(ts))
                sys.stdout.flush()
                if output_file:
                    output_file.write("\n--- response ---\n")
                    output_file.flush()

        elif inner_type == "content_block_stop":
            print()  # 换行结束当前 block
            sys.stdout.flush()
            if output_file:
                output_file.write("\n")
                output_file.flush()

        elif inner_type == "message_start":
            pass  # 静默

        elif inner_type == "message_delta":
            # 包含 stop_reason
            delta = inner.get("delta", {})
            stop = delta.get("stop_reason", "")
            if stop:
                print("[{}] stop_reason: {}".format(ts, stop))
                sys.stdout.flush()

    elif event_type == "assistant":
        turn_count += 1
        message = event.get("message")
        if not isinstance(message, dict):
            return turn_count

        content = message.get("content")
        if not isinstance(content, list):
            return turn_count

        for block in content:
            if not isinstance(block, dict):
                continue
            block_type = block.get("type", "")

            if block_type == "text":
                text = block.get("text", "").strip()
                if text:
                    # 完整 assistant 消息（stream_event 之后的汇总）
                    # 如果已经通过 stream_event 实时显示过了，这里只做简短标记
                    print("\n[{}] [Turn {}] Text ({} chars)".format(
                        ts, turn_count, len(text)))
                    sys.stdout.flush()

            elif block_type == "tool_use":
                name = block.get("name", "?")
                inp = block.get("input", {})
                summary = _summarize_tool_input(name, inp)
                print("[{}] [Turn {}] Tool: {}({})".format(
                    ts, turn_count, name, summary))
                sys.stdout.flush()
                if output_file:
                    output_file.write("\n[Tool] {}({})\n".format(name, summary))
                    output_file.flush()

            elif block_type == "tool_result":
                content_val = block.get("content", "")
                if isinstance(content_val, str) and content_val:
                    preview = content_val[:200]
                    print("[{}] [Turn {}] ToolResult: {}".format(
                        ts, turn_count, preview))
                    sys.stdout.flush()

    elif adapter.is_result_event(event):
        metadata = adapter.get_result_metadata(event)
        subtype = metadata.get("subtype", "")
        is_error = metadata.get("is_error", False)
        session_id = metadata.get("session_id") or ""
        cost = metadata.get("total_cost_usd", 0.0) or 0.0
        duration = (metadata.get("duration_ms", 0) or 0) / 1000.0
        num_turns = metadata.get("num_turns", 0)

        # 裁决使用 adapter 的 determine_status，保持与 AgentRunner 一致
        status = adapter.determine_status(metadata, None)
        print()
        print("=" * 50)
        print("[{}] {} | {:.0f}s | {} turns | ${:.4f}".format(
            ts, status, duration, num_turns, cost))
        if session_id:
            print("[{}] session: {}".format(ts, session_id))
        print("=" * 50)
        sys.stdout.flush()

        if output_file:
            output_file.write("\n\n=== Result: {} | {:.0f}s | {} turns | ${:.4f} ===\n".format(
                status, duration, num_turns, cost))
            output_file.flush()

    return turn_count


def _summarize_tool_input(name: str, inp: dict) -> str:
    """提取工具调用的关键参数做摘要。"""
    if name in ("Read", "Write", "Edit"):
        path = inp.get("file_path", inp.get("path", ""))
        if path:
            # 只取文件名
            return os.path.basename(str(path))
    elif name == "Bash":
        cmd = inp.get("command", "")
        return str(cmd)[:60]
    elif name in ("Glob", "Grep"):
        pattern = inp.get("pattern", "")
        return str(pattern)[:40]
    elif name == "Agent":
        desc = inp.get("description", "")
        return str(desc)[:40]

    # 通用：JSON 截断
    s = json.dumps(inp, ensure_ascii=False)
    if len(s) > 60:
        s = s[:57] + "..."
    return s


# ---------------------------------------------------------------------------
# stderr 读取线程
# ---------------------------------------------------------------------------

def _stderr_reader(process: subprocess.Popen, stderr_file: Any, stderr_path: str) -> None:
    """后台线程：读取 stderr 并写入文件 + 窗口显示。"""
    try:
        if process.stderr is None:
            return
        for line in iter(process.stderr.readline, b""):
            decoded = line.decode("utf-8", errors="replace").rstrip("\n\r")
            if decoded.strip():
                stderr_file.write(decoded + "\n")
                stderr_file.flush()
                # 在窗口中显示 stderr（红色标记）
                print("[{}] [stderr] {}".format(_timestamp(), decoded[:120]))
                sys.stdout.flush()
    except Exception:
        pass


# ---------------------------------------------------------------------------
# 主流程
# ---------------------------------------------------------------------------

def main():
    global _claude_process

    # 强制 stdout/stderr 使用 UTF-8（Windows GBK 环境下 print 特殊字符会崩溃）
    if sys.platform == "win32":
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Agent Window Process")
    parser.add_argument("--task-id", required=True)
    cmd_group = parser.add_mutually_exclusive_group(required=True)
    cmd_group.add_argument("--cmd", help="JSON-encoded command list (legacy)")
    cmd_group.add_argument("--cmd-file",
                           help="Path to JSON file holding command list. 推荐方式："
                                "避免 wt.exe new-tab 对命令行内 JSON 的引号转义问题。")
    parser.add_argument("--work-dir", required=True)
    parser.add_argument("--ndjson-path", required=True)
    parser.add_argument("--stderr-path", required=True)
    parser.add_argument("--sentinel-path", required=True)
    parser.add_argument("--prompt-file", required=True)
    parser.add_argument("--output-path", default=None,
                        help="人类可读的文本转写输出路径 (optional)")
    parser.add_argument("--window-title", default="Simple-Harness Agent",
                        dest="title")
    parser.add_argument("--env-json", default=None,
                        help="JSON-encoded environment variables (optional)")
    parser.add_argument("--cli-type", default=None,
                        help="CLI 适配器类型（默认 claude），决定结果事件解析方式")
    args = parser.parse_args()

    # 构造 adapter（agent_window 独立进程，需自行构造）
    adapter: CliAdapter = build_adapter(cli_type=args.cli_type)

    # Windows console 设置
    if sys.platform == "win32":
        try:
            os.system("chcp 65001 >nul 2>nul")
            ctypes.windll.kernel32.SetConsoleTitleW(args.title)
        except Exception:
            pass

    _setup_console_handler()
    _setup_signal_handlers()
    _print_header(args.title)

    # 命令来源：优先 --cmd-file（避免 wt.exe 命令行转义问题），回退 --cmd（向后兼容）
    if args.cmd_file:
        with open(args.cmd_file, "r", encoding="utf-8") as f:
            cmd = json.load(f)
    else:
        cmd = json.loads(args.cmd)
    start_time = time.monotonic()

    # 准备环境变量（由 adapter 声明需要剥离的变量）
    env = dict(os.environ)
    for var in adapter.get_excluded_env_vars():
        env.pop(var, None)
    if args.env_json:
        try:
            extra_env = json.loads(args.env_json)
            env.update(extra_env)
        except (json.JSONDecodeError, TypeError):
            pass

    # 确保输出目录存在
    # R3 P-WORK-3.2: 路径若为纯文件名（无目录分隔符），os.path.dirname 返回 ""，
    # `os.makedirs("", exist_ok=True)` 抛 FileNotFoundError，整个 agent_window 子进程
    # 崩溃，sentinel 不写，runner 误判"用户关闭窗口"。与 R1 5.5 同一根因，需在此处补修。
    for path in (args.ndjson_path, args.stderr_path, args.sentinel_path):
        parent = os.path.dirname(os.path.abspath(path))
        if parent:
            os.makedirs(parent, exist_ok=True)

    ndjson_file = None
    stderr_file = None
    stdin_file = None
    output_file = None  # 人类可读的文本转写
    exit_code = 1

    try:
        ndjson_file = open(args.ndjson_path, "a", encoding="utf-8")
        stderr_file = open(args.stderr_path, "a", encoding="utf-8")
        stdin_file = open(args.prompt_file, "r", encoding="utf-8")
        if args.output_path:
            os.makedirs(os.path.dirname(os.path.abspath(args.output_path)) or ".", exist_ok=True)
            output_file = open(args.output_path, "w", encoding="utf-8")

        # Fix 3: Windows 下优先用 shutil.which 解析实际路径，避免 shell=True
        use_shell = False
        if sys.platform == "win32":
            if cmd and isinstance(cmd, list):
                resolved = shutil.which(cmd[0])
                if resolved:
                    cmd[0] = resolved
                    use_shell = False
                else:
                    use_shell = True

        # Fix 3.2: CREATE_NEW_PROCESS_GROUP 让 taskkill /T 能穿越 console 边界杀掉 CLI
        _popen_extra: dict = {}
        if sys.platform == "win32":
            _popen_extra["creationflags"] = getattr(
                subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
        _claude_process = subprocess.Popen(
            cmd,
            stdin=stdin_file,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=args.work_dir,
            env=env,
            shell=use_shell,
            **_popen_extra,
        )

        print("[{}] {} CLI started (PID: {})".format(
            _timestamp(), adapter.name, _claude_process.pid))
        print()
        sys.stdout.flush()

        # 启动 stderr 读取线程
        stderr_thread = threading.Thread(
            target=_stderr_reader,
            args=(_claude_process, stderr_file, args.stderr_path),
            daemon=True,
        )
        stderr_thread.start()

        # 主循环：读取 NDJSON 事件
        turn_count = 0
        for raw_line in iter(_claude_process.stdout.readline, b""):
            decoded = raw_line.decode("utf-8", errors="replace").rstrip("\n\r")
            if not decoded.strip():
                continue

            # 写入 NDJSON 文件
            ndjson_file.write(decoded + "\n")
            ndjson_file.flush()

            # 解析并显示
            try:
                event = json.loads(decoded)
                if isinstance(event, dict):
                    turn_count = _print_event(event, turn_count, adapter, output_file)
            except (json.JSONDecodeError, ValueError):
                pass

        # 等待进程退出
        try:
            _claude_process.wait(timeout=30)
        except subprocess.TimeoutExpired:
            _claude_process.kill()
            _claude_process.wait(timeout=10)

        exit_code = _claude_process.returncode or 0

        # 等待 stderr 线程
        stderr_thread.join(timeout=5)

    except Exception as e:
        err_msg = "[{}] ERROR: {}".format(_timestamp(), str(e))
        print("\n" + err_msg)
        sys.stdout.flush()
        # 也写入 stderr 文件，确保主进程能看到错误
        try:
            if stderr_file and not stderr_file.closed:
                stderr_file.write(err_msg + "\n")
                stderr_file.flush()
            elif os.path.isdir(os.path.dirname(args.stderr_path)):
                with open(args.stderr_path, "a", encoding="utf-8") as f:
                    f.write(err_msg + "\n")
        except Exception:
            pass

    finally:
        duration = time.monotonic() - start_time

        # 写 sentinel 文件（含 tab_closed_at 时间戳，供 monitor 追踪窗口关闭状态）
        # Fix 3.2: 附带进程 pid，让 orchestrator 可直接 kill CLI 进程。
        # claude_pid 是向后兼容字段；cli_pid 是当前多 CLI 适配器下的通用字段。
        try:
            _proc_for_sentinel = _claude_process  # 可能已被清为 None，先本地持有
            sentinel_data = {
                "exit_code": exit_code,
                "duration_seconds": round(duration, 1),
                "task_id": args.task_id,
                "tab_closed_at": datetime.now(timezone.utc).isoformat(),
                "cli_pid": _proc_for_sentinel.pid if _proc_for_sentinel is not None else None,
                "claude_pid": _proc_for_sentinel.pid if _proc_for_sentinel is not None else None,
            }
            # P-WORK-1.3: 用 tmp + os.replace 原子写入，避免 SIGTERM 打断写入产生半截 JSON
            write_json_atomic(args.sentinel_path, sentinel_data)
        except Exception:
            pass

        # 关闭文件
        for fh in (ndjson_file, stderr_file, stdin_file, output_file):
            if fh:
                try:
                    fh.close()
                except Exception:
                    pass

        _claude_process = None

    # 最终摘要
    print()
    print("-" * 60)
    print("  Duration: {} | Exit code: {}".format(
        _format_elapsed(duration), exit_code))
    print("-" * 60)
    print()
    sys.stdout.flush()

    if exit_code != 0:
        print("Exit code != 0. Auto-closing in 3 seconds...")
        sys.stdout.flush()
        time.sleep(3)

    # 始终以 0 退出：wt.exe 默认 closeOnExit=graceful，非零退出码会阻止 tab 关闭。
    # 真实退出码已写入 sentinel 文件，AgentRunner 从那里读取。
    sys.exit(0)


if __name__ == "__main__":
    main()
