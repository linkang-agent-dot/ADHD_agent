#!/usr/bin/env python3
"""Resolve explicit Git conflict blocks without discarding auto-merged context.

Usage: resolve_merge_blocks.py <ours|theirs|both> <file> [<file> ...]
Only standard two-way conflict blocks are accepted. Nested/diff3 blocks fail closed.
"""

from __future__ import annotations

import pathlib
import sys


def resolve(text: str, choice: str) -> str:
    lines = text.splitlines(keepends=True)
    output: list[str] = []
    index = 0
    resolved = 0
    while index < len(lines):
        if not lines[index].startswith("<<<<<<< "):
            output.append(lines[index])
            index += 1
            continue

        start = index
        index += 1
        ours: list[str] = []
        while index < len(lines) and not lines[index].startswith("======="):
            if lines[index].startswith(("<<<<<<< ", "||||||| ", ">>>>>>> ")):
                raise ValueError(f"unsupported nested/diff3 marker near line {start + 1}")
            ours.append(lines[index])
            index += 1
        if index >= len(lines):
            raise ValueError(f"missing separator near line {start + 1}")

        index += 1
        theirs: list[str] = []
        while index < len(lines) and not lines[index].startswith(">>>>>>> "):
            if lines[index].startswith(("<<<<<<< ", "||||||| ", "=======")):
                raise ValueError(f"unsupported nested/diff3 marker near line {start + 1}")
            theirs.append(lines[index])
            index += 1
        if index >= len(lines):
            raise ValueError(f"missing end marker near line {start + 1}")
        index += 1

        if choice in ("ours", "both"):
            output.extend(ours)
        if choice in ("theirs", "both"):
            output.extend(theirs)
        resolved += 1

    if resolved == 0:
        raise ValueError("no conflict blocks found")
    return "".join(output)


def main() -> int:
    if len(sys.argv) < 3 or sys.argv[1] not in {"ours", "theirs", "both"}:
        print("usage: resolve_merge_blocks.py <ours|theirs|both> <file> [<file> ...]", file=sys.stderr)
        return 2
    choice = sys.argv[1]
    for raw_path in sys.argv[2:]:
        path = pathlib.Path(raw_path)
        original = path.read_text(encoding="utf-8")
        updated = resolve(original, choice)
        path.write_text(updated, encoding="utf-8", newline="")
        print(f"RESOLVED {choice} {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
