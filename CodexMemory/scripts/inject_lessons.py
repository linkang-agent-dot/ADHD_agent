#!/usr/bin/env python3
"""SessionStart hook: inject the distilled LESSONS card into new Codex sessions.

Reads the hook event from stdin (ignored except for fail-open), outputs
additionalContext containing errata/LESSONS.md so cross-session lessons are
present in context even if the model skips the AGENTS.md read step.
Fail-open: any error results in {"continue": true} and never blocks the task.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

LESSONS_PATH = Path(r"C:\ADHD_agent\CodexMemory\errata\LESSONS.md")
RECIPES_PATH = Path(r"C:\ADHD_agent\CodexMemory\RECIPES.md")
MAX_CHARS = 11000  # 2026-08-25: 9000 已被 LESSONS 撑破(9326)，会静默砍掉尾部两条规则
RECIPES_MAX_CHARS = 2500


def main() -> int:
    try:
        # Consume stdin so the runtime does not block on an unread pipe.
        try:
            sys.stdin.buffer.read()
        except Exception:
            pass

        text = LESSONS_PATH.read_text(encoding="utf-8", errors="replace").strip()
        if not text:
            result = {"continue": True}
        else:
            if len(text) > MAX_CHARS:
                text = text[:MAX_CHARS] + "\n...[规则卡超长已截断，完整版见 LESSONS.md]"
            context = (
                "[CODEX_LESSONS] 以下是历史高频踩坑规则卡（errata 蒸馏版）。"
                "执行命令/补丁/浏览器验证/派子代理前先对照；再犯的坑在 LESSONS.md 计数 +1，不新建 errata。\n\n"
                + text
            )
            try:
                recipes = RECIPES_PATH.read_text(encoding="utf-8", errors="replace").strip()
                if recipes:
                    if len(recipes) > RECIPES_MAX_CHARS:
                        recipes = recipes[:RECIPES_MAX_CHARS] + "\n...[配方卡超长已截断，完整版见 RECIPES.md]"
                    context += (
                        "\n\n[CODEX_RECIPES] 以下是已定稿验证的成功配方卡。"
                        "派发媒体/生成任务前先扫一遍，命中就按固定结构走，禁止凭 type 文档现摸；"
                        "产物被用户定稿确认时当场回写一行进 RECIPES.md。\n\n"
                        + recipes
                    )
            except FileNotFoundError:
                pass
            result = {
                "continue": True,
                "hookSpecificOutput": {
                    "hookEventName": "SessionStart",
                    "additionalContext": context,
                },
            }
    except Exception as exc:  # Hooks must never break the session.
        result = {"continue": True, "systemMessage": f"inject_lessons warning: {exc}"}
    # ensure_ascii=True: stdout may be GBK on Chinese Windows while the runtime
    # decodes UTF-8; ASCII-escaped JSON survives any codec.
    json.dump(result, sys.stdout)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
