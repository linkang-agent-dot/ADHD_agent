"""Write only the Markdown sibling of an existing core dynamic-audit JSON.

This is a report writer, not a scanner: no imports of scanning/building code,
no source downloads, no source-file revalidation, no JSON/index/gallery writes.
Counts use the actual records; stale stats are explicitly identified.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

DEFAULT_AUDIT = Path(r"C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\核心三类_has_dynamic_缓存扫描_20261119.json")
KINDS = {"city": "A 主城皮肤", "march_skin": "B 行军皮肤", "march_fx": "C 行军特效"}
MISSING = "未取到"


def verdict(value):
    if value is True or value == "是":
        return "是"
    if value is False or value == "否":
        return "否"
    return "未确定"


def cell(value):
    return str(value if value is not None else MISSING).replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def link(path, label, base):
    if not path:
        return MISSING
    path = Path(path)
    try:
        href = Path(os.path.relpath(path, base)).as_posix()
    except ValueError:  # Source references can be on another Windows volume.
        href = path.as_posix()
    href = href.replace(" ", "%20").replace("(", "%28").replace(")", "%29")
    return f"[{cell(label)}]({href})"


def evidence_sources(entry):
    """Read existing explicit source metadata; do not resolve or invent paths."""
    sources = []
    if isinstance(entry, dict):
        source = entry.get("source")
        if isinstance(source, dict) and source.get("path"):
            sources.append((source["path"], source.get("sha256", MISSING)))
        display = entry.get("display")
        if isinstance(display, dict):
            sources.extend(evidence_sources(display))
    return list(dict.fromkeys(sources))


def negative_scopes(records):
    grouped = defaultdict(set)
    exclusions = set()
    for row in records:
        if verdict(row.get("has_dynamic")) != "否":
            continue
        audit = row.get("dynamic_audit") or {}
        entries = list(row.get("negative_evidence") or []) + list(audit.get("negative_evidence") or [])
        for review in row.get("city_source_packet_reviews") or []:
            if verdict(review.get("has_dynamic")) == "否":
                entries.extend(review.get("negative_evidence") or [])
        groups_for_key = set()
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            scope = entry.get("scope") or audit.get("scope") or row.get("dynamic_scope") or MISSING
            sources = evidence_sources(entry) or [(MISSING, MISSING)]
            exclusions.update(str(x) for x in entry.get("scope_exclusions") or [])
            for path, sha in sources:
                groups_for_key.add((row["game"], scope, path, sha))
        if not groups_for_key:
            groups_for_key.add((row["game"], audit.get("scope") or MISSING, MISSING, MISSING))
        for group in groups_for_key:
            grouped[group].add(row["key"])
    return grouped, sorted(exclusions)


def render(data, input_path, input_sha):
    records = data.get("records")
    if not isinstance(records, list):
        raise ValueError("Existing JSON has no records list; no Markdown written")
    base = input_path.parent
    core = [r for r in records if r.get("category") in KINDS]
    totals = Counter(verdict(r.get("has_dynamic")) for r in core)
    by_group = defaultdict(list)
    for row in core:
        by_group[(row["game"], row["category"])].append(row)
    stats = data.get("stats") or []
    known_stats = {(s["game"], s["category"]): s for s in stats if s.get("category") in KINDS}
    games = list(dict.fromkeys([s["game"] for s in stats if s.get("category") in KINDS] + [r["game"] for r in core]))
    lines = [
        "# 核心三类动态判定摘要", "",
        f"当前三类共{len(core)}条：动态{totals['是']}、静态{totals['否']}、未确定{totals['未确定']}。数量来自现存JSON的records，不沿用旧扫描文字。", "",
        f"来源：{link(input_path, '逐条审计JSON', base)}；SHA256 `{input_sha}`。",
        f"摘要生成时间：{datetime.now().astimezone().isoformat()}。本工具只汇总现成判定，不重新扫描原件，不修改JSON、索引或网页。", "",
        "## 游戏 × ABC", "",
        "|游戏|类别|条目数|动态（是）|静态（否）|未确定|",
        "|---|---|---:|---:|---:|---:|",
    ]
    discrepancies = []
    for game in games:
        for kind, label in KINDS.items():
            key = (game, kind)
            if key not in by_group and key not in known_stats:
                continue
            rows = by_group[key]
            count = Counter(verdict(r.get("has_dynamic")) for r in rows)
            actual = {"total": len(rows), "has_dynamic_yes": count["是"], "has_dynamic_no": count["否"], "unresolved": count["未确定"]}
            lines.append(f"|{cell(game)}|{label}|{len(rows)}|{count['是']}|{count['否']}|{count['未确定']}|")
            existing = known_stats.get(key)
            if existing is None:
                discrepancies.append(f"{game} / {label}：stats未取到，使用records计算。")
            else:
                different = [f"{field}：stats={existing.get(field, MISSING)}，records={number}" for field, number in actual.items() if existing.get(field) != number]
                if different:
                    discrepancies.append(f"{game} / {label}：" + "；".join(different))
    lines += ["", "stats与records一致。" if not discrepancies else "stats存在下列差异；上表以records为准，未回写JSON："]
    if discrepancies:
        lines += [""] + ["- " + cell(x) for x in discrepancies]
    outside = len(records) - len(core)
    if outside:
        lines += ["", f"另有{outside}条category不在ABC映射中，未混入上述统计。"]
    lines += [
        "", "## 判据与负证据范围", "",
        "动态正证据仅在原记录的source_scope内成立，不自动代表完整周期GIF已交付或当前线上表现已验证。静态必须有负证据；未确定不等于静态。条目数也不等同于去重后的物理外观数。", "",
        "positive_evidence与negative_evidence分栏保留；后续合并的原范围及冲突见dynamic_audit.scope、city_source_packet_reviews与city_source_packet_conflicts。已有异范围证据不因后来记录而静默覆盖。", "",
    ]
    groups, exclusions = negative_scopes(core)
    if groups:
        lines += ["|游戏|静态条目数|source_scope（原证据范围）|原来源|SHA256|", "|---|---:|---|---|---|"]
        for (game, scope, path, sha), keys in sorted(groups.items()):
            source_link = link(path, Path(path).name, base) if path != MISSING else MISSING
            lines.append(f"|{cell(game)}|{len(keys)}|{cell(scope)}|{source_link}|`{cell(sha)}`|")
        if exclusions:
            lines += ["", "负证据原文排除范围：", ""] + ["- " + cell(x) for x in exclusions]
    else:
        lines += ["当前records没有静态判定；负证据来源范围未取到。"]
    conflict_count = sum(len(r.get("city_source_packet_conflicts") or []) for r in core)
    lines += ["", f"现存scope冲突记录：{conflict_count}条（直接汇总原JSON，不在摘要中裁决）。", "", "## 来源registry与合并入口", ""]
    registries = [(name, value) for name, value in data.items() if name.endswith("source_registry") and isinstance(value, dict)]
    if registries:
        for name, value in registries:
            lines.append(f"- {link(input_path, name, base)}：{len(value)}个来源引用，完整文件/成员路径及SHA在该JSON字段；本工具不重取源、不重验外部文件。")
    else:
        lines.append("- source_registry：未取到。")
    original_sources = data.get("sources")
    if isinstance(original_sources, list):
        lines.append(f"- {link(input_path, '原扫描sources', base)}：{len(original_sources)}条；与后续registry并存。")
    if data.get("source_index"):
        lines.append(f"- {link(data['source_index'], '原索引入口', base)}；审计记载索引SHA `{data.get('source_index_sha256', MISSING)}`。")
    imported = data.get("city_source_packet_import") or {}
    first = imported.get("first_contract") or {}
    if first.get("path"):
        lines.append(f"- {link(first['path'], '首批候选合同', base)}；SHA `{first.get('sha256', MISSING)}`。")
    ledgers = imported.get("latest_ledgers") or []
    for ledger in ledgers:
        count = ledger.get("counts") or {}
        lines.append(f"- {link(ledger.get('path'), '第' + str(ledger.get('round', MISSING)) + '轮合并来源', base)}：该轮动态{count.get('是', MISSING)}、静态{count.get('否', MISSING)}、未确定{count.get('未确定', MISSING)}；SHA `{ledger.get('sha256', MISSING)}`。")
    if not first and not ledgers:
        lines.append("- 主城多轮合并入口：未取到；保持原JSON现状。")
    lines += ["", "各轮数量是历史来源快照，不重复累加。后续原run/GPU或其他正证据以本摘要顶部及游戏×ABC表中的当前records统计为准。", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", type=Path, default=DEFAULT_AUDIT, help="existing audit JSON; writes only its .md sibling")
    args = parser.parse_args()
    if args.audit.suffix.lower() != ".json":
        raise ValueError("--audit must be an existing JSON file")
    raw = args.audit.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    data = json.loads(raw.decode("utf-8-sig"))
    markdown = render(data, args.audit, sha)
    # Avoid publishing a report for an audit replaced by another worker meanwhile.
    # This rereads only this same small JSON; no external source validation.
    if args.audit.read_bytes() != raw:
        raise RuntimeError("audit JSON changed during summary generation; no Markdown written")
    out = args.audit.with_suffix(".md")
    out.write_text(markdown, encoding="utf-8")
    print(json.dumps({"markdown": str(out), "source_json": str(args.audit), "source_sha256": sha, "records": len(data["records"]), "json_modified": False}, ensure_ascii=False))


if __name__ == "__main__":
    main()
