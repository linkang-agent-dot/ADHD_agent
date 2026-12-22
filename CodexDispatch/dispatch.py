r"""Codex 派送台：leader(Claude) 给 Codex 窗口下指令、Codex 回报结果。
  leader:  python dispatch.py send <UUID前缀> <指令md文件>     # 写进该窗口收件箱，它下次收到用户消息时自动注入
           python dispatch.py pending                           # 看哪些指令还没送达
           python dispatch.py reports [--since 2h]              # 看各窗口回报
  codex:   python dispatch.py report --session <UUID> --status 已提交|已改未验|阻塞|完成 --msg "..."
  hook:    python dispatch.py hook   (Codex UserPromptSubmit，读 stdin payload；任何异常静默放行)
"""
import argparse
import glob
import json
import os
import re
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(r"C:\ADHD_agent\CodexDispatch")
INBOX, DONE, REP = ROOT / "inbox", ROOT / "delivered", ROOT / "reports"


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def full_uuid(prefix):
    fs = glob.glob(os.path.expanduser(f"~/.codex/sessions/*/*/*/*{prefix}*.jsonl"))
    ids = {os.path.basename(f)[-42:-6] for f in fs}
    if len(ids) != 1:
        sys.exit(f"UUID前缀 {prefix} 命中 {len(ids)} 个会话: {sorted(ids)[:5]}")
    return ids.pop()


UI_RESKIN_RE = re.compile(r"复刻|换皮|改版|prefab|Prefab|UICollectCard|UICardBook|WindowBuilder|界面|弹窗|盲测")
UI_RESKIN_NOTE = ("☠ 本单涉及界面复刻/换皮：开工前先读错题本 "
                  r"C:\ADHD_agent\KB\方法论\活动程序开发\X3活动UI复刻换皮错题本.md"
                  "（15 条高频坑：原件整棵复用、原件元素不许少、包装残留、文案出处、跨页一致、不写自评……），"
                  "交付前逐条逐页自查一遍。\n\n")


def wrap(sid, body):
    note = UI_RESKIN_NOTE if (UI_RESKIN_RE.search(body) and "UI复刻换皮错题本" not in body) else ""
    return ("[LEADER_DISPATCH] 以下是任务派送 leader（Claude 窗口，用户授权）给你的指令；"
            "与用户本人的最新要求冲突时以用户为准。\n\n" + note + body
            + "\n\n回报方式：每完成一步或被卡住，运行 "
            f"python C:\\ADHD_agent\\CodexDispatch\\dispatch.py report --session {sid} "
            "--status <已提交|已改未验|阻塞|完成> --msg \"<做了什么+证据(commit/MR/路径)+下一步>\"")


def queue(sid, path):
    """用 Codex 官方 `codex queue` 把指令排进该会话：窗口在跑就排到当前轮之后，用户在窗口里可见。"""
    import subprocess
    msg = wrap(sid, path.read_text(encoding="utf-8"))
    js = Path(os.environ.get("APPDATA", "")) / "npm" / "node_modules" / "@openai" / "codex" / "bin" / "codex.js"
    # 绕开 codex.cmd：cmd.exe 会把多行/含引号的中文参数拆坏
    cmd = [shutil.which("node") or "node", str(js)] if js.is_file() else [shutil.which("codex") or "codex"]
    r = subprocess.run(cmd + ["queue", "--thread", sid, "--message", msg],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    ok = r.returncode == 0
    print(("✅ 已排进队列 " if ok else f"❌ queue 失败(exit {r.returncode}) ") + sid,
          (r.stdout + r.stderr).strip()[-300:])
    return ok


def hook():
    ev = json.load(sys.stdin)
    sid = str(ev.get("session_id") or "")
    if not sid:
        return
    files = sorted(INBOX.glob(f"{sid}__*.md"))
    if not files:
        return
    parts = []
    DONE.mkdir(parents=True, exist_ok=True)
    for f in files:
        parts.append(f.read_text(encoding="utf-8", errors="replace"))
        shutil.move(str(f), DONE / f"{f.stem}__送达{datetime.now():%m%d-%H%M}.md")
    ctx = (
        "[LEADER_DISPATCH] 以下是任务派送 leader（Claude 窗口，用户授权）给你的指令，"
        "优先级高于你当前计划；与用户本条消息冲突时以用户为准。\n\n"
        + "\n\n---\n\n".join(parts)
        + "\n\n回报方式：每完成一步或被卡住，运行 "
        f"python C:\\ADHD_agent\\CodexDispatch\\dispatch.py report --session {sid} "
        "--status <已提交|已改未验|阻塞|完成> --msg \"<做了什么+证据(commit/MR/路径)+下一步>\""
    )
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                             "additionalContext": ctx[:9000]}}, ensure_ascii=True))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("send"); s.add_argument("uuid"); s.add_argument("file")
    sp.add_parser("pending"); sp.add_parser("hook"); sp.add_parser("flush")
    r = sp.add_parser("reports"); r.add_argument("--since", default="24h")
    p = sp.add_parser("report")
    p.add_argument("--session", required=True); p.add_argument("--status", required=True); p.add_argument("--msg", required=True)
    a = ap.parse_args()
    if a.cmd == "hook":
        try:
            hook()
        except Exception:
            pass
        return
    for d in (INBOX, DONE, REP):
        d.mkdir(parents=True, exist_ok=True)
    if a.cmd == "send":
        sid = full_uuid(a.uuid)
        body = Path(a.file).read_text(encoding="utf-8")
        out = INBOX / f"{sid}__{datetime.now():%m%d-%H%M%S}.md"
        out.write_text(f"# 指令 {now()}\n\n{body}", encoding="utf-8")
        print("已存档:", out)
        if queue(sid, out):
            shutil.move(str(out), DONE / f"{out.stem}__queued{datetime.now():%m%d-%H%M}.md")
    elif a.cmd == "flush":
        for f in sorted(INBOX.glob("*.md")):
            if queue(f.name.split("__")[0], f):
                shutil.move(str(f), DONE / f"{f.stem}__queued{datetime.now():%m%d-%H%M}.md")
    elif a.cmd == "pending":
        for f in sorted(INBOX.glob("*.md")):
            print(f.name)
    elif a.cmd == "report":
        with open(REP / f"{a.session}.md", "a", encoding="utf-8") as fh:
            fh.write(f"- {now()} [{a.status}] {a.msg}\n")
        print("已回报")
    elif a.cmd == "reports":
        sec = float(a.since[:-1]) * (3600 if a.since.endswith("h") else 60)
        t = time.time() - sec
        for f in sorted(REP.glob("*.md"), key=os.path.getmtime, reverse=True):
            if os.path.getmtime(f) >= t:
                print(f"## {f.stem}\n{f.read_text(encoding='utf-8')}")


if __name__ == "__main__":
    main()
