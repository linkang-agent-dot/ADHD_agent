"""渲染审计：rendered.json（gen.py 渲染时用的值）逐项对 gt.json 独立重算；再抽查 HTML 里确实出现这些数。不一致 = 报告改漏了，exit 1。"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
g = json.load(open(os.path.join(D, "gt.json"), encoding="utf-8")); r = json.load(open(os.path.join(D, "rendered.json"), encoding="utf-8"))
h = open(os.path.join(D, "X3黑五整体回归_FINAL.html"), encoding="utf-8").read()
tot = [x for x in g["phase"] if x["ph"] is None][0]; af = g["arpc_final"]["第一批"]
exp = {"fest_rev": tot["frev"], "all_rev": tot["rev"], "payers": tot["payers"], "fbuyers": tot["fbuyers"],
       "arpc_bf": round(af["黑五"]["arpc"], 1), "arpc_hw": round(af["万圣"]["arpc3"], 1), "arpc_an3": round(af["周年"]["arpc3"], 1),
       "lift_arpc_hw": round(af["lift"]["万圣"]["arpc"], 3), "lift_fest_hw": round(af["lift"]["万圣"]["fest"], 3),
       **{f"line_{x['ln']}": x["rev"] for x in g["line_all"] if x["ln"]},
       **{f"mono_{x['ph']}_arpu": round(x["arpu"], 2) for x in g["mono_phase"]},
       **{f"sp_{x['per']}_rev": x["rev"] for x in g["sp3735"]["period"]}}
mp = g["mono_phase"]; exp["mono_avg_payrate"] = round(sum(x["payrate"] for x in mp) / 4, 4); exp["mono_avg_arpu"] = round(sum(x["arpu"] for x in mp) / 4, 2)
bad = [(k, v, r.get(k)) for k, v in exp.items() if r.get(k) != v]
show = {"fest_rev": f"${tot['frev']:,.0f}", "arpc_bf": f"${af['黑五']['arpc']:,.1f}", "sp_海妖期_rev": "$1,240"}
miss = [k for k, s in show.items() if s not in h]
print("checked", len(exp), "mismatch", bad, "missing_in_html", miss)
sys.exit(1 if bad or miss else 0)
