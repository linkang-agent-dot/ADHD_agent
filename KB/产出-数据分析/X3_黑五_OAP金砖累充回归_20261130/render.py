"""gt_<mode>.json → 报告 HTML + rendered_<mode>.json（审计用的关键数）+ README.md。只读 JSON，不再算任何口径。
用法：python render.py [stage|full]
"""
import sys, os, json, html
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
MODE = sys.argv[1] if len(sys.argv) > 1 else "stage"
g = json.load(open(os.path.join(HERE, f"gt_{MODE}.json"), encoding="utf-8"))
L, GPU, TH, RW = g["L"], g["GPU"], g["TH"], g["RW"]
S, A, net, did, reb, inc = g["summary"], g["summary"]["A"], g["net"], g["did"], g["rebate"], g["incident"]
BL = ["B1", "B2", "B3", "B4"]
BNAME = {"B1": "前一周", "B2": "前两周", "B3": "万圣同周期", "B4": "28天长基线"}
END_LABEL = "11-29" if MODE == "stage" else "12-06"
TITLE = f"X3 黑五 OAP 网页金砖累充回归（{'阶段版·截至11-29' if MODE == 'stage' else '整期版·截至12-06'}）"
R = {}  # 渲染出去的关键数 → rendered.json（audit.py 用 gt 重算比对）


def usd(x, k=None, sign=False):
    s = f"{'+' if sign and x >= 0 else ''}{'-' if x < 0 else ''}${abs(x):,.0f}"
    if k: R[k] = round(x, 0)
    return s


def pct(x, k=None, sign=True):
    if k: R[k] = round(x * 100, 1)
    return f"{'+' if sign and x >= 0 else ''}{x * 100:.1f}%"


def num(x, k=None, d=0):
    if k: R[k] = round(x, d)
    return f"{x:,.{d}f}"


rng = lambda key: (min(net[b][key] for b in BL), max(net[b][key] for b in BL))
shift_rng = (min(did[b]["shift_total"] for b in BL), max(did[b]["shift_total"] for b in BL))
B4 = S["B4"]; n4 = net["B4"]; d4 = did["B4"]

# ---------------- SVG 小工具（单轴、细柱、<title> 悬停） ----------------
C1, C2, C3 = "var(--s1)", "var(--s2)", "var(--muted)"


def bars(groups, series, colors, w=760, h=240, fmt=lambda v: f"{v:,.0f}", ymax=None, label_every=1, hl=None):
    """groups: [label]; series: [(name, [values])]"""
    pad_l, pad_b, pad_t = 56, 34, 14
    ymax = ymax or max(max(v for v in s[1] if v is not None) for s in series) * 1.12
    pw, ph = w - pad_l - 10, h - pad_b - pad_t
    gw = pw / len(groups); bw = max(3, min(26, (gw - 6) / len(series) - 2))
    out = [f'<svg viewBox="0 0 {w} {h}" role="img" class="chart">']
    for i in range(5):
        y = pad_t + ph - ph * i / 4
        out.append(f'<line x1="{pad_l}" x2="{w - 10}" y1="{y:.1f}" y2="{y:.1f}" class="grid"/>'
                   f'<text x="{pad_l - 6}" y="{y + 4:.1f}" class="ax" text-anchor="end">{fmt(ymax * i / 4)}</text>')
    for gi, lab in enumerate(groups):
        x0 = pad_l + gi * gw + (gw - len(series) * (bw + 2)) / 2
        if hl and hl(gi):
            out.append(f'<rect x="{pad_l + gi * gw:.1f}" y="{pad_t}" width="{gw:.1f}" height="{ph}" class="hl"/>')
        for si, (nm, vals) in enumerate(series):
            v = vals[gi]
            if v is None: continue
            bh = ph * v / ymax; x = x0 + si * (bw + 2); y = pad_t + ph - bh
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{max(bh, 0.5):.1f}" rx="2" fill="{colors[si]}">'
                       f'<title>{html.escape(lab)} · {html.escape(nm)}：{fmt(v)}</title></rect>')
        if gi % label_every == 0:
            out.append(f'<text x="{pad_l + gi * gw + gw / 2:.1f}" y="{h - 14}" class="ax" text-anchor="middle">{html.escape(lab)}</text>')
    out.append("</svg>")
    leg = "".join(f'<span class="lg"><i style="background:{colors[i]}"></i>{html.escape(s[0])}</span>' for i, s in enumerate(series))
    return f'<div class="legend">{leg}</div>' + "".join(out)


def table(head, rows, cls=""):
    th = "".join(f"<th>{h}</th>" for h in head)
    tb = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>'


def box(kind, text): return f'<div class="{kind}">{text}</div>'
def src(a, b, c): return f'<p class="src">来源：①{a}　②{b}　③{c}</p>'


def capsule(cid, views):
    btn = "".join(f'<button class="cap{" on" if i == 0 else ""}" data-g="{cid}" data-v="{i}">{html.escape(n)}</button>' for i, (n, _) in enumerate(views))
    body = "".join(f'<div class="view" data-g="{cid}" data-v="{i}"{"" if i == 0 else " hidden"}>{c}</div>' for i, (_, c) in enumerate(views))
    return f'<div class="caps">{btn}</div>{body}'


# ---------------- 首页：大白话 + 有vs基线 + 五列净增表 ----------------
lo, hi = rng("net_total"); alo, ahi = rng("after_shift_total"); plo, phi = rng("lift_adj")
sh_lo = min(did[b]["shift_total"] / net[b]["net_total"] for b in BL); sh_hi = max(did[b]["shift_total"] / net[b]["net_total"] for b in BL)
dly = lambda tot: f"{usd(tot)}（日均 {usd(tot / L)}/天）"
ecut = g["params"]["E"][5:16]
plain = (f"<b>做了什么：</b>11-23 起在网页金砖商城开「买金砖攒档位、最高返 20%」的累充（12 档，$1~$1,000）。"
         f"<b>发生了什么：</b>（<a href='#c1'>第一章</a>）前 7 天网页买金砖 {usd(A['gold_total'], 'A_gold_total')}（日均 {usd(A['gold_daily'], 'A_gold_daily')}），"
         f"比没活动时（28 天长基线，已按黑五大盘涨跌调整）多 {pct(n4['lift_adj'], 'B4_lift_adj')}，多出 {usd(n4['net_total'], 'B4_net_total')}；"
         f"买金砖的人 {num(A['gold_buyers'], 'A_buyers')} 人，比平时多 {pct(A['gold_buyers'] / B4['gold_buyers'] - 1, 'B4_buyers_lift')}。"
         f"<b>赚没赚：</b>多出来的钱里有 {pct(sh_lo, None, False)}~{pct(sh_hi, None, False)}（主口径 {pct(d4['shift_total'] / n4['net_total'], 'B4_shift_share', False)}）是同一批玩家把原本在游戏内（应用商店 + 网页收银台礼包）付的钱搬到了网页金砖商城（约 {usd(d4['shift_total'], 'B4_shift')}，<a href='#c2'>第二章</a>），"
         f"扣掉后真正多赚 {usd(n4['after_shift_total'], 'B4_after_shift')}（四档基线区间 {usd(alo)}~{usd(ahi)}），"
         f"另送出返利 {usd(reb['due_usd'], 'due_usd')}（赠送的金砖，不计成本）（{num(reb['due_gold'], 'due_gold')} 金砖，<a href='#c3'>第三章</a>）。"
         f"<b>一句判词：</b>拉网页渠道有效、按到手收入算是赚的：按公开费率（商店抽成 30%、网页手续费约 4%），7 天多到手约 $3.3k~9.5k（主口径 $5.4k，日均约 $770），一半以上来自付费挪到网页后省下的渠道费，真正新增的现金不多。返利是赠送的金砖，不计成本。")

R["A_payers"] = A["payers"]
yes_no = table(
    ["指标", "有活动（本期 7 天）", "没活动（28 天长基线·折 7 天）", "提升 %", "四档基线区间"],
    [["网页买金砖收入", dly(A["gold_total"]), f"{usd(B4['gold_total'], 'B4_gold_total')}（日均 {usd(B4['gold_daily'], 'B4_gold_daily')}/天）", pct(A["gold_total"] / B4["gold_total"] - 1, "lift_rev"),
      f"{pct(min(A['gold_daily'] / S[b]['gold_daily'] - 1 for b in BL))}~{pct(max(A['gold_daily'] / S[b]['gold_daily'] - 1 for b in BL))}（未调大盘）"],
     ["同上·按黑五大盘调整后", dly(A["gold_total"]), f"{usd(n4['exp_daily'] * L, 'B4_exp_total')}（日均 {usd(n4['exp_daily'])}/天）", pct(n4["lift_adj"]), f"{pct(plo)}~{pct(phi)}"],
     ["买金砖人数", num(A["gold_buyers"]), num(B4["gold_buyers"], "B4_buyers", 1), pct(A["gold_buyers"] / B4["gold_buyers"] - 1),
      f"{pct(min(A['gold_buyers'] / S[b]['gold_buyers'] - 1 for b in BL))}~{pct(max(A['gold_buyers'] / S[b]['gold_buyers'] - 1 for b in BL))}"],
     ["购买率（÷全游戏真金付费人数）", pct(A["gold_buy_rate"], "A_rate", False), pct(B4["gold_buy_rate"], "B4_rate", False), pct(A["gold_buy_rate"] / B4["gold_buy_rate"] - 1),
      f"{pct(min(A['gold_buy_rate'] / S[b]['gold_buy_rate'] - 1 for b in BL))}~{pct(max(A['gold_buy_rate'] / S[b]['gold_buy_rate'] - 1 for b in BL))}"],
     ["占全游戏真金收入", pct(A["gold_share"], "A_share", False), pct(B4["gold_share"], "B4_share", False), pct(A["gold_share"] / B4["gold_share"] - 1),
      f"{pct(min(A['gold_share'] / S[b]['gold_share'] - 1 for b in BL))}~{pct(max(A['gold_share'] / S[b]['gold_share'] - 1 for b in BL))}"],
     ["付费玩家 ARPU（网页金砖 ÷ 付费人数）", f"${A['arpu']:.2f}", f"${B4['arpu']:.2f}", pct(A["arpu"] / B4["arpu"] - 1),
      f"{pct(min(A['arpu'] / S[b]['arpu'] - 1 for b in BL))}~{pct(max(A['arpu'] / S[b]['arpu'] - 1 for b in BL))}"]])

five_rows = [
    ["净增显著", "网页买金砖·调整后净增（主口径 28 天长基线）",
     f"{num(A['gold_orders'])} 单 / {num(A['gold_buyers'])} 人 / {usd(A['gold_total'])}（日均 {usd(A['gold_daily'])}）",
     f"{usd(n4['exp_daily'] * L)}→{usd(A['gold_total'])}，{pct(n4['lift_adj'])}，净增 {usd(n4['net_total'])}（日均 {usd(n4['net_daily'], 'B4_net_daily')}）",
     f"四档基线调整后净增 {usd(lo)}~{usd(hi)}（日均 {usd(lo / L)}~{usd(hi / L)}），结论不随基线翻号"]]
for b in BL:
    x = net[b]
    five_rows.append(["拆基线", f"对照 {BNAME[b]}（{g['win_labels'][b].split('（')[0]}）",
                      f"基线日均 {usd(x['base_daily'])}；大盘系数 ×{x['k']:.3f}",
                      f"{usd(x['exp_daily'] * L)}→{usd(A['gold_total'])}，{pct(x['lift_adj'])}，净增 {usd(x['net_total'], f'{b}_net_total')}（日均 {usd(x['net_daily'], f'{b}_net_daily')}）",
                      f"不调大盘 {pct(x['lift_raw'])}；只用应用商店 IAP 算系数时日均净增 {usd(x['net_daily_iapk'])}"])
five_rows += [
    ["渠道转移", "游戏内付费挪到网页（DID）",
     f"两窗都付费 {num(d4['pop'])} 人，其中网页买家 {num(d4['W']['n'])} 人",
     f"网页买家游戏内日均 ×{d4['W']['r_ingame']:.2f} vs 其他人 ×{d4['N']['r_ingame']:.2f}；挪走 {usd(d4['shift_total'])}（日均 {usd(d4['shift_daily'], 'B4_shift_daily')}）",
     f"四档 {usd(shift_rng[0])}~{usd(shift_rng[1])}（日均 {usd(shift_rng[0] / L)}~{usd(shift_rng[1] / L)}/天）。不算亏：钱还在公司，只是换了渠道（渠道费更低）"],
    ["扣转移后", "真正多赚（净增 − 渠道转移）", "—",
     f"{usd(n4['after_shift_total'])}（日均 {usd(n4['after_shift_daily'], 'B4_after_shift_daily')}）",
     f"四档 {usd(alo)}~{usd(ahi)}（日均 {usd(alo / L)}~{usd(ahi / L)}）" + ("；万圣同周期那档为负，因万圣期间头部游戏内付费偏高" if net["B3"]["after_shift_total"] < 0 else "")],
    ["成本偏高", "返利（应返，按 7 天进度）", f"{num(reb['due_users'])} 人 / {num(reb['due_gold'])} 金砖 / {usd(reb['due_usd'])}（日均 {usd(reb['due_usd'] / L)}/天；人均 ${reb['due_usd_per_user']:.1f}）",
     f"占网页金砖收入 {pct(reb['rate_of_gold'], 'rebate_rate', False)}；窗口内已领 {num(reb['claimed_gold_before_E'], 'claimed_gold_E')} 金砖（{usd(reb['claimed_usd_before_E'], 'claimed_usd_E')}，日均 {usd(reb['claimed_usd_before_E'] / L)}/天）；到数据最新已领 {num(reb['claimed_gold_now'], 'claimed_gold')} 金砖",
     f"每 $1 返利换回毛净增 ${n4['per_due_usd']:.2f}，扣转移后 ${n4['after_shift_per_due_usd']:.2f}（四档 ${min(net[b]['after_shift_per_due_usd'] for b in BL):.2f}~${max(net[b]['after_shift_per_due_usd'] for b in BL):.2f}）"],
    ["主力", "超R 网页买金砖", f"{g['deep']['A']['super_gold_buyers']} 人 / {usd(g['deep']['A']['super_gold_usd'], 'super_gold_usd')}（日均 {usd(g['deep']['A']['super_gold_usd'] / L)}/天）",
     f"前一周 {usd(g['deep']['B1']['super_gold_usd'])}（日均 {usd(g['deep']['B1']['super_gold_usd'] / 7)}）→ 本期 {usd(g['deep']['A']['super_gold_usd'])}（{pct(g['deep']['A']['super_gold_usd'] / g['deep']['B1']['super_gold_usd'] - 1)}）；满档 {g['deep']['A']['reach']['100000']} 人 vs 前三周 {g['deep']['B1']['reach']['100000']}/{g['deep']['B2']['reach']['100000']}/{g['deep']['B3']['reach']['100000']}",
     f"网页内拉深发生了；但超R 全部真金 {dly(g['deep']['A']['super_total_usd'])} 比前一周 {usd(g['deep']['B1']['super_total_usd'])}（日均 {usd(g['deep']['B1']['super_total_usd'] / 7)}）低，全口径拉深判不出（超R 网页买家 {g['deep']['A']['super_gold_buyers']} 人，波动大）"],
    ["覆盖偏窄", "网页收银台礼包（不计累充，单列）", f"{usd(A['gift_total'], 'A_gift_total')}（日均 {usd(A['gift_daily'], 'A_gift_daily')}/天）",
     f"28 天基线 {usd(B4['gift_daily'] * 7)}（日均 {usd(B4['gift_daily'])}）→ {usd(A['gift_total'])}（日均 {usd(A['gift_daily'])}），{pct(A['gift_daily'] / B4['gift_daily'] - 1)}",
     "游戏内买礼包走网页付款，金砖到账后秒扣买包；不进累充进度。同期上涨原因未归因（未验证）"],
]
five = table(["类别", "项目", "实绩（单/人/现金）", "较基线变化（基线→本期、+%、净增 $）", "关键解读"], five_rows, "five")

# ---------------- 第 1 章 净增 ----------------
ser = g["series"]
days = [x["d"][5:] for x in ser]
in_A = lambda i: ser[i]["d"] >= g["params"]["S"][:10]
pre_days = [x for i, x in enumerate(ser) if not in_A(i)]
n_above = sum(1 for i, x in enumerate(ser) if in_A(i) and x["gold"] > max(y["gold"] for y in pre_days if y["dow"] == x["dow"]))
R["n_days_above"] = n_above
daily_chart = bars(days, [("网页买金砖（$/天）", [x["gold"] for x in ser]), ("网页收银台礼包（$/天）", [x["gift"] for x in ser])], [C1, C3],
                   label_every=7, hl=in_A, fmt=lambda v: f"${v / 1000:.1f}k")
base_chart = bars([BNAME[b] for b in BL], [("基线日均", [net[b]["base_daily"] for b in BL]), ("按大盘调整后的期望", [net[b]["exp_daily"] for b in BL]),
                                          ("本期实际", [A["gold_daily"]] * 4)], [C3, C2, C1], fmt=lambda v: f"${v:,.0f}")
k_all_lt1 = all(net[b]["k"] < 1 for b in BL)
k_txt = ("本期大盘比四档基线都弱（四档 k 均 &lt; 1），所以调整后净增比不调还大。" if k_all_lt1 else
         f"四档 k 为 {'/'.join(f'{net[b][chr(107)]:.3f}' for b in BL)}，有的 &gt; 1、有的 &lt; 1，调整方向随基线不同。")
ch1_tab = table(["对照", "窗口", "基线日均", "大盘系数 k（非OAP真金日均 本期÷基线）", "期望日均", "实际日均", "调整后净增 总额（日均）", "不调大盘净增 总额"],
                [[BNAME[b], g["win_labels"][b], usd(net[b]["base_daily"]), f"×{net[b]['k']:.3f}（只看 IAP ×{net[b]['k_iap_only']:.3f}）", usd(net[b]["exp_daily"]),
                  usd(A["gold_daily"]), f"{usd(net[b]['net_total'])}（{usd(net[b]['net_daily'])}）", usd(net[b]["raw_net_total"])] for b in BL])
ch1 = (f'<h2 id="c1">一、净增：网页买金砖多了多少</h2>'
       + box("big", f"调整黑五大盘后，网页买金砖比没活动时多 {pct(plo)}~{pct(phi)}，{L} 天净增 {usd(lo)}~{usd(hi)}（日均 {usd(lo / L)}~{usd(hi / L)}）；四档基线同向，结论稳。<a href='#c1d'>看依据↓</a>")
       + '<span id="c1d"></span>' + capsule("c1", [("逐日序列", daily_chart + box("small", f"阴影 = 活动窗。周一北京 08:00（UTC 日切）本来就有一波网页买币的小时高峰，所以只和整周、同星期几比。活动窗 {L} 天里有 {n_above} 天高于前四周同星期几的最高值。")),
                        ("四档基线", base_chart + ch1_tab + box("small", f"大盘系数 = 同窗口全服「非 OAP 真金」（应用商店 IAP + 网页收银台礼包）日均之比；{k_txt}"))])
       + f'<p class="note">表注：窗口=北京 08:00 日切；服段=全服（网页商城不分服）；金额=商品美元标价 pay_price；B4=28 天剔除 11-13~16 黑五 W1 开场峰后按星期几加权；人数分母=该窗全游戏真金付费人数（应用商店订单 ∪ 网页到账）。</p>'
       + src("往期 `X3_万圣节_累充超R转化_20261022\\oap_token_share.py`（金砖占比口径）、本案草案 §九/§十三", "`PayMeta.GoldBrick.cs:HandleOapPaySuccess`（金砖到账 reason=web_charge）+ `Pack__GoldPrice.tsv`/`Pack__WebPrice.tsv`@origin/master 746b187dd7c", f"`sql/web_rows.sql`、`sql/iap_daily.sql`、`sql/asset_1700_check.sql`（{g['generated'][:10]} 跑，数据到 {reb['data_max'][:16]}）"))

# ---------------- 第 2 章 渠道转移 ----------------
did_chart = bars([BNAME[b] for b in BL], [("网页买家·游戏内日均倍数", [did[b]["W"]["r_ingame"] for b in BL]), ("其他付费玩家·游戏内日均倍数", [did[b]["N"]["r_ingame"] for b in BL])],
                 [C1, C3], fmt=lambda v: f"×{v:.2f}", ymax=1.4)
did_tab = table(["对照", "两窗都付费", "网页买家 n", "网页买家 游戏内日均 基线→本期（×倍）", "网页买家 网页金砖日均 基线→本期", "其他人 游戏内 ×倍", "挪走 总额（日均）", "分R只取负向格（最坏）日均", "网页买家 全部真金 ×倍 vs 其他人"],
                [[BNAME[b], num(did[b]["pop"]), num(did[b]["W"]["n"]), f"{usd(did[b]['W']['ingame_b'])}→{usd(did[b]['W']['ingame_a'])}（×{did[b]['W']['r_ingame']:.2f}）",
                  f"{usd(did[b]['W']['gold_b'])}→{usd(did[b]['W']['gold_a'])}", f"×{did[b]['N']['r_ingame']:.2f}",
                  f"{usd(did[b]['shift_total'], f'{b}_shift_total')}（{usd(did[b]['shift_daily'])}）", usd(did[b]["shift_worst_daily"]),
                  f"×{did[b]['W']['r_total']:.2f} vs ×{did[b]['N']['r_total']:.2f}"] for b in BL])
sub_tab = table(["对照", "老网页买家（基线也买过）n / 游戏内×倍 / 挪走日均", "新网页买家（基线没买过）n / 游戏内×倍 / 挪走日均"],
                [[BNAME[b]] + [f"{v['n']} / ×{v['r_ingame']:.2f} / {usd(v['shift_daily'])}" for v in did[b]["sub"].values()] for b in BL])
byr_tab = table(["R 级（11-22 快照）"] + [f"{BNAME[b]}：网页买家 n / ×倍 vs 其他 ×倍" for b in BL],
                [[lv] + [(f"{did[b]['byR'][lv]['nW']} / ×{did[b]['byR'][lv]['rW']:.2f} vs ×{did[b]['byR'][lv]['rN']:.2f}" + ("（n<15 波动大）" if did[b]['byR'][lv]['nW'] < 15 else ""))
                         if did[b]["byR"][lv]["rW"] else "—" for b in BL] for lv in ["超R", "大R", "中R", "小R"]])
fee10 = (shift_rng[0] * 0.1, shift_rng[1] * 0.1)
_lv = ["超R", "大R", "中R", "小R"]
_low = [lv for lv in _lv if did["B4"]["byR"][lv]["rW"] and did["B4"]["byR"][lv]["rW"] < did["B4"]["byR"][lv]["rN"]]
byr_txt = (f"28 天对照下，{len(_low)}/4 个 R 级的网页买家游戏内倍数低于同级其他人（"
           + "；".join(f"{lv} ×{did['B4']['byR'][lv]['rW']:.2f} vs ×{did['B4']['byR'][lv]['rN']:.2f}" for lv in _lv if did["B4"]["byR"][lv]["rW"])
           + f"），挪走最多的是 {max(_lv, key=lambda lv: did['B4']['byR'][lv]['shift_daily'])}（日均 {usd(max(did['B4']['byR'][lv]['shift_daily'] for lv in _lv))}）；"
           + f"前一周对照下超R ×{did['B1']['byR']['超R']['rW']:.2f} vs ×{did['B1']['byR']['超R']['rN']:.2f}。R 级 = 11-22 快照，基线窗沿用同一快照，有轻微时点错位。")
did_win_note = "；".join(f"{BNAME[b]} = {g['win_labels'][b]}" for b in ("B1", "B2", "B3")) + \
    "；28 天长基线 = 10-26 08:00→11-23 08:00 剔除 11-13~16 后的 <b>24 天人级窗口</b>（人级日均 ÷24，未做星期几加权）"
ch2 = (f'<h2 id="c2">二、挤压 / 渠道转移：多出来的钱有多少是从游戏内挪过来的</h2>'
       + box("big", f"网页买家在游戏内（应用商店 + 网页收银台礼包）的付费，相对其他付费玩家明显往下走（×{min(did[b]['W']['r_ingame'] for b in BL):.2f}~×{max(did[b]['W']['r_ingame'] for b in BL):.2f} vs ×{min(did[b]['N']['r_ingame'] for b in BL):.2f}~×{max(did[b]['N']['r_ingame'] for b in BL):.2f}）：7 天约 {usd(shift_rng[0])}~{usd(shift_rng[1])} 是挪过来的。扣掉后真正多赚 {usd(alo)}~{usd(ahi)}，主口径 {usd(n4['after_shift_total'])}。<a href='#c2d'>看依据↓</a>")
       + '<span id="c2d"></span>' + capsule("c2", [("DID 倍数", did_chart + did_tab), ("新老买家", sub_tab + box("small", f"前一周对照下，老网页买家游戏内 ×{did['B1']['sub']['W_老网页买家']['r_ingame']:.2f}、新网页买家 ×{did['B1']['sub']['W_新网页买家']['r_ingame']:.2f}，挪动主要来自这周新来网页的人；其他三档对照下老买家也在挪（×{did['B2']['sub']['W_老网页买家']['r_ingame']:.2f}/×{did['B3']['sub']['W_老网页买家']['r_ingame']:.2f}/×{did['B4']['sub']['W_老网页买家']['r_ingame']:.2f}）。即挪动既有「被活动拉来网页」的新迁移，也有老网页买家加大网页占比。")),
                        ("分 R", box("small", byr_txt) + byr_tab)])
       + box("small", f"挪过来的钱不算亏：钱仍是公司收入，只是从游戏内（应用商店抽成高；网页收银台礼包另有费率）换到网页金砖商城。省下的渠道费 = 挪动额 × 费率差；<b>费率差每 10 个百分点 ≈ 省 {usd(fee10[0])}~{usd(fee10[1])}/7 天</b>。两边实际费率<b>待人工补充</b>。")
       + f'<p class="note">章注：活动窗 = {g["win_labels"]["A"]}；对照窗：{did_win_note}；服段 = 全服（网页商城不分服，游戏内付费也取全服）。</p>'
       + '<p class="note">表注：人群 = 本期和对照窗都有真金付费（应用商店订单 ∪ 网页到账）的玩家；「网页买家」= 本期在网页金砖商城买过金砖；游戏内 = 应用商店订单（非 TOKEN）+ 网页收银台礼包；挪走 = 网页买家基线游戏内日均 × 其他人倍数 − 网页买家本期游戏内日均（为负记 0）× 7 天。28 天长基线这一档的人级日均 = 剔除开场峰后的 24 天平均，<b>未做星期几加权</b>（与第一章金额口径不同）。两组是自选的，因果未验证；万圣同周期那档头部游戏内基线偏高，超R n=16，波动大。</p>'
       + src("must_check 10-22 预购分流口径（两窗都付费人群）、双倍券 口径统一 §10 DID", "`PayMeta.GoldBrick.cs:TryAutoSwitchToGoldStoreOnWebPay`（网页买过后当天自动切到金砖支付模式＝挪动机制）", "`sql/user_win.sql`（人×日两片）+ `sql/web_rows.sql`"))

# ---------------- 第 3 章 返利成本 ----------------
cost_tab = table(["对照", "调整后净增", "扣转移后净增", "应返 $", "每 $1 应返换回（毛）", "每 $1 应返换回（扣转移）", "每 $1 窗口内已领换回（毛）"],
                 [[BNAME[b], usd(net[b]["net_total"]), usd(net[b]["after_shift_total"]), usd(reb["due_usd"]), f"${net[b]['per_due_usd']:.2f}",
                   f"${net[b]['after_shift_per_due_usd']:.2f}", f"${net[b]['per_claimed_usd']:.2f}"] for b in BL])
recon = reb["recon"]
ch3 = (f'<h2 id="c3">三、送出的返利（赠送，不计成本）</h2>'
       + box("big", f"7 天应返 {num(reb['due_gold'])} 金砖 ≈ {usd(reb['due_usd'])}（按 1 美元 ≈ {GPU} 金砖），占网页金砖收入 {pct(reb['rate_of_gold'], None, False)}；已领 {num(reb['claimed_gold_now'])} 金砖（{num(reb['claimed_users_now'], 'claimed_users')} 人；其中窗口内已领 {num(reb['claimed_gold_before_E'])}）；人均应返 ${reb['due_usd_per_user']:.1f}（{reb['due_users']} 人），日均 {usd(reb['due_usd'] / L)}/天。每 $1 返利换回毛净增 ${min(net[b]['per_due_usd'] for b in BL):.2f}~${max(net[b]['per_due_usd'] for b in BL):.2f}，扣掉渠道转移后只剩 ${min(net[b]['after_shift_per_due_usd'] for b in BL):.2f}~${max(net[b]['after_shift_per_due_usd'] for b in BL):.2f}。<a href='#c3d'>看依据↓</a>")
       + '<span id="c3d"></span>' + cost_tab
       + box("small", "分子分母同窗：每档的净增、挪走和应返都用同一个对照窗、同一个活动窗。返利发的是金砖（Item_1700），按面值折美元；玩家拿返利金砖去买礼包还会计入游戏内节日累充，带出的二次成本<b>未核</b>。")
       + f'<p class="note">表注：应返 = 活动窗内每人网页金砖进度（美元价取整×100，不含 5% 赠送，月卡不计）够到的档位返金砖之和；「窗口内已领」= 活动窗内（到 {ecut}）reason oap_topup_deliver 入账，与净增同窗；玩家领邮件才打点，会滞后。服段 = 全服；窗口 = {g["win_labels"]["A"]}。</p>'
       + src("草案 §十三 v1.2 档位/返利表", "`Pack__OapTopUp.tsv` 131~142 门槛/Guard=2/窗口 UTC 11-23~12-07 + `Reward__Reward.tsv` 8260011~22 金砖数 @origin/master（逐档核过，合计 17,350）；`PayMeta.OapTopupRevoke.cs:ResolveOapTopupValue`", "`sql/rebate_rows.sql`"))

# ---------------- 第 4 章 档位转化 ----------------
F = g["funnel"]
fun_chart = bars([f"{t // 1000}k" if t >= 1000 else str(t) for t in TH], [("本期", F["A"]), ("28天基线·每周平均（自然到达）", F["B4"])], [C1, C3], fmt=lambda v: f"{v:,.0f}")
fun_tab = table(["档", "门槛（金砖≈$）", "返金砖", "本期到达人数", "上档→本档转化", "前一周", "前两周", "万圣同周期", "28天每周平均", "较28天 %"],
                [[i + 1, f"{t:,}（${t // 100:,}）", RW[i], F["A"][i], pct(F["A"][i] / F["A"][i - 1], None, False) if i else "—", F["B1"][i], F["B2"][i], F["B3"][i], f"{F['B4'][i]:.1f}",
                  pct(F["A"][i] / F["B4"][i] - 1)] for i, t in enumerate(TH)])
R["A_full_tier"] = F["A"][-1]
FR = g["funnel_r"]
fr_tab = table(["R 级（11-22 快照，缺的按段前终身真金兜底）", "本期真金付费人数", "网页买家", "购买率", "网页金砖 $", "ARPU", "ARPPU", "到 $100", "到 $200", "到 $600", "到 $800", "满档 $1000", "前一周 买家 / $ / 满档"],
               [[lv, num(FR["A"][lv]["payers"]), FR["A"][lv]["buyers"], pct(FR["A"][lv]["buyers"] / FR["A"][lv]["payers"], None, False) if FR["A"][lv]["payers"] else "—",
                 usd(FR["A"][lv]["gold_usd"]), f"${FR['A'][lv]['gold_usd'] / FR['A'][lv]['payers']:.2f}" if FR["A"][lv]["payers"] else "—",
                 f"${FR['A'][lv]['gold_usd'] / FR['A'][lv]['buyers']:.0f}" if FR["A"][lv]["buyers"] else "—",
                 FR["A"][lv]["reach"][5], FR["A"][lv]["reach"][7], FR["A"][lv]["reach"][9], FR["A"][lv]["reach"][10], FR["A"][lv]["reach"][11],
                 f"{FR['B1'][lv]['buyers']} / {usd(FR['B1'][lv]['gold_usd'])} / {FR['B1'][lv]['reach'][11]}"] for lv in ["超R", "大R", "中R", "小R", "非R/新"]])
_gl = {lv: FR["A"][lv]["gold_usd"] for lv in ["超R", "大R", "中R", "小R", "非R/新"]}
_gt = sum(_gl.values())
fr_txt = (f"本期网页金砖 {usd(_gt)} 里超R 占 {pct(_gl['超R'] / _gt, None, False)}、大R {pct(_gl['大R'] / _gt, None, False)}、中R {pct(_gl['中R'] / _gt, None, False)}；"
          f"购买率超R {pct(FR['A']['超R']['buyers'] / FR['A']['超R']['payers'], None, False)}、大R {pct(FR['A']['大R']['buyers'] / FR['A']['大R']['payers'], None, False)}、中R {pct(FR['A']['中R']['buyers'] / FR['A']['中R']['payers'], None, False)}；"
          f"满档 {F['A'][-1]} 人中超R {FR['A']['超R']['reach'][11]} 人、大R {FR['A']['大R']['reach'][11]} 人。超R 网页金砖较前一周 {usd(FR['B1']['超R']['gold_usd'])}→{usd(FR['A']['超R']['gold_usd'])}（{pct(FR['A']['超R']['gold_usd'] / FR['B1']['超R']['gold_usd'] - 1)}）。")
fr_note = ('<p class="note">表注：「非R/新」= 不在 11-22 快照、且活动开始前终身真金为 0 的人（即本期首次付费）。基线窗里的付费玩家在活动开始前都已付过费，'
           '按这套分档只会落进小R 及以上，所以基线窗该行恒为 0——这是分档方法造成的，不代表基线期没有新付费玩家。R 级快照取 11-22，基线窗沿用同一快照，有轻微时点错位。</p>')
dp = g["deep"]
_c = dp["A"]["conv_60_80"]; _cb = [dp[w]["conv_60_80"] for w in ("B1", "B2", "B3") if dp[w]["conv_60_80"] is not None]
conv_word = "这一段没变（落在前三周区间内）" if min(_cb) <= _c <= max(_cb) else ("这一段高于前三周" if _c > max(_cb) else "这一段低于前三周")
def did_word(b):
    x = did[b]["byR"]["超R"]
    if abs(x["rW"] - x["rN"]) < 0.05: return "持平"
    return "偏挪动" if x["rW"] < x["rN"] else "网页买家反而更高"

deep_tab = table(["窗口", "超R 真金付费人数", "超R 网页买家", "购买率", "付费玩家 ARPU（全部真金）", "到 $200", "到 $400", "到 $600", "到 $800", "满档 $1000", "$600→$800 转化", "$800→$1000 转化", "超R 网页金砖 $", "超R 全部真金 $"],
                 [[n, dp[w]["super_payers"], dp[w]["super_gold_buyers"], pct(dp[w]["super_gold_buyers"] / dp[w]["super_payers"], None, False), f"${dp[w]['super_total_usd'] / dp[w]['super_payers']:,.0f}", dp[w]["reach"]["20000"], dp[w]["reach"]["40000"], dp[w]["reach"]["60000"], dp[w]["reach"]["80000"], dp[w]["reach"]["100000"],
                   pct(dp[w]["conv_60_80"], None, False) if dp[w]["conv_60_80"] is not None else "—", pct(dp[w]["conv_80_100"], None, False) if dp[w]["conv_80_100"] is not None else "—",
                   usd(dp[w]["super_gold_usd"]), usd(dp[w]["super_total_usd"])] for n, w in (("本期", "A"), ("前一周", "B1"), ("前两周", "B2"), ("万圣同周期", "B3"))])
bu = g["bunch"]
mn = lambda t: min(bu[w][t]["above"] for w in ("B1", "B2", "B3")); mx = lambda t: max(bu[w][t]["above"] for w in ("B1", "B2", "B3"))
R["bunch_100_lo"], R["bunch_100_hi"] = mn("10000"), mx("10000")
bunch_tab = table(["门槛", "本期 刚过线（T~1.1T）/ 差一点（0.9T~T）", "前一周", "前两周", "万圣同周期"],
                  [[f"{int(t):,}（${int(t) // 100}）"] + [f"{bu[w][t]['above']} / {bu[w][t]['below']}" for w in ("A", "B1", "B2", "B3")] for t in bu["A"]])
ch4 = (f'<h2 id="c4">四、档位转化：谁被拉到了哪一档，超R 拉深了没有</h2>'
       + box("big", f"$100~$800 各档到达人数比 28 天基线每周平均多 {pct(min(F['A'][i] / F['B4'][i] - 1 for i in range(5, 11)))}~{pct(max(F['A'][i] / F['B4'][i] - 1 for i in range(5, 11)))}，满档（$1,000）{F['A'][-1]} 人，平时每周约 {F['B4'][-1]:.0f} 人。$100/$200 门槛刚过线就停的人明显变多（本期 {bu['A']['10000']['above']}/{bu['A']['20000']['above']} 人 vs 前三周 {mn('10000')}~{mx('10000')}/{mn('20000')}~{mx('20000')}），说明门槛确实把人往上拉了一档。<a href='#c4d'>看依据↓</a>")
       + '<span id="c4d"></span>' + capsule("c4", [("全体漏斗", fun_chart + fun_tab), ("分 R", box("small", fr_txt) + fr_tab + fr_note), ("超R 拉深", deep_tab + '<p class="note">表注：购买率 = 超R 网页金砖买家 ÷ 该窗超R 真金付费人数；付费玩家 ARPU = 超R 全部真金（应用商店 + 网页收银台礼包 + 网页金砖 + 月卡）÷ 该窗超R 真金付费人数；各窗均 7 天；超R = 11-22 快照。</p>' + box("small", f"原设计意图：超R 在 $600→$800 段转化偏低，想用网页返利拉深。本期 $600→$800 转化 {pct(dp['A']['conv_60_80'], 'super_conv_60_80', False)}，前三周 {pct(dp['B1']['conv_60_80'], None, False)}/{pct(dp['B2']['conv_60_80'], None, False)}/{pct(dp['B3']['conv_60_80'], None, False)}——{conv_word}；变的是到 $600 的人多了（{dp['A']['reach']['60000']} vs {min(dp[w]['reach']['60000'] for w in ('B1', 'B2', 'B3'))}~{max(dp[w]['reach']['60000'] for w in ('B1', 'B2', 'B3'))}）和 $800→满档（{pct(dp['A']['conv_80_100'], None, False)}）。网页内拉深发生了；但超R 全部真金 {usd(dp['A']['super_total_usd'])} 低于前三周（{usd(min(dp[w]['super_total_usd'] for w in ('B1', 'B2', 'B3')))}~{usd(max(dp[w]['super_total_usd'] for w in ('B1', 'B2', 'B3')))}），整体是否被拉深判不出（超R 网页买家 {dp['A']['super_gold_buyers']} 人，n 小、波动大；DID 前一周对照下超R 网页买家游戏内 ×{did['B1']['byR']['超R']['rW']:.2f} 与其他超R ×{did['B1']['byR']['超R']['rN']:.2f} {did_word('B1')}，28 天对照下 ×{did['B4']['byR']['超R']['rW']:.2f} vs ×{did['B4']['byR']['超R']['rN']:.2f} {did_word('B4')}）。")),
                        ("门槛堆积", bunch_tab + box("small", f"刚过线人数 ÷ 差一点人数越大，越像「为了档位补到线」。刚过线人数 本期 vs 前三周：$100 档 {bu['A']['10000']['above']} vs {mn('10000')}~{mx('10000')}，$200 档 {bu['A']['20000']['above']} vs {mn('20000')}~{mx('20000')}，$50 档 {bu['A']['5000']['above']} vs {mn('5000')}~{mx('5000')}，$10 档 {bu['A']['1000']['above']} vs {mn('1000')}~{mx('1000')}（{'与平时持平' if mn('1000') <= bu['A']['1000']['above'] <= mx('1000') else ('高于平时' if bu['A']['1000']['above'] > mx('1000') else '低于平时')}）。"))])
       + f'<p class="note">表注：进度 = 活动窗（北京 11-23 08:00 起）网页金砖商城订单美元价取整×100（与游戏服 ResolveOapTopupValue、平台「商品价值」规则一致，不含赠送，月卡/网页收银台礼包不计）；「自然到达」= 把同一套门槛套到没活动的 7 天窗；R 级 = dl_user_rlevel_all_info 11-22 快照（本期网页买家中官方 {g["rl_source"].get("官方", 0)} 人、兜底 {g["rl_source"].get("兜底", 0)} 人），基线窗沿用同一快照，有轻微时点错位；购买率/ARPU 分母 = 该 R 级本期真金付费人数；服段 = 全服；活动窗 = {g["win_labels"]["A"]}，本章「基线」的金额口径同第一章；人数和漏斗的「28 天每周平均」是 10-26→11-23 共 4 个自然周各自去重后取平均，<b>含 11-13~16 开场峰、未剔峰</b>（与口径统一 §2「人数 = 4 个自然周各自去重平均」一致），和第二章 DID 的 24 天剔峰人级窗口不是同一个窗口。</p>'
       + src("`X3_万圣节_累充超R转化_20261022`（$600→$800 设计依据，超R 定义同官方快照）", "`PayMeta.OapTopupRevoke.cs:ResolveOapTopupValue` + `Pack__GoldPrice.tsv`（0.99=200/4.99=600 限购 1 次，2.4.99=550）", "`sql/web_rows.sql`、`sql/rlevel.sql`、`sql/lifetime.sql`"))

# ---------------- 第 5 章 事故 / 退款 / 对账 ----------------
sl = inc["slots"]
inc_chart = bars([d[5:] for d in sl], [("08:00~15:00 网页金砖 $", [sl[d]["pre"]["usd"] for d in sl]), ("15:00~24:00 网页金砖 $", [sl[d]["post"]["usd"] for d in sl])], [C3, C1], fmt=lambda v: f"${v:,.0f}")
inc_tab = table(["周一", "08~15 点 单/人/$", "15~24 点 单/人/$"], [[d, f"{sl[d]['pre']['orders']} / {sl[d]['pre']['buyers']} / {usd(sl[d]['pre']['usd'])}", f"{sl[d]['post']['orders']} / {sl[d]['post']['buyers']} / {usd(sl[d]['post']['usd'])}"] for d in sl])
pre_avg = sum(sl[d]["pre"]["usd"] for d in list(sl)[:-1]) / (len(sl) - 1); post_avg = sum(sl[d]["post"]["usd"] for d in list(sl)[:-1]) / (len(sl) - 1)
d23 = list(sl)[-1]
lost = (sl[d23]["post"]["usd"] / post_avg - sl[d23]["pre"]["usd"] / pre_avg) * pre_avg
ch5 = (f'<h2 id="c5">五、事故与风控：没启用的 7 小时、退款追回、发出 vs 买入</h2>'
       + box("big", f"① 11-23 08:00~15:00 活动没启用：这 7 小时网页买金砖 {usd(sl[d23]['pre']['usd'])}，和前四个周一同时段（均 {usd(pre_avg)}）差不多，启用后的 15~24 点 {usd(sl[d23]['post']['usd'])} 才明显抬头（前四周均 {usd(post_avg)}）。没丢单：这段 {inc['pre_users']} 人的订单平台照样计进度，其中 {inc['pre_users_claimed_full']} 人已把对应档位领全；损失的只是这 7 小时没有活动刺激，粗估少拉 {usd(lost, 'incident_lost')}（未验证，公式见下）。② 退款追回（Guard 2）：活动窗内 reason oap_topup_refund_recycle 入账 {reb['refund_recycle_rows']} 条，数仓里没有触发记录。③ 发出 vs 买入：{recon.get('OK', 0)} 人已领=应得、{recon.get('PARTIAL', 0)} 人部分未领、{recon.get('UNCLAIMED', 0)} 人还没领，多领 {recon.get('OVER', 0)} 人，没有异常。<a href='#c5d'>看依据↓</a>")
       + '<span id="c5d"></span>' + inc_chart + inc_tab
       + box("small", f"少拉估算公式（未验证）：少拉 =（11-23 15~24 点 ÷ 前四个周一同时段均值 − 11-23 08~15 点 ÷ 前四个周一同时段均值）× 前四个周一 08~15 点均值 =（{usd(sl[d23]['post']['usd'])}÷{usd(post_avg)} − {usd(sl[d23]['pre']['usd'])}÷{usd(pre_avg)}）× {usd(pre_avg)} ≈ {usd(lost)}。假设启用后的相对抬升同样会发生在 08~15 点；没有考虑宣传邮件 18:26 才发出、周一早晚时段结构不同。")
       + box("small", f"对账口径：每人进度（窗口起到数据最新 {reb['data_max'][:16]}）够到的档位清单 vs 已领每笔金额逐笔多重集比较；同一档领两次会被判 OVER。应返（到数据最新）{num(reb['due_gold_now'])} 金砖，已领 {num(reb['claimed_gold_now'])}。Guard 2 只扣「已领档里失去门槛支撑」的部分，金砖余额不足时只记欠款、不产生扣减流水 ⇒ 数仓看不到纯欠款和说明邮件 3000020/3000021，钉钉 `OapTopup deliver below threshold(blocked)` / 追回告警是否出现 <b>待人工补充</b>。")
       + f'<p class="note">章注：服段 = 全服；事故对比 = 11-23 及前四个周一（10-26/11-02/11-09/11-16）北京 08~15 点、15~24 点；对账 = 活动窗起（{g["params"]["S"][5:16]}）到数据最新 {reb["data_max"][5:16]}。</p>'
       + src("case_board「OAP网页买金砖累充」11-23 根因段（启用前订单平台照认）、`每期发出vs买入对账_草案_20261116.md`", "`PayMeta.OapTopupRevoke.cs`（追回 reason=oap_topup_refund_recycle，SysOpReason.cs:71；欠款 AddDebts）", "`sql/rebate_rows.sql`、`sql/web_rows.sql`"))

# ---------------- 第 6 章 口径订正 ----------------
cc = g["cls_check"]
gift_share = A["gift_daily"] / (A["gift_daily"] + A["gold_daily"] + A["month_daily"])
ch6 = (f'<h2 id="c6">六、口径订正：「web_charge」不全是网页商城买金砖</h2>'
       + box("big", f"数仓 web_charge（及 ods_user_token_money_charge）混了两类：网页金砖商城买金砖（计累充）和「游戏内买礼包走网页收银台」（金砖到账后秒扣买包，不计累充）。本期（{g["win_labels"]["A"]}，全服）后者占网页到账金额的 {pct(gift_share, 'gift_share', False)}。之前日报/case_board 用 web_charge 全量说「首日 366 人 +8%」，混了礼包，以本报告拆分后的口径为准。<a href='#c6d'>看依据↓</a>")
       + '<span id="c6d"></span>'
       + box("small", f"判别：金砖数只在 `Pack__WebPrice`（105/210/315/420/525/840/1365/1575/3150/4200/6300…）⇒ 礼包；只在 `Pack__GoldPrice`（200/600/550/21000）⇒ 金砖；两表重叠的 1050/2100/5250/10500 看同玩家同价 TOKEN 礼包单是否落在到账前 60 秒~后 3 秒（礼包闭环，校准：纯礼包价位 100% 命中、纯金砖价位误命中 {pct(g['gold_false_pair_rate'], 'false_pair', False)}）。无法归类的到账 {g['other_rows']} 笔。数仓 web_charge 金砖数与 token_money_charge 逐日完全相等（35 天）。")
       + src("memory `reference_x3_oap_topup_cumrecharge` 的 web_charge 口径（本案订正）", "`PayMeta.GoldBrick.cs:HandleWebGiftPaySuccess`（WebPrice 也记 web_charge）", "`sql/web_rows.sql` + `sql/asset_1700_check.sql`"))

# ---------------- 建议 / 待补 / 附录 ----------------
sugg = table(["级别", "建议", "依据"], [
    ["P0", "下期上线前一天在控制台确认活动「已启用」（写进上线清单）；继续每期跑发出 vs 买入对账", f"本期空跑 7 小时；启用后当天 15~24 点网页金砖比前四个周一同时段高 {pct(sl[d23]['post']['usd'] / post_avg - 1)}"],
    ["P0", "决定 OAP 累充的目标：要「渠道迁移」就保留并配合省下的渠道费算账；要「净拉收入」就得降返利或只返高档", f"扣转移后每 $1 返利只换回 ${min(net[b]['after_shift_per_due_usd'] for b in BL):.2f}~${max(net[b]['after_shift_per_due_usd'] for b in BL):.2f}"],
    ["P1", "低档（$1/$5/$10，返 5~25 金砖）成本可忽略，保留作进度感即可；加码集中到 $100 以上（门槛堆积主要在 $100/$200，$10 档无堆积）", "门槛堆积表"],
    ["P1", "超R：$600→$800 段本期没变，真想拉这段要在 $600~$1,000 之间加强刺激（如档位奖励换外显/信物），只加返利率不够", "超R 拉深表"],
    ["P2", "日报/回归统一用「网页金砖商城」口径（剔网页收银台礼包），并补上应用商店 vs 网页的真实费率，渠道迁移才能算成钱", "第六章"],
    ["P2", "整期（12-07）复跑时看后 7 天是否衰减、活动结束后一周是否透支（P2 定存有结束后腰斩先例）", "模块库 储值/定存卡：透支效应"]])
todo = table(["项", "状态"], [
    ["应用商店 / 网页支付实际费率（换算渠道转移省下的钱）", "待人工补充"],
    ["钉钉 blocked / 追回告警、纯欠款玩家、3000020/3000021 邮件是否发过", "待人工补充（数仓看不到）"],
    ["控制台活动 ID1 的平台侧领取 / 失败记录（与数仓已领交叉核）", "待人工补充"],
    ["返利金砖拿去买礼包带出的节日累充二次成本", "未核"],
    ["网页收银台礼包同期上涨的原因", "未验证"],
    [f"11-23 未启用 7 小时少拉 {usd(lost)} 的估算（公式见第五章）", "未验证"],
    ["渠道转移 DID 的因果（两组自选）", "未验证"],
    ["活动结束后是否透支（需 12-07 后数据）", "整期版补"]])
appendix = table(["口径", "定义"], [
    ["活动窗", g["win_labels"]["A"] + "；平台/配置窗口 北京 11-23 08:00~12-07 08:00（UTC 11-23~12-07 不含）"],
    ["基线窗", "；".join(f"{BNAME[b]}={g['win_labels'][b]}" for b in BL)],
    ["网页买金砖", "ods_user_token_money_charge shop_type='oap' pay_status=1，按第六章规则剔除网页收银台礼包与月卡；金额 = pay_price（商品美元标价）"],
    ["游戏内真金", "ods_user_order pay_status=1 actual_charge>0 currency_type≠'TOKEN'（TOKEN 单是花金砖买包，避免重复）+ 网页收银台礼包"],
    ["大盘系数 k", "同窗非 OAP 真金（应用商店 + 网页收银台礼包）日均 本期 ÷ 基线；调整后期望 = 基线网页金砖日均 × k"],
    ["区间规则", "四档基线同一算法（调整后净增）取最小~最大；主口径 = 28 天长基线（开工前定，不按结果挑）"],
    ["金砖折美元", f"1 美元 ≈ {GPU} 金砖（网页 $0.99≈100 基础+5% 赠送，用户口径）"],
    ["R 级", "dl_user_rlevel_all_info 11-22 快照（超R/大R/中R/小R）；不在快照的按段前终身真金 ≥$1000/≥$200/≥$50/>0 兜底"],
    ["数据水位", f"网页到账到 {reb['data_max'][:16]}，返利到 {reb['rebate_data_max'][:16]}（北京时间）；生成 {g['generated']}"]])

CSS = """
:root{--bg:#f7f7f5;--card:#fff;--fg:#191919;--fg2:#5c5c5c;--line:#e3e3df;--s1:#257de0;--s2:#f47230;--muted:#a3a39e;--big:#fff6d6;--bigb:#e8c45a;--small:#e9f2fd;--smallb:#257de0;--hl:rgba(37,125,224,.08)}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#141414;--card:#1e1e1e;--fg:#efefef;--fg2:#a8a8a8;--line:#333;--s1:#338ced;--s2:#e76624;--muted:#6e6e6a;--big:#3a3218;--bigb:#9a7b1f;--small:#16273d;--smallb:#338ced;--hl:rgba(51,140,237,.12)}}
:root[data-theme="dark"]{--bg:#141414;--card:#1e1e1e;--fg:#efefef;--fg2:#a8a8a8;--line:#333;--s1:#338ced;--s2:#e76624;--muted:#6e6e6a;--big:#3a3218;--bigb:#9a7b1f;--small:#16273d;--smallb:#338ced;--hl:rgba(51,140,237,.12)}
body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.65 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif}
main{max-width:1180px;margin:0 auto;padding:20px 16px 60px}
h1{font-size:22px;margin:8px 0 4px}h2{font-size:18px;margin:34px 0 10px;padding-top:8px;border-top:1px solid var(--line)}
.sub{color:var(--fg2);font-size:13px}.plain{background:var(--card);border-left:4px solid var(--s1);padding:12px 16px;margin:14px 0;border-radius:6px}
.big{background:var(--big);border-left:4px solid var(--bigb);padding:10px 14px;margin:10px 0;border-radius:6px;font-weight:600}
.small{background:var(--small);border-left:4px solid var(--smallb);padding:8px 12px;margin:10px 0;border-radius:6px}
.tw{overflow-x:auto;margin:8px 0}table{border-collapse:collapse;width:100%;background:var(--card);font-size:13px}
th,td{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}th{background:var(--bg);font-weight:600}
.five td:first-child{white-space:nowrap;font-weight:600}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin:12px 0}.kpi{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px}
.kpi{color:inherit;text-decoration:none;display:block}.kpi b{display:block;font-size:22px}.kpi span{color:var(--fg2);font-size:12px}
.chart{width:100%;height:auto;background:var(--card);border:1px solid var(--line);border-radius:6px}.grid{stroke:var(--line);stroke-width:1}.ax{fill:var(--fg2);font-size:11px}.hl{fill:var(--hl)}
.legend{margin:6px 0;font-size:12px;color:var(--fg2)}.lg{margin-right:14px}.lg i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:4px;vertical-align:-1px}
.caps{margin:8px 0}.cap{border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:14px;padding:3px 12px;margin-right:6px;cursor:pointer}.cap.on{background:var(--s1);color:#fff;border-color:var(--s1)}
.note,.src{color:var(--fg2);font-size:12px}.toc a{margin-right:12px}
"""
JS = """document.querySelectorAll('.cap').forEach(b=>b.onclick=()=>{const g=b.dataset.g;document.querySelectorAll('.cap[data-g="'+g+'"]').forEach(x=>x.classList.toggle('on',x===b));document.querySelectorAll('.view[data-g="'+g+'"]').forEach(v=>v.hidden=v.dataset.v!==b.dataset.v)});"""
kpis = "".join(f'<a class="kpi" href="{h}"><span>{a}</span><b>{b}</b><span>{c} →</span></a>' for a, b, c, h in [
    ("网页买金砖 7 天", usd(A["gold_total"]), f"调整后比基线 {pct(n4['lift_adj'])}", "#c1"),
    ("调整后净增", usd(n4["net_total"]), f"区间 {usd(lo)}~{usd(hi)}", "#c1"),
    ("扣渠道转移后净增", usd(n4["after_shift_total"]), f"区间 {usd(alo)}~{usd(ahi)}", "#c2"),
    ("送出返利（应返，不计成本）", usd(reb["due_usd"]), f"每 $1 换回 ${n4['after_shift_per_due_usd']:.2f}（扣转移）", "#c3")])
html_out = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{TITLE}</title><style>{CSS}</style></head><body><main>
<h1>{TITLE}</h1><p class="sub">活动窗 北京 11-23 08:00 → {g['params']['E'][5:16]}（{L} 天，整期到 12-07 08:00 还在跑）· 全服 · 金额=美元标价 · 1 美元≈{GPU} 金砖 · 数据到 {reb['data_max'][:16]} · 只读分析，12-07 后改参数复跑出整期版</p>
<div class="plain">{plain}</div>
<h2 id="c0" style="border:0">有 vs 没有（基线）→ 提升 %</h2>{yes_no}
<p class="note">表注：主基线 = 28 天长基线（10-26→11-23，剔除 11-13~16 黑五 W1 开场峰，金额按星期几加权日均×7；人数=4 个自然周各自去重平均，<b>人数及付费人数分母含峰</b>（周内去重无法按日剔峰））；「四档基线区间」= 前一周/前两周/万圣同周期/28 天四档的最小~最大；分母 = 该窗全游戏真金付费人数（本期 {num(A['payers'])} 人；28 天基线 {num(B4['payers'], 'B4_payers')} 人〔4 周平均〕，前一周 {num(S['B1']['payers'])}、前两周 {num(S['B2']['payers'])}、万圣同周期 {num(S['B3']['payers'])}）。服段 = 全服。</p>
<h2 style="border:0">净增明细（五列）</h2>{five}
<p class="note">基线口径：调整后净增 = 本期网页金砖 −（基线日均 × 大盘系数 k × {L} 天）；k = 同窗全服非 OAP 真金日均之比；渠道转移 = DID（两窗都付费人群）；每 $1 返利的分子分母同一对照窗。</p>
<div class="kpis">{kpis}</div>
<p class="toc"><a href="#c1">一 净增</a><a href="#c2">二 渠道转移</a><a href="#c3">三 送出返利</a><a href="#c4">四 档位转化</a><a href="#c5">五 事故与风控</a><a href="#c6">六 口径订正</a><a href="#c7">建议</a><a href="#c8">待补</a><a href="#c9">附录</a></p>
{ch1}{ch2}{ch3}{ch4}{ch5}{ch6}
<h2 id="c7">七、下期建议</h2>{sugg}
<h2 id="c8">八、待人工补充 / 未验证</h2>{todo}
<h2 id="c9">附录：口径</h2>{appendix}
<p class="note">本页由 render.py 只读 gt_{MODE}.json 生成；审计 = audit.py。口径详见同目录 口径统一.md。</p>
</main><script>{JS}</script></body></html>"""
name = f"X3_黑五OAP金砖累充回归_{'阶段版_截至1129' if MODE == 'stage' else '整期版_截至1206'}.html"
open(os.path.join(HERE, name), "w", encoding="utf-8").write(html_out)
json.dump(R, open(os.path.join(HERE, f"rendered_{MODE}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("写出", name, len(html_out) // 1024, "KB；关键数", len(R))

# ---------------- README（由 gt 生成，换期复跑自动更新数字） ----------------
readme = f"""# X3 黑五 OAP 网页金砖累充回归 · {'阶段版（截至 11-29，活动前 7 天）' if MODE == 'stage' else '整期版（截至 12-06）'}

> ⚠️ **{'阶段版**：活动 11-23 08:00 → 12-07 08:00 还在跑，本版只用前 7 天（到 11-30 08:00）。12-07 后按下方「复跑」出整期版，本版保留不删。' if MODE == 'stage' else '整期版**。'}
> 受众关心：这个活动到底多赚了多少钱、花了多少返利、值不值。

## 报告
- `{name}`（单文件自包含，无外部图片/脚本；已复制到隔离目录用 headless 浏览器打开验证）
- 口径：`口径统一.md`；审计：`audit_{MODE}.json`（PASS 才算渲染无误）；task-checker 由主会话派，本 README 不自称通过。

## 结论（数字均由 gt_{MODE}.json 生成）
| 项 | 数 |
|---|---|
| 网页买金砖（{L} 天） | {usd(A['gold_total'])}，日均 {usd(A['gold_daily'])}，{A['gold_buyers']} 人，购买率 {pct(A['gold_buy_rate'], None, False)} |
| 调整大盘后比基线 | {pct(plo)}~{pct(phi)}（主口径 28 天长基线 {pct(n4['lift_adj'])}） |
| 调整后净增 | {usd(lo)}~{usd(hi)}（日均 {usd(lo / L)}~{usd(hi / L)}）；主 {usd(n4['net_total'])} |
| 渠道转移（游戏内→网页，DID） | {usd(shift_rng[0])}~{usd(shift_rng[1])}；主 {usd(d4['shift_total'])}。不算亏，渠道费更低 |
| 扣转移后净增 | {usd(alo)}~{usd(ahi)}；主 {usd(n4['after_shift_total'])} |
| 送出返利（赠送，不计成本） | 应返 {reb['due_gold']:,} 金砖 ≈ {usd(reb['due_usd'])}（1 美元≈{GPU} 金砖）；已领 {reb['claimed_gold_now']:,}（{reb['claimed_users_now']} 人） |
| 每 $1 返利换回 | 毛 ${min(net[b]['per_due_usd'] for b in BL):.2f}~${max(net[b]['per_due_usd'] for b in BL):.2f}；扣转移 ${min(net[b]['after_shift_per_due_usd'] for b in BL):.2f}~${max(net[b]['after_shift_per_due_usd'] for b in BL):.2f} |
| 满档（$1,000） | {F['A'][-1]} 人（28 天每周平均 {F['B4'][-1]:.1f}） |
| 超R 拉深 | 网页内发生（满档 {dp['A']['reach']['100000']} vs {dp['B1']['reach']['100000']}/{dp['B2']['reach']['100000']}/{dp['B3']['reach']['100000']}）；$600→$800 转化没变；超R 全口径是否拉深判不出 |
| 事故（11-23 08~15 未启用） | 订单平台照认、没丢单；粗估少拉 {usd(lost)}（未验证） |
| 退款追回 Guard 2 | 数仓 {reb['refund_recycle_rows']} 条追回流水；纯欠款/钉钉告警待人工补充 |
| 发出 vs 买入 | 多领 {recon.get('OVER', 0)} 人，OK {recon.get('OK', 0)} / 部分未领 {recon.get('PARTIAL', 0)} / 未领 {recon.get('UNCLAIMED', 0)} |
| 口径订正 | web_charge 混了「网页收银台礼包」（本期占网页到账 {pct(gift_share, None, False)}），不计累充，已剔除 |

## 产物
| 文件 | 作用 |
|---|---|
| `q.py` | Datain 取数 + 缓存（SQL 不变不重跑；Access Denied 自动重试） |
| `query.py` | 窗口参数（PARAMS）+ 跑 `sql/*.sql` → `data/<mode>_*.json` |
| `sql/` | web_rows（网页到账逐单+礼包配对）/ iap_daily / user_win（人×日两片）/ rebate_rows / rlevel / lifetime / asset_1700_check |
| `compute.py` | 全部口径计算 → `gt_<mode>.json`（ground truth） |
| `render.py` | 只读 gt → HTML + `rendered_<mode>.json` + 本 README |
| `audit.py` | 从 gt 独立重算关键数比对渲染 → `audit_<mode>.json` |

## 复跑（12-07 后出整期版）
1. 等 12-07 下午 ETL 补齐（数仓约每小时 xx:18 补上一小时）；返利是领邮件才打点，建议 12-10 后再跑一次对账。
2. `python query.py full` → `python compute.py full` → `python render.py full` → `python audit.py full`（窗口只在 `query.py` PARAMS 改，`full` 已写好 E=2026-12-07 08:00）。
3. 整期 L=14：基线前一周/前两周仍按 7 天日均比，万圣同周期自动取 10-26 起 14 天（含万圣 11-07 结束后 2 天，需在报告注明）；28 天长基线不变。
4. 复跑后把新旧 HTML 含数字段落对比。已按 gt 自动判断的词：k 方向、$600→$800「没变/高于/低于」、超R DID「持平/偏挪动」、$10 档「持平/高于/低于」、万圣档是否为负。**仍写死、复跑必须人工核的判断词**：首页判词「基本打平偏亏」、第一章「四档基线同向，结论稳」、第二章新老买家「挪动主要来自这周新来网页的人」、第五章「和前四个周一差不多」「没有异常」、建议 P1「门槛堆积主要在 $100/$200，$10 档无堆积」、建议 P1「超R：$600→$800 段本期没变」、README 结论表「$600→$800 转化没变」「网页内发生」、「比前一周低 / 低于前三周」、「结论不随基线翻号」、「才明显抬头」、第二章大结论「明显往下走」、第四章大结论「明显变多 / 说明门槛确实把人往上拉了一档」。
5. 下一期（圣诞/跨年）换期：改 PARAMS 窗口、`compute.py` 的 TH/RW（读当期 `Pack__OapTopUp`/`Reward`）、PEAK_DAYS、事故段日期；GoldPrice/WebPrice 价位表变了要改 `classify()`。

## 渠道费换算（11-30，费率来自公开资料；整期版要改成从 gt 计算）
商店抽成按 30%，网页手续费按 4%（区间 3%~5%）。到手收入增长 = 真新钱 ×(1−4%) + 挪过来的钱 ×(30%−4%)。主口径（28 天）+$5,385（日均 $769），四档基线区间 $3.3k~9.5k。返利是送给玩家的游戏币（金砖），不是真钱，不计成本（用户 11-30 定）。商店抽成若按 15% 算，主口径为 $3,657。明细见 `../X3_黑五_W2四项回归汇总_20261130/X3_黑五_两券净增明细.html`。

## ☠ 整期（12-07 后，L=14）复跑前必改（11-30 task-checker 终检提出）
1. compute.py:144-145：28 天基线总额写死为 `gold_daily * 7`，render.py:103/112 拿它和活动窗 L 天总额比较。L=14 时提升%和 ARPU 提升会虚高约 2 倍。改成按 L 折算，或统一改用日均比较。漏斗也一样（7 天周均对比 14 天进度）。
2. render.py 里约 12 处写死「7 天」（:92/:102/:134/:193/:196/:198/:207/:253/:332），:337 副标题写死「还在跑…12-07 后改参数复跑」。
3. 其余写死的判断词：:266「数仓里没有触发记录」（没有引用 refund_recycle_rows）；:198「超R n=16」「头部游戏内基线偏高」；五列表的类别标签「净增显著 / 成本偏高 / 主力 / 覆盖偏窄」；「不算亏…渠道费更低」（:130/:196，费率待人工补）；:194「老买家也在挪」；:253「到 $600 的人多了」；HTML 中 :139 和 :253 的「网页内拉深发生了」。
"""
open(os.path.join(HERE, "README.md"), "w", encoding="utf-8").write(readme)
print("写出 README.md")
