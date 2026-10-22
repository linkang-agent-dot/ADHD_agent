#!/usr/bin/env python3
"""Append reviewed generated protobuf classes from a git ref into a merged file.

This is a narrow merge-recovery helper: protocol source files remain authoritative,
while this script restores generated class blocks temporarily so the repository can
compile before Unity's official protobuf generator becomes available.
"""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path


def git_show(repo: Path, ref: str, relative_path: str) -> str:
    result = subprocess.run(
        ["git", "show", f"{ref}:{relative_path}"],
        cwd=repo,
        check=True,
        stdout=subprocess.PIPE,
    )
    return result.stdout.decode("utf-8-sig")


def extract_class(text: str, class_name: str) -> str:
    marker = f"    public sealed partial class {class_name} "
    start = text.find(marker)
    if start < 0:
        raise ValueError(f"class not found in source ref: {class_name}")
    brace_start = text.find("{", start)
    if brace_start < 0:
        raise ValueError(f"class opening brace not found: {class_name}")

    depth = 0
    for index in range(brace_start, len(text)):
        char = text[index]
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text[start : index + 1]
    raise ValueError(f"class closing brace not found: {class_name}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True)
    parser.add_argument("--path", required=True)
    parser.add_argument("--source-ref", default="HEAD")
    parser.add_argument("--classes", nargs="+", required=True)
    parser.add_argument("--relocate-existing", action="store_true")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    target = repo / args.path
    current = target.read_text(encoding="utf-8-sig")
    source = git_show(repo, args.source_ref, args.path)

    blocks: list[str] = []
    for class_name in args.classes:
        exists = f"class {class_name} " in current
        if exists and not args.relocate_existing:
            raise ValueError(f"target already contains class: {class_name}")
        block = extract_class(current if exists else source, class_name)
        if exists:
            current = current.replace(block, "", 1)
        blocks.append(block)

    runtime_marker = "\n}\n\npublic class ILRuntime_"
    insert_at = current.find(runtime_marker)
    if insert_at < 0:
        insert_at = current.rfind("\n}")
    if insert_at < 0:
        raise ValueError("namespace closing brace not found")
    merged = current[:insert_at] + "\n\n" + "\n\n".join(blocks) + current[insert_at:]
    target.write_text(merged, encoding="utf-8", newline="\n")

    print(f"APPEND_GENERATED_CLASSES_OK path={args.path} classes={','.join(args.classes)}")


if __name__ == "__main__":
    main()
