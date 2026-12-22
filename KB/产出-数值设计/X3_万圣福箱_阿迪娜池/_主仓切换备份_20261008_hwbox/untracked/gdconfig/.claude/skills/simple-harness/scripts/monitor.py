#!/usr/bin/env python3
"""
Simple-Harness Monitor — 实时监控 agent 工作进度。

在独立终端窗口中显示各 agent 的状态、进度和最近操作。
由 orchestrator 在 Phase 4 开始时自动启动（Windows 下新开 console 窗口）。

作为 rate-limit 调度中枢（--auto-resume 默认开启）：
  - 检测 `{mission_dir}/rate-limit-stop.json`，显示倒计时
  - 倒计时结束后自动 spawn `orchestrator.py --phase resume` 作为 detached 子进程
  - 不退出，持续监控直到 mission 全部 AUDIT_PASS/FAILED 且无待恢复的 rate-limit

用法:
  python monitor.py --mission-dir .simple-harness [--follow] [--interval 2]
  python monitor.py --mission-dir .simple-harness --auto-resume --work-dir .
"""

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from typing import Dict, List, Optional

from io_utils import write_json_atomic

RATE_LIMIT_STOP_FILENAME = "rate-limit-stop.json"
REDO_GUARD_STOP_FILENAME = "redo-guard-stop.json"


def read_sentinel(task_dir: str) -> Optional[dict]:
    """读取 window_exit.json（sentinel），失败返回 None。"""
    path = os.path.join(task_dir, "window_exit.json")
    if not os.path.isfile(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return None


def read_heartbeat(task_dir: str) -> Optional[dict]:
    """读取 heartbeat.json，失败返回 None。"""
    return read_heartbeat_file(os.path.join(task_dir, "heartbeat.json"))


def read_heartbeat_file(path: str) -> Optional[dict]:
    """读取指定路径的 heartbeat JSON 文件，失败返回 None。"""
    if not os.path.isfile(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return None


def read_transcript_tail(task_dir: str, max_lines: int = 3, filename: str = "transcript.ndjson") -> List[str]:
    """读取 transcript NDJSON 最后几行的文本摘要。
    P1#6: 从文件末尾反向读取，避免大文件时内存暴涨。"""
    tp = os.path.join(task_dir, filename)
    if not os.path.isfile(tp):
        return []
    try:
        file_size = os.path.getsize(tp)
        if file_size == 0:
            return []
        # 从末尾读取最多 64KB（足够覆盖最后几行 NDJSON）
        read_size = min(file_size, 65536)
        with open(tp, "rb") as f:
            f.seek(max(0, file_size - read_size))
            tail_bytes = f.read()
        lines = tail_bytes.decode("utf-8", errors="replace").split("\n")
    except IOError:
        return []

    texts = []
    for raw in reversed(lines):
        raw = raw.strip()
        if not raw:
            continue
        try:
            ev = json.loads(raw)
        except (json.JSONDecodeError, ValueError):
            continue
        if not isinstance(ev, dict):
            continue
        # 提取文本
        msg = ev.get("message")
        if isinstance(msg, dict):
            content = msg.get("content")
            if isinstance(content, list):
                for block in content:
                    if isinstance(block, dict) and block.get("type") == "text":
                        text = block.get("text", "").strip()
                        if text:
                            texts.append(text[:120])
                            if len(texts) >= max_lines:
                                break
        if len(texts) >= max_lines:
            break
    texts.reverse()
    return texts


def read_rate_limit_stop(mission_dir: str) -> Optional[dict]:
    """读取 rate-limit-stop.json；不存在或损坏返回 None。

    返回 dict 含 cooldown_until (float POSIX ts)、reset_source、agent_role、
    rate_limit_message 等字段，由 orchestrator._trigger_rate_limit_stop 写入。
    """
    path = os.path.join(mission_dir, RATE_LIMIT_STOP_FILENAME)
    if not os.path.isfile(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict) or "cooldown_until" not in data:
            return None
        return data
    except (json.JSONDecodeError, IOError, OSError):
        return None


def read_redo_guard_stop(mission_dir: str) -> Optional[dict]:
    """Read redo-guard-stop.json, returning None when absent/corrupt."""
    path = os.path.join(mission_dir, REDO_GUARD_STOP_FILENAME)
    if not os.path.isfile(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else None
    except (json.JSONDecodeError, IOError, OSError):
        return None


def read_running_redo_guard(mission_dir: str, stale_after_seconds: int = 300) -> Optional[dict]:
    """Return the newest recent redo guard heartbeat, if a guard appears active."""
    guard_dir = os.path.join(mission_dir, "guard")
    if not os.path.isdir(guard_dir):
        return None
    now = time.time()
    candidates = []
    for name in os.listdir(guard_dir):
        if "redo-guard" not in name or not name.endswith("-heartbeat.json"):
            continue
        path = os.path.join(guard_dir, name)
        try:
            mtime = os.path.getmtime(path)
        except OSError:
            continue
        age = now - mtime
        if age > stale_after_seconds:
            continue
        heartbeat = read_heartbeat_file(path) or {}
        runner_key = name[:-len("-heartbeat.json")]
        candidates.append((mtime, {"runner_key": runner_key, "age": age, "heartbeat": heartbeat}))
    if not candidates:
        return None
    return sorted(candidates, key=lambda item: item[0], reverse=True)[0][1]


def rate_limit_stop_path(mission_dir: str) -> str:
    return os.path.join(mission_dir, RATE_LIMIT_STOP_FILENAME)


def spawn_detached_resume(mission_dir: str, work_dir: str,
                            python_cmd: Optional[str] = None,
                            log_dir: Optional[str] = None) -> Optional[int]:
    """冷却结束后拉起 `orchestrator.py --phase resume` 作为独立进程。

    返回子进程 PID；失败返回 None。日志写到 `{mission_dir}/.monitor-resume.log`，
    供事后复盘。设计上 monitor 不等待 orchestrator 结束——resume 可能跑数小时。
    """
    scripts_dir = os.path.dirname(os.path.abspath(__file__))
    orchestrator = os.path.join(scripts_dir, "orchestrator.py")
    if not os.path.isfile(orchestrator):
        sys.stderr.write("[monitor] orchestrator.py 不存在: {}\n".format(orchestrator))
        return None

    py = python_cmd or sys.executable or "python"
    cmd = [
        py, orchestrator,
        "--mission-dir", mission_dir,
        "--phase", "resume",
        "--work-dir", work_dir,
    ]

    log_path = os.path.join(log_dir or mission_dir, ".monitor-resume.log")
    try:
        os.makedirs(os.path.dirname(log_path), exist_ok=True)
    except OSError:
        pass

    try:
        log_fh = open(log_path, "a", encoding="utf-8", buffering=1)
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_fh.write("\n[{}] monitor 触发 resume: {}\n".format(ts, " ".join(cmd)))
    except OSError as e:
        sys.stderr.write("[monitor] 无法打开 resume 日志 {}: {}\n".format(log_path, e))
        log_fh = None

    kwargs: Dict[str, object] = {
        "cwd": work_dir,
        "stdin": subprocess.DEVNULL,
        "stdout": log_fh if log_fh else subprocess.DEVNULL,
        "stderr": subprocess.STDOUT if log_fh else subprocess.DEVNULL,
    }
    # 跨平台：POSIX 用 start_new_session；Windows 用 CREATE_NEW_PROCESS_GROUP + DETACHED_PROCESS
    if sys.platform == "win32":
        # CREATE_NEW_PROCESS_GROUP=0x200  DETACHED_PROCESS=0x8
        kwargs["creationflags"] = 0x00000200 | 0x00000008
    else:
        kwargs["start_new_session"] = True

    try:
        proc = subprocess.Popen(cmd, **kwargs)  # type: ignore[arg-type]
        return proc.pid
    except (OSError, ValueError) as e:
        sys.stderr.write("[monitor] 启动 resume 失败: {}\n".format(e))
        return None
    finally:
        # 主进程关闭自己持有的日志句柄；子进程继承 fd 不受影响。
        if log_fh:
            try:
                log_fh.close()
            except OSError:
                pass


def read_mission_state(mission_dir: str) -> Optional[dict]:
    """读取 mission.json。"""
    mj = os.path.join(mission_dir, "mission.json")
    if not os.path.isfile(mj):
        return None
    try:
        with open(mj, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return None


def format_elapsed(seconds: float) -> str:
    """格式化耗时。"""
    if seconds < 60:
        return "{:.0f}s".format(seconds)
    if seconds < 3600:
        return "{:.0f}m{:.0f}s".format(seconds // 60, seconds % 60)
    return "{:.0f}h{:.0f}m".format(seconds // 3600, (seconds % 3600) // 60)


def truncate(text: str, max_len: int) -> str:
    if len(text) <= max_len:
        return text
    return text[:max_len - 3] + "..."


def read_audit_log_tail(mission_dir: str, max_events: int = 3) -> List[str]:
    """C1: 读取 audit.jsonl 最近几条事件的摘要文本。"""
    log_path = os.path.join(mission_dir, "audit.jsonl")
    if not os.path.isfile(log_path):
        return []
    try:
        file_size = os.path.getsize(log_path)
        if file_size == 0:
            return []
        read_size = min(file_size, 32768)
        with open(log_path, "rb") as f:
            f.seek(max(0, file_size - read_size))
            tail_bytes = f.read()
        lines = tail_bytes.decode("utf-8", errors="replace").split("\n")
    except IOError:
        return []

    events = []
    for raw in reversed(lines):
        raw = raw.strip()
        if not raw:
            continue
        try:
            ev = json.loads(raw)
        except (json.JSONDecodeError, ValueError):
            continue
        if not isinstance(ev, dict):
            continue
        event_type = ev.get("event", "?")
        task_id = ev.get("task_id", "")
        ts = ev.get("timestamp", "")
        # 提取时间部分
        time_part = ts[11:19] if len(ts) >= 19 else ts
        summary = "[{}] {} {}".format(time_part, event_type, task_id)
        if event_type == "audit_pass":
            score = ev.get("score")
            if score is not None:
                summary += " (score: {})".format(score)
        elif event_type == "audit_fail":
            feedback = ev.get("feedback", "")[:60]
            if feedback:
                summary += " - {}".format(feedback)
        elif event_type == "precheck_fail":
            errors = ev.get("errors", [])
            if errors:
                summary += " - {}".format(errors[0][:50])
        events.append(summary)
        if len(events) >= max_events:
            break
    events.reverse()
    return events


def render_table(mission_dir: str, verbose: bool = False, silent: bool = False) -> tuple:
    """渲染状态表格。"""
    # P-ORCH-1.8: 检测 tombstone，任务已归档则优雅退出
    tombstone_path = os.path.join(mission_dir, "monitor-done.json")
    if os.path.isfile(tombstone_path):
        try:
            with open(tombstone_path, "r", encoding="utf-8") as _tf:
                _td = json.load(_tf)
            archive_path = _td.get("archive_path", "?")
        except Exception:
            archive_path = "?"
        return "[monitor] 任务已完成并归档至: {}\n".format(archive_path), "archived"

    state = read_mission_state(mission_dir)
    if state is None:
        return "[monitor] 未找到 mission.json\n", False

    tasks = state.get("tasks", [])
    phase = state.get("phase", "?")

    lines = []
    now_str = datetime.now().strftime("%H:%M:%S")
    lines.append("=" * 80)
    lines.append("  Simple-Harness Monitor  |  Phase: {}  |  {}".format(phase, now_str))
    lines.append("=" * 80)
    lines.append("")

    # 表头
    header = "{:<10} {:<20} {:>5} {:>4} {:>8} {:<28}".format(
        "Task", "Status", "Turn", "Redo", "Elapsed", "Last Tool")
    lines.append(header)
    lines.append("-" * 80)

    tasks_dir = os.path.join(mission_dir, "tasks")
    all_done = True

    for task in tasks:
        tid = task["id"]
        status = task.get("status", "?")
        task_dir = os.path.join(tasks_dir, tid)

        turn = "-"
        elapsed = "-"
        last_tool = "-"

        hb = read_heartbeat(task_dir)
        if hb:
            turn = str(hb.get("turn", "-"))
            elapsed_sec = hb.get("elapsed_sec", 0)
            elapsed = format_elapsed(elapsed_sec)
            lt = hb.get("last_tool", "-")
            last_tool = truncate(lt, 40)

        # tab 关闭检测：sentinel 文件中的 tab_closed_at 标记
        sentinel = read_sentinel(task_dir)
        tab_closed = sentinel is not None and "tab_closed_at" in sentinel

        # 状态着色标记（纯文本）
        status_display = status
        if status in ("RUNNING", "AUDITING"):
            if tab_closed:
                status_display = "{} [closed]".format(status)
            else:
                status_display = ">> {} <<".format(status)
            all_done = False
        elif status in ("PENDING", "RATE_LIMITED"):
            all_done = False
        elif tab_closed:
            status_display = "{} [closed]".format(status)

        redo = str(task.get("redo_count", 0))

        row = "{:<10} {:<20} {:>5} {:>4} {:>8} {:<28}".format(
            truncate(tid, 10), truncate(status_display, 20),
            turn, redo, elapsed, last_tool)
        lines.append(row)

        # 最近文本输出
        if status in ("RUNNING", "AUDITING"):
            max_transcript = 5 if verbose else (3 if silent else 2)
            trunc_len = 120 if verbose else (100 if silent else 68)
            # Enhancement 8: AUDITING 状态读取审计 agent 的 heartbeat
            if status == "AUDITING":
                audit_hb = read_heartbeat_file(os.path.join(task_dir, "audit_heartbeat.json"))
                if audit_hb:
                    a_turn = str(audit_hb.get("turn", "-"))
                    a_elapsed = format_elapsed(audit_hb.get("elapsed_sec", 0))
                    a_tool = truncate(audit_hb.get("last_tool", "-"), 40)
                    lines.append("           [audit] turn:{} elapsed:{} tool:{}".format(
                        a_turn, a_elapsed, a_tool))
                texts = read_transcript_tail(task_dir, max_lines=max_transcript,
                                              filename="audit_transcript.ndjson")
            else:
                texts = read_transcript_tail(task_dir, max_lines=max_transcript)
            for t in texts:
                lines.append("           {}".format(truncate(t, trunc_len)))

    lines.append("-" * 80)

    # 统计
    total = len(tasks)
    pass_count = sum(1 for t in tasks if t.get("status") == "AUDIT_PASS")
    fail_count = sum(1 for t in tasks if t.get("status") == "FAILED")
    running = sum(1 for t in tasks if t.get("status") in ("RUNNING", "AUDITING"))
    lines.append("  Total: {}  |  Pass: {}  |  Failed: {}  |  Running: {}  |  Progress: {}% ({}/{})".format(
        total, pass_count, fail_count, running,
        int((pass_count + fail_count) * 100 / total) if total > 0 else 0,
        pass_count + fail_count, total))
    lines.append("")

    # Rate-limit 冷却横幅：有 stop 文件时显示倒计时 / source / 原始文案
    stop_data = read_rate_limit_stop(mission_dir)
    if stop_data:
        now_ts = time.time()
        cooldown_until = float(stop_data.get("cooldown_until", 0))
        remaining = cooldown_until - now_ts
        reset_source = stop_data.get("reset_source", "?")
        role = stop_data.get("agent_role", "?")
        raw_msg = (stop_data.get("rate_limit_message") or "").strip()
        reset_dt = datetime.fromtimestamp(cooldown_until).strftime("%Y-%m-%d %H:%M:%S")
        if remaining > 0:
            lines.append("  [RATE LIMIT] {} triggered by {}; resume at {} ({}s left)".format(
                reset_source, role, reset_dt, int(remaining)))
            all_done = False  # 冷却中永不退出
        else:
            lines.append("  [RATE LIMIT] cooldown expired at {}, awaiting resume".format(reset_dt))
            all_done = False
        if raw_msg:
            lines.append("               msg: {}".format(truncate(raw_msg, 72)))
        lines.append("")

    guard_stop = read_redo_guard_stop(mission_dir)
    running_guard = read_running_redo_guard(mission_dir)
    if running_guard and not guard_stop:
        hb = running_guard.get("heartbeat", {}) if isinstance(running_guard, dict) else {}
        turn = hb.get("turn", "-")
        elapsed = format_elapsed(hb.get("elapsed_sec", 0))
        tool = truncate(str(hb.get("last_tool", "-")), 40)
        lines.append("  [REDO GUARD] running {}".format(
            truncate(str(running_guard.get("runner_key", "?")), 60)))
        lines.append("               turn:{} elapsed:{} tool:{}".format(turn, elapsed, tool))
        lines.append("")
        all_done = False

    if guard_stop:
        decision = guard_stop.get("decision", {}) if isinstance(guard_stop, dict) else {}
        lines.append("  [REDO GUARD] mission stopped after repeated redo failures")
        lines.append("               task: {}  classification: {}".format(
            guard_stop.get("source_task_id", "?"),
            decision.get("classification", "?")))
        message = guard_stop.get("message") or decision.get("summary") or ""
        if message:
            lines.append("               msg: {}".format(truncate(str(message), 100)))
        artifact = decision.get("artifact_path")
        if artifact:
            lines.append("               artifact: {}".format(truncate(str(artifact), 100)))
        lines.append("")
        all_done = True

    # C1: silent 模式下显示 audit.jsonl 最近事件
    if silent:
        audit_events = read_audit_log_tail(mission_dir, max_events=3)
        if audit_events:
            lines.append("  Recent Events:")
            for ae in audit_events:
                lines.append("    {}".format(ae))
            lines.append("")

    return "\n".join(lines), all_done


def _enable_vt100_windows() -> bool:
    """Windows 下启用 VT100 ANSI 转义序列支持。返回是否成功。"""
    if sys.platform != "win32":
        return True
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
        mode = ctypes.c_ulong()
        if not kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            return False
        # ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004
        new_mode = mode.value | 0x0004
        if not kernel32.SetConsoleMode(handle, new_mode):
            return False
        # 验证是否真的生效
        verify = ctypes.c_ulong()
        kernel32.GetConsoleMode(handle, ctypes.byref(verify))
        return bool(verify.value & 0x0004)
    except Exception:
        return False


def clear_screen():
    """清屏。使用 ANSI escape 减少闪烁。"""
    if sys.platform == "win32":
        os.system("cls")
    else:
        sys.stdout.write("\033[2J\033[H")
        sys.stdout.flush()


def home_and_clear():
    """光标归位到左上角。后续输出覆盖旧内容，结尾用 \\033[J 清除残留行。
    比 clear_screen 更平滑，不会闪烁。"""
    sys.stdout.write("\033[H")
    sys.stdout.flush()


def _maybe_auto_resume(mission_dir: str, work_dir: str,
                        already_spawned_until: float,
                        python_cmd: Optional[str],
                        max_consecutive_resumes: int = 3) -> float:
    """冷却到期时自动拉起 orchestrator resume；返回更新后的 "已触发到期时刻"。

    already_spawned_until 记录上一次触发 resume 对应的 cooldown_until；若同一
    冷却窗口内反复达到 now >= cooldown_until（因为 orchestrator 还没来得及删
    stop 文件），避免重复 spawn。

    连续 rate limit 恢复超过 max_consecutive_resumes 次后停止自动恢复，
    要求人工介入（--phase clear-rate-limit 或 --phase resume）。
    """
    stop = read_rate_limit_stop(mission_dir)
    if not stop:
        return already_spawned_until
    cooldown_until = float(stop.get("cooldown_until", 0))
    if time.time() < cooldown_until:
        return already_spawned_until
    if already_spawned_until == cooldown_until:
        return already_spawned_until

    resume_count = int(stop.get("resume_count", 0))
    if resume_count >= max_consecutive_resumes:
        sys.stdout.write(
            "\n[monitor] 连续 rate limit 恢复已达 {} 次上限，停止自动恢复。"
            "请人工检查后使用 --phase clear-rate-limit 清除或 --phase resume 手动恢复。\n"
            .format(resume_count))
        sys.stdout.flush()
        return cooldown_until

    # P-ORCH-1.7: 先原子递增，再 spawn；spawn 失败则回退
    _increment_resume_count(mission_dir, stop)
    pid = spawn_detached_resume(mission_dir, work_dir, python_cmd=python_cmd)
    if pid is None:
        # spawn 失败，回退计数
        _decrement_resume_count(mission_dir)
        # Fix 6.3: spawn 失败时不更新去重标记 already_spawned_until,
        # 让下一个 monitor tick 重试。
        sys.stdout.write(
            "\n[monitor] WARNING: spawn resume 失败 (返回 pid=None),将在下个 tick 重试\n")
        sys.stdout.flush()
        return already_spawned_until  # 不更新去重标记,下次会重试
    sys.stdout.write(
        "\n[monitor] 冷却到期，已拉起 resume 子进程 (pid={}, 第 {} 次恢复)。"
        "orchestrator 将自行删除 stop 文件。\n".format(pid, resume_count + 1))
    sys.stdout.flush()
    return cooldown_until


def _increment_resume_count(mission_dir: str, stop_data: dict) -> None:
    """原子递增 rate-limit-stop.json 中的 resume_count。

    并发保护：用文件锁包裹"读 → 改 → 写"全过程，防止多个 monitor 实例同时
    调用时各自读到旧值导致 increment 丢失（绕过 max_consecutive_resumes 上限）。
    """
    path = rate_limit_stop_path(mission_dir)
    lock_path = path + ".lock"
    # 延迟 import 避免顶层 import 循环
    from state_manager import _lock_file, _unlock_file  # type: ignore

    lock_fh = None
    try:
        try:
            lock_fh = open(lock_path, "a+")
            _lock_file(lock_fh, timeout=5.0)
        except Exception:
            if lock_fh is not None:
                try:
                    lock_fh.close()
                except Exception:
                    pass
            sys.stdout.write(
                "[monitor] 无法获取 monitor 锁，跳过本轮自动 resume，"
                "请检查 .simple-harness/.monitor.lock 是否被其他进程占用\n")
            sys.stdout.flush()
            return

        try:
            with open(path, "r", encoding="utf-8") as f:
                current_data = json.load(f)
        except (OSError, json.JSONDecodeError):
            current_data = dict(stop_data)
        current_data["resume_count"] = int(current_data.get("resume_count", 0)) + 1
        write_json_atomic(path, current_data)
    except OSError as e:
        sys.stderr.write("[monitor] 更新 resume_count 失败: {}\n".format(e))
    finally:
        if lock_fh is not None:
            try:
                _unlock_file(lock_fh)
            except Exception:
                pass
            try:
                lock_fh.close()
            except Exception:
                pass


def _decrement_resume_count(mission_dir: str) -> None:
    """spawn 失败时原子回退 resume_count，避免误算上限。"""
    path = rate_limit_stop_path(mission_dir)
    lock_path = path + ".lock"
    from state_manager import _lock_file, _unlock_file  # type: ignore
    lock_fh = None
    try:
        try:
            lock_fh = open(lock_path, "a+")
            _lock_file(lock_fh, timeout=5.0)
        except Exception:
            if lock_fh is not None:
                try:
                    lock_fh.close()
                except Exception:
                    pass
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                current_data = json.load(f)
        except (OSError, json.JSONDecodeError):
            return
        current_data["resume_count"] = max(0, int(current_data.get("resume_count", 0)) - 1)
        write_json_atomic(path, current_data)
    except OSError:
        pass
    finally:
        if lock_fh is not None:
            try:
                _unlock_file(lock_fh)
            except Exception:
                pass
            try:
                lock_fh.close()
            except Exception:
                pass


def main():
    parser = argparse.ArgumentParser(description="Simple-Harness Monitor")
    parser.add_argument("--mission-dir", default=".simple-harness",
                        help="任务数据目录 (默认: .simple-harness)")
    parser.add_argument("--follow", action="store_true",
                        help="持续刷新模式")
    parser.add_argument("--interval", type=float, default=2.0,
                        help="刷新间隔秒数 (默认: 2)")
    parser.add_argument("--verbose", action="store_true",
                        help="显示更多 transcript 文本")
    parser.add_argument("--silent", action="store_true",
                        help="静默模式: 显示更多信息（transcript + audit 事件）")
    parser.add_argument("--auto-resume", dest="auto_resume",
                        action="store_true", default=True,
                        help="冷却到期时自动 spawn orchestrator resume (默认开启)")
    parser.add_argument("--no-auto-resume", dest="auto_resume",
                        action="store_false",
                        help="关闭自动 resume（仅显示倒计时）")
    parser.add_argument("--work-dir", default=None,
                        help="resume 时传给 orchestrator 的 --work-dir；"
                             "默认取当前目录")
    parser.add_argument("--python-cmd", default=None,
                        help="resume 子进程使用的 Python 解释器，默认 sys.executable")
    parser.add_argument("--post-done-seconds", type=float, default=10.0,
                        help="所有任务完成后 monitor 退出前的等待秒数（默认 10）")

    args = parser.parse_args()

    if sys.platform == "win32":
        # Windows: 设置控制台标题
        try:
            import ctypes
            ctypes.windll.kernel32.SetConsoleTitleW("Simple-Harness Monitor")
        except Exception:
            pass

    # 启用 VT100 ANSI 转义序列（Windows 10+ 支持）
    vt100_ok = _enable_vt100_windows()

    # 设置 UTF-8 输出
    if sys.platform == "win32":
        try:
            os.system("chcp 65001 >nul 2>nul")
        except Exception:
            pass

    work_dir = args.work_dir or os.getcwd()

    if not args.follow:
        table_str, _ = render_table(args.mission_dir, verbose=args.verbose, silent=args.silent)
        print(table_str)
        return

    # follow 模式
    spawned_until = 0.0  # 去重标记：上次触发 resume 的 cooldown_until
    # mission.json 持续缺失时主动退出，避免 wt tab 死循环刷屏 + 用户手动关不掉。
    # 阈值按 interval 折算成"约 30 秒持续找不到"。
    missing_threshold = max(5, int(30.0 / max(0.5, args.interval)))
    missing_streak = 0
    try:
        clear_screen()
        while True:
            if vt100_ok:
                home_and_clear()
            else:
                clear_screen()
            try:
                table_str, all_done = render_table(
                    args.mission_dir, verbose=args.verbose, silent=args.silent)
            except Exception as _render_err:  # broad: 任何 render 失败都不该让进程 exit 1
                table_str = "[monitor] render 异常 (本轮跳过): {}\n".format(_render_err)
                all_done = False

            sys.stdout.write(table_str)
            if vt100_ok:
                sys.stdout.write("\033[J")  # 清除光标到屏幕底部的残留行
            sys.stdout.flush()

            # mission.json 缺失计数：渲染层在这种情况下返回 (msg, False)。
            # 用消息特征判断（保持与 render_table 当前实现解耦不引新 sentinel）。
            if "未找到 mission.json" in table_str:
                missing_streak += 1
                if missing_streak >= missing_threshold:
                    print(
                        "\n[monitor] mission.json 持续缺失 {:.0f}s，退出 monitor。"
                        "（可能任务已被清理/归档；如需重看，请确认 --mission-dir）"
                        .format(missing_streak * args.interval))
                    return  # 干净 exit 0，wt tab 会自动关闭
            else:
                missing_streak = 0

            # 冷却到期自动 resume（render_table 已把 all_done 置为 False）
            if args.auto_resume:
                try:
                    spawned_until = _maybe_auto_resume(
                        args.mission_dir, work_dir, spawned_until, args.python_cmd)
                except Exception as _resume_err:  # 兜底：auto-resume 异常不该让 monitor 崩
                    sys.stdout.write(
                        "\n[monitor] auto-resume 异常 (本轮跳过): {}\n".format(_resume_err))
                    sys.stdout.flush()

            if all_done:
                print("  所有任务已完成，monitor 将在 {:.0f} 秒后退出...".format(
                    args.post_done_seconds))
                time.sleep(args.post_done_seconds)
                break

            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\n[monitor] 已停止")


if __name__ == "__main__":
    main()
