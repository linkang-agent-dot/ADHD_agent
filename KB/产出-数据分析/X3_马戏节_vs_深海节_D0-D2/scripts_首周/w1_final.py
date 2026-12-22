# -*- coding: utf-8 -*-
"""汇总 SRV59 同口径主结论 + 87服实际盘子，输出核对表。"""
import json
B = r"C:/Users/linkang/AppData/Local/Temp/claude/C--Users-linkang/e8a77ce2-b352-480f-88f3-6ed3d4e973cd/scratchpad/"
raw = json.load(open(B + "w1_raw.json", encoding="utf-8"))
c59 = json.load(open(B + "w1_srv59.json", encoding="utf-8"))
c59h = json.load(open(B + "w1_srv59_half.json", encoding="utf-8"))
dh = json.load(open(B + "w1_half.json", encoding="utf-8"))["deepsea"]
D = raw["deepsea"]

L = []
cp, dp = c59["payers"], D["overall"]["payers"]
L.append("========== 主口径：共同 SRV59 服段 · D0-D6 ==========")
L.append(f"付费人数 马 {cp} / 深 {dp}      DAU去重 马 {c59h['dau_uniq']} / 深 {D['dau_uniq']}")
L.append(f"总流水   马 {c59['total_rev']:,.0f} / 深 {D['overall']['total_rev']:,.0f}")
L.append(f"节日流水 马 {c59['fest_rev']:,.0f} / 深 {D['overall']['fest_rev']:,.0f}  ({c59['fest_rev']/D['overall']['fest_rev']-1:+.1%})")
L.append(f"节日付费玩家ARPU 马 {c59['fest_rev']/cp:.2f} / 深 {D['overall']['fest_rev']/dp:.2f}  ({(c59['fest_rev']/cp)/(D['overall']['fest_rev']/dp)-1:+.1%})")
L.append(f"节日渗透率 马 {c59['fest_payers']/cp:.2%} / 深 {D['overall']['fest_payers']/dp:.2%}")
L.append(f"节日ARPPU  马 {c59['fest_rev']/c59['fest_payers']:.2f} / 深 {D['overall']['fest_rev']/D['overall']['fest_payers']:.2f}")
L.append(f"总付费率(/DAU) 马 {cp/c59h['dau_uniq']:.2%} / 深 {dp/D['dau_uniq']:.2%}")
L.append(f"节日占总流水 马 {c59['fest_rev']/c59['total_rev']:.1%} / 深 {D['overall']['fest_rev']/D['overall']['total_rev']:.1%}")
L.append(f"上线前7日拉升 马 {c59['total_rev']/c59h['baseline_agg']['total_rev']-1:+.1%} (基线干净) / "
         f"深 {D['overall']['total_rev']/D['baseline_agg']['total_rev']-1:+.1%} (基线=世界杯D0-D6, 不可用)")
L.append("")
FAMS = ["通行证线", "开箱线", "大富翁线", "每日礼包", "存钱罐", "拜访礼包", "装饰礼包", "节日周卡"]
L.append(f"{'族':<10}{'马ARPU':>8}{'深ARPU':>8}{'Δ%':>7}{'ARPU差':>8} | {'马付费率':>8}{'深付费率':>8} | {'马ARPPU':>8}{'深ARPPU':>8}")
fam_rows = []
for f in FAMS:
    a = c59["fam"].get(f, {"buyers": 0, "rev": 0.0})
    b = D["families"].get(f, {"buyers": 0, "rev": 0.0})
    ca, da = a["rev"] / cp, b["rev"] / dp
    cr, dr = a["buyers"] / cp, b["buyers"] / dp
    cpp = a["rev"] / a["buyers"] if a["buyers"] else 0
    dpp = b["rev"] / b["buyers"] if b["buyers"] else 0
    chg = f"{ca/da-1:+.0%}" if da else "NEW"
    fam_rows.append({"fam": f, "c_arpu": ca, "d_arpu": da, "delta": ca - da, "c_rate": cr, "d_rate": dr,
                     "c_arppu": cpp, "d_arppu": dpp, "c_rev": a["rev"], "d_rev": b["rev"],
                     "c_buyers": a["buyers"], "d_buyers": b["buyers"]})
    L.append(f"{f:<10}{ca:>8.2f}{da:>8.2f}{chg:>7}{ca-da:>+8.2f} | {cr:>8.2%}{dr:>8.2%} | {cpp:>8.2f}{dpp:>8.2f}")
L.append(f"{'合计':<10}{sum(r['c_arpu'] for r in fam_rows):>8.2f}{sum(r['d_arpu'] for r in fam_rows):>8.2f}"
         f"{'':>7}{sum(r['delta'] for r in fam_rows):>+8.2f}")
L.append("")
L.append("子模块（马戏@59服 · 整周）")
for m, v in sorted(c59h["subs_week"].items(), key=lambda t: -t[1]["rev"]):
    L.append(f"  {m:<14} rev={v['rev']:>8.0f} buyers={v['buyers']:>4} ARPU={v['rev']/cp:>6.2f} 率={v['buyers']/cp:>6.2%} ARPPU={v['rev']/max(v['buyers'],1):>7.2f}")
L.append("")
L.append("========== 半周拆解（同 SRV59 口径）==========")
half_rows = {}
for h, lbl in (("H1", "前半周 D0-D3"), ("H2", "后半周 D4-D6")):
    cc, dd = c59h[h], dh[h]
    cpp_, dpp_ = cc["payers"], dd["payers"]
    ct = sum(v["rev"] for v in cc["fam"].values()) / cpp_
    dt = sum(v["rev"] for v in dd["fam"].values()) / dpp_
    L.append(f"{lbl}: 节日付费玩家ARPU 马 {ct:.2f} / 深 {dt:.2f}  ({ct/dt-1:+.1%})   付费人数 {cpp_}/{dpp_}")
    rows = []
    for f in FAMS:
        a = cc["fam"].get(f, {"buyers": 0, "rev": 0.0}); b = dd["fam"].get(f, {"buyers": 0, "rev": 0.0})
        ca, da = a["rev"] / cpp_, b["rev"] / dpp_
        rows.append({"fam": f, "c": ca, "d": da, "delta": ca - da})
        if a["rev"] or b["rev"]:
            L.append(f"    {f:<10} 马 {ca:>6.2f}  深 {da:>6.2f}  Δ {ca-da:>+6.2f}")
    half_rows[h] = {"c_total": ct, "d_total": dt, "rows": rows, "c_payers": cpp_, "d_payers": dpp_}
L.append("")
L.append("========== 参考：马戏 87 服实际盘子（非对比口径）==========")
C87 = raw["circus"]
L.append(f"付费人数 {C87['overall']['payers']}  节日流水 {C87['overall']['fest_rev']:,.0f}  "
         f"总流水 {C87['overall']['total_rev']:,.0f}  节日付费玩家ARPU {C87['overall']['fest_rev']/C87['overall']['payers']:.2f}")
L.append(f"87服 vs 59服子集 节日ARPU: {C87['overall']['fest_rev']/C87['overall']['payers']:.2f} vs {c59['fest_rev']/cp:.2f} "
         f"→ 新增 28 服(2020-2290)把节日ARPU稀释 {(C87['overall']['fest_rev']/C87['overall']['payers'])/(c59['fest_rev']/cp)-1:+.1%}")

open(B + "final.txt", "w", encoding="utf-8").write("\n".join(L))
json.dump({"fam_rows": fam_rows, "half": half_rows,
           "c59": c59, "c59h": c59h, "deepsea": D, "deepsea_half": dh, "circus87": C87},
          open(B + "report_data.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
