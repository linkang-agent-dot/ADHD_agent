# -*- coding: utf-8 -*-
"""P2 三节日玩法排期热力图（由付费礼包逐日收入还原）：行=玩法(同族礼包合并)，列=节日第几天，色深=当天收入。
竖虚线=第 17 天（留存对比窗口）。数据 p2_schedule.json(q_p2_schedule.py)。运行：python -X utf8 fig_schedule.py"""
import json, os, re, collections as C, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
os.chdir(os.path.dirname(os.path.abspath(__file__)))
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]; plt.rcParams["axes.unicode_minus"] = False
MERGE = [("斗士抽奖", "斗士抽奖GACHA"), ("掉落", "掉落合成"), ("猜酒杯", "猜酒杯"), ("挖孔", "挖孔"), ("老虎机", "老虎机"),
         ("深海探宝", "深海探宝"), ("云上探宝", "云上探宝"), ("节日挖矿", "节日挖矿(关卡)"), ("限时抢购", "限时抢购"),
         ("大富翁", "大富翁(普通/异族/复活节)"), ("贬值转盘", "贬值转盘"), ("海战棋", "海战棋"), ("宴会", "节日宴会"),
         ("机甲GACHA", "机甲GACHA"), ("一番赏", "一番赏GACHA"), ("组件GACHA", "组件GACHA"), ("RPG", "RPG随机宝箱"),
         ("对对碰", "对对碰"), ("预购", "预购连锁"), ("卡册", "卡册/集卡"), ("5星卡", "卡册/集卡"), ("竞猜", "世界杯竞猜"),
         ("许愿", "装饰许愿"), ("省省卡", "省省卡"), ("英雄连锁", "英雄连锁"), ("团购", "礼包团购"), ("竞速", "漫游竞速赛")]
def fam(nm):
    for k, v in MERGE:
        if k in nm: return v
    return None   # BP/通行证/头像框/行军特效/表情等非深度玩法不画
D = json.load(open("p2_schedule.json", encoding="utf-8"))
order = ["音乐节", "7月节", "周年庆"]
fig, axes = plt.subplots(3, 1, figsize=(17, 21), facecolor="#fcfcfb", gridspec_kw={"height_ratios": [1, 1, 1.15]})
fig.text(0.04, 0.99, "P2 节日玩法排期（由付费礼包逐日收入还原）：音乐节 vs 7月节 vs 周年庆", fontsize=20, weight="bold", va="top")
fig.text(0.04, 0.973, "行＝玩法（同族礼包合并，BP/通行证/头像框/行军特效等不画）；格子色越深＝当天该玩法收入越高（每个节日各自按自己最高格归一）；右侧＝全窗收入 / 其中超R收入。\n"
         r"超R＝节前 90 天全游戏付费 ≥$5,000。红虚线＝第 17 天（留存对比用的窗口）。iap_type「混合-节日活动」，pay_price，北京时间。",
         fontsize=11.5, color="#52514e", va="top", linespacing=1.6)
for ax, f in zip(axes, order):
    v = D[f]; n = v["days"]
    M = C.defaultdict(lambda: np.zeros(n)); tot = C.Counter(); sc = C.Counter()
    for r in v["rows"]:
        k = fam(r["nm"])
        if not k: continue
        d = int(r["dd"])
        if 0 <= d < n: M[k][d] += float(r["s"])
        tot[k] += float(r["s"]); sc[k] += float(r["sc"])
    rows = [k for k, _ in tot.most_common(13)]
    Z = np.array([M[k] for k in rows]); Z = Z / Z.max()
    ax.imshow(Z, aspect="auto", cmap="Blues", vmin=0, vmax=0.6, interpolation="nearest")
    ax.set_yticks(range(len(rows))); ax.set_yticklabels(rows, fontsize=12)
    ax.set_xticks(range(0, n, 2)); ax.set_xticklabels([f"D{i}" for i in range(0, n, 2)], fontsize=10)
    ax.axvline(16.5, color="#e34948", ls="--", lw=2)
    for i, k in enumerate(rows):
        ax.text(n - 0.3, i, rf"  \${tot[k]/1e4:.1f}万 / 超R \${sc[k]/1e4:.1f}万", va="center", ha="left", fontsize=10.5, color="#0b0b0b")
    ax.set_xlim(-0.5, n - 0.5)
    ax.set_title(f"{f}（{v['d0']} 起 {n} 天）", loc="left", fontsize=16, weight="bold")
    for s in ax.spines.values(): s.set_visible(False)
plt.tight_layout(rect=(0, 0, 0.86, 0.955))
plt.savefig("P2节日玩法排期_音乐节vs7月节vs周年庆_20261103.png", dpi=120)
print("ok")
