"""审计：从 gt.json 独立重算关键数，对 rendered.json 和 HTML 文本。"""
import json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
gt = json.load(open("gt.json", encoding="utf-8")); rd = json.load(open("rendered.json", encoding="utf-8")); h = io.open("X3万圣_分R投放偏好_FINAL.html", encoding="utf-8").read()
ok = True
def chk(name, a, b):
    global ok; good = abs(a - b) < 0.06; ok &= good; print("PASS" if good else "FAIL", name, a, b)
# 中R 大富翁集市皮肤币占比：皮肤兑换位 = 135302/135402/135502/135602 之类，按名字从 prefs 取
pf = json.load(open("prefs.json", encoding="utf-8"))
skin = {r["slot"] for sh in ("101353", "101354", "101355", "101356") for r in pf["rows"][sh] if any(k in r["name"] for k in ("阿米娜", "哈妮", "露娜", "战斧女王"))}
for R in ("中R", "大R"):
    num = sum(r["amt"] for r in gt["ex"] if r["rb"] == R and r["slot"] in skin); den = sum(r["amt"] for r in gt["ex"] if r["rb"] == R and r["shop"] in ("101353", "101354", "101355", "101356"))
    v = round(100 * num / den, 1); chk(R + " 集市皮肤币占比", v, rd["share"]["0"][R]["英雄皮肤"]); assert ("%s%%" % v) in h
b = {(r["rb"], r["lb"]): r for r in gt["q2_ltv_bucket"]}
for k in ("b200-500", "e2k+"):
    v = round(100 * b[("中R", k)]["cos"] / b[("中R", k)]["payers"], 1); chk("中R 外显直购率 " + k, v, rd["q2_rate"][k]); assert ("%s%%" % v) in h
tot = sum(r["payers"] for (rb, _), r in b.items() if rb == "中R"); print("中R 付费人数合计", tot, "(整体回归 1004)"); ok &= tot == 1004
allp = sum(r["payers"] for r in gt["q2_ltv_bucket"]); print("5 档合计付费人数", allp, "(整体回归 2844)"); ok &= allp == 2844
cos = sum(r["cos"] for (rb, _), r in b.items() if rb == "中R"); print("中R 外显买家", cos, "(line_r 73)"); ok &= cos == 73
ok &= "<img" not in h and "http" not in h
print("AUDIT", "PASS" if ok else "FAIL")
