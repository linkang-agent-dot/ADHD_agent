# -*- coding: utf-8 -*-
"""批量接管 media-worker 交还的 GRFal 轮询。

背景：x3-media 的 worker 按 Step 4.5 只查三次就把 grfal_task_id 交还主 agent
（见 x3-media Gotcha 15b/15l，「轮询这活归主 agent」）。派 12 个 worker 就要起 12 次
poll_grfal.py，手工起既啰嗦又容易漏。本脚本扫一遍 tasks 目录，把所有「还没下载完」的
任务并发轮询掉，主 agent 只需要起这一个后台进程。

用法（主 agent 用 Bash run_in_background 起）：
    python poll_all.py                 # 扫全部 running 任务
    python poll_all.py --prefix 20260916-164547   # 只接某一批
    python poll_all.py --dry            # 只列出会轮询谁，不实际跑

判据与安全性：
- 只处理 status == "running" 且 params._grfal_task_id 非空的任务
  （status=success 的已完成；_grfal_task_id 为空的是「提交都没成功」，
   按 Gotcha 15e 要重派 worker 而不是轮询，本脚本会跳过并提示）
- 若目标文件已存在则跳过，重跑本脚本是幂等的
- 每个任务独立 subprocess 跑 poll_grfal.py，按 task_id 隔离，
  不共用日志文件（Gotcha 15n：共用日志会导致张冠李戴下错文件）
"""
import argparse
import glob
import json
import io
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

# ☠ Windows 控制台默认 GBK：poll_grfal.py 的输出里带 "✔"(U+2714)，直接 print 会
# UnicodeEncodeError 把整个脚本炸掉——**而子进程其实已经把文件下载成功了**，
# 只是父进程汇总打印时挂了，看上去像"轮询失败"。所以第一件事就是把 stdout 转 UTF-8。
for _s in ("stdout", "stderr"):
    try:
        getattr(sys, _s).reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SKILL_ROOT = r"C:\Users\linkang\.claude\skills\x3-media"
TASKS_DIR = os.path.join(SKILL_ROOT, "state", "tasks")
POLL = os.path.join(SKILL_ROOT, "scripts", "poll_grfal.py")

# 轮询锁：worker 是陆续交还的，所以本脚本会被反复调用。
# 「目标文件已存在」只挡得住已下载完的，挡不住「另一个 poll_all 正在轮询同一个任务」——
# 那会导致两个进程抢同一个 grfal_task_id、重复下载。用锁文件按 grfal_id 互斥。
# 锁带 TTL：进程被杀时锁会残留，超过 TTL 视为过期自动清理。
LOCK_DIR = os.path.join(SKILL_ROOT, "state", "poll_locks")
LOCK_TTL = 3600


def collect(prefix=None):
    """扫出所有待轮询的任务。返回 [(task_id, grfal_id, out_dir, out_name), ...]"""
    todo, skipped = [], []
    for path in sorted(glob.glob(os.path.join(TASKS_DIR, "*.json"))):
        tid = os.path.splitext(os.path.basename(path))[0]
        if prefix and not tid.startswith(prefix):
            continue
        try:
            j = json.load(io.open(path, encoding="utf-8"))
        except Exception as e:
            skipped.append((tid, "json 读取失败: %s" % e))
            continue
        if j.get("status") != "running":
            continue
        p = j.get("params", {})
        gid = p.get("_grfal_task_id")
        if not gid:
            # Gotcha 15e：提交都没成功，要重派 worker，不是轮询
            skipped.append((tid, "无 _grfal_task_id → 提交未成功，应按 resume 协议重派 worker"))
            continue
        out_dir = p.get("output_dir") or ""
        base = os.path.splitext(p.get("output_filename") or (tid + ".png"))[0]
        out_name = base + "_raw"
        # 已下载过就跳过（幂等）
        if glob.glob(os.path.join(out_dir, out_name + "*")):
            skipped.append((tid, "已存在 %s* → 跳过" % out_name))
            continue
        # 已有别的 poll_all 进程在轮询它就跳过（见 LOCK_DIR 说明）
        lock = os.path.join(LOCK_DIR, gid + ".lock")
        if os.path.exists(lock):
            age = int(time.time() - os.path.getmtime(lock))
            if age < LOCK_TTL:
                skipped.append((tid, "另一进程轮询中（锁 %ds 前）→ 跳过" % age))
                continue
            os.remove(lock)  # 过期锁（进程已死）自动清理
        todo.append((tid, gid, out_dir, out_name))
    return todo, skipped


def run_one(item, tries):
    tid, gid, out_dir, out_name = item
    lock = os.path.join(LOCK_DIR, gid + ".lock")
    try:
        io.open(lock, "w", encoding="utf-8").write("%s\n%d\n" % (tid, os.getpid()))
    except Exception:
        pass
    cmd = [sys.executable, POLL, gid, out_dir, out_name, str(tries)]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=3600)
        tail = "\n".join([l for l in (r.stdout or "").splitlines() if l.strip()][-3:])
        return tid, r.returncode, tail
    except Exception as e:
        return tid, -1, "异常: %s" % e
    finally:
        try:
            os.remove(lock)
        except OSError:
            pass


def sweep(prefix, tries, workers, dry):
    """扫一遍并把当前可轮询的全部处理掉。返回 (处理数, 失败数, 剩余未就绪数)。"""
    todo, skipped = collect(prefix)
    pending_submit = sum(1 for _, why in skipped if "_grfal_task_id" in why)
    print("待轮询 %d 个，跳过 %d 个（其中 %d 个 worker 尚未提交）"
          % (len(todo), len(skipped), pending_submit))
    for tid, why in skipped:
        print("  - 跳过 %s：%s" % (tid, why))
    for tid, gid, _, name in todo:
        print("  * %s → %s → %s" % (tid, gid, name))
    sys.stdout.flush()
    if dry or not todo:
        return 0, 0, pending_submit

    ok = fail = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(run_one, it, tries): it[0] for it in todo}
        for f in as_completed(futs):
            tid, rc, tail = f.result()
            flag = "OK " if rc == 0 else "FAIL"
            if rc == 0:
                ok += 1
            else:
                fail += 1
            print("[%s] %s (exit %s)\n%s" % (flag, tid, rc, tail))
            sys.stdout.flush()
    return ok, fail, pending_submit


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prefix", default=None, help="只接 task_id 以此开头的一批")
    ap.add_argument("--tries", type=int, default=30)
    ap.add_argument("--workers", type=int, default=6, help="并发数")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--watch", type=int, default=0, metavar="MIN",
                    help="守望模式：循环扫描最多 MIN 分钟，直到整批收完。"
                         "worker 是陆续交还的，用它就不必每收到一个通知手跑一次")
    ap.add_argument("--interval", type=int, default=60, help="守望模式的扫描间隔秒数")
    a = ap.parse_args()

    if not a.watch:
        ok, fail, _ = sweep(a.prefix, a.tries, a.workers, a.dry)
        print("\n完成：成功 %d / 失败 %d" % (ok, fail))
        return 0 if fail == 0 else 1

    deadline = time.time() + a.watch * 60
    total_ok = total_fail = 0
    round_no = 0
    while time.time() < deadline:
        round_no += 1
        print("\n=== 第 %d 轮扫描 ===" % round_no)
        ok, fail, pending = sweep(a.prefix, a.tries, a.workers, a.dry)
        total_ok += ok
        total_fail += fail
        if ok == 0 and pending == 0:
            print("\n整批已收完（无待轮询、无未提交）")
            break
        left = int(deadline - time.time())
        if left <= 0:
            break
        nap = min(a.interval, left)
        print("\n还有 %d 个未提交，%ds 后再扫（剩余预算 %ds）" % (pending, nap, left))
        sys.stdout.flush()
        time.sleep(nap)
    print("\n守望结束：累计成功 %d / 失败 %d，共 %d 轮" % (total_ok, total_fail, round_no))
    return 0 if total_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
