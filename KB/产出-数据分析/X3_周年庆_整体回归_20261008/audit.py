"""审计：从 gt.json 独立重算关键数，检查 HTML 里出现的值一致；并检查单文件自包含（无外链资源、无本机路径 img）。"""
import json, re, os, sys
D = os.path.dirname(os.path.abspath(__file__))
g = json.load(open(os.path.join(D, "gt.json"), encoding="utf-8"))
h = open(os.path.join(D, "X3周年庆整体回归_FINAL.html"), encoding="utf-8").read()
fail = []
def chk(name, s):
    if s not in h: fail.append(f"{name}: 找不到「{s}」")
tot = [r for r in g["phase"] if r["ph"] is None][0]
chk("节日流水", f"${tot['frev']/1000:,.1f}k")
chk("节日占比", f"{tot['frev']/tot['rev']*100:.1f}%")
for r in g["phase"]:
    if r["ph"]: chk(f"{r['ph']} 节日流水", f"${r['frev']/1000:,.1f}k")
for r in g["mod_all"]:
    v = r["rev"]; s = f"${v/1000:,.1f}k" if v >= 10000 else f"${v:,.0f}"
    if r["md"] in ("皮肤礼包", "每日礼包"): chk(r["md"], s)
b = {x["b"]: x for x in g["base_blocks"]}
pre = (b[-2]["rev"] + b[-1]["rev"]) / 2; dur = sum(b[k]["rev"] for k in range(4)) / 4
TS = g["trend"]["fits"]["short"]
chk("节前付费人数周变化", f"{TS['payers']['weekly_change']*100:+.1f}%")
chk("节后流水vs趋势", f"{next(x for x in TS['rev']['segs'] if x['seg'].startswith('10-05'))['diff']*100:+.0f}%")
n = len(g["common_servers"]); a = g["anniv_on_common"][0]; c = g["circus_on_common"][0]
chk("每服每天周年", f"${a['frev']/n/31:.0f}"); chk("每服每天马戏", f"${c['frev']/n/14:.0f}")
mp = {(r["ph"], r["md"]): r for r in g["mod_phase"]}
P = {r["ph"]: r for r in g["phase"]}
MW = {(r["ph"], r["md"]): r for r in g["mod_window"]}
for (ph, md) in [("P4", "挖孔寻宝"), ("P2", "星光巡演BP"), ("P3", "开箱豪礼连锁")]:
    x = mp[(ph, md)]; chk(f"{md}付费率(自身窗口)", f"{x['u']/MW[(ph, md)]['payers']*100:.1f}%")
for ph in ["P1", "P2", "P3", "P4"]:
    x = mp[(ph, "大富翁成就礼包")]; chk(f"成就ARPU {ph}", f"${x['rev']/MW[(ph, '大富翁成就礼包')]['payers']:.2f}")
for row in g["pack_phase"]:
    pass
# 单文件
if re.search(r"<img[^>]+src=\"(?!data:)", h): fail.append("有非 data URI 的 img")
if re.search(r"<(script|link)[^>]+(src|href)=\"http", h): fail.append("有外链脚本/样式")
if re.search(r"[A-Z]:\\[^<]*\.(png|jpg)", h): fail.append("有本机图片路径")
print("FAIL" if fail else "PASS", *fail, sep="\n")
