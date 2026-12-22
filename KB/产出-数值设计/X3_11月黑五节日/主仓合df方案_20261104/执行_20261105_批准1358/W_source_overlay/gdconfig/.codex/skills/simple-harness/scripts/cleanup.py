#!/usr/bin/env python3
"""
Simple-Harness Cleanup — 归档或删除任务数据。

用法:
  python cleanup.py --mission-dir .simple-harness --mode archive [--output backup.tar.gz] [--delete-after]
  python cleanup.py --mission-dir .simple-harness --mode clean
  python cleanup.py --mission-dir .simple-harness --mode clean-locks
  python cleanup.py --mission-dir .simple-harness --mode clean-transcripts
"""

import argparse
import glob as _glob
import os
import json
import re
import shutil
import sys
import tarfile
import tempfile
from datetime import datetime, timezone


def archive_mission(mission_dir: str, output_path: str = None, delete_after: bool = False) -> bool:
    """归档 .simple-harness/ 为 tar.gz 文件。"""
    if not os.path.isdir(mission_dir):
        sys.stderr.write("目录不存在: {}\n".format(mission_dir))
        return False

    if output_path is None:
        ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        output_path = "simple-harness-archive-{}.tar.gz".format(ts)

    with tarfile.open(output_path, "w:gz") as tar:
        tar.add(mission_dir, arcname=os.path.basename(mission_dir))

    size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print("已归档: {} ({:.1f} MB)".format(output_path, size_mb))

    if delete_after:
        clean_mission(mission_dir)

    return True


def clean_mission(mission_dir: str) -> None:
    """删除 .simple-harness/ 目录及所有内容。"""
    if not os.path.isdir(mission_dir):
        print("目录不存在: {}".format(mission_dir))
        return

    clean_locks(mission_dir)
    shutil.rmtree(mission_dir, ignore_errors=True)
    print("已清理: {}".format(mission_dir))


def clean_locks(mission_dir: str) -> None:
    """删除 .lock 和 .tmp 残留文件。"""
    if not os.path.isdir(mission_dir):
        return
    count = 0
    for root, _dirs, files in os.walk(mission_dir):
        for f in files:
            if f.endswith(".lock") or f.endswith(".tmp"):
                try:
                    os.remove(os.path.join(root, f))
                    count += 1
                except OSError:
                    pass
    if count:
        print("已删除 {} 个残留文件 (.lock/.tmp)".format(count))
    else:
        print("无残留文件")


def clean_transcripts(mission_dir: str) -> None:
    """删除大体积的 transcript.ndjson 和 heartbeat.json 文件，保留其他数据。"""
    if not os.path.isdir(mission_dir):
        print("目录不存在: {}".format(mission_dir))
        return
    count = 0
    freed = 0
    targets = {"transcript.ndjson", "heartbeat.json", "heartbeat.json.tmp",
               "window_stderr.log", "window_exit.json", "output.txt"}
    for root, _dirs, files in os.walk(mission_dir):
        for f in files:
            if f in targets:
                fp = os.path.join(root, f)
                try:
                    freed += os.path.getsize(fp)
                    os.remove(fp)
                    count += 1
                except OSError:
                    pass
    freed_mb = freed / (1024 * 1024)
    print("已删除 {} 个 transcript/heartbeat 文件，释放 {:.1f} MB".format(count, freed_mb))


def clean_tempdirs(mission_dir: str = None) -> None:
    """清理残留的 simple-harness tempdir。

    优先从 mission.json 中读取已记录的 tempdir_path 定向删除，
    全局扫描系统临时目录作为 fallback（只删除包含 .simple-harness-marker 或 .long-mission-marker 的目录）。
    """
    removed = 0
    skipped = 0

    # 优先：从 mission.json 中读取已记录的 tempdir 路径定向删除
    if mission_dir:
        mission_json = os.path.join(mission_dir, "mission.json")
        if os.path.isfile(mission_json):
            try:
                with open(mission_json, "r", encoding="utf-8") as f:
                    state = json.load(f)
                for task in state.get("tasks", []):
                    tempdir = task.get("tempdir_path")
                    if tempdir and os.path.isdir(tempdir):
                        try:
                            shutil.rmtree(tempdir, ignore_errors=True)
                            removed += 1
                        except Exception:
                            pass
            except (json.JSONDecodeError, IOError):
                pass

    # Fallback：扫描系统临时目录中的 lm-* 目录
    temp_root = tempfile.gettempdir()
    pattern = os.path.join(temp_root, "lm-*")
    matches = _glob.glob(pattern)

    for path in matches:
        if os.path.isdir(path):
            # 优先检查新 marker，向后兼容旧 marker
            marker = os.path.join(path, ".simple-harness-marker")
            if not os.path.isfile(marker):
                marker = os.path.join(path, ".long-mission-marker")  # backward compatibility
            if os.path.isfile(marker):
                # Fix 18: 二次校验 — 读取 marker 内容确认是合法 task_id
                try:
                    with open(marker, "r", encoding="utf-8") as f:
                        marker_content = f.read().strip()
                    if not re.match(r'^[a-zA-Z0-9_-]+$', marker_content):
                        skipped += 1
                        continue
                    # 如果有 mission_dir，进一步校验 task_id 是否存在于 mission.json
                    if mission_dir:
                        mission_json_path = os.path.join(mission_dir, "mission.json")
                        if os.path.isfile(mission_json_path):
                            with open(mission_json_path, "r", encoding="utf-8") as f:
                                mstate = json.load(f)
                            task_ids = {t["id"] for t in mstate.get("tasks", [])}
                            if marker_content not in task_ids:
                                skipped += 1
                                continue
                except (IOError, json.JSONDecodeError, ValueError):
                    skipped += 1
                    continue
                try:
                    shutil.rmtree(path, ignore_errors=True)
                    removed += 1
                except Exception:
                    pass
            else:
                skipped += 1

    if removed or skipped:
        msg = "已清理 {} 个残留 lm-* 临时目录".format(removed)
        if skipped:
            msg += " (跳过 {} 个无 marker 的目录)".format(skipped)
        print(msg)
    else:
        print("无残留 lm-* 临时目录")


def auto_cleanup(mission_dir: str) -> None:
    """智能清理: 根据 mission 状态决定清理策略。

    - DONE: 清理 transcript/heartbeat + lock/tmp
    - EXECUTING/其他活跃状态: 只清理 lock/tmp
    - 无 mission.json: 提示无任务数据
    """
    if not os.path.isdir(mission_dir):
        print("目录不存在: {}".format(mission_dir))
        return

    mission_json = os.path.join(mission_dir, "mission.json")
    if not os.path.isfile(mission_json):
        print("无任务数据: {} 中没有 mission.json".format(mission_dir))
        return

    try:
        with open(mission_json, "r", encoding="utf-8") as f:
            state = json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        print("读取 mission.json 失败: {}".format(str(e)))
        return

    phase = state.get("phase", "UNKNOWN")
    print("当前阶段: {}".format(phase))

    # 所有状态都清理 lock/tmp
    clean_locks(mission_dir)

    if phase == "DONE":
        # 已完成: 额外清理 transcript/heartbeat 大文件 + 残留 tempdir
        clean_transcripts(mission_dir)
        clean_tempdirs(mission_dir)
        print("智能清理完成 (DONE 模式: lock/tmp + transcript/heartbeat + 残留 tempdir)")
    else:
        print("智能清理完成 (活跃模式: 仅 lock/tmp)")


def main():
    parser = argparse.ArgumentParser(description="Simple-Harness Cleanup")
    parser.add_argument("--mission-dir", default=".simple-harness",
                        help="任务数据目录 (默认: .simple-harness)")
    parser.add_argument("--mode", required=True,
                        choices=["archive", "clean", "clean-locks", "clean-transcripts", "clean-tempdirs", "auto"],
                        help="清理模式")
    parser.add_argument("--output",
                        help="归档输出路径 (仅 archive 模式)")
    parser.add_argument("--delete-after", action="store_true",
                        help="归档后删除原目录")

    args = parser.parse_args()

    if args.mode == "archive":
        archive_mission(args.mission_dir, args.output, args.delete_after)
    elif args.mode == "clean":
        clean_mission(args.mission_dir)
    elif args.mode == "clean-locks":
        clean_locks(args.mission_dir)
    elif args.mode == "clean-transcripts":
        clean_transcripts(args.mission_dir)
    elif args.mode == "clean-tempdirs":
        clean_tempdirs(args.mission_dir)
    elif args.mode == "auto":
        auto_cleanup(args.mission_dir)


if __name__ == "__main__":
    main()
