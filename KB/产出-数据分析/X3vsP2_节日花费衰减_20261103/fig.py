# -*- coding: utf-8 -*-
"""X3 万圣 vs P2 最近三节日（音乐节/周年庆/7月节）前 17 天：节日花费「留存曲线」叠图。
纵轴＝这一层节日付费玩家里，节日花费 ≥ 横轴金额的占比；分层＝节前 90 天全游戏付费（两游戏同一套美元门槛）。
不分模块、不标外显。数据：x3.json(q_x3.py) + p2.json(q_p2.py)。运行：python -X utf8 fig.py"""
import json, os, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
os.chdir(os.path.dirname(os.path.abspath(__file__)))
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]; plt.rcParams["axes.unicode_minus"] = False
P2 = json.load(open("p2.json", encoding="utf-8")); E = P2["edges"]
TH = E[1:] + [2000]                                   # 留存门槛
R = ["超R", "大R", "中R", "小R", "全部"]
DEF = {"超R": r"节前90天 ≥\$5,000", "大R": r"\$2,000–5,000", "中R": r"\$300–2,000", "小R": r"<\$300", "全部": "全部节日付费玩家"}
tier = lambda p: "超R" if p >= 5000 else "大R" if p >= 2000 else "中R" if p >= 300 else "小R"
x3 = {r: [] for r in R}
for x in json.load(open("x3.json", encoding="utf-8"))["rows"]:
    v = float(x["rev"])
    if v > 0:
        x3[tier(float(x["pre"]))].append(v); x3["全部"].append(v)
def surv_x3(r):
    v = np.array(x3[r]); return len(v), [(v >= t).mean() * 100 for t in TH]
def surv_p2(f, r):
    rows = P2["data"][f]; cnt = np.zeros(len(E))
    for x in rows:
        if r in ("全部", x["t"]): cnt[int(x["b"])] += int(x["n"])
    n = cnt.sum(); out = []
    for t in TH:
        if t in E: out.append(cnt[E.index(t):].sum() / n * 100)
        else: out.append(np.nan)                        # $2000 P2 侧无此边界
    return int(n), out
COL = {"音乐节": "#e34948", "周年庆": "#eb6834", "7月节": "#9a6a2f"}
fig, axes = plt.subplots(5, 1, figsize=(15, 26), facecolor="#fcfcfb")
fig.text(0.05, 0.988, "节日花费留存：X3 万圣 vs P2 最近三个节日（都取开场后前 17 天）", fontsize=21, weight="bold")
fig.text(0.05, 0.979, "纵轴＝这一层节日付费玩家里，节日花费 ≥ 横轴金额的人占几成；曲线越平＝越多人继续往上花。分层＝节前 90 天全游戏付费，两个游戏用同一套美元门槛（P2 没有官方 R 级表）。\n"
         "X3＝万圣 W1 102 服，北京 10-16 15:46 起 17 天，节日礼包白名单；P2＝全服，iap_type「混合-节日活动」（含 BP/挖矿），pay_price。不分模块、不标外显。",
         fontsize=11.5, color="#52514e", va="top", linespacing=1.6)
xs = np.arange(len(TH)); lab = [rf"≥\${t:,}" for t in TH]
for ax, r in zip(axes, R):
    ax.set_facecolor("#fcfcfb")
    n3, s3 = surv_x3(r)
    ax.fill_between(xs, s3, color="#2a78d6", alpha=0.22, lw=0)
    ax.plot(xs, s3, color="#2a78d6", lw=3.2, marker="o", label=f"X3 万圣（{n3}人）")
    for i, v in enumerate(s3):
        ax.text(i, v + 2.5, f"{v:.0f}%", ha="center", color="#1c5cab", fontsize=11, weight="bold")
    for f, c in COL.items():
        n2, s2 = surv_p2(f, r)
        ax.plot(xs[:-1], s2[:-1], color=c, lw=2, ls="--", marker="s", ms=5, label=f"P2 {f}（{n2}人）")
    ax.set_title(f"{r}　{DEF[r]}", loc="left", fontsize=16, weight="bold")
    ax.set_xticks(xs); ax.set_xticklabels(lab, fontsize=12); ax.set_ylim(0, 108); ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_yticklabels([f"{v}%" for v in [0, 25, 50, 75, 100]], color="#898781")
    ax.grid(axis="y", color="#e1e0d9"); [ax.spines[s].set_visible(False) for s in ("top", "right")]
    ax.legend(loc="upper right", fontsize=11, frameon=False)
plt.tight_layout(rect=(0, 0, 1, 0.965))
plt.savefig("节日花费留存_X3万圣vsP2近三节_17天_20261103.png", dpi=130)
# 文字版
for r in R:
    n3, s3 = surv_x3(r); print(f"\n{r} X3({n3}) " + " ".join(f"{t}:{v:.0f}" for t, v in zip(TH, s3)))
    for f in COL:
        n2, s2 = surv_p2(f, r); print(f"   P2{f}({n2}) " + " ".join(f"{t}:{v:.0f}" for t, v in zip(TH[:-1], s2[:-1])))
