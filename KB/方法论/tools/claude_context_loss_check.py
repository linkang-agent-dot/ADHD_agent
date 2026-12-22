r"""检测 Claude Code 会话「Stop hook 拦截后失忆」：拦截后那一轮的总输入 token 骤降到 <3000 就算丢上下文。
用法: python claude_context_loss_check.py [--last 15]
输出每个会话：CC 版本 / 回包 model / Stop 拦截次数 / 丢上下文次数 / cache 命中轮次。
背景见 memory reference_claude_context_loss_onehub（2026-10-30：One-hub + CC 2.1.310/312 必现，2.1.314 正常）。"""
import argparse
import glob
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser()
ap.add_argument("--last", type=int, default=15)
a = ap.parse_args()
root = os.path.expanduser(r"~/.claude/projects/C--Users-linkang")
for f in sorted(glob.glob(os.path.join(root, "*.jsonl")), key=os.path.getmtime)[-a.last:]:
    rows = []
    for line in open(f, encoding="utf-8", errors="replace"):
        try:
            rows.append(json.loads(line))
        except ValueError:
            pass
    blobs = {d["hash"]: d["message"] for d in rows if d.get("type") == "api-request-blob"}
    ver = {d.get("version") for d in rows if d.get("type") == "api-request"}
    models, good, bad, cache, pend = set(), 0, 0, 0, False
    for d in rows:
        if d.get("type") == "api-request":
            pend = any((blobs.get(h) or {}).get("role") == "system"
                       and "Stop hook" in json.dumps(blobs.get(h), ensure_ascii=False) for h in d.get("tail", []))
        elif d.get("type") == "assistant" and not d.get("isSidechain"):
            m = d.get("message") or {}
            u = m.get("usage") or {}
            models.add(m.get("model"))
            cache += bool(u.get("cache_read_input_tokens"))
            if pend:
                t = u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
                bad += t < 3000
                good += t >= 3000
                pend = False
    flag = "❌失忆" if bad else ""
    print(f"{os.path.basename(f)[:8]} 版本{sorted(v for v in ver if v)} model{sorted(x for x in models if x)} "
          f"Stop拦截后正常{good} 丢上下文{bad} cache命中{cache} {flag}")
