# -*- coding: utf-8 -*-
r"""P2 付费面（分R级）× X3 万圣叠图：每层一张，横轴＝节日花费区间（同 X3 外显付费面图 8 档），纵轴＝该层节日付费玩家落在该区间的占比。
面积＝P2 音乐节（格下标人数）；虚线＝P2 周年庆 / 7月节；蓝线＝X3 万圣；竖线＝各自该层节日花费中位数。
分层＝节前 90 天全游戏付费（≥$5k / $2k–5k / $300–2k / <$300），都取开场后前 17 天。不标外显、不分模块。
数据：p2.json、p2_median.json、x3.json。运行：python -X utf8 fig_paysurface.py"""
import json, os, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
os.chdir(os.path.dirname(os.path.abspath(__file__)))
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]; plt.rcParams["axes.unicode_minus"] = False
BANDS = [(0, 50), (50, 100), (100, 200), (200, 300), (300, 500), (500, 800), (800, 1300), (1300, 1e9)]
LAB = [r"<\$50", r"\$50–100", r"\$100–200", r"\$200–300", r"\$300–500", r"\$500–800", r"\$800–1300", r"\$1300+"]
P2 = json.load(open("p2.json", encoding="utf-8")); MED = json.load(open("p2_median.json", encoding="utf-8"))
E = P2["edges"]                       # 9 档：0,50,100,200,300,400,500,800,1300
MAP = [0, 1, 2, 3, 4, 4, 5, 6, 7]       # 300-400 与 400-500 合并成 300-500
R = ["超R", "大R", "中R", "小R"]
DEF = {"超R": r"节前90天 ≥\$5,000", "大R": r"\$2,000–5,000", "中R": r"\$300–2,000", "小R": r"<\$300"}
tier = lambda p: "超R" if p >= 5000 else "大R" if p >= 2000 else "中R" if p >= 300 else "小R"
x3 = {r: [] for r in R}
for x in json.load(open("x3.json", encoding="utf-8"))["rows"]:
    if float(x["rev"]) > 0: x3[tier(float(x["pre"]))].append(float(x["rev"]))
def p2cnt(f, r):
    c = np.zeros(8)
    for x in P2["data"][f]:
        if x["t"] == r: c[MAP[int(x["b"])]] += int(x["n"])
    return c
def pos(v):
    for i, (a, b) in enumerate(BANDS):
        if a <= v < b:
            b2 = b if b < 1e8 else 2600
            return min(i - 0.5 + (v - a) / (b2 - a), 7.45)
    return 7.45
fig, axes = plt.subplots(4, 1, figsize=(16, 21), facecolor="#fcfcfb")
fig.text(0.045, 0.99, "付费面：P2 vs X3，分 R 级（都取开场后前 17 天）", fontsize=21, weight="bold", va="top")
fig.text(0.045, 0.972, "每层一张。面积＝P2 音乐节这一层节日付费玩家落在各花费区间的占比（格下标人数）；虚线＝P2 周年庆 / 7月节；蓝线＝X3 万圣；竖线＝这一层节日花费中位数（红＝P2 音乐节，蓝＝X3 万圣）。\n"
         "分层＝节前 90 天全游戏付费，两个游戏同一套美元门槛（P2 没有官方 R 级表）。P2＝全服 iap_type「混合-节日活动」(含BP/挖矿) pay_price；X3＝万圣 W1 102 服节日礼包白名单。只比占比，不比人数。",
         fontsize=11.5, color="#52514e", va="top", linespacing=1.6)
xs = np.arange(8); xx = np.linspace(-0.5, 7.5, 801)
for ax, r in zip(axes, R):
    ax.set_facecolor("#fcfcfb")
    c = p2cnt("音乐节", r); s = c / c.sum() * 100
    ax.fill_between(xx, np.interp(xx, xs, s), color="#e34948", alpha=0.18, lw=0)
    ax.plot(xs, s, color="#e34948", lw=2.6, marker="o", label=f"P2 音乐节（{int(c.sum())}人）")
    for i, (v, n) in enumerate(zip(s, c)):
        ax.text(i, -3.5, f"{int(n)}人", ha="center", va="top", fontsize=10.5, color="#898781")
    for f, col in (("周年庆", "#eb6834"), ("7月节", "#9a6a2f")):
        cc = p2cnt(f, r); ax.plot(xs, cc / cc.sum() * 100, color=col, lw=1.6, ls="--", marker="s", ms=4, label=f"P2 {f}（{int(cc.sum())}人）")
    v = np.array(x3[r]); cx = np.array([((v >= a) & (v < b)).sum() for a, b in BANDS]); s3 = cx / cx.sum() * 100
    ax.plot(xs, s3, color="#2a78d6", lw=3, marker="D", ms=6, label=f"X3 万圣（{len(v)}人）")
    for i, val in enumerate(s3):
        ax.text(i + 0.12, val + 1.2, f"{val:.0f}%", color="#1c5cab", fontsize=10, weight="bold")
    m2, m3 = MED["音乐节"][r]["med"], float(np.median(v))
    top = max(s.max(), s3.max())
    ax.axvline(pos(m2), color="#e34948", lw=2, ls=(0, (6, 3))); ax.axvline(pos(m3), color="#2a78d6", lw=2, ls=(0, (6, 3)))
    ax.text(pos(m2) + 0.05, top * 1.12, rf"P2 音乐节中位 \${m2:,.0f}", color="#e34948", fontsize=12, weight="bold")
    ax.text(pos(m3) + 0.05, top * (0.85 if abs(pos(m3) - pos(m2)) < 0.6 else 1.02), rf"X3 万圣中位 \${m3:,.0f}", color="#2a78d6", fontsize=12, weight="bold")
    ax.text(7.45, top * 1.22, rf"中位：P2 周年 \${MED['周年庆'][r]['med']:,.0f} · 7月节 \${MED['7月节'][r]['med']:,.0f}", ha="right", fontsize=11, color="#52514e")
    ax.set_title(f"{r}　{DEF[r]}", loc="left", fontsize=16, weight="bold")
    ax.set_xlim(-0.5, 7.5); ax.set_ylim(-9, top * 1.3)
    ax.set_xticks(xs); ax.set_xticklabels(LAB, fontsize=12.5); ax.tick_params(axis="x", length=0, pad=18)
    ax.set_yticks([]); [ax.spines[k].set_visible(False) for k in ("top", "right", "left")]
    ax.legend(loc="upper center", fontsize=10.5, frameon=False, ncol=4, bbox_to_anchor=(0.5, 1.0))
plt.tight_layout(rect=(0, 0, 1, 0.955))
plt.savefig("付费面_P2vsX3_分R级_17天_20261103.png", dpi=125)
for r in R:
    v = np.array(x3[r]); cx = np.array([((v >= a) & (v < b)).sum() for a, b in BANDS])
    c = p2cnt("音乐节", r)
    print(r, "X3", " ".join(f"{x/cx.sum()*100:.0f}" for x in cx), "| P2音乐", " ".join(f"{x/c.sum()*100:.0f}" for x in c), f"| 中位 X3 {np.median(v):.0f} P2 {MED['音乐节'][r]['med']:.0f}")
