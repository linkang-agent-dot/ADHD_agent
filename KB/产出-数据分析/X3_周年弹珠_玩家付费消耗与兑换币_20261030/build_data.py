"""Reconcile player identities, paid orders, actual item flows and recorded scores."""
import collections
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
load = lambda name: json.loads((ROOT / (name + ".json")).read_text(encoding="utf-8"))["rows"]
PERIODS = {
    "7683877942043344896": {"label": "9月主批", "start": "2026-09-14 08:00:00", "end_exclusive": "2026-09-21 08:00:00", "servers": 96},
    "7687905496085561344": {"label": "10月补开", "start": "2026-10-02 08:00:00", "end_exclusive": "2026-10-09 08:00:00", "servers": 12},
}
DIRECT = {str(n) for n in [13045, 13046, 13047, 13048, 13049, 231602, 231604, 231606, 231608, 231610, 231612, 800025, 800026, 800027, 800028, 800029]}
BP = {"820021", "820022", "820029", "820031", "820032", "820039"}


def main():
    bi = load("activity_players")
    pivot = load("asset_player_pivot")
    orders = load("order_player_totals")
    assert len(pivot) < 50000 and len(bi) < 50000 and len(orders) < 50000
    assets = {(r["activity_id"], r["user_id"]): r for r in pivot}
    assert len(assets) == len(pivot)
    histories = collections.defaultdict(list)
    for r in bi:
        histories[(r["activity_id"], r["user_id"])].append(r)
    payments = collections.defaultdict(collections.Counter)
    for r in orders:
        p = payments[(r["activity_id"], r["user_id"])]
        p["total_usd"] += r["pay_usd"]
        if r["iap_id"] in DIRECT:
            p["direct_usd"] += r["pay_usd"]
        if r["iap_id"] in BP:
            p["bp_usd"] += r["pay_usd"]
        if r["iap_id"] == "19242":
            p["skin_with_marble_usd"] += r["pay_usd"]
    rows, excluded, score_mismatches = [], [], []
    for key, history in histories.items():
        aid, uid = key
        server = max(history, key=lambda r: r["last_event"])["server_id"]
        a = assets[key]
        pay = payments[key]
        scores = [r["rank_score"] for r in history if r["rank_score"] is not None]
        score = max(scores) if scores else None
        computed = (a["normal_used"] + a["super_used"]) * 200
        row = {"period": PERIODS[aid]["label"], "activity_id": aid, "server_id": server, "user_id": uid,
               **{k: round(pay[k], 2) for k in ["total_usd", "direct_usd", "bp_usd", "skin_with_marble_usd"]},
               **{k: a[k] for k in a if k not in ("activity_id", "user_id")},
               "rank_score": score, "computed_score": computed, "score_difference": None if score is None else score - computed,
               "eligible_250000": score is not None and score >= 250000,
               "settled_normal_marble": sum(r["settled_normal_marble"] for r in history),
               "settled_super_marble": sum(r["settled_super_marble"] for r in history),
               "observed_servers": sorted({r["server_id"] for r in history}, key=int)}
        assert row["coin_received"] == row["coin_slot"] + row["coin_ring"] + row["coin_other"]
        assert row["advanced_received"] == row["advanced_machine"] + row["advanced_other"]
        if uid == "2105947":
            excluded.append(row)
            continue
        if row["score_difference"] not in (0, None):
            score_mismatches.append(row)
        rows.append(row)
    rows.sort(key=lambda r: (r["activity_id"], -(r["rank_score"] or 0), int(r["user_id"])))
    summary = {}
    for aid, meta in PERIODS.items():
        members = [r for r in rows if r["activity_id"] == aid]
        qualified = [r for r in members if r["eligible_250000"]]
        ranked = sorted(members, key=lambda r: r["rank_score"] or 0, reverse=True)
        summary[aid] = {**meta, "players": len(members), "cross_server_identity_rows": sum(len(r["observed_servers"]) > 1 for r in members),
                        "qualified_at_250000": len(qualified), "qualified_free_players": sum(r["total_usd"] == 0 for r in qualified),
                        "qualified_no_direct_buy": sum(r["direct_usd"] == 0 for r in qualified),
                        "qualified_pay_min": min((r["total_usd"] for r in qualified), default=None),
                        "qualified_pay_max": max((r["total_usd"] for r in qualified), default=None),
                        "rank_100_score_estimate": ranked[99]["rank_score"],
                        "score_mismatch_players": sum(r["score_difference"] not in (0, None) for r in members),
                        "no_rank_bi_players": sum(r["rank_score"] is None for r in members),
                        **{k: round(sum(r[k] for r in members), 2) for k in ["total_usd", "direct_usd", "bp_usd", "normal_used", "super_used", "coin_received", "coin_slot", "coin_ring", "coin_other", "advanced_received", "advanced_machine", "advanced_other"]}}
    output = {"periods": PERIODS, "direct_packs": sorted(DIRECT, key=int), "bp_packs": sorted(BP, key=int),
              "threshold": 250000, "points_per_marble": 200, "known_test_excluded": excluded,
              "summary": summary, "score_mismatches": score_mismatches, "players": rows}
    (ROOT / "player_analysis.json").write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print("SCORE_MISMATCHES", json.dumps([{k: r[k] for k in ["period", "user_id", "normal_used", "super_used", "rank_score", "computed_score"]} for r in score_mismatches], ensure_ascii=False))
    print("QUALIFIED", json.dumps([{k: r[k] for k in ["period", "server_id", "user_id", "total_usd", "direct_usd", "bp_usd", "normal_used", "super_used", "coin_received", "advanced_received", "rank_score"]} for r in rows if r["eligible_250000"]], ensure_ascii=False))


if __name__ == "__main__":
    main()
