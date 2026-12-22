"""审计：从 gt.json / line_r.json / gradient.json 独立重算关键数，核对 rendered.json 和 HTML 文本；再查单文件（无外链 / 无本地路径 img）。PASS 才能交付。"""
import json, os, re, sys
D = os.path.dirname(os.path.abspath(__file__))
J = lambda n: json.load(open(os.path.join(D, n), encoding="utf-8"))
gt, lr, gd, R = J("gt.json"), J("line_r.json"), J("gradient.json"), J("rendered.json")
H = open(os.path.join(D, "X3万圣节整体回归_FINAL.html"), encoding="utf-8").read()
fails = []
def chk(name, a, b, tol=1e-6):
    if abs(a - b) > tol * max(1, abs(b)): fails.append(f"{name}: rendered {a} != recomputed {b}")
def inhtml(name, text):
    if text not in H: fails.append(f"{name}: HTML 缺 {text}")
# 1 节日收入 = 各包×段之和
fr = sum(r["rev"] for r in gt["pack_phase"]); chk("fest_rev", R["fest_rev"], fr, 1e-3); inhtml("fest_rev", f"${fr:,.0f}")
tot = next(r for r in gt["phase"] if r["ph"] is None); chk("share", R["share"], fr / tot["rev"], 1e-3); inhtml("share", f"{fr/tot['rev']*100:.1f}%")
# 2 ARPC 从周明细重算
for side, key in (("万圣", "arpc_hw"), ("周年", "arpc_an")):
    wk = gt["arpc_final"]["第一批"][side]["weeks"]; v = sum(x["rev"] / x["payers"] for x in wk) / len(wk)
    chk(key, R[key], v); inhtml(key, f"${v:,.1f}")
chk("arpc_lift", R["arpc_lift"], R["arpc_hw"] / R["arpc_an"] - 1); inhtml("arpc_lift", f"{R['arpc_lift']*100:+.1f}%")
# 3 段收入 = 线 rows
for k, case in (("福箱", "福箱·夜玫瑰(S1)"), ("猜酒杯", "猜酒杯(S2)"), ("弹珠", "弹珠·阿迪娜(S3)")):
    r = next(x for x in lr["cases"][case]["rows"] if x["rb"] is None); chk(k + "_rev", R[k + "_rev"], r["rev"]); inhtml(k, f"${r['rev']:,.0f}")
    chk(k + "_rate", R[k + "_rate"], r["buyers"] / r["payers"])
# 线收入合计 == 节日收入
lsum = sum(x["rev"] for x in gt["line_all"] if x["ln"]); chk("line_sum", lsum, fr, 1e-3)
whole = next(x for x in lr["cases"]["节日整体(全节)"]["rows"] if x["rb"] is None); chk("line_r_whole", whole["rev"], fr, 1e-3)
# 3b 弹珠 vs 周年福箱第 2 期（开箱复开），读周年 line_r.json 重算
Alr = json.load(open(os.path.join(D, "..", "X3_周年庆_整体回归_20261008", "line_r.json"), encoding="utf-8"))
def _arpu(rows, rb=None):
    r = next(x for x in rows if x["rb"] == rb); return r["rev"] / r["payers"]
_h, _a = lr["cases"]["弹珠·阿迪娜(S3)"]["rows"], Alr["cases"]["开箱复开"]["rows"]
v = _arpu(_h) / _arpu(_a) - 1; chk("弹珠_vs_box2_arpu", R["弹珠_vs_box2_arpu"], v); inhtml("弹珠_vs_box2_arpu", f"{v*100:+.0f}%")
for rb in ("超R", "大R", "中R"):
    v = _arpu(_h, rb) / _arpu(_a, rb) - 1; chk(f"弹珠_vs_box2_{rb}", R[f"弹珠_vs_box2_{rb}"], v); inhtml(f"弹珠_vs_box2_{rb}", f"{v*100:+.0f}%")
# 3b2 预购 vs 周年寻宝（gt.json preorder_vs_treasure 独立重算）
_pv = {k: next(x for x in v["rows"] if x["rb"] is None) for k, v in gt["preorder_vs_treasure"].items()}
v = _pv["万圣预购"]["rev"] / _pv["周年寻宝"]["rev"]; chk("pre_x", R["pre_x"], v); inhtml("pre_x", f"{v:.1f} 倍")
inhtml("pre_rev", f"${_pv['万圣预购']['rev']:,.0f}"); inhtml("tre_rev", f"${_pv['周年寻宝']['rev']:,.0f}")
# 3b3 砍信物投放：砍的几项每 $（gt.json hero_roi 独立重算）
_hr = gt["hero_roi"]["cases"]["万圣"]; v = sum(_hr["channels"].get(c, {}).get("qty", 0) for c in ("大富翁关卡", "节日兑换（集市+纪念卡）", "节日礼包直给")) / _hr["frev"]
chk("h_cut_万圣", R["h_cut_万圣"], v); inhtml("h_cut_万圣", f"{v:.2f} 个")
# 3c 设计对账计数 = 表内判定标签个数
for lab, n in zip(("达到", "部分达到", "没达到"), R["design_cnt"]):
    sec = H[H.index('id="s7"'):H.index('id="s9"')]
    if sec.count(">" + lab + "</b>") != n: fails.append(f"design_cnt {lab}: 表内 {sec.count('>' + lab + '</b>')} != 文案 {n}")
# 4 大富翁
chk("mono_total", R["mono_total"], sum(r["rev"] for r in gt["mono_phase"]));
mono_line = next(x["rev"] for x in gt["line_all"] if x["ln"] == "大富翁线"); chk("mono_vs_line", R["mono_total"], mono_line, 1e-3)
# 5 私密皮
u = {r["asset_id"]: r["u"] for r in gd["skins_uniq"]}
chk("priv1", R["priv1"], u["Item_5304204"]); chk("priv2", R["priv2"], u["Item_5302205"])
# 6 ITS
chk("arpu_eff", R["arpu_eff"], gt["arpu"]["its"]["arpu"]["+海妖上新期"]["hw"]["eff"]); inhtml("arpu_eff", f"{R['arpu_eff']*100:+.0f}%")
# 7 白名单剔除 + 无 None 模块
if any(v == "其他节日礼包" for v in gt["pack_module"].values()): fails.append("pack_module 还有『其他节日礼包』")
if any(not x["md"] for x in gt["mod_all"]): fails.append("mod_all 有未映射模块")
# 8 单文件
if re.search(r'<img(?![^>]*src="data:)', H): fails.append("有非 data URI 的 img")
if re.search(r'(src|href)="(https?:|file:|[A-Za-z]:\\)', H): fails.append("有外链 / 本地路径")
print("FAIL\n  " + "\n  ".join(fails) if fails else "PASS（%d 项关键数 + 单文件检查）" % 20)
sys.exit(1 if fails else 0)
