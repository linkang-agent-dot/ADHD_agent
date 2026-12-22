# -*- coding: utf-8 -*-
r"""周年 vs 万圣 外显付费面对照简表（写进 README）。
周年：..\X3_周年庆_付费结构_20260923\q20_full.json（每人节日花费+R级，96 服，09-04~10-05 全程）+ q22_anniv_union.json（获得者 uid）。
万圣：q20_hw.json（102 服，10-16 15:46 ~ 11-02 08:00 北京，未结束）。
获取率＝该层节日付费玩家里拿到≥1件节日外显的占比（分子只算付费玩家，故 ≤100%；单件图上的「拿到 X%」分子含非付费者）。
运行：python -X utf8 compare_周年vs万圣.py"""
import json, os, collections as C, statistics as st
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import importlib.util
spec = importlib.util.spec_from_file_location("f", "fig_外显付费面_万圣.py"); f = importlib.util.module_from_spec(spec); spec.loader.exec_module(f)
rr = lambda r: "小R" if r == "非R" else r
R = ["超R", "大R", "中R", "小R"]
A = json.load(open(r"..\X3_周年庆_付费结构_20260923\q20_full.json", encoding="utf-8"))
AU = json.load(open("q22_anniv_union.json", encoding="utf-8"))["rows"]
H = json.load(open("q20_hw.json", encoding="utf-8"))
A_SOLID = {"返场·月影华裳", "直售·赛米拉", "直售·黑潮舰长", "传说(凌霜+柳柳)", "至尊(凌霜+柳柳)"}
H_SOLID = {"哈妮典藏·万圣魔女", "露娜典藏·亡灵花祭", "预购·南瓜灯岬主城", "万圣之约·南瓜糖果屋", "夜玫瑰私密·玫瑰私语", "阿迪娜私密·午夜猎痕"}
# 周年图上的外显所在区间（fig_外显付费面_全程.py ITEMS 有内容的档：0,1,2,3,5,7；4=$300–500、6=$800–1300 空档）
A_BANDS = {0: "月影$49.99", 1: "赛米拉/黑潮$99.99", 2: "月影三档$149.97·主城≈$180", 3: "航迹≈$240·行军≈$264", 5: "传说≈$800", 7: "至尊$1,385+"}
H_BANDS = C.defaultdict(list)
for it in f.ITEMS:
    H_BANDS[f.band_of(it[0])].append(it[2].split("(")[0])


def stats(users, got_any, got_solid):
    out = {}
    for r in R:
        us = [x for x in users if rr(x["rb"]) == r]
        ids = {x["uid"] for x in us}
        out[r] = (len(us), st.median(float(x["rev"]) for x in us), len(ids & got_any) / len(us), len(ids & got_solid) / len(us))
    return out


a = stats(A["user"], {x["uid"] for x in AU}, {x["uid"] for x in AU if x["g"] in A_SOLID})
h = stats(H["user"], {x["uid"] for x in H["items"]}, {x["uid"] for x in H["items"] if x["g"] in H_SOLID})
L = ["| R级 | 节日付费人数 周年→万圣 | 花费中位 周年→万圣 | 外显获取率(任意) 周年→万圣 | 付费直达获取率 周年→万圣 |", "|---|---|---|---|---|"]
for r in R:
    L.append(f"| {r} | {a[r][0]} → {h[r][0]} | \\${a[r][1]:,.0f} → \\${h[r][1]:,.0f} | {a[r][2]:.0%} → {h[r][2]:.0%} | {a[r][3]:.0%} → {h[r][3]:.0%} |")
L += ["", "| 花费区间 | 周年 有无外显 | 万圣 有无外显 |", "|---|---|---|"]
for i, lab in enumerate(["<$50", "$50–100", "$100–200", "$200–300", "$300–500", "$500–800", "$800–1300", "$1300+"]):
    hb = H_BANDS.get(i)
    L.append(f"| {lab} | {A_BANDS.get(i, '**空档**')} | {' / '.join(hb) if hb else '**空档**'} |")
# 每个 R 级在各区间的人数（万圣），给读法用
L += ["", "万圣各区间人数（超R/大R/中R/小R）："]
for i, (lo, hi) in enumerate(f.BANDS):
    L.append(f"- {lo}–{hi if hi < 1e8 else '+'}: " + " / ".join(str(sum(1 for x in H['user'] if rr(x['rb']) == r and lo <= float(x['rev']) < hi)) for r in R))
txt = "\n".join(L)
open("compare_周年vs万圣.txt", "w", encoding="utf-8").write(txt)
print(txt)
