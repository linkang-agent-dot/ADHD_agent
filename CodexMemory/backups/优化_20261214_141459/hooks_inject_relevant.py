#!/usr/bin/env python3
r"""UserPromptSubmit hook: 按当前用户消息精准召回相关规则/配方/修复记录。

背景（2026-08-12）：SessionStart 整墙注入的 LESSONS 到执行时早被稀释——
"上下文里有"≠"想起来"。本 hook 模仿 Claude 的 memory recall：每条用户消息
进来时，用关键词撞 LESSONS / RECIPES / FIXLOG，只把命中的 2-3 条注入眼前。
Fail-open：任何异常静默放行；无命中不注入（不制造噪音）。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

SOURCES = [
    ("LESSONS", Path(r"C:\ADHD_agent\CodexMemory\errata\LESSONS.md")),
    ("RECIPES", Path(r"C:\ADHD_agent\CodexMemory\RECIPES.md")),
    ("FIXLOG", Path(r"C:\ADHD_agent\CodexMemory\FIXLOG.md")),
]
MAX_HITS = 3
MIN_SCORE = 0.22
MAX_CHARS = 1800


def ascii_tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9_]{3,}", text.lower()) if not t.isdigit()}


def cjk_tokens(text: str) -> set[str]:
    cjk = re.findall(r"[\u4e00-\u9fff]", text)
    return {"".join(p) for p in zip(cjk, cjk[1:])}


def score(prompt_a: set[str], prompt_c: set[str], line: str) -> float:
    # 剥掉行尾再犯注记（（×N；再犯…）），那是历史流水不是规则正文，会造成假命中
    core = re.sub(r"[（(]×.*$", "", line)
    la, lc = ascii_tokens(core), cjk_tokens(core)

    def channel(pt: set[str], lt: set[str]) -> float:
        if not pt or not lt:
            return 0.0
        inter = len(pt & lt)
        if inter == 0:
            return 0.0
        # 分母下限 3：单 token 撞上不许打满分
        return inter / max(len(pt), 3)

    return max(channel(prompt_a, la), channel(prompt_c, lc))


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return
    if str(payload.get("hook_event_name", "")) not in ("", "UserPromptSubmit"):
        return
    prompt = str(payload.get("prompt") or "")
    if len(prompt) < 6:
        return
    pa, pc = ascii_tokens(prompt), cjk_tokens(prompt)
    if not pa and len(pc) < 3:
        return
    hits: list[tuple[float, str, str]] = []
    try:
        for src, path in SOURCES:
            if not path.is_file():
                continue
            for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
                line = line.strip()
                if not (line.startswith("- ") or line.startswith("| ")):
                    continue
                if len(line) < 30:
                    continue
                s = score(pa, pc, line)
                if s >= MIN_SCORE:
                    hits.append((s, src, line))
    except Exception:
        return
    # 2026-12-09：界面复刻/换皮类消息，固定置顶错题本指针（关键词召回撞不准长条目，这里不靠打分）
    ui_pin = bool(re.search(r"复刻|换皮|改版|prefab|UICollectCard|UICardBook|WindowBuilder|盲测|三栏", prompt, re.I))
    if not hits and not ui_pin:
        return
    hits.sort(key=lambda x: -x[0])
    picked, seen = [], set()
    if ui_pin:
        picked.append(r"(错题本) 界面复刻/换皮必读 C:\ADHD_agent\KB\方法论\活动程序开发\X3活动UI复刻换皮错题本.md ：15 条高频坑，开工前读、交付前逐条逐页自查。")
    for s, src, line in hits:
        key = line[:60]
        if key in seen:
            continue
        seen.add(key)
        picked.append(f"({src}) {line}")
        if len(picked) >= MAX_HITS:
            break
    context = (
        "[CODEX_RECALL] 与本条消息相关的已沉淀规则/配方/修复（执行前对照，别重新踩/重新发明）：\n"
        + "\n".join(picked)
    )[:MAX_CHARS]
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "UserPromptSubmit",
                    "additionalContext": context,
                }
            },
            ensure_ascii=True,
        )
    )


if __name__ == "__main__":
    main()
