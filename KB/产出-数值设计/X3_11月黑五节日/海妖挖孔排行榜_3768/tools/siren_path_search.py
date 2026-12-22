"""Bounded beam search over siren_path_replay.py.

NOT a global optimum; NOT a statistical confidence interval.
No config writes. --output explicitly enables a JSON artifact.
Uses the reference replay's conditional activity/whitelist assumptions.
"""
import argparse
import collections
import hashlib
import json
import time
from pathlib import Path


def load_module(path):
    scope = {"__name__": "siren_replay_reference", "__file__": str(path)}
    exec(compile(Path(path).read_text(encoding="utf-8"), str(path), "exec"), scope)
    return scope


def clone(s):
    t = object.__new__(type(s))
    t.__dict__ = s.__dict__.copy()
    for k in [
        "sources", "purchases", "bank_day", "recharge_claimed", "exchanged",
        "chain_counts", "logs", "days", "warnings"
    ]:
        setattr(t, k, getattr(s, k).copy())
    return t


def signature(s):
    i = s.i
    lifetime = tuple(
        (p, s.purchases[p])
        for p in list(i.achievement)
        + [str(x) for x in range(13701, 13706)] + ["208562"]
        if s.purchases[p]
    )
    return (
        s.spent, s.points, round(s.score, 7), round(s.pig, 7),
        round(s.energy, 7), s.idx, round(s.debt, 7), s.level,
        s.super, s.bp_claimed, s.daily_claimed, s.chain_index,
        tuple(sorted(s.chain_counts.items())), lifetime,
        tuple(sorted(s.bank_day.items())),
        tuple(sorted(s.exchanged.items()))
    )


def prune(states, width, bucket):
    unique = {}
    for s in states:
        key = signature(s)
        if key not in unique:
            unique[key] = s
    groups = collections.defaultdict(list)
    for s in unique.values():
        groups[s.spent // bucket].append(s)
    out = []
    for ss in groups.values():
        ss.sort(
            key=lambda s: (
                s.score,
                sum(s.i.shovels(r["SuperReward"])
                    for r in s.i.bp[s.bp_claimed:]) if s.super else 0,
                s.pig, -s.spent
            ),
            reverse=True
        )
        out.extend(ss[:width])
    return out


def candidates(s, values):
    i = s.i
    ps = (
        list(i.achievement) + list(i.bank_gates)
        + [str(x) for x in range(13701, 13706)]
    )
    if not s.super and not s.purchases["208562"] and s.bp_claimed == 0:
        ps += ["208562"]
    if s.chain_index < len(i.chain):
        ps += [i.chain[s.chain_index]]
    out = []
    for pid in ps:
        cents, points, shovels = values[pid]
        if cents <= 0 or s.spent + cents > s.budget * 100:
            continue
        if pid in i.achievement:
            if s.level < i.achievement[pid] or s.purchases[pid]:
                continue
        elif pid in i.bank_gates:
            if (
                s.pig + 1e-8 < i.bank_gates[pid]
                or s.bank_day.get(pid) == s.day
            ):
                continue
        elif pid not in i.chain:
            limit = int(i.pack[pid]["BuyCount"] or 0)
            if limit and s.purchases[pid] >= limit:
                continue
        out.append(pid)
    return out


def finish_day(s):
    t = clone(s)
    if t.day == 7 and t.puzzle:
        t.grant(40, "puzzle")
        t.advance()
    t.claim_hangup()
    t.check_balance()
    t.days.append({
        "day": t.day,
        "spent_usd": t.spent / 100,
        "score_proxy": t.score,
        "completed_main": t.level,
        "sources": dict(t.sources),
        "bp_claimed_levels": t.bp_claimed,
        "remaining_energy": t.energy
    })
    return t


def verify_route(ns, inp, budget, endpoint, logs):
    """Fresh original replay, independent of the search day-loop."""
    root = ns["Replay"](inp, budget, True, endpoint, True, "current")
    root.advance()
    for day in range(1, 8):
        root.day = day
        root.daily_claimed = False
        root.chain_index = 0
        root.chain_counts.clear()
        root.claim_chain_free()
        for row in logs:
            if row["day"] == day:
                root.buy(row["pack"])
        if day == 7:
            root.grant(40, "puzzle")
            root.advance()
        root.claim_hangup()
        root.check_balance()
    return root


def search(ns, inp, budget, endpoint, width, bucket, maxdepth):
    start = ns["Replay"](inp, budget, True, endpoint, True, "current")
    start.advance()
    population = [start]
    stats = []
    t0 = time.monotonic()
    allp = (
        set(inp.achievement) | set(inp.bank_gates) | set(inp.chain)
        | {"208562"} | {str(x) for x in range(13701, 13706)}
    )
    values = {p: inp.pack_values(p) for p in allp}

    for day in range(1, 8):
        frontier = []
        for s in population:
            t = clone(s)
            t.day = day
            t.daily_claimed = False
            t.chain_index = 0
            t.chain_counts.clear()
            # Exactly one initial free-tier claim per day, including D1.
            t.claim_chain_free()
            frontier.append(t)

        stops = []
        expanded = 0
        for depth in range(maxdepth):
            stops.extend(frontier)
            children = []
            for s in frontier:
                for pid in candidates(s, values):
                    t = clone(s)
                    t.buy(pid)
                    t.check_balance()
                    children.append(t)
                    expanded += 1
            if not children:
                break
            frontier = prune(children, width, bucket)
            if len(stops) > 12000:
                stops = prune(stops, width * 2, bucket)
        else:
            stops.extend(frontier)

        completed = [
            finish_day(s) for s in prune(stops, width * 2, bucket)
        ]
        population = prune(completed, width, bucket)
        best = max(population, key=lambda s: (s.score, -s.spent))
        stats.append({
            "day": day,
            "expanded": expanded,
            "retained": len(population),
            "best_score": best.score,
            "best_spent": best.spent / 100
        })
        print(json.dumps({
            "progress": budget, "endpoint": endpoint, **stats[-1]
        }, ensure_ascii=False), flush=True)

    best = max(population, key=lambda s: (s.score, -s.spent))
    reference_budget = 200 if budget <= 200 else 400
    # Historical fixed-route outputs, not approved design thresholds.
    target = {
        200: {"early": 2403, "late": 2382},
        400: {"early": 3968, "late": 3945}
    }[reference_budget][endpoint]
    eligible = [s for s in population if s.score + 1e-7 >= target]
    cheap = min(eligible, key=lambda s: (s.spent, -s.score)) if eligible else None

    verified = verify_route(ns, inp, budget, endpoint, best.logs)
    assert verified.spent == best.spent
    assert abs(verified.score - best.score) < 1e-6
    if cheap is not None:
        v = verify_route(ns, inp, budget, endpoint, cheap.logs)
        assert v.spent == cheap.spent
        assert abs(v.score - cheap.score) < 1e-6

    cheapest = None if cheap is None else {
        "target": target,
        "spent_usd": cheap.spent / 100,
        "score_proxy": cheap.score,
        "sources": dict(cheap.sources),
        "purchase_checks": cheap.logs,
        "daily_ledger": cheap.days,
        "warnings": cheap.warnings
    }
    return {
        "budget": budget,
        "endpoint": endpoint,
        "width_per_cost_bucket": width,
        "cost_bucket_cents": bucket,
        "max_purchase_depth_per_day": maxdepth,
        "not_optimal": True,
        "not_statistical_ci": True,
        "independent_replay_passed": True,
        "super_purchased": best.super,
        "elapsed": time.monotonic() - t0,
        "spent_usd": best.spent / 100,
        "score_proxy": best.score,
        "completed_main": best.level,
        "cheapest_known_for_reference": cheapest,
        "points": best.points,
        "sources": dict(best.sources),
        "purchase_checks": best.logs,
        "daily_ledger": best.days,
        "warnings": best.warnings,
        "stats": stats
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--replay", required=True)
    ap.add_argument("--width", type=int, default=2)
    ap.add_argument("--bucket", type=int, default=1000)
    ap.add_argument("--depth", type=int, default=40)
    ap.add_argument("--output", help="Optional JSON file; absent = stdout only")
    ap.add_argument("--budgets", type=int, nargs="+", default=[200, 400])
    ap.add_argument("--endpoints", nargs="+", default=["early", "late"])
    a = ap.parse_args()
    ns = load_module(a.replay)
    i = ns["Inputs"](a.repo)
    head = ns["git"](i.repo, "rev-parse", "HEAD")
    results = [
        search(ns, i, b, e, a.width, a.bucket, a.depth)
        for b in a.budgets for e in a.endpoints
    ]
    changed = [
        n for n, h in i.hashes.items()
        if hashlib.sha256((i.tsv / n).read_bytes()).hexdigest() != h
    ]
    assert not changed, "source changed:" + str(changed)
    assert ns["git"](i.repo, "rev-parse", "HEAD") == head, "HEAD changed"
    report = {
        "source_sha256": i.hashes,
        "head": head,
        "reference_code_sha256":
            hashlib.sha256(Path(a.replay).read_bytes()).hexdigest(),
        "results": results
    }
    if a.output:
        dest = Path(a.output).resolve()
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8"
        )
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
