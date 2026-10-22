#!/usr/bin/env python3
"""Merge a Unity SpriteAtlas conflict as an index-parallel GUID/name union.

The incoming (stage 3) document supplies scalar settings and ordering. Existing
festival-only sprites from stage 2 are appended when their GUID still resolves
to a .meta file under the atlas asset directory.
"""

from __future__ import annotations

import pathlib
import re
import subprocess
import sys


KEY_RE = re.compile(r"^    - ([0-9a-f]{32}): (\d+)\r?\n$")
SPRITE_RE = re.compile(r"^  - \{fileID: (\d+), guid: ([0-9a-f]{32}), type: (\d+)\}\r?\n$")


def git_stage(stage: int, path: str) -> str:
    result = subprocess.run(
        ["git", "show", f":{stage}:{path}"],
        check=True,
        stdout=subprocess.PIPE,
    )
    return result.stdout.decode("utf-8")


def section(lines: list[str], header: str, item_prefix: str) -> tuple[int, int, list[str]]:
    start = lines.index(header) + 1
    end = start
    while end < len(lines) and lines[end].startswith(item_prefix):
        end += 1
    return start, end, lines[start:end]


def parse(text: str) -> tuple[list[str], dict[str, tuple[str, str, str]]]:
    lines = text.splitlines(keepends=True)
    _, _, key_lines = section(lines, "    packedSpriteRenderDataKeys:\n", "    - ")
    _, _, sprite_lines = section(lines, "  m_PackedSprites:\n", "  - ")
    _, _, name_lines = section(lines, "  m_PackedSpriteNamesToIndex:\n", "  - ")
    if not (len(key_lines) == len(sprite_lines) == len(name_lines)):
        raise ValueError(
            f"parallel list mismatch: keys={len(key_lines)} sprites={len(sprite_lines)} names={len(name_lines)}"
        )

    order: list[str] = []
    entries: dict[str, tuple[str, str, str]] = {}
    for key_line, sprite_line, name_line in zip(key_lines, sprite_lines, name_lines):
        key_match = KEY_RE.match(key_line)
        sprite_match = SPRITE_RE.match(sprite_line)
        if key_match is None or sprite_match is None:
            raise ValueError("unexpected SpriteAtlas list syntax")
        key_guid = key_match.group(1)
        sprite_guid = sprite_match.group(2)
        if key_guid != sprite_guid:
            raise ValueError(f"parallel GUID mismatch: {key_guid} != {sprite_guid}")
        if key_guid in entries:
            raise ValueError(f"duplicate GUID: {key_guid}")
        order.append(key_guid)
        entries[key_guid] = (key_line, sprite_line, name_line)
    return order, entries


def live_guids(asset_dir: pathlib.Path) -> set[str]:
    result: set[str] = set()
    for meta in asset_dir.glob("*.meta"):
        try:
            for line in meta.read_text(encoding="utf-8").splitlines():
                if line.startswith("guid: "):
                    result.add(line[6:].strip())
                    break
        except UnicodeDecodeError:
            continue
    return result


def replace_section(lines: list[str], header: str, item_prefix: str, replacement: list[str]) -> None:
    start, end, _ = section(lines, header, item_prefix)
    lines[start:end] = replacement


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: merge_unity_spriteatlas_conflict.py <atlas-path>", file=sys.stderr)
        return 2
    raw_path = sys.argv[1].replace("\\", "/")
    ours_text = git_stage(2, raw_path)
    theirs_text = git_stage(3, raw_path)
    ours_order, ours_entries = parse(ours_text)
    theirs_order, theirs_entries = parse(theirs_text)

    atlas_path = pathlib.Path(raw_path)
    existing = live_guids(atlas_path.parent)
    final_order = list(theirs_order)
    appended: list[str] = []
    dropped: list[str] = []
    for guid in ours_order:
        if guid in theirs_entries:
            continue
        if guid in existing:
            final_order.append(guid)
            appended.append(guid)
        else:
            dropped.append(guid)

    final_entries = dict(theirs_entries)
    final_entries.update({guid: ours_entries[guid] for guid in appended})
    lines = theirs_text.splitlines(keepends=True)
    replace_section(
        lines,
        "    packedSpriteRenderDataKeys:\n",
        "    - ",
        [final_entries[guid][0] for guid in final_order],
    )
    replace_section(
        lines,
        "  m_PackedSprites:\n",
        "  - ",
        [final_entries[guid][1] for guid in final_order],
    )
    replace_section(
        lines,
        "  m_PackedSpriteNamesToIndex:\n",
        "  - ",
        [final_entries[guid][2] for guid in final_order],
    )
    atlas_path.write_text("".join(lines), encoding="utf-8", newline="")

    final_parsed_order, _ = parse(atlas_path.read_text(encoding="utf-8"))
    if final_parsed_order != final_order:
        raise ValueError("round-trip order validation failed")
    print(
        f"SPRITEATLAS_UNION_OK incoming={len(theirs_order)} appended_festival={len(appended)} "
        f"dropped_missing={len(dropped)} final={len(final_order)}"
    )
    if dropped:
        print("DROPPED_MISSING " + " ".join(dropped))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
