#!/usr/bin/env python3
"""
Simple-Harness Hook: mission_state 状态管理

在 SessionStart 时检查是否有未完成的长任务，如有则注入恢复指令。

子命令:
  hook   - IDE 原生 hook 入口 (SessionStart)，输出恢复指令文本
  check  - 检查是否有活跃任务，输出 JSON
  create - 创建活跃任务标记
  clear  - 清除活跃任务标记

Exit codes:
  0 - 有活跃任务（hook/check: stdout 有输出）
  1 - 无活跃任务（静默）
  2 - 输入错误

用法:
  python mission_state.py hook [--git-dir <path>]
  python mission_state.py check [--git-dir <path>]
  python mission_state.py create --mission-dir <path> --phase <phase> --incomplete-count <n> [--git-dir <path>]
  python mission_state.py clear [--git-dir <path>]
"""
import argparse
import json
import os
import sys
import tempfile
from datetime import datetime, timezone


STATE_DIR_NAME = "simple-harness"
STATE_FILE_NAME = "active_mission.json"
EXPIRE_DAYS = 90


# ---------------------------------------------------------------------------
# Git directory resolution
# ---------------------------------------------------------------------------

def get_state_dir(git_dir):
    """状态文件存放在 .git/simple-harness/ 下（支持 worktree）。"""
    git_path = os.path.join(git_dir, ".git")
    if os.path.isfile(git_path):
        with open(git_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
        if content.startswith("gitdir:"):
            actual_git = content[len("gitdir:"):].strip()
            if not os.path.isabs(actual_git):
                actual_git = os.path.join(git_dir, actual_git)
            actual_git = os.path.normpath(actual_git)
            return os.path.join(actual_git, STATE_DIR_NAME)
    return os.path.join(git_path, STATE_DIR_NAME)


def get_state_file(git_dir):
    return os.path.join(get_state_dir(git_dir), STATE_FILE_NAME)


def resolve_git_dir(raw_path):
    """将路径解析为 git 仓库根目录。"""
    abs_path = os.path.abspath(raw_path)
    current = abs_path
    for _ in range(20):
        if os.path.isdir(os.path.join(current, ".git")) or os.path.isfile(os.path.join(current, ".git")):
            return current
        parent = os.path.dirname(current)
        if parent == current:
            break
        current = parent
    return None


# ---------------------------------------------------------------------------
# State read/write helpers
# ---------------------------------------------------------------------------

def read_state(git_dir):
    """读取状态文件，返回 dict 或 None。过期状态自动清理。"""
    state_file = get_state_file(git_dir)
    if not os.path.isfile(state_file):
        return None
    try:
        with open(state_file, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, IOError):
        return None

    if data.get("status") != "active":
        return None

    # 过期检查
    create_time_str = data.get("create_time", "")
    try:
        ct = datetime.strptime(create_time_str, "%Y-%m-%d %H:%M:%S %z")
        age = datetime.now(timezone.utc) - ct
        if age.days > EXPIRE_DAYS:
            try:
                os.remove(state_file)
                state_dir = get_state_dir(git_dir)
                if os.path.isdir(state_dir) and not os.listdir(state_dir):
                    os.rmdir(state_dir)
            except OSError:
                pass
            return None
    except (ValueError, TypeError):
        pass

    return data


def write_state(git_dir, data):
    """原子写入状态文件。"""
    state_dir = get_state_dir(git_dir)
    os.makedirs(state_dir, exist_ok=True)
    state_file = get_state_file(git_dir)

    try:
        fd, tmp_path = tempfile.mkstemp(dir=state_dir, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, state_file)
    except PermissionError:
        with open(state_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        try:
            os.remove(tmp_path)
        except OSError:
            pass


# ---------------------------------------------------------------------------
# Hook output formatter
# ---------------------------------------------------------------------------

def format_hook_output(data):
    """格式化 hook 输出文本。"""
    mission_dir = data.get("mission_dir", ".simple-harness")
    phase = data.get("phase", "?")
    incomplete = data.get("incomplete_count", 0)
    create_time = data.get("create_time", "?")
    work_dir = data.get("work_dir", os.getcwd())

    # R3 P-CFG-3.2: 不再输出字面 `<skill-path>` 占位符（用户复制即报错）。
    # mission_state.py 自身位于 <skill-path>/hooks/，反推到 skill 根目录后拼出
    # 真实可执行路径。SKILL.md 第 13 行的占位规则只对主 agent 重写命令时生效，
    # 但 hook 输出由用户直接看到，无主 agent 介入。
    skill_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    orchestrator_path = os.path.join(skill_dir, "scripts", "orchestrator.py")
    lines = [
        "[Simple Harness] 检测到未完成的长任务:",
        "  任务目录: {}".format(mission_dir),
        "  当前阶段: {}".format(phase),
        "  未完成任务: {} 个".format(incomplete),
        "  创建时间: {}".format(create_time),
        "",
        "请使用 /simple-harness 命令恢复任务，或执行:",
        "  python \"{}\" --mission-dir {} --phase resume --work-dir {}".format(
            orchestrator_path, mission_dir, work_dir
        ),
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Subcommands
# ---------------------------------------------------------------------------

def cmd_hook(args):
    """IDE SessionStart hook 入口。"""
    git_dir = args.git_dir

    try:
        if not sys.stdin.isatty():
            raw = sys.stdin.buffer.read()
            stdin_data = raw.decode("utf-8", errors="replace").strip()
            if stdin_data:
                ctx = json.loads(stdin_data)
                if "cwd" in ctx:
                    git_dir = ctx["cwd"]
    except (json.JSONDecodeError, IOError):
        pass

    resolved = resolve_git_dir(git_dir)
    if resolved is None:
        sys.exit(1)

    data = read_state(resolved)

    # P1: Fallback — 如果 active_mission.json 不存在，检查 .simple-harness/mission.json
    if data is None:
        candidate = os.path.join(resolved, ".simple-harness", "mission.json")
        if os.path.isfile(candidate):
            try:
                with open(candidate, "r", encoding="utf-8") as f:
                    mstate = json.load(f)
                phase = mstate.get("phase", "DONE")
                if phase not in ("DONE", "INIT"):
                    tasks = mstate.get("tasks", [])
                    terminal = {"AUDIT_PASS", "FAILED"}
                    incomplete = sum(1 for t in tasks if t.get("status") not in terminal)
                    data = {
                        "status": "active",
                        "mission_dir": os.path.join(resolved, ".simple-harness"),
                        "phase": phase,
                        "incomplete_count": incomplete,
                        "create_time": mstate.get("created_at", "?"),
                        "work_dir": mstate.get("work_dir", resolved),
                    }
            except (json.JSONDecodeError, IOError):
                pass

    if data is None:
        sys.exit(1)

    # Fix 7: 从 mission.json 刷新实时状态（phase 和 incomplete_count）
    mission_dir = data.get("mission_dir")
    if mission_dir and os.path.isdir(mission_dir):
        mission_json = os.path.join(mission_dir, "mission.json")
        if os.path.isfile(mission_json):
            try:
                with open(mission_json, "r", encoding="utf-8") as f:
                    mstate = json.load(f)
                data["phase"] = mstate.get("phase", data.get("phase", "?"))
                tasks = mstate.get("tasks", [])
                terminal = {"AUDIT_PASS", "FAILED"}
                incomplete = sum(1 for t in tasks if t.get("status") not in terminal)
                data["incomplete_count"] = incomplete
            except (json.JSONDecodeError, IOError):
                pass  # 读取失败时使用缓存数据

    print(format_hook_output(data))
    sys.exit(0)


def cmd_check(args):
    """检查是否有活跃任务。"""
    resolved = resolve_git_dir(args.git_dir)
    if resolved is None:
        sys.exit(1)

    data = read_state(resolved)
    if data is None:
        sys.exit(1)

    print(json.dumps(data, ensure_ascii=False, indent=2))
    sys.exit(0)


def cmd_create(args):
    """创建活跃任务标记。"""
    resolved = resolve_git_dir(args.git_dir)
    if resolved is None:
        print("Error: not inside a git repository", file=sys.stderr)
        sys.exit(2)

    data = {
        "status": "active",
        "mission_dir": args.mission_dir,
        "phase": args.phase,
        "incomplete_count": args.incomplete_count,
        "create_time": datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S %z"),
        "work_dir": os.path.abspath(resolved),
    }

    write_state(resolved, data)
    state_file = get_state_file(resolved)
    print("Created: {}".format(state_file))
    print(json.dumps(data, ensure_ascii=False, indent=2))


def cmd_clear(args):
    """清除活跃任务标记。"""
    resolved = resolve_git_dir(args.git_dir)
    if resolved is None:
        print("No git repository found, nothing to clear.")
        return

    state_file = get_state_file(resolved)
    if os.path.isfile(state_file):
        os.remove(state_file)
        print("Cleared: {}".format(state_file))
    else:
        print("No active mission to clear.")

    state_dir = get_state_dir(resolved)
    if os.path.isdir(state_dir) and not os.listdir(state_dir):
        os.rmdir(state_dir)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    git_dir_parent = argparse.ArgumentParser(add_help=False)
    git_dir_parent.add_argument("--git-dir", default=os.getcwd(),
                                help="Git 仓库路径")

    parser = argparse.ArgumentParser(description="Simple-Harness active_mission 管理")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("hook", parents=[git_dir_parent],
                    help="IDE SessionStart hook (输出恢复指令文本)")
    sub.add_parser("check", parents=[git_dir_parent],
                    help="检查是否有活跃任务 (输出 JSON)")

    p_create = sub.add_parser("create", parents=[git_dir_parent],
                               help="创建活跃任务标记")
    p_create.add_argument("--mission-dir", required=True,
                           help=".simple-harness 目录路径")
    p_create.add_argument("--phase", required=True,
                           help="当前阶段")
    p_create.add_argument("--incomplete-count", type=int, default=0,
                           help="未完成任务数")

    sub.add_parser("clear", parents=[git_dir_parent],
                    help="清除活跃任务标记")

    args = parser.parse_args()

    if args.command == "hook":
        cmd_hook(args)
    elif args.command == "check":
        cmd_check(args)
    elif args.command == "create":
        cmd_create(args)
    elif args.command == "clear":
        cmd_clear(args)


if __name__ == "__main__":
    main()
