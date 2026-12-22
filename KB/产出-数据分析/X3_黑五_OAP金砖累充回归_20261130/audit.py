"""渲染审计：从 gt_<mode>.json 独立重算关键数，比对 rendered_<mode>.json，并确认每个数以展示格式出现在 HTML 里。
用法：python audit.py [stage|full]   退出码 0 = 全过
"""
import sys, os, json, re, glob
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
MODE = sys.argv[1] if len(sys.argv) > 1 else "stage"
g = json.load(open(os.path.join(HERE, f"gt_{MODE}.json"), encoding="utf-8"))
R = json.load(open(os.path.join(HERE, f"rendered_{MODE}.json"), encoding="utf-8"))
htmlf = [f for f in glob.glob(os.path.join(HERE, "X3_黑五OAP金砖累充回归_*.html")) if ("阶段版" in f) == (MODE == "stage") and "单文件" not in f][0]
H = re.sub(r"<[^>]+>", "", open(htmlf, encoding="utf-8").read())
A, B4, n, d, rb = g["summary"]["A"], g["summary"]["B4"], g["net"], g["did"], g["rebate"]
L = g["L"]
EXP = {
    "A_gold_total": A["gold_total"], "A_gold_daily": A["gold_daily"], "B4_lift_adj": n["B4"]["lift_adj"] * 100,
    "B4_net_total": n["B4"]["net_total"], "A_buyers": A["gold_buyers"], "B4_buyers_lift": (A["gold_buyers"] / B4["gold_buyers"] - 1) * 100,
    "B4_shift": d["B4"]["shift_total"], "B4_after_shift": n["B4"]["net_total"] - d["B4"]["shift_total"],
    "due_usd": rb["due_gold"] / g["GPU"], "due_gold": rb["due_gold"], "B4_gold_total": B4["gold_daily"] * 7,
    "lift_rev": (A["gold_total"] / (B4["gold_daily"] * 7) - 1) * 100, "B4_exp_total": B4["gold_daily"] * n["B4"]["k"] * L,
    "A_rate": A["gold_buyers"] / A["payers"] * 100, "A_share": A["gold_share"] * 100, "B4_share": B4["gold_share"] * 100,
    "claimed_gold": rb["claimed_gold_now"], "A_full_tier": g["funnel"]["A"][-1], "refund_rows": rb["refund_recycle_rows"],
    "claimed_gold_E": rb["claimed_gold_before_E"], "claimed_usd_E": rb["claimed_gold_before_E"] / g["GPU"], "A_gift_total": A["gift_total"],
    "B4_shift_share": d["B4"]["shift_total"] / n["B4"]["net_total"] * 100, "B4_gold_daily": B4["gold_daily"],
}
for b in ("B1", "B2", "B3", "B4"):
    EXP[f"{b}_net_total"] = (A["gold_daily"] - g["summary"][b]["gold_daily"] * A["nonoap_daily"] / g["summary"][b]["nonoap_daily"]) * L
    EXP[f"{b}_shift_total"] = d[b]["shift_total"]
bad = []
for k, v in EXP.items():
    if k not in R: continue
    if abs(R[k] - round(v, 1 if isinstance(R[k], float) and R[k] != int(R[k]) else 0)) > 1.01:
        bad.append(f"{k}: 渲染 {R[k]} ≠ 重算 {v:.2f}")
for k, v in R.items():   # 每个渲染值都要能在 HTML 里找到（$ 千分位 / 百分比 / 整数）
    cands = {f"${abs(v):,.0f}", f"{v:+.1f}%", f"{v:.1f}%", f"{v:,.0f}", f"{v:,.1f}"}
    if not any(c in H for c in cands): bad.append(f"{k}={v} 未在 HTML 文本中出现")
# 结构检查
for must in ("有 vs 没有（基线）→ 提升 %", "净增明细（五列）", "类别", "关键解读", "来源：①", "待人工补充", "未验证", "表注"):
    if must not in H: bad.append(f"缺少段落：{must}")
for ch in ("一、", "二、", "三、", "四、", "五、"):
    seg = H.split(ch, 1)[1][:6000] if ch in H else ""
    if "来源：①" not in seg: bad.append(f"章 {ch} 没有三方来源")
res = dict(html=os.path.basename(htmlf), checked=len(EXP), rendered=len(R), fail=bad)
json.dump(res, open(os.path.join(HERE, f"audit_{MODE}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("FAIL" if bad else "PASS", json.dumps(res, ensure_ascii=False, indent=1))
sys.exit(1 if bad else 0)
