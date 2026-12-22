# -*- coding: utf-8 -*-
"""wt_space_gate：建 worktree / 新工程前的空间门槛（超哥规则：剩余空间低于门槛就拒绝新建）。

用法:
  python -X utf8 wt_space_gate.py [目标路径] [--min 15]
    目标路径 = 准备建 WT 的位置（默认 D:\\X3Worktrees），只看它所在的盘。
退出码: 0=够（可以建）  1=目标盘低于门槛（别建，先清理或换盘）  2=参数/读盘失败
无论通过与否都打印三盘余量，一行一盘。

Python 里调用:
  from wt_space_gate import wt_space_gate
  ok, msg = wt_space_gate(r"E:\\X3Worktrees\\foo")
"""
import argparse, os, shutil, sys

GB = 1024 ** 3
DRIVES = ("C:", "D:", "E:")


def free_gib(drive):
    try:
        return shutil.disk_usage(drive + "\\").free / GB
    except OSError:
        return None


def wt_space_gate(path=r"D:\X3Worktrees", min_gib=15.0):
    drive = os.path.splitdrive(os.path.abspath(path))[0].upper()
    frees = {d: free_gib(d) for d in DRIVES}
    if drive not in frees:
        frees[drive] = free_gib(drive)
    line = "  ".join("%s %s" % (d, "?" if v is None else "%.1fG" % v) for d, v in frees.items())
    f = frees.get(drive)
    if f is None:
        return None, "读不到 %s 盘余量；三盘：%s" % (drive, line)
    if f < min_gib:
        return False, "拒绝新建：%s 盘只剩 %.1fG（门槛 %.0fG）。三盘：%s" % (drive, f, min_gib, line)
    return True, "通过：%s 盘剩 %.1fG（门槛 %.0fG）。三盘：%s" % (drive, f, min_gib, line)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", nargs="?", default=r"D:\X3Worktrees")
    ap.add_argument("--min", type=float, default=15.0)
    a = ap.parse_args()
    ok, msg = wt_space_gate(a.path, a.min)
    print(msg)
    sys.exit(2 if ok is None else (0 if ok else 1))


if __name__ == "__main__":
    main()
