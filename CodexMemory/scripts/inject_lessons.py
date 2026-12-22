#!/usr/bin/env python3
"""SessionStart hook: inject the distilled LESSONS card into new Codex sessions.

Reads the hook event from stdin (ignored except for fail-open), outputs
additionalContext containing errata/LESSONS.md so cross-session lessons are
present in context even if the model skips the AGENTS.md read step.
Fail-open: any error results in {"continue": true} and never blocks the task.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

LESSONS_PATH = Path(r"C:\ADHD_agent\CodexMemory\errata\LESSONS.md")
RECIPES_PATH = Path(r"C:\ADHD_agent\CodexMemory\RECIPES.md")


def startup(text, recipes):
    """保留用户硬约束，其他经验按标题索引，明细由消息检索或按路径查阅。"""
    body = [
        "[CODEX_LESSONS] 先看用户约束。项目执行前按主题查原文 " + str(LESSONS_PATH),
        "新坑、再犯统一走 CodexMemory/scripts/errata_add.py。通用任务直接完成，业务专用技能按需用。",
    ]
    headings = []
    hard = False
    for line in text.splitlines():
        if line.startswith('## '):
            hard = any(t in line for t in ('用户口径','用户硬约束','磁盘'))
            continue
        if not line.lstrip().startswith('- '):
            continue
        if hard or '读含凭证' in line:
            body.append(line)
        else:
            topic = line.strip()[2:].split('**')[1] if line.strip().startswith('- **') else line.strip()[2:]
            headings.append(re.split(r'[：。（]',topic)[0][:32])
    body.append('教训索引（查原文再执行） '+ '、'.join(dict.fromkeys(headings)))
    if recipes:
        body.append('[CODEX_RECIPES] 已定稿配方索引。开工前按新旧名称查 '+str(RECIPES_PATH)+'，命中沿用定稿，用户确认后回写一行。')
        labels=[]
        for line in recipes.splitlines():
            if line.startswith('- '):
                label=re.split(r'→|[（：]',line[2:].split('**')[1] if line.startswith('- **') else line[2:])[0]
                labels.append(label.strip()[:22])
        body.append('、'.join(dict.fromkeys(labels)))
    return '\n'.join(body)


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
            recipes = RECIPES_PATH.read_text(encoding="utf-8-sig", errors="replace") if RECIPES_PATH.is_file() else ""
            context = startup(text, recipes)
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
