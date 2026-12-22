"""Bind a character QA run to a plan and candidate. Python 3.10+, stdlib only."""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

AREAS = "fidelity form mesh material rig garment physics delivery".split()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(x):
    return isinstance(x, str) and bool(x.strip())


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def unique(pairs):
    obj = {}
    for k, v in pairs:
        require(k not in obj, f"duplicate key: {k}")
        obj[k] = v
    return obj


def read(path):
    obj = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    require(isinstance(obj, dict), f"expected JSON object: {path}")
    return obj


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def rules(plan):
    groups = plan.get("dimensions")
    require(text(plan.get("scope")), "specify scope")
    require(isinstance(groups, dict) and set(groups) == set(AREAS), "expected all eight dimensions")
    checks, na = {}, {}
    for area in AREAS:
        items = groups[area]
        if isinstance(items, dict) and set(items) == {"na"} and text(items["na"]):
            na[area] = items["na"]
            continue
        require(isinstance(items, list) and items, f"{area}: provide checks or a reason for N/A")
        for c in items:
            require(isinstance(c, dict), f"{area}: invalid check")
            key, op = c.get("id"), c.get("op")
            require(text(key) and key not in checks, f"invalid or repeated id: {key}")
            require(text(c.get("method")) and op in ("min", "max", "review"), f"{key}: invalid method/op")
            fields = {"id", "method", "op", "negative"}
            if op != "review":
                fields.update(("unit", "limit", "baseline", "tolerance"))
                require(text(c.get("unit")) and number(c.get("limit")), f"{key}: missing unit/limit")
                if "baseline" in c or "tolerance" in c:
                    require(number(c.get("baseline")) and number(c.get("tolerance"))
                            and c["tolerance"] >= 0, f"{key}: need baseline and nonnegative tolerance")
            require(not set(c) - fields, f"{key}: unknown rule fields {set(c) - fields}")
            require("negative" not in c or text(c["negative"]), f"{key}: empty defect")
            checks[key] = (area, c)
    require(checks, "all dimensions excluded")
    return checks, na


def prepare(plan, candidate, result):
    checks, _ = rules(read(plan))
    require(candidate.stat().st_size > 0, "empty candidate")
    rows = {}
    for key, (_, c) in checks.items():
        row = {"value": None, "evidence": "", "note": ""}
        if "negative" in c:
            row["bad"] = {"value": None, "evidence": ""}
        rows[key] = row
    doc = {"plan_sha256": sha(plan), "candidate": str(candidate.resolve()),
           "candidate_sha256": sha(candidate), "results": rows}
    with result.open("x", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)


def evaluate(rule, value, regression=True):
    if rule["op"] == "review":
        return {"pass": True, "fail": False}.get(value) if text(value) else None
    if not number(value):
        return None
    direction = 1 if rule["op"] == "max" else -1
    if direction * (value - rule["limit"]) > 0:
        return False
    if regression and "baseline" in rule:
        return direction * (value - rule["baseline"]) <= rule["tolerance"]
    return True


def evidence(row, directory):
    locator = row.get("evidence")
    if not text(locator):
        return False
    file, _, anchor = locator.partition("#")
    path = directory / file
    return text(anchor) and path.is_file() and path.stat().st_size > 0


def inspect(rule, row, directory):
    if not isinstance(row, dict):
        return "REVIEW", ["missing result"]
    require(not set(row) - {"value", "note", "evidence", "bad"}, "unknown result field")
    failed, gaps = [], []
    ok = evaluate(rule, row.get("value"))
    if ok is False:
        failed.append("failed rule or regression")
    if ok is None or not text(row.get("note")) or not evidence(row, directory):
        gaps.append("need valid value, observation and local evidence#locator")
    if "negative" in rule:
        bad = row.get("bad")
        if not isinstance(bad, dict):
            bad = {}
        hit = evaluate(rule, bad.get("value"), regression=False)
        if hit is True:
            failed.append("detector accepted defect")
        if hit is None or not evidence(bad, directory) or bad.get("evidence") == row.get("evidence"):
            gaps.append("need distinct negative-control measurement and evidence")
    else:
        require("bad" not in row, "unplanned negative control")
    return ("FAIL" if failed else "REVIEW" if gaps else "PASS"), failed + gaps


def check(plan, result):
    spec, doc = read(plan), read(result)
    checks, na = rules(spec)
    require(doc.get("plan_sha256") == sha(plan), "plan changed; do not reuse results")
    require(text(doc.get("candidate")), "missing candidate")
    require(doc.get("candidate_sha256") == sha(result.parent / doc["candidate"]), "candidate changed")
    rows = doc.get("results")
    require(isinstance(rows, dict) and not set(rows) - set(checks), "unknown check or missing results")
    counts = dict(PASS=0, FAIL=0, REVIEW=0)
    items = []
    for key, (area, rule) in checks.items():
        row = rows.get(key)
        status, notes = inspect(rule, row, result.parent)
        counts[status] += 1
        items.append(dict(area=area, id=key, status=status, reasons=notes, record=row, rule=rule))
    status = "FAIL" if counts["FAIL"] else "REVIEW" if counts["REVIEW"] else "PASS"
    return dict(status=status, scope=spec["scope"], counts=counts, excluded=na,
                candidate=doc["candidate"], candidate_sha256=doc["candidate_sha256"],
                plan_sha256=doc["plan_sha256"], checks=items)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cmds = cli.add_subparsers(required=True, dest="command")
    draft = cmds.add_parser("prepare", help="create an empty run, never overwrite")
    draft.add_argument("plan", type=Path)
    draft.add_argument("candidate", type=Path)
    draft.add_argument("result", type=Path)
    run = cmds.add_parser("check", help="evaluate recorded measurements and evidence")
    run.add_argument("plan", type=Path)
    run.add_argument("result", type=Path)
    try:
        args = cli.parse_args()
        if args.command == "prepare":
            prepare(args.plan, args.candidate, args.result)
            return 0
        report = check(args.plan, args.result)
        print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
        return {"PASS": 0, "FAIL": 1, "REVIEW": 2}[report["status"]]
    except (ValueError, OSError, OverflowError) as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
