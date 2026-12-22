# -*- coding: utf-8 -*-
r"""P2 按模块付费面（形式照 X3 fig_按模块付费面_万圣.py）：每个 R 级一张，面积＝该层人数（蓝=中位以下/灰=中位以上，红竖线=中位）；
每个花费区间上方一根 100% 堆叠条＝落在该区间的该层玩家，节日花费按模块构成；条上写占比最高的模块和该区间人均花费；<5 人标「样本少」。
占全节 <3% 的零碎模块并入灰色「其他」（不单独标）。用法：python -X utf8 fig_p2_mod_paysurface.py [音乐节|周年庆]"""
import json, os, sys, collections as C, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
os.chdir(os.path.dirname(os.path.abspath(__file__)))
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]; plt.rcParams["axes.unicode_minus"] = False
F = sys.argv[1] if len(sys.argv) > 1 else "音乐节"
D = json.load(open(f"p2_mod_band_{F}.json", encoding="utf-8")); MED = json.load(open("p2_median.json", encoding="utf-8"))
R = ["超R", "大R", "中R", "小R"]
DEF = {"超R": r"节前90天 ≥\$5,000", "大R": r"\$2,000–5,000", "中R": r"\$300–2,000", "小R": r"<\$300"}
BANDS = [(0, 50), (50, 100), (100, 200), (200, 300), (300, 500), (500, 800), (800, 1300), (1300, 1e9)]
LAB = [r"<\$50", r"\$50–100", r"\$100–200", r"\$200–300", r"\$300–500", r"\$500–800", r"\$800–1300", r"\$1300+"]
PAL = ["#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e0a91b", "#a8326e", "#0f8f8f", "#8c6d4f", "#d1495b", "#5aa0e6", "#7a9a2f", "#c2185b"]
tot = C.Counter()
for r in D["rows"]: tot[r["mod"]] += float(r["s"])
S = sum(tot.values())
mods = [m for m, v in tot.most_common() if m != "其他" and v / S >= 0.03]
COL = {m: PAL[i % len(PAL)] for i, m in enumerate(mods)}; COL["其他"] = "#c9c8c0"
cat = lambda m: m if m in COL else "其他"
SP = C.defaultdict(C.Counter); N = C.Counter(); TS = C.Counter()
for r in D["rows"]: SP[(r["tier"], int(r["b"]))][cat(r["mod"])] += float(r["s"])
for r in D["cnt"]: N[(r["tier"], int(r["b"]))] += int(r["n"]); TS[(r["tier"], int(r["b"]))] += float(r["s"])
def pos(v):
    for i, (a, b) in enumerate(BANDS):
        if a <= v < b:
            b2 = b if b < 1e8 else 2600
            return min(i - 0.5 + (v - a) / (b2 - a), 7.45)
    return 7.45
fig = plt.figure(figsize=(18, 23), facecolor="#fcfcfb")
fig.text(0.045, 0.988, f"P2 {F} 付费面·按模块：每个 R 级在每个花费区间的钱花在哪（开场后前 17 天，起 {D['d0']}）", fontsize=21, weight="bold", va="top")
fig.text(0.045, 0.972, "每个 R 级一张。面积＝这一层节日付费玩家在各花费区间的人数（深蓝=中位以下、灰=中位以上，红竖虚线＝这一层节日花费中位数）。\n"
         "每个区间上方的条＝落在这个区间的玩家，节日花费按模块的构成（100% 堆叠，同一模块全图同色）；条上写占比最高的模块和该区间人均花费；<5 人标「样本少」。\n"
         "分层＝节前 90 天全游戏付费（P2 没有官方 R 级表）；节日花费＝iap_type「混合-节日活动」，pay_price，全服；模块按礼包名归类，占全节 <3% 的并入灰色「其他」。"
         + ("\n注意：周年庆 36 天，前 17 天不含老虎机（D20 起）和贬值转盘主体（D28 起）。" if F == "周年庆" else ""),
         fontsize=11.5, color="#52514e", va="top", linespacing=1.6)
H = 0.222; y_top = 0.925; xx = np.linspace(-0.5, 7.5, 801); xs = np.arange(8)
for ri, r in enumerate(R):
    cnt = np.array([N[(r, i)] for i in range(8)], float); n = int(cnt.sum()); top = cnt.max()
    med = MED[F][r]["med"]; xm = pos(med)
    ax = fig.add_axes([0.06, y_top - (ri + 1) * H + 0.025, 0.92, H - 0.06], facecolor="#fcfcfb")
    yy = np.interp(xx, xs, cnt)
    ax.fill_between(xx, yy, where=xx <= xm, color="#2a78d6", alpha=0.25, lw=0)
    ax.fill_between(xx, yy, where=xx >= xm, color="#c3c2b7", alpha=0.45, lw=0)
    ax.plot(xx, yy, color="#52514e", lw=2)
    ax.axvline(xm, color="#e34948", lw=2.2, ls=(0, (6, 3)))
    YB, HB = top * 1.25, top * 1.15           # 堆叠条底与高
    for i in range(8):
        ax.text(i, -top * 0.03, f"{int(cnt[i])}人", ha="center", va="top", fontsize=11, color="#898781")
        if cnt[i] < 5:
            ax.text(i, YB + HB * 0.5, "样本少" + (f"\n({int(cnt[i])}人)" if cnt[i] else ""), ha="center", va="center", fontsize=12, color="#898781", weight="bold"); continue
        sp = SP[(r, i)]; s = sum(sp.values()); y = YB
        order = [m for m in mods if sp.get(m)] + (["其他"] if sp.get("其他") else [])
        for m in order:
            h = sp[m] / s * HB
            ax.add_patch(Rectangle((i - 0.27, y), 0.54, h, color=COL[m], lw=0.6, ec="white"))
            if sp[m] / s >= 0.12 and m != "其他":
                ax.text(i, y + h / 2, f"{m} {sp[m]/s:.0%}", ha="center", va="center", fontsize=9, color="white", weight="bold")
            y += h
        bm = max((m for m in sp if m != "其他"), key=lambda m: sp[m])
        ax.text(i, YB + HB + top * 0.04, rf"最高 {bm} {sp[bm]/s:.0%}" + "\n" + rf"人均 \${TS[(r, i)]/cnt[i]:,.0f}", ha="center", va="bottom", fontsize=10.5, weight="bold")
    ax.text(max(xm, 2.6) + 0.05, YB + HB + top * 0.48, rf"红线＝中位 \${med:,.0f}（左＝付得起 · 右＝付不起）", ha="left", fontsize=12.5, color="#e34948", weight="bold")
    ax.text(-0.45, YB + HB + top * 0.48, r, fontsize=20, weight="bold", va="bottom")
    ax.text(0.05, YB + HB + top * 0.50, f"{DEF[r]} · 节日付费 {n} 人", fontsize=11.5, color="#52514e", va="bottom")
    ax.set_xlim(-0.5, 7.5); ax.set_ylim(-top * 0.12, YB + HB + top * 0.72)
    ax.set_xticks(xs); ax.set_xticklabels(LAB, fontsize=12.5); ax.tick_params(axis="x", length=0, pad=20)
    ax.set_yticks([]); [ax.spines[k].set_visible(False) for k in ("top", "right", "left")]
lx = 0.045
for m in mods + ["其他"]:
    fig.patches.append(Rectangle((lx, 0.008), 0.014, 0.008, color=COL[m], transform=fig.transFigure, figure=fig))
    fig.text(lx + 0.017, 0.012, m, fontsize=11, va="center"); lx += 0.017 + 0.011 * len(m) + 0.02
out = f"付费面_P2{F}_按模块_分R级_17天_20261103.png"
plt.savefig(out, dpi=115); print(out, mods)
