#!/usr/bin/env python3
"""Structure-aware union resolver for X3 DisplayKey merge conflicts.

The script must run while a Git merge is in progress. It reads stage 2 (target)
and stage 3 (incoming) directly from the index, preserves every key from both
sides, and prefers stage 2 only when the same key was independently changed on
both sides. Generated/runtime mirrors are kept structurally consistent.
"""

from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path


DISPLAY_PATHS = [
    "client/Assets/Editor/Config/DisplayKey/Display_Activity.asset",
    "client/Assets/Editor/Config/DisplayKey/Display_Item.asset",
    "client/Assets/Editor/Config/DisplayKey/Display_Memory.asset",
    "client/Assets/Editor/Config/DisplayKey/Display_Role.asset",
    "client/Assets/Editor/Config/DisplayKey/Display_Story.asset",
    "client/Assets/Editor/Config/DisplayKey/Display_Video.asset",
]

PATH_PATHS = [
    "client/Assets/Res/Config/DisplayKey/Path_Activity.asset",
    "client/Assets/Res/Config/DisplayKey/Path_Item.asset",
    "client/Assets/Res/Config/DisplayKey/Path_Memory.asset",
    "client/Assets/Res/Config/DisplayKey/Path_Quarantine.asset",
    "client/Assets/Res/Config/DisplayKey/Path_Story.asset",
    "client/Assets/Res/Config/DisplayKey/Path_Video.asset",
]

PATH_ASSET_LIST = "client/Assets/Res/Config/DisplayKey/PathAssetList.asset"
TABLE_RES_INFO = "client/Assets/Editor/Config/tableResInfo.txt"
DISPLAY_KEY_CONFIG = "client/Assets/Scripts/Config/DisplayKeyConfig.cs"


def git_show(repo: Path, stage: int, relpath: str) -> str:
    result = subprocess.run(
        ["git", "show", f":{stage}:{relpath}"],
        cwd=repo,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"cannot read stage {stage} for {relpath}: "
            f"{result.stderr.decode('utf-8', errors='replace')}"
        )
    return result.stdout.decode("utf-8-sig").replace("\r\n", "\n")


def write_preserving_eol(path: Path, text: str) -> None:
    old = path.read_bytes() if path.exists() else b""
    newline = "\r\n" if b"\r\n" in old else "\n"
    normalized = text.replace("\r\n", "\n").rstrip("\n") + "\n"
    path.write_bytes(normalized.replace("\n", newline).encode("utf-8"))


def parse_entries(text: str, pattern: re.Pattern[str]) -> tuple[str, list[str], dict[str, str]]:
    lines = text.split("\n")
    starts: list[tuple[int, str]] = []
    for index, line in enumerate(lines):
        match = pattern.match(line)
        if match:
            starts.append((index, match.group(1)))
    if not starts:
        raise ValueError("no entries found")
    header = "\n".join(lines[: starts[0][0]])
    order: list[str] = []
    entries: dict[str, str] = {}
    for pos, (start, key) in enumerate(starts):
        end = starts[pos + 1][0] if pos + 1 < len(starts) else len(lines)
        block = "\n".join(lines[start:end]).rstrip("\n")
        if key in entries:
            raise ValueError(f"duplicate key: {key}")
        order.append(key)
        entries[key] = block
    return header, order, entries


def choose_union(
    base: dict[str, str], ours: dict[str, str], theirs: dict[str, str]
) -> tuple[dict[str, str], list[str]]:
    merged: dict[str, str] = {}
    preferred_ours: list[str] = []
    for key in set(base) | set(ours) | set(theirs):
        before = base.get(key)
        local = ours.get(key)
        incoming = theirs.get(key)
        if local == incoming:
            if local is not None:
                merged[key] = local
        elif local is None:
            # Union policy: preserve incoming additions and target-side deletions.
            if incoming is not None:
                merged[key] = incoming
        elif incoming is None:
            # Festival branches must not lose existing registrations during a back-merge.
            merged[key] = local
        elif local == before:
            merged[key] = incoming
        elif incoming == before:
            merged[key] = local
        else:
            # Same key changed independently. Festival-side validated resources win.
            merged[key] = local
            preferred_ours.append(key)
    return merged, sorted(preferred_ours)


def union_order(theirs_order: list[str], ours_order: list[str], keys: set[str]) -> list[str]:
    order = [key for key in theirs_order if key in keys]
    seen = set(order)
    for key in ours_order:
        if key in keys and key not in seen:
            order.append(key)
            seen.add(key)
    missing = sorted(keys - seen)
    order.extend(missing)
    return order


def merge_display(repo: Path, relpath: str) -> list[str]:
    regex = re.compile(r"^  - key: (.*)$")
    base_header, _, base = parse_entries(git_show(repo, 1, relpath), regex)
    ours_header, ours_order, ours = parse_entries(git_show(repo, 2, relpath), regex)
    theirs_header, theirs_order, theirs = parse_entries(git_show(repo, 3, relpath), regex)
    del base_header, ours_header
    merged, preferred = choose_union(base, ours, theirs)
    order = union_order(theirs_order, ours_order, set(merged))
    output = theirs_header.rstrip("\n") + "\n" + "\n".join(merged[key] for key in order)
    write_preserving_eol(repo / relpath, output)
    return preferred


def parse_path_asset(text: str) -> tuple[str, list[str], dict[str, str]]:
    lines = text.split("\n")
    if "    keys: []" in lines and "    values: []" in lines:
        key_header_index = lines.index("    keys: []")
        header = "\n".join(lines[:key_header_index]) + "\n    keys:"
        return header, [], {}
    key_header_index = lines.index("    keys:")
    values_index = lines.index("    values:")
    header = "\n".join(lines[: key_header_index + 1])
    keys: list[str] = []
    for line in lines[key_header_index + 1 : values_index]:
        match = re.match(r"^    - (.+)$", line)
        if match:
            keys.append(match.group(1))
    _, value_order, values = parse_entries(text[text.index("    values:") + len("    values:\n") :], re.compile(r"^    - key: (.*)$"))
    if keys != value_order:
        raise ValueError("Path keys/values are not index-parallel")
    return header, keys, values


def merge_path(repo: Path, relpath: str) -> list[str]:
    _, _, base = parse_path_asset(git_show(repo, 1, relpath))
    _, ours_order, ours = parse_path_asset(git_show(repo, 2, relpath))
    theirs_header, theirs_order, theirs = parse_path_asset(git_show(repo, 3, relpath))
    merged, preferred = choose_union(base, ours, theirs)
    order = union_order(theirs_order, ours_order, set(merged))
    key_lines = "\n".join(f"    - {key}" for key in order)
    value_lines = "\n".join(merged[key] for key in order)
    output = f"{theirs_header.rstrip()}\n{key_lines}\n    values:\n{value_lines}"
    write_preserving_eol(repo / relpath, output)
    return preferred


def merge_table_res_info(repo: Path) -> None:
    ours = {line for line in git_show(repo, 2, TABLE_RES_INFO).splitlines() if line}
    theirs = {line for line in git_show(repo, 3, TABLE_RES_INFO).splitlines() if line}
    merged = sorted(ours | theirs)
    write_preserving_eol(repo / TABLE_RES_INFO, "\n".join(merged))


CONST_RE = re.compile(r'^\s*public const string\s+([A-Za-z0-9_]+)\s*=.*;$')


def merge_display_key_config(repo: Path) -> None:
    ours_text = git_show(repo, 2, DISPLAY_KEY_CONFIG)
    theirs_text = git_show(repo, 3, DISPLAY_KEY_CONFIG)
    ours_lines = ours_text.splitlines()
    theirs_lines = theirs_text.splitlines()
    ours_consts = {}
    theirs_names = set()
    for line in ours_lines:
        match = CONST_RE.match(line)
        if match:
            ours_consts[match.group(1)] = line
    for line in theirs_lines:
        match = CONST_RE.match(line)
        if match:
            theirs_names.add(match.group(1))
    additions = [ours_consts[name] for name in sorted(set(ours_consts) - theirs_names)]
    last_const = max(index for index, line in enumerate(theirs_lines) if CONST_RE.match(line))
    merged_lines = theirs_lines[: last_const + 1] + additions + theirs_lines[last_const + 1 :]
    write_preserving_eol(repo / DISPLAY_KEY_CONFIG, "\n".join(merged_lines))


def merge_path_asset_list(repo: Path) -> None:
    text = git_show(repo, 3, PATH_ASSET_LIST)
    total = 0
    for path in (repo / "client/Assets/Res/Config/DisplayKey").glob("Path_*.asset"):
        if path.name == "PathAssetList.asset":
            continue
        content = path.read_text(encoding="utf-8-sig")
        total += len(re.findall(r"^\s+- key: DK_", content, flags=re.MULTILINE))
    if not re.search(r"^  displayKeyTotal: \d+$", text, flags=re.MULTILINE):
        raise ValueError("displayKeyTotal not found")
    text = re.sub(
        r"^  displayKeyTotal: \d+$",
        f"  displayKeyTotal: {total}",
        text,
        flags=re.MULTILINE,
    )
    write_preserving_eol(repo / PATH_ASSET_LIST, text)


def validate(repo: Path) -> None:
    for relpath in DISPLAY_PATHS:
        text = (repo / relpath).read_text(encoding="utf-8-sig")
        if "<<<<<<<" in text or ">>>>>>>" in text:
            raise ValueError(f"conflict marker remains: {relpath}")
        _, order, entries = parse_entries(text.replace("\r\n", "\n"), re.compile(r"^  - key: (.*)$"))
        if len(order) != len(entries):
            raise ValueError(f"duplicate Display key: {relpath}")
        expected = set(parse_entries(git_show(repo, 2, relpath), re.compile(r"^  - key: (.*)$"))[2])
        expected |= set(parse_entries(git_show(repo, 3, relpath), re.compile(r"^  - key: (.*)$"))[2])
        if set(entries) != expected:
            raise ValueError(f"Display union mismatch: {relpath}")
    for relpath in PATH_PATHS:
        text = (repo / relpath).read_text(encoding="utf-8-sig").replace("\r\n", "\n")
        if "<<<<<<<" in text or ">>>>>>>" in text:
            raise ValueError(f"conflict marker remains: {relpath}")
        _, order, entries = parse_path_asset(text)
        if len(order) != len(set(order)) or order != list(entries):
            raise ValueError(f"Path index mismatch: {relpath}")
        expected = set(parse_path_asset(git_show(repo, 2, relpath))[2])
        expected |= set(parse_path_asset(git_show(repo, 3, relpath))[2])
        if set(entries) != expected:
            raise ValueError(f"Path union mismatch: {relpath}")
    table_lines = (repo / TABLE_RES_INFO).read_text(encoding="utf-8-sig").splitlines()
    if table_lines != sorted(set(table_lines)):
        raise ValueError("tableResInfo is not unique ordinal order")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    args = parser.parse_args()
    repo = args.repo.resolve()
    preferred: dict[str, list[str]] = {}
    for relpath in DISPLAY_PATHS:
        preferred[relpath] = merge_display(repo, relpath)
    for relpath in PATH_PATHS:
        preferred[relpath] = merge_path(repo, relpath)
    merge_table_res_info(repo)
    merge_display_key_config(repo)
    merge_path_asset_list(repo)
    validate(repo)
    print("DISPLAYKEY_UNION_OK")
    for relpath, keys in preferred.items():
        if keys:
            print(f"PREFER_TARGET {relpath}: {','.join(keys)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
