# -*- coding: utf-8 -*-
"""万圣付费面 · 按模块版（2026-11-02，用户追加；形式同外显版：每个 R 级一张、x=节日花费区间同 BANDS、面积=该层人数、红竖虚线=该层花费中位）。
外显标记换成模块：每个花费区间上方一根 100% 堆叠条＝落在该区间的该层玩家的节日花费按模块构成（同一模块全图同色）；
条上方标「占比最高的模块 + 占比」和「该区间人均节日花费」；该区间该层 <5 人标「样本少」不画条。
模块＝日报 x3_halloween_daily 的 PACK_OVERRIDE 模块名（q20_hw.json user_mod 已按 build_module_case 归好），这里只并成大类，不改归属：
  福箱＝万圣福箱·连锁/钥匙锚点；弹弹乐＝阿迪娜弹弹乐·连锁/锚点；大富翁＝航海之路·成就礼包/存钱罐/罗盘连锁/抽奖券；
  猜酒杯/扭蛋＝船长的酒窖(猜酒杯)/朗姆酒券锚点/万圣扭蛋机；通行证＝福箱/巡航/猜酒杯通行证+星光集结(BP基金)；
  皮肤外显直售＝哈妮/露娜典藏阶梯+万圣魔女·哈妮(CP644)+万圣之约(南瓜糖果屋)；预购＝万圣预购；每日礼包＝万圣每日礼包；其他＝限时抢购/许愿池/其他节日礼包。
  「累充相关」：万圣累充/万圣挚礼本身没有付费包（日报注释），不成模块，图里不出现。
运行：python -X utf8 fig_按模块付费面_万圣.py"""
import json, os, collections as C
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
os.chdir(os.path.dirname(os.path.abspath(__file__)))
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False
SURF, INK, INK2, MUTE = "#fcfcfb", "#0b0b0b", "#52514e", "#898781"
GAP = "#e34948"
R = ["超R", "大R", "中R", "小R"]
BANDS = [(0, 50), (50, 100), (100, 200), (200, 300), (300, 500), (500, 800), (800, 1300), (1300, 1e9)]
LABELS = ["<\\$50", "\\$50–100", "\\$100–200", "\\$200–300", "\\$300–500", "\\$500–800", "\\$800–1300", "\\$1300+"]
CAT = [("福箱", "#2a78d6"), ("弹弹乐", "#eb6834"), ("大富翁", "#1baf7a"), ("猜酒杯/扭蛋", "#4a3aa7"), ("通行证", "#e0a91b"),
       ("皮肤外显直售", "#a8326e"), ("预购", "#0f8f8f"), ("每日礼包", "#8c6d4f"), ("其他", "#b9b8b0")]
COL = dict(CAT)


def cat_of(md):
    if md.startswith("万圣福箱"): return "福箱"
    if md.startswith("阿迪娜弹弹乐"): return "弹弹乐"
    if md.startswith("航海之路"): return "大富翁"
    if md.startswith("船长的酒窖") or md == "万圣扭蛋机": return "猜酒杯/扭蛋"
    if "通行证" in md or md == "星光集结": return "通行证"
    if "典藏" in md or md.startswith("万圣魔女·哈妮") or md == "万圣之约": return "皮肤外显直售"
    if md == "万圣预购": return "预购"
    if md == "万圣每日礼包": return "每日礼包"
    return "其他"


D = json.load(open("q20_hw.json", encoding="utf-8"))
rr = lambda r: "小R" if r == "非R" else r
RB = {x["uid"]: rr(x["rb"]) for x in D["user"]}
SP = {x["uid"]: float(x["rev"]) for x in D["user"]}
UM = C.defaultdict(C.Counter)
for x in D["user_mod"]:
    UM[x["uid"]][cat_of(x["md"] or "其他")] += float(x["rev"])
assert abs(sum(sum(v.values()) for v in UM.values()) - sum(SP.values())) < 1, "模块合计≠节日花费"


def band_of(v):
    for i, (a, b) in enumerate(BANDS):
        if a <= v < b:
            return i
    return len(BANDS) - 1


def pos_of(val):
    for i, (a, b) in enumerate(BANDS):
        if a <= val < b:
            b2 = b if b < 1e8 else 2600
            return min(i - 0.5 + (val - a) / (b2 - a), 7.42)
    return 7.42


# cell[(r, band)] = (人数, 总花费, Counter(模块→花费))
cell = C.defaultdict(lambda: [0, 0.0, C.Counter()])
for u, s in SP.items():
    c = cell[(RB[u], band_of(s))]
    c[0] += 1; c[1] += s; c[2].update(UM[u])
OUTTXT = []

if __name__ == "__main__":
    fig = plt.figure(figsize=(18, 22), facecolor=SURF)
    fig.text(0.045, 0.985, "万圣付费面·按模块：每个 R 级在每个花费区间的钱花在哪（截至 北京 11-02 08:00，节日 11-07 才结束）",
             fontsize=20, color=INK, weight="bold")
    fig.text(0.045, 0.972, "每个 R 级一张。面积＝这一层的万圣节日付费玩家在各花费区间的人数（深蓝=付得起、灰=付不起，红色竖虚线=这一层的节日花费中位数）\n"
             "每个区间上方的条＝落在这个区间的玩家，节日花费按模块的构成（100% 堆叠，同一模块全图同色）；条上写占比最高的模块和该区间人均花费；<5 人标「样本少」\n"
             f"（万圣 W1 {D['meta']['servers']} 服，北京 10-16 15:46 起，R 级=10-15 快照；小R 含非R；模块=日报 PACK_OVERRIDE 并大类；累充/挚礼无付费包，不成模块）",
             fontsize=12, color=INK2, va="top", linespacing=1.5)
    H = 0.230; y_top = 0.925
    for ri, r in enumerate(R):
        v = np.array([s for u, s in SP.items() if RB[u] == r]); n = len(v); med = np.median(v)
        base = y_top - (ri + 1) * H
        ax = fig.add_axes([0.06, base + 0.03, 0.92, H - 0.07], facecolor=SURF)
        cnt = [cell[(r, i)][0] for i in range(8)]
        top = max(cnt)
        xm = pos_of(med)
        xx = np.linspace(-0.5, 7.5, 801)
        yy = np.interp(xx, np.arange(8), cnt)
        ax.fill_between(xx, yy, where=xx <= xm, color="#2a78d6", alpha=0.22, lw=0, zorder=1)
        ax.fill_between(xx, yy, where=xx >= xm, color="#c3c2b7", alpha=0.40, lw=0, zorder=1)
        ax.plot(xx, yy, color="#52514e", lw=2, zorder=2)
        for i, c in enumerate(cnt):
            ax.text(i, -top * 0.02, f"{c}人", ha="center", va="top", fontsize=11, color=MUTE)
        ax.axvline(xm, color=GAP, lw=2.2, ls=(0, (6, 3)), zorder=3)
        ax.text(xm - 0.05, top * 2.62, "← 付得起", ha="right", va="top", fontsize=13, color=GAP, weight="bold")
        ax.text(xm + 0.05, top * 2.62, f"付不起 →（中位 \\${med:,.0f}）", ha="left", va="top", fontsize=13, color=GAP, weight="bold")
        y0, y1 = top * 1.08, top * 2.08          # 堆叠条的纵向区间（固定在面积上方）
        for i in range(8):
            k, tot, mods = cell[(r, i)]
            if k < 5:
                ax.text(i, (y0 + y1) / 2, "样本少" + (f"\n（{k}人）" if k else ""), ha="center", va="center", fontsize=12, color=MUTE, weight="bold")
                OUTTXT.append(f"{r} {LABELS[i]}: {k}人 样本少")
                continue
            yb = y0
            for nm, col in CAT:
                sh = mods.get(nm, 0) / tot
                if sh <= 0:
                    continue
                hgt = (y1 - y0) * sh
                ax.add_patch(Rectangle((i - 0.27, yb), 0.54, hgt, fc=col, ec=SURF, lw=0.8, zorder=4))
                if sh >= 0.12:
                    ax.text(i, yb + hgt / 2, f"{nm} {sh:.0%}", ha="center", va="center", fontsize=9,
                            color="white" if nm != "其他" else INK, weight="bold", zorder=5)
                yb += hgt
            tm, tv = mods.most_common(1)[0]
            ax.text(i, y1 + top * 0.04, f"最高 {tm} {tv / tot:.0%}\n人均 \\${tot / k:,.0f}", ha="center", va="bottom", fontsize=10.5,
                    color=INK, weight="bold", zorder=5, linespacing=1.3)
            OUTTXT.append(f"{r} {LABELS[i]}: {k}人 人均${tot / k:,.0f} | " + " · ".join(f"{a} {b / tot:.0%}" for a, b in mods.most_common()))
        ax.set_xlim(-0.5, 7.5); ax.set_ylim(-top * 0.12, top * 2.66)
        ax.set_xticks(range(8)); ax.set_xticklabels(LABELS, fontsize=13, color=INK)
        ax.tick_params(axis="x", length=0, pad=22)
        ax.set_yticks([])
        for sp in ["top", "right", "left"]:
            ax.spines[sp].set_visible(False)
        ax.spines["bottom"].set_color("#c3c2b7"); ax.spines["bottom"].set_position(("data", 0))
        ax.text(-0.5, top * 2.74, r, fontsize=20, weight="bold", color=INK, va="bottom")
        ax.text(-0.1, top * 2.75, f"节日付费 {n} 人", fontsize=13, color=INK2, va="bottom")
    lx, ly = 0.045, 0.01
    for lab, col in CAT:
        fig.patches.append(FancyBboxPatch((lx, ly - 0.004), 0.016, 0.009, boxstyle="round,pad=0.001",
                                          fc=col, ec=col, lw=1.2, transform=fig.transFigure, figure=fig))
        fig.text(lx + 0.02, ly, lab, fontsize=11, color=INK2, va="center"); lx += 0.03 + 0.0095 * len(lab)
    fig.savefig("外显线付费面_万圣_按模块_20261102.png", dpi=130, facecolor=SURF)
    open("按模块_区间构成.txt", "w", encoding="utf-8").write("\n".join(OUTTXT))
    print("\n".join(OUTTXT))
