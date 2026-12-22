#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Apply guarded TSV row-clone and field-update operations from a JSON manifest.

The tool preserves every unrelated physical line byte-for-byte (UTF-8, original
line endings). It is intended for X3 TSV additions where csv.writer would
rewrite unrelated quoting and where new rows must match an existing schema.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path


def first_field(line: str) -> str:
    return line.rstrip("\r\n").split("\t", 1)[0]


def line_ending(line: str) -> str:
    if line.endswith("\r\n"):
        return "\r\n"
    if line.endswith("\n"):
        return "\n"
    return "\n"


def apply_file(repo: Path, rel: str, operations: list[dict], dry_run: bool) -> None:
    path = repo / rel
    if not path.is_file():
        raise RuntimeError(f"missing TSV: {path}")
    with path.open("r", encoding="utf-8", newline="") as handle:
        lines = handle.readlines()

    for operation in operations:
        op_type = operation["type"]
        row_id = operation["id"]
        matches = [i for i, line in enumerate(lines) if first_field(line) == row_id]
        if len(matches) != 1:
            raise RuntimeError(f"{rel}: id {row_id!r} matched {len(matches)} rows")

        if op_type == "clone":
            new_id = operation["new_id"]
            if any(first_field(line) == new_id for line in lines):
                raise RuntimeError(f"{rel}: new id already exists: {new_id}")
            source = lines[matches[0]]
            if "\n" in source.rstrip("\r\n") or "\r" in source.rstrip("\r\n"):
                raise RuntimeError(f"{rel}: multiline source rows are not supported")
            fields = source.rstrip("\r\n").split("\t")
            fields[0] = new_id
            for index_text, value in operation.get("set", {}).items():
                index = int(index_text)
                if index >= len(fields):
                    raise RuntimeError(
                        f"{rel}: id {row_id!r} has {len(fields)} fields, cannot set {index}"
                    )
                fields[index] = str(value)
            after_id = operation.get("after_id", row_id)
            anchors = [i for i, line in enumerate(lines) if first_field(line) == after_id]
            if len(anchors) != 1:
                raise RuntimeError(f"{rel}: anchor {after_id!r} matched {len(anchors)} rows")
            new_line = "\t".join(fields) + line_ending(lines[anchors[0]])
            lines.insert(anchors[0] + 1, new_line)
            print(f"[clone] {rel}: {row_id} -> {new_id} after {after_id}")
        elif op_type == "set":
            index = int(operation["field"])
            fields = lines[matches[0]].rstrip("\r\n").split("\t")
            if index >= len(fields):
                raise RuntimeError(f"{rel}: id {row_id!r} has no field {index}")
            old = str(operation["old"])
            if fields[index] != old:
                raise RuntimeError(
                    f"{rel}: id {row_id!r} field {index} expected {old!r}, got {fields[index]!r}"
                )
            fields[index] = str(operation["new"])
            lines[matches[0]] = "\t".join(fields) + line_ending(lines[matches[0]])
            print(f"[set] {rel}: {row_id} field {index}")
        else:
            raise RuntimeError(f"unsupported operation type: {op_type}")

    if not dry_run:
        with path.open("w", encoding="utf-8", newline="") as handle:
            handle.writelines(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    grouped: dict[str, list[dict]] = defaultdict(list)
    for operation in manifest["operations"]:
        grouped[operation["file"]].append(operation)
    for rel, operations in grouped.items():
        apply_file(Path(args.repo), rel, operations, args.dry_run)
    print("[dry-run] no files written" if args.dry_run else "[OK] manifest applied")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        raise SystemExit(1)
