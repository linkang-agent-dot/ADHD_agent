# -*- coding: utf-8 -*-
"""万圣外显线 × R级付费面（2026-11-02，形式照周年定稿 fig_外显付费面_全程.py，不改形式）。
每个 R 级一张：面积＝该层万圣节日付费玩家在各花费区间的人数（深蓝=付得起、灰=付不起；红竖虚线=该层花费中位）；
折线上的标记＝这个价位能拿到的外显，「拿到 X%」＝该层获得人数/该层节日付费人数；实心=付费直达(直售/累充门槛)，白底=榜单/随机/兑换顺带；红底=空档。
价位：直售=售价；累充/榜单/随机/兑换=实际得主节日花费中位（标签注明，累充另注数据核实门槛）。
数据：q20_hw.json（q20_hw.py 取，口径见 README）。运行：python -X utf8 fig_外显付费面_万圣.py"""
import json, collections as C, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
os.chdir(os.path.dirname(os.path.abspath(__file__)))
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False
SURF, INK, INK2, MUTE, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9"
GAP = "#e34948"
SKIN = {"至尊": "#0d366b", "传说": "#1c5cab", "直售": "#2a78d6", "私密": "#a8326e"}
CITY, DECOR, FRAME = "#1baf7a", "#9a6a2f", "#eb6834"
R = ["超R", "大R", "中R", "小R"]
BANDS = [(0, 50), (50, 100), (100, 200), (200, 300), (300, 500), (500, 800), (800, 1300), (1300, 1e9)]
LABELS = ["<\\$50", "\\$50–100", "\\$100–200", "\\$200–300", "\\$300–500", "\\$500–800", "\\$800–1300", "\\$1300+"]
CUT = "截至 北京 11-02 08:00（=UTC 11-01 日末）"

D = json.load(open("q20_hw.json", encoding="utf-8"))
rr = lambda r: "小R" if r == "非R" else r
SP = {x["uid"]: float(x["rev"]) for x in D["user"]}
spend = C.defaultdict(list)
for x in D["user"]:
    spend[rr(x["rb"])].append(float(x["rev"]))
GOT = C.defaultdict(dict); UIDS = C.defaultdict(set); _seen = set()
for x in D["items"]:
    UIDS[x["g"]].add(x["uid"])
    if (x["g"], x["uid"]) in _seen:
        continue
    _seen.add((x["g"], x["uid"])); r = rr(x["rb"])
    GOT[x["g"]][r] = GOT[x["g"]].get(r, 0) + 1
g = lambda k: dict(GOT.get(k, {}))
med_of = lambda k: float(np.median([SP.get(u, 0.0) for u in UIDS[k]])) if UIDS[k] else 0.0
T3 = C.defaultdict(C.Counter)
for x in D["tiers"]:
    if int(x["k"]) == 3:
        T3[x["h"]][rr(x["rb"])] += int(x["u"])


def M(k, nm, col, solid):
    """累充/榜单/随机/兑换类：价位＝实际得主节日花费中位。"""
    v = med_of(k)
    return (v, f"中位≈\\${v:,.0f}" if v > 0 else "≈\\$0", nm, col, solid, g(k))


# (价格数值, 价格标签, 名称, 颜色, 实心?, {R: 人数})
ITEMS = [
    (49.99, "\\$49.99", "典藏·万圣魔女哈妮", SKIN["直售"], True, g("哈妮典藏·万圣魔女")),
    (49.99, "\\$49.99", "典藏·亡灵花祭露娜", SKIN["直售"], True, g("露娜典藏·亡灵花祭")),
    (99.99, "\\$99.99", "预购·南瓜灯岬主城", CITY, True, g("预购·南瓜灯岬主城")),
    (99.99, "\\$99.99", "万圣之约·南瓜糖果屋", DECOR, True, g("万圣之约·南瓜糖果屋")),
    (149.97, "\\$149.97", "哈妮·三档买满", SKIN["直售"], True, dict(T3["哈妮"])),
    (149.97, "\\$149.97", "露娜·三档买满", SKIN["直售"], True, dict(T3["露娜"])),
    M("传说·月蚀猎装阿迪娜", "传说·月蚀猎装(宝箱随机)", SKIN["传说"], False),
    M("头像框·血月", "头像框·血月(集市1000勋章)", FRAME, False),
    M("头像框·月蚀", "头像框·月蚀(商店500券)", FRAME, False),
    M("传说·血月伪装夜玫瑰", "传说·血月伪装(本服榜前3/福箱大奖)", SKIN["传说"], False),
    M("夜玫瑰私密·玫瑰私语", "私密·夜玫瑰(累充门槛\\$800)", SKIN["私密"], True),
    M("猜酒杯50关·窖藏侍酒师赛米拉", "皮·窖藏侍酒师(猜酒杯50关)", SKIN["直售"], False),
    M("至尊·血月伪装高级", "至尊·血月伪装(福箱全服榜前20)", SKIN["至尊"], False),
    M("阿迪娜私密·午夜猎痕", "私密·阿迪娜(累充门槛\\$800)", SKIN["私密"], True),
]


def band_of(val):
    for i, (a, b) in enumerate(BANDS):
        if a <= val < b:
            return i
    return len(BANDS) - 1


def pos_of(val):
    """金额 → 横轴位置（档内线性插值；$1300+ 档按 $2600 封顶，超出的贴右边）。"""
    for i, (a, b) in enumerate(BANDS):
        if a <= val < b:
            b2 = b if b < 1e8 else 2600
            return min(i - 0.5 + (val - a) / (b2 - a), 7.42)
    return 7.42


xpos = lambda p: pos_of(p) if p > 0 else -0.42
RIGHT = {"传说·血月伪装(本服榜前3/福箱大奖)": (5.05, 1), "私密·夜玫瑰(累充门槛\\$800)": (5.05, 2),
         "皮·窖藏侍酒师(猜酒杯50关)": (5.05, 3), "至尊·血月伪装(福箱全服榜前20)": (6.75, 2),
         "私密·阿迪娜(累充门槛\\$800)": (6.75, 3)}
HAS = C.Counter(band_of(it[0]) for it in ITEMS)

if __name__ == "__main__":
    fig = plt.figure(figsize=(18, 22), facecolor=SURF)
    fig.text(0.045, 0.985, f"万圣外显线：每个 R 级在每个价位上能拿到什么（{CUT}，节日 11-07 才结束）", fontsize=21, color=INK, weight="bold")
    fig.text(0.045, 0.972, "每个 R 级一张。面积＝这一层的万圣节日付费玩家在各花费区间的人数（深蓝=付得起、灰=付不起，红色竖虚线=这一层的节日花费中位数）\n"
             "折线上的标记＝这个价位能拿到的外显，「拿到 X%」＝这一层拿到的人占比；直售按售价放，累充/榜单/随机/兑换按实际得主节日花费中位放；红底＝这个价位没有外显"
             f"\n（万圣 W1 {D['meta']['servers']} 服，北京 10-16 15:46 起，R 级=10-15 快照；小R 含非R）",
             fontsize=12, color=INK2, va="top", linespacing=1.5)
    H = 0.230; y_top = 0.93
    MK = {SKIN["至尊"]: "*", SKIN["传说"]: "D", SKIN["直售"]: "o", SKIN["私密"]: "p", CITY: "h", DECOR: "s", FRAME: "^"}
    order = sorted(range(len(ITEMS)), key=lambda j: (xpos(ITEMS[j][0]), j))
    for ri, r in enumerate(R):
        v = np.array(spend[r]); n = len(v); med = np.median(v)
        base = y_top - (ri + 1) * H
        ax = fig.add_axes([0.06, base + 0.03, 0.92, H - 0.07], facecolor=SURF)
        cnt = [int(((v >= a) & (v < b)).sum()) for a, b in BANDS]
        top = max(cnt)
        xm = pos_of(med)
        xx = np.linspace(-0.5, 7.5, 801)
        yy = np.interp(xx, np.arange(8), cnt)
        for i in range(8):
            if not HAS[i]:
                ax.axvspan(i - 0.5, i + 0.5, color=GAP, alpha=0.08, lw=0, zorder=0)
                ax.text(i, top * 0.12, "空档", ha="center", va="bottom", fontsize=15, color=GAP, weight="bold", zorder=4)
        ax.fill_between(xx, yy, where=xx <= xm, color="#2a78d6", alpha=0.28, lw=0, zorder=1)
        ax.fill_between(xx, yy, where=xx >= xm, color="#c3c2b7", alpha=0.45, lw=0, zorder=1)
        ax.plot(xx, yy, color="#52514e", lw=2, zorder=2)
        for i, c in enumerate(cnt):
            ax.text(i, -top * 0.02, f"{c}人", ha="center", va="top", fontsize=11, color=MUTE)
        ax.axvline(xm, color=GAP, lw=2.2, ls=(0, (6, 3)), zorder=3)
        ax.text(xm - 0.05, top * 2.36, "← 付得起", ha="right", va="top", fontsize=13, color=GAP, weight="bold")
        ax.text(xm + 0.05, top * 2.36, f"付不起 →（中位 \\${med:,.0f}）", ha="left", va="top", fontsize=13, color=GAP, weight="bold")
        # 标签排布：按标记 x 排序，4 层高度轮转，同层标签横向至少隔 1.3 个区间宽，避免重叠
        last = [-9.0] * 4
        for k, j in enumerate(order):
            price, pr, nm, col, solid, got = ITEMS[j]
            x0 = xpos(price)
            dup = sum(1 for jj in order[:k] if abs(xpos(ITEMS[jj][0]) - x0) < 0.02)
            x = x0 + 0.12 * dup                     # 同价位的标记稍微错开
            y = float(np.interp(x, np.arange(8), cnt))
            if nm in RIGHT:                          # 右侧 $800+ 扎堆的 5 件手排两列，标签借用左边空档区上方
                lx, lvl = RIGHT[nm]
            else:
                lvl = k % 4
                lx = min(max(x, last[lvl] + 1.3, 0.15), 6.9)
                last[lvl] = lx
            rate = min(got.get(r, 0) / n, 1) if n else 0
            rt = f"{rate:.0%}" if rate >= 0.01 or rate == 0 else f"{rate:.1%}"
            ly = top * (0.55 + 0.42 * lvl)
            ax.annotate(f"{nm}\n{pr} · 拿到 {rt}（{got.get(r, 0)}人）", xy=(x, y), xytext=(lx, ly), ha="center", va="bottom", fontsize=10,
                        color="white" if solid else INK, weight="bold", zorder=6,
                        bbox=dict(boxstyle="round,pad=0.3", fc=col if solid else "white", ec=col, lw=2),
                        arrowprops=dict(arrowstyle="-", color=col, lw=1.3, shrinkA=0, shrinkB=4))
            ax.scatter([x], [y], s=260 if MK[col] == "*" else 110, marker=MK[col], zorder=7,
                       facecolor=col if solid else "white", edgecolor=col if not solid else "white", linewidth=2)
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
    for lab, col, solid in [("皮肤·至尊", SKIN["至尊"], False), ("皮肤·传说", SKIN["传说"], False), ("皮肤·典藏/其他", SKIN["直售"], True),
                            ("皮肤·私密(累充)", SKIN["私密"], True), ("主城", CITY, True), ("拜访装饰", DECOR, True), ("头像框", FRAME, False)]:
        fig.patches.append(FancyBboxPatch((lx, ly - 0.004), 0.016, 0.009, boxstyle="round,pad=0.001",
                                          fc=col if solid else "white", ec=col, lw=1.8, transform=fig.transFigure, figure=fig))
        fig.text(lx + 0.02, ly, lab, fontsize=11, color=INK2, va="center"); lx += 0.028 + 0.0095 * len(lab)
    fig.text(lx + 0.01, ly, "实心=付费直达(直售/累充门槛)　白底彩框=榜单/随机/兑换顺带　红底=空档", fontsize=11, color=INK2, va="center")
    fig.savefig("外显线付费面_万圣_20261102.png", dpi=130, facecolor=SURF)
    print("ok", {r: (len(spend[r]), float(np.median(spend[r]))) for r in R})
