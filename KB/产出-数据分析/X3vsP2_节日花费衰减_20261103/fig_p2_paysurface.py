# -*- coding: utf-8 -*-
r"""P2 单独的付费面（分R级），形式照 X3 外显付费面图（fig_外显付费面_万圣.py）的面积部分：
每层一张，面积＝该层节日付费玩家在各花费区间的人数（蓝=中位以下 付得起、灰=中位以上 付不起），红竖虚线＝该层节日花费中位数。不叠 X3、不标外显。
分层＝节前 90 天全游戏付费（≥$5k / $2k–5k / $300–2k / <$300），开场后前 17 天。数据 p2.json + p2_median.json。
用法：python -X utf8 fig_p2_paysurface.py [节日=音乐节|周年庆|7月节]"""
import json, os, sys, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
os.chdir(os.path.dirname(os.path.abspath(__file__)))
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]; plt.rcParams["axes.unicode_minus"] = False
F = sys.argv[1] if len(sys.argv) > 1 else "音乐节"
BANDS = [(0, 50), (50, 100), (100, 200), (200, 300), (300, 500), (500, 800), (800, 1300), (1300, 1e9)]
LAB = [r"<\$50", r"\$50–100", r"\$100–200", r"\$200–300", r"\$300–500", r"\$500–800", r"\$800–1300", r"\$1300+"]
MAP = [0, 1, 2, 3, 4, 4, 5, 6, 7]
P2 = json.load(open("p2.json", encoding="utf-8")); MED = json.load(open("p2_median.json", encoding="utf-8"))
R = ["超R", "大R", "中R", "小R"]
DEF = {"超R": r"节前90天 ≥\$5,000", "大R": r"\$2,000–5,000", "中R": r"\$300–2,000", "小R": r"<\$300"}
def pos(v):
    for i, (a, b) in enumerate(BANDS):
        if a <= v < b:
            b2 = b if b < 1e8 else 2600
            return min(i - 0.5 + (v - a) / (b2 - a), 7.45)
    return 7.45
fig = plt.figure(figsize=(18, 19), facecolor="#fcfcfb")
fig.text(0.045, 0.985, f"P2 {F} 付费面：每个 R 级的节日花费落在哪（开场后前 17 天，起 {P2['fest'][F]}）", fontsize=21, weight="bold", va="top")
fig.text(0.045, 0.965, "每个 R 级一张。面积＝这一层节日付费玩家在各花费区间的人数（深蓝=中位以下、灰=中位以上），红竖虚线＝这一层节日花费中位数，格上标人数与占比。\n"
         "分层＝节前 90 天全游戏付费（P2 没有官方 R 级表）。节日花费＝iap_type「混合-节日活动」（含 BP / 节日挖矿），pay_price，全服。",
         fontsize=12, color="#52514e", va="top", linespacing=1.6)
H = 0.225; y_top = 0.92; xx = np.linspace(-0.5, 7.5, 801); xs = np.arange(8)
for ri, r in enumerate(R):
    cnt = np.zeros(8)
    for x in P2["data"][F]:
        if x["t"] == r: cnt[MAP[int(x["b"])]] += int(x["n"])
    n = int(cnt.sum()); top = cnt.max(); med = MED[F][r]["med"]; xm = pos(med)
    ax = fig.add_axes([0.06, y_top - (ri + 1) * H + 0.03, 0.92, H - 0.07], facecolor="#fcfcfb")
    yy = np.interp(xx, xs, cnt)
    ax.fill_between(xx, yy, where=xx <= xm, color="#2a78d6", alpha=0.28, lw=0)
    ax.fill_between(xx, yy, where=xx >= xm, color="#c3c2b7", alpha=0.45, lw=0)
    ax.plot(xx, yy, color="#52514e", lw=2)
    for i, c in enumerate(cnt):
        ax.text(i, c + top * 0.04, f"{int(c)}人 · {c / n:.0%}", ha="center", va="bottom", fontsize=11.5, color="#0b0b0b")
    ax.axvline(xm, color="#e34948", lw=2.2, ls=(0, (6, 3)))
    if xm > 1.2: ax.text(xm - 0.05, top * 1.42, "← 付得起", ha="right", va="top", fontsize=13, color="#e34948", weight="bold")
    ax.text(max(xm, 1.6) + 0.05, top * 1.42, rf"付不起 →（中位 \${med:,.0f}）", ha="left", va="top", fontsize=13, color="#e34948", weight="bold")
    ax.text(-0.45, top * 1.42, f"{r}", fontsize=20, weight="bold", va="top")
    ax.text(-0.45, top * 1.22, f"{DEF[r]} · 节日付费 {n} 人", fontsize=12, color="#52514e", va="top")
    ax.set_xlim(-0.5, 7.5); ax.set_ylim(0, top * 1.45)
    ax.set_xticks(xs); ax.set_xticklabels(LAB, fontsize=13); ax.tick_params(axis="x", length=0, pad=8)
    ax.set_yticks([]); [ax.spines[k].set_visible(False) for k in ("top", "right", "left")]
out = f"付费面_P2{F}_分R级_17天_20261103.png"
plt.savefig(out, dpi=120); print(out)
