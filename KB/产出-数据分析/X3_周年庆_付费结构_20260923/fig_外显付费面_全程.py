# -*- coding: utf-8 -*-
"""外显线 × R级付费面（2026-09-23 v6 · 定稿：每个 R 级一张大面积图，外显直接标在折线上；v5 · 用户定稿形式＝第一版「柱子 + 外显色块」按 R 级拆 4 张 + 付得起分割线）
每个 R 级一块：上＝该层周年节日付费玩家在各价位的人数面积图（深蓝=付得起、灰=付不起）；红色竖虚线＝该层花费中位数（左边一半人付得起，右边付不起）；
下＝每个价位能拿到的外显色块，颜色＝外显大类（英雄皮肤=蓝色系、越深越高档；主城=绿；行军=橙；航迹=紫；宝箱彩蛋=灰），
  实心=付费直达/门槛清楚，白底彩框=靠弹珠顺带或弱榜；色块里「拿到 X%」＝该层实际获取率；红虚框＝空档（没有外显）。
数据（全程版 10-10；10-13 加月影华裳三档买满=q21_moonveil3.json）：q20_full.json（每人节日花费 + R级 + 各外显按 R 去重获得人数，96 服，09-04~10-05）。原中期版数据：q2.json+ 外显获取人数/价格（皮肤线拆分_获取与深度.md）。
换期复跑：重跑 q2.py，改 BANDS / ITEMS。配色已用 dataviz validate_palette.js 过（light）。"""
import json, collections as C
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False
SURF, INK, INK2, MUTE, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9"
GAP, BAR = "#e34948", "#86b6ef"
SKIN = {"至尊": "#0d366b", "传说": "#1c5cab", "直售": "#2a78d6", "返场": "#5598e7"}
CITY, MARCH, TRAIL, FREE = "#1baf7a", "#eb6834", "#4a3aa7", "#9e9d97"
R = ["超R", "大R", "中R", "小R"]

BANDS = [(0, 50), (50, 100), (100, 200), (200, 300), (300, 500), (500, 800), (800, 1300), (1300, 1e9)]
LABELS = ["<\\$50", "\\$50–100", "\\$100–200", "\\$200–300", "\\$300–500", "\\$500–800", "\\$800–1300", "\\$1300+"]
# 档位 -> [(价格, 名称, 颜色, 实心?, {R: 获取人数})]
import json as _j, collections as _C
_D = _j.load(open("q20_full.json", encoding="utf-8"))
_G = _C.defaultdict(dict)
for _r in _D["items"]:
    _G[_r["g"]]["小R" if _r["rb"] == "非R" else _r["rb"]] = _G[_r["g"]].get("小R" if _r["rb"] == "非R" else _r["rb"], 0) + int(_r["u"])
g = lambda k: dict(_G.get(k, {}))
# 月影华裳阶梯礼包三档($49.99×3)全买的人数，q21_moonveil3.py 取（10-13 加）
MV3 = _C.Counter()
for _r in _j.load(open("q21_moonveil3.json", encoding="utf-8"))["rows"]:
    if int(_r["k"]) == 3:
        MV3["小R" if _r["rb"] == "非R" else _r["rb"]] += int(_r["u"])
MV3 = dict(MV3)
ITEMS = {
    0: [("\$49.99", "返场·月影华裳", SKIN["返场"], True, g("返场·月影华裳"))],
    1: [("\$99.99", "直售·赛米拉", SKIN["直售"], True, g("直售·赛米拉")),
        ("\$99.99 ", "直售·黑潮舰长(W4)", SKIN["直售"], True, g("直售·黑潮舰长"))],
    2: [("\$149.97", "月影华裳·三档买满", SKIN["返场"], True, MV3),
        ("≈\$180", "主城·1周年返场", CITY, False, g("主城·1周年返场"))],
    3: [("≈\$240", "航迹·黑帆", TRAIL, False, g("航迹·黑帆")),
        ("≈\$264", "行军·黑帆", MARCH, False, g("行军·黑帆"))],
    4: [],
    5: [("≈\$800", "传说·鎏金/盛宴", SKIN["传说"], True, g("传说(凌霜+柳柳)"))],
    6: [],
    7: [("\$1,385+", "至尊·鎏金/盛宴", SKIN["至尊"], True, g("至尊(凌霜+柳柳)"))],
}
# 宝箱彩蛋人数 = 宝箱开出的行军 + 航迹（按 R 相加，可能有同一人两样都中）

u = json.load(open("q20_full.json", encoding="utf-8"))["user"]
spend = C.defaultdict(list)
for x in u:
    spend["小R" if x["rb"] == "非R" else x["rb"]].append(float(x["rev"]))

def pos_of(val):
    """把金额换成横轴位置（档内按线性插值）。"""
    for i, (a, b) in enumerate(BANDS):
        if a <= val < b:
            b2 = b if b < 1e8 else 2600
            return i - 0.5 + (val - a) / (b2 - a)
    return len(BANDS) - 0.5

fig = plt.figure(figsize=(18, 22), facecolor=SURF)
fig.text(0.045, 0.985, "周年庆外显线（全程版）：每个 R 级在每个价位上能拿到什么", fontsize=22, color=INK, weight="bold")
fig.text(0.045, 0.972, "每个 R 级一张。面积＝这一层的节日付费玩家在各价位的人数（深蓝=付得起、灰=付不起，红色竖虚线=这一层的花费中位数）\n"
         "折线上的标记＝这个价位能拿到的外显，标签里「拿到 X%」＝这一层实际拿到的人占比；红底＝这个价位没有外显（96服，周年全程 09-04~10-05；航迹/行军含弹珠宝箱白拿）",
         fontsize=12, color=INK2, va="top", linespacing=1.5)
H = 0.232; y_top = 0.935
MK = {SKIN["至尊"]: "*", SKIN["传说"]: "D", SKIN["直售"]: "o", SKIN["返场"]: "s", CITY: "h", TRAIL: "P", MARCH: "^", FREE: "X"}
for ri, r in enumerate(R):
    v = np.array(spend[r]); n = len(v); med = np.median(v)
    base = y_top - (ri + 1) * H
    ax = fig.add_axes([0.06, base + 0.03, 0.92, H - 0.07], facecolor=SURF)
    cnt = [((v >= a) & (v < b)).sum() for a, b in BANDS]
    top = max(cnt)
    xm = pos_of(med)
    xx = np.linspace(-0.5, 7.5, 801)
    yy = np.interp(xx, np.arange(8), cnt)
    for i in range(8):
        if not ITEMS[i]:
            ax.axvspan(i - 0.5, i + 0.5, color=GAP, alpha=0.08, lw=0, zorder=0)
            ax.text(i, top * 0.12, "空档", ha="center", va="bottom", fontsize=15, color=GAP, weight="bold", zorder=4)
    ax.fill_between(xx, yy, where=xx <= xm, color="#2a78d6", alpha=0.28, lw=0, zorder=1)
    ax.fill_between(xx, yy, where=xx >= xm, color="#c3c2b7", alpha=0.45, lw=0, zorder=1)
    ax.plot(xx, yy, color="#52514e", lw=2, zorder=2)
    for i, c in enumerate(cnt):
        ax.text(i, -top * 0.02, f"{c}人", ha="center", va="top", fontsize=11, color=MUTE)
    ax.axvline(xm, color=GAP, lw=2.2, ls=(0, (6, 3)), zorder=3)
    ax.text(xm - 0.05, top * 2.36, "← 付得起", ha="right", va="top", fontsize=13, color=GAP, weight="bold")
    ax.text(xm + 0.05, top * 2.36, f"付不起 →（中位 \${med:,.0f}）", ha="left", va="top", fontsize=13, color=GAP, weight="bold")
    # 外显标记：落在折线上，引线拉出标签，标签高度错开
    k = 0
    for i in range(8):
        for pr, nm, col, solid, got in ITEMS[i]:
            price = float(pr.replace("\$", "").replace("≈", "").replace(",", "").replace("+", ""))
            x = (-0.42 if price == 0 else pos_of(price)) + (0.18 if pr.endswith(" ") else 0)
            y = float(np.interp(x, np.arange(8), cnt))
            rate = min(got.get(r, 0) / n, 1)
            rt = f"{rate:.0%}" if rate >= 0.01 or rate == 0 else f"{rate:.1%}"
            ly = min(y + top * (0.3 + 0.42 * (k % 3)), top * 1.85)
            ax.annotate(f"{nm} {pr}\n拿到 {rt}" + (f"（{got.get(r, 0)}人）" if "三档" in nm else ""), xy=(x, y), xytext=(x, ly), ha="center", va="bottom", fontsize=11,
                        color="white" if solid else INK, weight="bold", zorder=6,
                        bbox=dict(boxstyle="round,pad=0.35", fc=col if solid else "white", ec=col, lw=2),
                        arrowprops=dict(arrowstyle="-", color=col, lw=1.6, shrinkA=0, shrinkB=4))
            ax.scatter([x], [y], s=260 if MK[col] == "*" else 110, marker=MK[col], zorder=7,
                       facecolor=col if solid else "white", edgecolor=col if not solid else "white", linewidth=2)
            k += 1
    ax.set_xlim(-0.5, 7.5); ax.set_ylim(-top * 0.12, top * 2.42)
    ax.set_xticks(range(8)); ax.set_xticklabels(LABELS, fontsize=13, color=INK)
    ax.tick_params(axis="x", length=0, pad=22)
    ax.set_yticks([])
    for sp in ["top", "right", "left"]:
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color("#c3c2b7"); ax.spines["bottom"].set_position(("data", 0))
    ax.text(-0.5, top * 2.52, r, fontsize=20, weight="bold", color=INK, va="bottom")
    ax.text(-0.1, top * 2.53, f"节日付费 {n} 人", fontsize=13, color=INK2, va="bottom")

lx, ly = 0.045, 0.01
for lab, col, solid in [("皮肤·至尊", SKIN["至尊"], True), ("皮肤·传说", SKIN["传说"], True), ("皮肤·直售", SKIN["直售"], True),
                        ("皮肤·返场", SKIN["返场"], True), ("主城", CITY, False), ("航迹", TRAIL, False), ("行军", MARCH, False),
                        ("宝箱彩蛋", FREE, False)]:
    fig.patches.append(FancyBboxPatch((lx, ly - 0.004), 0.016, 0.009, boxstyle="round,pad=0.001",
                                      fc=col if solid else "white", ec=col, lw=1.8, transform=fig.transFigure, figure=fig))
    fig.text(lx + 0.02, ly, lab, fontsize=11, color=INK2, va="center"); lx += 0.028 + 0.0095 * len(lab)
fig.text(lx + 0.01, ly, "实心=付费直达　白底彩框=靠弹珠顺带或弱榜　红虚框=空档", fontsize=11, color=INK2, va="center")
fig.savefig("外显线付费面_全程_20261013.png", dpi=130, facecolor=SURF)
print("ok")
