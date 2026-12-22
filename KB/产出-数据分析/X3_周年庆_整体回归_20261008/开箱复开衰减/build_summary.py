r"""开箱复开衰减 · 汇总派生数（只读 JSON，不查数仓）→ summary.json。README 里所有数字从这里或各 *.json 取。"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
L = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
h = L("head_compare.json")["summary"]; hb = L("history_box.json"); pr = L("pairs.json"); op = L("opens.json")
s = {}
for g in ("回购", "没回购"):
    x = h[g]
    s[g] = dict(n=x["n"], r0903=x["rlevel_0903"],
        per_user_day={k: x[f"all_{k}_per_user_day"] for k in ("pre14", "p1", "gap", "p2", "p4")},
        vs_pre14={k: round(x[f"all_{k}_per_user_day"] / x["all_pre14_per_user_day"], 2) for k in ("p1", "gap", "p2", "p4")},
        p2_box=x["box_p2"], p2_other_fest=x["p2_nonbox_fest"], p2_nonfest=x["p2_nonfest"], gap_fest=x["fest_gap"], gap_all=x["all_gap"],
        box_p1=x["box_p1"], opens_p1=x["open_p1"], opens_p2=x["open_p2"], opened_any_p2=x["opened_any_p2"])
s["周年_96服_每服每天"] = {"池1": round(hb["周年池1_96服含BP"]["rev"] / 96 / 10, 1), "池2": round(hb["周年池2_96服含BP"]["rev"] / 96 / 7, 1)}
s["周年_96服_每服每天"]["变化"] = round(s["周年_96服_每服每天"]["池2"] / s["周年_96服_每服每天"]["池1"] - 1, 3)
s["情人节→春节_每服每天"] = {"情人节": hb["情人节"]["rev_per_server_day"], "春节": hb["春节"]["rev_per_server_day"],
                         "变化": round(hb["春节"]["rev_per_server_day"] / hb["情人节"]["rev_per_server_day"] - 1, 3)}
s["Top20_next_over_prev"] = {r["pair"]: dict(ratio=r["next_over_prev"], back_rate=r["back_rate"]) for r in pr if r.get("seg") == "Top20"}
s["opens"] = {k: op[k] for k in ("池1", "池2")}
json.dump(s, open(os.path.join(HERE, "summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(s, ensure_ascii=False, indent=1))
