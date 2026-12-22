r"""各窗口上下文占用监控：判断哪个 Claude / Codex 窗口该开新窗口了。
用法:
  python window_context_monitor.py                 # 打一张表
  python window_context_monitor.py --watch 300     # 每 300 秒检查，只在有窗口「新进入」红灯时打一行（给 Monitor 用）
口径:
  Claude 窗口：读 ~/.claude/sessions/*.json 拿到存活窗口名和 sessionId，再读对应 transcript 最后一条 assistant 的 usage，
    当前上下文 = input + cache_read + cache_creation；同时数自动压缩（compact_boundary）次数。
    压缩会丢细节，所以压缩次数也是判据。
  Codex 窗口：读 ~/.codex/sessions/**/rollout-*.jsonl 最后一条 token_count，取 last_token_usage.input_tokens / model_context_window。
判灯（Claude 阈值可用参数改）：
  🔴 上下文 ≥ --red（默认 350k），或压缩 ≥ 3 次 → 建议收尾后开新窗口
  🟡 上下文 ≥ --yellow（默认 220k），或压缩 2 次 → 准备交接文档
  🟢 其他
  Codex：≥ 85% 🔴，≥ 65% 🟡
2026-11-12 leader linkang-44 建（用户：「加一个token监控，看看什么时候需要开新窗口」）。
"""
import argparse
import glob
import json
import os
import sys
import time
from datetime import datetime, timezone, timedelta

sys.stdout.reconfigure(encoding="utf-8")
HOME = os.path.expanduser("~")
TZ = timezone(timedelta(hours=8))


def tail_lines(path, max_bytes=4_000_000):
    size = os.path.getsize(path)
    with open(path, "rb") as fh:
        if size > max_bytes:
            fh.seek(size - max_bytes)
            fh.readline()
        return fh.read().decode("utf-8", errors="replace").splitlines()


def claude_rows():
    rows = []
    for sj in glob.glob(os.path.join(HOME, ".claude", "sessions", "*.json")):
        try:
            s = json.load(open(sj, encoding="utf-8"))
        except Exception:
            continue
        sid = s.get("sessionId")
        if not sid:
            continue
        hits = glob.glob(os.path.join(HOME, ".claude", "projects", "*", sid + ".jsonl"))
        if not hits:
            continue
        tp = hits[0]
        ctx, last_ts, compacts = None, None, 0
        with open(tp, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if '"compact_boundary"' in line:
                    compacts += 1
        for line in reversed(tail_lines(tp)):
            if '"usage"' not in line:
                continue
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("type") != "assistant" or d.get("isSidechain"):
                continue
            u = (d.get("message") or {}).get("usage") or {}
            ctx = u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
            last_ts = d.get("timestamp")
            break
        rows.append(dict(kind="claude", name=s.get("name") or sid[:8], status=s.get("status", ""), ctx=ctx,
                         compacts=compacts, ts=last_ts, sid=sid))
    return rows


def codex_rows(hours):
    rows = []
    cutoff = time.time() - hours * 3600
    for f in glob.glob(os.path.join(HOME, ".codex", "sessions", "**", "rollout-*.jsonl"), recursive=True):
        if os.path.getmtime(f) < cutoff:
            continue
        info, ts = None, None
        for line in reversed(tail_lines(f, 2_000_000)):
            if '"token_count"' not in line:
                continue
            try:
                d = json.loads(line)
            except ValueError:
                continue
            info = (d.get("payload") or {}).get("info")
            ts = d.get("timestamp")
            if info:
                break
        if not info:
            continue
        uid = os.path.basename(f)[-42:-6]
        last = info.get("last_token_usage") or {}
        win = info.get("model_context_window") or 0
        rows.append(dict(kind="codex", name=uid[:8], status="", ctx=last.get("input_tokens", 0), win=win, ts=ts, sid=uid))
    return rows


def light(r, a):
    if r["kind"] == "codex":
        p = r["ctx"] / r["win"] if r.get("win") else 0
        return ("🔴" if p >= 0.85 else "🟡" if p >= 0.65 else "🟢"), f"{p:.0%} of {r['win'] // 1000}k"
    c = r["ctx"] or 0
    if c >= a.red or r["compacts"] >= 3:
        lv = "🔴"
    elif c >= a.yellow or r["compacts"] >= 2:
        lv = "🟡"
    else:
        lv = "🟢"
    return lv, f"压缩{r['compacts']}次"


def fmt_ts(ts):
    if not ts:
        return "-"
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(TZ).strftime("%m-%d %H:%M")
    except ValueError:
        return ts[:16]


def snapshot(a):
    rows = claude_rows() + codex_rows(a.codex_hours)
    out = []
    for r in rows:
        lv, extra = light(r, a)
        out.append((lv, r, extra))
    order = {"🔴": 0, "🟡": 1, "🟢": 2}
    out.sort(key=lambda x: (order[x[0]], -(x[1]["ctx"] or 0)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--yellow", type=int, default=220_000)
    ap.add_argument("--red", type=int, default=350_000)
    ap.add_argument("--codex-hours", type=float, default=12)
    ap.add_argument("--watch", type=int, default=0, help="秒；>0 时循环，只报新进入红灯的窗口")
    a = ap.parse_args()
    if not a.watch:
        print(f"{'灯':2} {'类型':6} {'窗口':12} {'当前上下文':>10} {'附注':16} {'最后活动':12} 状态")
        for lv, r, extra in snapshot(a):
            ctx = f"{(r['ctx'] or 0) / 1000:.0f}k"
            print(f"{lv:2} {r['kind']:6} {r['name']:12} {ctx:>10} {extra:16} {fmt_ts(r['ts']):12} {r['status']}")
        print("建议：🔴 = 让它把在途状态写进交接文档 / memory，然后开新窗口接手；🟡 = 提前写交接，别再塞大文件。")
        return
    reds = set()
    while True:
        cur = set()
        for lv, r, extra in snapshot(a):
            if lv == "🔴":
                cur.add(r["sid"])
                if r["sid"] not in reds:
                    print(f"{datetime.now(TZ):%H:%M} 🔴 {r['kind']} {r['name']} 上下文 {(r['ctx'] or 0) / 1000:.0f}k {extra} → 该收尾开新窗口了", flush=True)
        reds = cur
        time.sleep(a.watch)


if __name__ == "__main__":
    main()
