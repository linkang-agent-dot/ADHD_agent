# -*- coding: utf-8 -*-
"""ground_truth_<tag>.json → 单文件 HTML（只读 JSON，不算数）+ 渲染审计（关键数必须原样出现在 HTML）。
python render.py --tag stage   → X3_黑五双倍券回归_阶段版_截至1129.html
python render.py --tag full    → X3_黑五双倍券回归_整期_FINAL.html
"""
import argparse, json, sys, html as H
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent
AUD = []


def m(x, d=0):  # 金额
    s = (f"−${-x:,.{d}f}" if x < 0 else f"${x:,.{d}f}"); AUD.append(s); return s


def n(x):
    s = f"{x:,}"; AUD.append(s); return s


def p(x, d=1):
    s = f"{x:.{d}f}%"; AUD.append(s); return s


def bars(rows, keys, colors, labels, w=760, h=240, fmt=lambda v: f"${v:,.0f}", stacked=True):
    """简单堆叠/并列柱状图（inline SVG，跟随主题色变量）"""
    pad_l, pad_b, pad_t = 56, 34, 16
    mx = max(sum(r[k] for k in keys) if stacked else max(r[k] for k in keys) for r in rows) or 1
    bw = (w - pad_l - 10) / len(rows)
    out = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img">']
    for i in range(5):
        y = pad_t + (h - pad_b - pad_t) * i / 4
        out.append(f'<line x1="{pad_l}" x2="{w-6}" y1="{y:.1f}" y2="{y:.1f}" class="grid"/>'
                   f'<text x="{pad_l-6}" y="{y+4:.1f}" class="ax" text-anchor="end">{fmt(mx*(1-i/4))}</text>')
    for j, r in enumerate(rows):
        x0 = pad_l + j * bw + bw * 0.15; base = h - pad_b
        if stacked:
            for k, c in zip(keys, colors):
                hh = (h - pad_b - pad_t) * r[k] / mx; base -= hh
                out.append(f'<rect x="{x0:.1f}" y="{base:.1f}" width="{bw*0.7:.1f}" height="{hh:.1f}" fill="{c}"><title>{H.escape(r["_l"])} {fmt(r[k])}</title></rect>')
        else:
            sw = bw * 0.7 / len(keys)
            for t, (k, c) in enumerate(zip(keys, colors)):
                hh = (h - pad_b - pad_t) * r[k] / mx
                out.append(f'<rect x="{x0+t*sw:.1f}" y="{base-hh:.1f}" width="{sw-1:.1f}" height="{hh:.1f}" fill="{c}"><title>{H.escape(r["_l"])} {fmt(r[k])}</title></rect>')
        out.append(f'<text x="{x0+bw*0.35:.1f}" y="{h-pad_b+14}" class="ax" text-anchor="middle">{H.escape(r["_l"])}</text>')
    lg = "".join(f'<span class="lg"><i style="background:{c}"></i>{H.escape(l)}</span>' for c, l in zip(colors, labels))
    out.append("</svg>")
    return f'<div class="legend">{lg}</div>' + "".join(out)


def td(total, per_day):
    return f"{m(total)}（日均 {m(per_day)}/天）"


def table(head, rows, cls=""):
    th = "".join(f"<th>{h}</th>" for h in head)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def chapter(cid, title, big, views, note):
    chips = "".join(f'<button class="chip{" on" if i==0 else ""}" data-v="{cid}-{i}">{H.escape(v[0])}</button>' for i, v in enumerate(views))
    body = "".join(f'<div class="view{" on" if i==0 else ""}" id="{cid}-{i}"><div class="vc">{v[1]}</div>{v[2]}</div>' for i, v in enumerate(views))
    return f'<section id="{cid}"><h2>{title}</h2><div class="bigcon">{big} <a class="cl" href="#{cid}-0">→看图表</a></div><div class="chips" data-g="{cid}">{chips}</div>{body}<p class="note">{note}</p></section>'


def main(tag):
    g = json.loads((ROOT / f"ground_truth_{tag}.json").read_text(encoding="utf-8"))
    o, inc, pe, c, lk, dv = g["overview"], g["increment"], g["people"], g["cost"], g["lock"], g["diversion"]
    stage = tag != "full"
    end_lbl = g["params"]["E"][:10]
    title = "X3 黑五双倍券回归（阶段版·截至11-29）" if stage else "X3 黑五双倍券回归（整期 FINAL）"
    src = ("来源：①前作 <code>X3_双倍券礼包日报补齐_20261121</code>、<code>X3_多倍券_SKU购买力对照_20261109</code>、"
           "<code>产出-验证报告/X3_双倍券线上体检_20261123</code> ②<code>ActvGiftCouponPack/Pack/Reward/ActvTask/ActvOnline</code>@master "
           f"{g['config_commit'][:11]}（开场前；当前 master / dev_festival 一致） ③<code>query.py</code> 跑数 {g['params']['S'][:10]}~{end_lbl}")
    win = f"窗口：北京 {g['params']['S'][:16]} → {g['params']['E'][:16]}（{g['win_days']} 天）；服段：参与口径 {g['servers']} 服"
    inc_lo, inc_hi = sorted([inc["inc_A"], inc["inc_B"]])  # 旧口径（未乘抬升系数），仅章二保留对照
    ni = g["net_inc"]; nf = ni["family"]; nmk = ni["market"]
    nlo, nhi, nmain = ni["family_range"]["lo"], ni["family_range"]["hi"], ni["family_range"]["main"]
    opp1, opp2 = nf["c1"]["cannibal"], nf["c2"]["cannibal"]; opp_lo, opp_hi = sorted([opp1, opp2])
    fin = ni["final"]; frow = fin["rows"]; co = ni["crowd_out"]; lb = ni["long_base"]

    one = (f"「原包 + 双倍包」合计净增 {m(fin['lo'])}~{m(fin['hi'])}（日均 {m(fin['lo_per_day'])}~{m(fin['hi_per_day'])}/天，<a href='#cn'>→净增</a>），没有挤占别处的消费；"
           f"<b>拉宽发生在已付费的人群里</b>（窗口付费玩家 {p(o['payrate_among_payers'])} 买过，ARPPU {m(o['arppu'],2)}，<a href='#c2'>→二</a>）。"
           f"双倍券在 {g['servers']} 服 {g['win_days']} 天卖出 {m(o['revenue'])}（{n(o['buyers'])} 人）；多发的道具是赠送的游戏内资源，不计成本（<a href='#c3'>→三</a>）；"
           f"锁券 BUG 释放了 {lk['released_users_total']} 人 {lk['released_total_incl_trial']} 个预占，扣券对账零差错（<a href='#c6'>→六</a>）。")
    kpi = [("券包收入 / 买家", f"{m(o['revenue'])}", f"{n(o['orders'])} 单 · {n(o['buyers'])} 人 · ARPPU {m(o['arppu'],2)}"),
           ("付费玩家付费率 / ARPU", p(o["payrate_among_payers"]), f"分母 {n(o['window_payers'])} 付费玩家 · ARPU {m(o['arpu_payers'],2)}"),
           ("原包 + 双倍包 合计净增（扣族外挤压后；大盘判不出）", f"{m(fin['lo'])}~{m(fin['hi'])}", f"日均 {m(fin['lo_per_day'])}~{m(fin['hi_per_day'])}/天 · 族外挤压 $0 · 原包被替掉 {m(opp_lo)}~{m(opp_hi)} 已含在内"),
           ("多发道具（赠送，不计成本）", f"{n(c['diamond_total'])} 钻", f"折钻名义值 {m(c['usd_total'])}，仅作参考 · 加速包每单多发 4~5 倍售价")]
    kpis = "".join(f'<div class="kpi"><div class="kl">{a}</div><div class="kv">{b}</div><div class="ks">{d}</div></div>' for a, b, d in kpi)

    # ---- 章1 领券与用券 ----
    dist = o["claimers_distribution"]
    fun = table(["环节", "人数 / 张数", "转化"], [
        ["领到券的人", n(o["claimers"]), "—"],
        ["发券（张）", n(o["coupons_issued"]), f"人均 {o['coupons_issued']/o['claimers']:.2f} 张"],
        ["用券（张）=券包单", n(o["coupons_used"]), f"用券率 {p(o['use_rate'])}"],
        ["用券买家", n(o["buyers"]), f"领券人中 {p(o['buyer_rate_of_claimers'])}；复购 {p(o['repeat_rate'])}；人均 {o['avg_orders_per_buyer']} 单；单人最多 {o['max_user_orders']} 单 / {m(o['max_user_usd'],2)}"],
        ["截至窗口终点未用的券", n(o["unused_coupons"]), f"{n(o['holders_unused'])} 人手里还有券（活动结束回收）"]])
    dist_rows = [{"_l": f"{k}张", "v": dist[str(k)]} for k in range(1, 7)]
    ch1 = chapter("c1", "一、领券与用券：发得很宽，用得很少",
                  f"{n(o['claimers'])} 人领了 {n(o['coupons_issued'])} 张券，只用掉 {p(o['use_rate'])}；领 3 张（只做登录档）的 {n(dist['3'])} 人是大头，做过累充档（≥4 张）的 {n(o['claimers_ge4'])} 人。券不缺，缺的是买的人。",
                  [("领券→用券漏斗", f"🤖 用券率 {p(o['use_rate'])}，领券人中 {p(o['buyer_rate_of_claimers'])} 买过 → 👤 绝大多数领券人没有买的意图，券本身不是门槛 → 🔧 下期券量可减、按 R 级定向。", fun),
                   ("每人领券张数", "🤖 登录 3 张是主体，≥4 张（做过累充$5档以上）只占领券人约五分之一 → 👤 累充档才是付费人群，登录券大多沉淀。",
                    bars(dist_rows, ["v"], ["#4f7cff"], ["领券人数"], fmt=lambda v: f"{v:,.0f}"))],
                  f"{win}；用券率=已用张÷已发张；领券人=窗口内有 activity_reward 的人。逐单对账：券包单 {n(lk['recon']['orders'])} = 扣券 {n(lk['recon']['debits'])}，无单无券 {lk['recon']['orders_without_debit']}、有券无单 {lk['recon']['debits_without_order']}、同人同 SKU 重复 {lk['recon']['dup_user_sku']}。<br>{src}")

    # ---- 章2 拉宽 / 拉深 ----
    inc_tbl = table(["口径", "窗口", "对照", "净增"], [
        ["A 付费玩家 ARPU 法", f"族收入 {m(inc['family_window'])} ÷ {n(inc['payers_window'])} = ${inc['arpu_family_window']:.3f}",
         f"等长窗族收入 {m(inc['family_pre_equal'])} ÷ {n(inc['payers_pre_equal'])} = ${inc['arpu_family_pre']:.3f}", m(inc["inc_A"])],
        ["B DAU 归一法（28 天基线·作废，仅作历史对照）", f"族/DAU/天 {inc['fam_per_dau_day_window']:.4f}（DAU {n(inc['dau_window'])}）",
         f"28 天 {inc['fam_per_dau_day_pre28']:.4f}（DAU {n(inc['dau_pre28'])}）", m(inc["inc_B"])],
        ["其中被吃掉的原包", f"原包实卖 {m(inc['orig_window'])}", f"C1/C2 对照日均×天数×抬升系数 应卖 {m(nf['c1']['orig_expected'])} / {m(nf['c2']['orig_expected'])}", f"−{m(opp_lo)}~{m(opp_hi)}（见净增章）"]])
    inc_tbl = inc_tbl.replace("<td>A 付费玩家 ARPU 法</td>", "<td>A 付费玩家 ARPU 法（等长前窗·作废，仅作历史对照）</td>")
    pr = inc["pairs"]
    PW = o["window_payers"]
    sku_rows = [[f"{x['coupon']}←{x['orig']}", H.escape(x["name"]), f"${x['usd_price']}", n(x["cp_n"]), m(x["cp_usd"]),
                 f"{x['cp_n']/PW*100:.2f}%", f"${x['cp_usd']/PW:.3f}", m(x["or_p_usd"]), m(x["or_w_usd"]),
                 f"{(x['cp_usd']+x['or_w_usd'])/x['or_p_usd']:.1f}×" if x["or_p_usd"] else "对照 0"] for x in pr]
    sku_tbl = table(["券包←原包", "族", "价", "券包单=买家（限购1）", "券包收入", "付费玩家付费率", "付费玩家ARPU", "原包·对照等长窗（含节日前段·描述性，作废于增量）", "原包·窗内", "族窗内÷对照"], sku_rows)
    ppl = table(["人维度", "数值", "读法"], [
        ["券包买家里「族新客」（前 28 天+对照窗没买过 19 原包）", f"{n(pe['family_new_buyers'])} 人（{p(pe['family_new_pct'])}）", f"贡献 {m(pe['family_new_usd'])}：族内拉宽"],
        ["券包买家里前 28 天零付费的", f"{n(pe['no_pay_28d_buyers'])} 人（{p(pe['no_pay_28d_pct'])}）", "几乎没拉来新付费/回流"],
        ["（作废：等长前窗）两窗都付费：买家 窗内÷对照 全游戏付费", f"{pe['ratio_buyers']:.2f}（n={n(pe['both_window_buyers'])}）", f"扣掉券包后 {pe['ratio_buyers_excl_coupon']:.2f}"],
        ["（作废：等长前窗）两窗都付费：非买家 同比值", f"{pe['ratio_nonbuyers']:.2f}（n={n(pe['both_window_nonbuyers'])}）", "已按 C1/C2 重做，见净增章「挤压」视图"]])
    fam_rows = [{"_l": "对照等长窗", "a": inc["family_pre_equal"], "b": 0}, {"_l": "活动窗", "a": inc["orig_window"], "b": inc["coupon_window"]}]
    ch2 = chapter("c2", "二、拉宽还是拉深：拉宽",
                  f"19 原包族 ARPU ×{inc['arpu_family_window']/inc['arpu_family_pre']:.1f}（描述性：对比作废的等长窗），C1/C2 粗增量（未调抬升）{m(min(nf['c1']['raw'], nf['c2']['raw']))}~{m(max(nf['c1']['raw'], nf['c2']['raw']))}（调整后 {m(nlo)}~{m(nhi)}，见<a href='#cn'>净增章</a>）；来自「付费玩家里更多人买」（付费率 {p(o['payrate_among_payers'])}、ARPPU 只有 {m(o['arppu'],2)}），不是单人花更多，也没拉来新付费（零付费买家 {p(pe['no_pay_28d_pct'])}）。",
                  [("族内净增", f"🤖 按现行 C1/C2 口径，族内调整增量 {m(nlo)}~{m(nhi)}（表中 A/B 两行是作废旧口径，只作历史对照）→ 👤 券确实把这 19 个包卖出去了，但只算族内，不是大盘净增 → 🔧 判大盘要等整期跑 ITS。",
                    bars(fam_rows, ["a", "b"], ["#9aa3b2", "#4f7cff"], ["原包", "券包"]) + inc_tbl),
                   ("逐 SKU 对照", "🤖 治疗 $1.99、美酒 $19.99、加速 $4.99 三档卖得最多；原包窗内普遍腰斩 → 👤 券包同时吃掉了原包需求，也补出新需求。", sku_tbl),
                   ("人维度", "🤖 三分之一买家是族新客，但 95% 以上本来就在付费 → 👤 拉宽发生在已付费人群内部。", ppl)],
                  f"{win}；族=原包+券包；分母=82 服窗口付费玩家 N={n(PW)}（逐 SKU 表付费率/ARPU 均 ÷{n(PW)}）；对照①=开场前等长窗（含黑五节日前段、无券），对照②=开场前 28 天按 DAU 归一。82 服窗口日均总流水 vs 前 28 天日均 {m(g['pre_daily_avg']['usd'])}：券包日均约占 4%，大盘层面淹没在波动里，<b>大盘净增未验证</b>。「原包 −71%」=窗内原包收入÷对照等长窗原包收入（未归一）；「吃掉 $」= C1/C2 对照窗原包日均 × 本窗天数 × 抬升系数 − 窗内原包实卖（与净增章、口径统一 §5/§9 一致）；表中 A 法（等长前窗）、B 法（28 天 DAU 归一）两行都是 11-30 前的旧口径，已作废，只作历史对照；现行增量口径见净增章。族内净增表（A/B 旧口径）是族层收入拆解，不单列付费率：A 行 ARPU 是族收入 ÷ 付费玩家，付费率见逐 SKU 表（分母 2,377）。<br>{src}")

    # ---- 章3 多发了什么（赠送，不计成本） ----
    cr = c["rows"]
    cost_tbl = table(["券包", "价", "单数", "每单多发（折钻→$）", "多发÷售价", "合计多发 $", "算法"],
                     [[f"{x['coupon']} {H.escape(x['name'])}", f"${x['usd_price']}", n(x["orders"]), f"{x['extra_diamond_per_order']:,} 钻 → ${x['extra_usd_per_order']:.2f}",
                       f"{x['extra_ratio_to_price']:.2f}×", m(x["extra_usd_total"]), H.escape(x["basis"])] for x in cr])
    speed = sum(x["extra_usd_total"] for x in cr if x["coupon"] in ("3740003", "3740004", "3740005"))
    three = table(["项目", "数量 / 名义值", "怎么读"], [
        ["多发道具折钻名义值（1 USD=500 钻）", f"{n(c['diamond_total'])} 钻 ≈ {m(c['usd_total'])}", "赠送的游戏内资源，<b>不计成本</b>；只用来看送得多不多、送在哪"],
        ["其中通用加速 3 档", m(speed), "每单多发 4~5 倍售价，送得偏多"],
        ["原包被替掉", f"{m(opp_lo)}~{m(opp_hi)}", "已含在「原包 + 双倍包」合计净增内，不单独计"]])
    if c["unanchored"]:
        three += f'<p class="note">未计入：{"、".join(f"{H.escape(k)} {v:,} 个" for k,v in c["unanchored"].items())}（无钻石锚）。</p>'
    ch3 = chapter("c3", "三、多发了什么（赠送道具，不计成本）",
                  f"多发道具折钻名义值按买家人均 {m(c['usd_total']/o['buyers'],1)}/人（{n(o['buyers'])} 名券包买家），" f"多发的道具和金砖是送给玩家的游戏内资源，不是真钱，不计成本。按折钻名义值参考：共 {n(c['diamond_total'])} 钻（≈{m(c['usd_total'])}），通用加速 3 档占 {m(speed)}，每单多发达售价 4~5 倍，从体验和经济平衡看送得偏多。",
                  [("多发总览", "🤖 加速包是多发的大头 → 👤 加速一次给太多会压缩后续加速类付费和养成节奏 → 🔧 下期加速包改倍率（只翻 1h 或 1.5 倍），理由是体验和经济平衡。", three),
                   ("逐 SKU 多发", "🤖 加速包多发÷售价 4.2~5.0×，其他 0.8~1.9× → 👤 加速锚 800 钻/小时，翻倍后单包送出量明显高于其他族。", cost_tbl)],
                  f"多发量=券包 Reward−原包 Reward（cfg_extract 逐道具）；钻石锚=<code>KB/方法论/tools/x3_pack_rate_compare.py</code> UNIT；5/1 分钟加速按 1h 锚折时长（未验证）；地牢药水=纯道具直购包按原包标价；1 USD=500 钻（充值口径，未用节日表 1000 钻口径）。{win}；单数=窗内券包单。<br>{src}")

    # ---- 净增量章（对齐折扣券一期） ----
    def fr(k):
        x = nf[k]; return [ni["why"][k].split("：")[0] + f"（{ni['windows'][k]['from'][5:16]}~{ni['windows'][k]['to'][5:16]}，{ni['windows'][k]['days']:g} 天）",
                           f"${x['fam_ctl_per_day']:,.0f}/天", f"${x['other_ctl_per_day']:,.0f} → ${x['other_win_per_day']:,.0f}/天", f"{x['lift']:.4f}",
                           f"{ni['win_payrate'][k]['payrate']:.2f}% / ${ni['win_payrate'][k]['arpu']:.3f}（分母 {ni['win_payrate'][k]['payers']:,}）",
                           m(x["raw"]), m(x["adj"]), m(x["orig_expected"]), m(x["cannibal"]), m(x["a_method"])]
    wp = ni["win_payrate"]["win"]
    fam_tbl = table(["对照窗", "基线期原包日均", "「其他」日均 对照→本窗", "抬升系数", "对照窗 族付费率 / 付费玩家ARPU", "粗增量", "调整增量", "原包应卖（×系数）", "被吃掉的原包", "A 法（稳健性，不进区间）"], [fr("c1"), fr("c2")]) + \
        f'<p class="note">本窗族付费率 {wp["payrate"]:.2f}% / 付费玩家 ARPU ${wp["arpu"]:.3f}（分母=本窗 82 服付费玩家 {wp["payers"]:,}）；对照窗分母=该对照窗 82 服付费玩家（窗长不同，付费率随窗长变，只作参考，增量用日均法）。</p>'
    se = ni["segments_exact"]
    seg_tbl = table(["时段", "原包 + 双倍包 合计", "族付费率", "付费玩家ARPU", "c1：段内抬升 / 调整增量", "c2：段内抬升 / 调整增量"], [
        [lbl, td(nf["c1"]["segments"][k]["fam"], nf["c1"]["segments"][k]["fam_per_day"]), f"{se[sk]['payrate']:.2f}%", f"${se[sk]['arpu']:.3f}", f"{nf['c1']['segments'][k]['lift']:.3f} / {td(nf['c1']['segments'][k]['adj'], nf['c1']['segments'][k]['adj_per_day'])}", f"{nf['c2']['segments'][k]['lift']:.3f} / {td(nf['c2']['segments'][k]['adj'], nf['c2']['segments'][k]['adj_per_day'])}"]
        for k, sk, lbl in (("1121_1125", "s1", "11-21 08:00~11-26 08:00（无折扣券）"), ("1126_1129", "s2", "11-26 08:00~11-30 00:00（与折扣券重叠）"))]) + \
        f'<p class="note">付费率/ARPU 分母=该段 82 服去重付费玩家（{se["s1"]["payers"]:,} / {se["s2"]["payers"]:,}）。</p>'
    nz = nmk["noise"]
    mk_tbl = table(["大盘（82 服全部付费）", "对照日均", "本窗日均", "本窗 − 对照×天数", "变化"], [
        [k.upper(), m(nmk[k]["all_ctl_per_day"]), m(nmk[k]["all_win_per_day"]), m(nmk[k]["raw"]), p(nmk[k]["raw_pct"])] for k in ("c1", "c2")] + [
        ["噪声", f"开场前 28 天日流水 SD {m(nz['pre28_daily_sd'])}（剔 W1 开场峰 {m(nz['pre28_daily_sd_excl_w1_peak'])}）", f"8.67 天累计 SD≈{m(nz['window_sum_sd'])}（=剔峰日 SD {m(nz['pre28_daily_sd_excl_w1_peak'])}×√8.67）", f"95% 带 ±{m(nz['window_sum_95'])}", f"族调整增量只占本窗流水 {p(nz['family_adj_share_of_window_total'])}"]])
    mk_tbl += '<p class="note">大盘层只判 82 服全部付费的流水增量，不列付费率 / 付费玩家 ARPU：大盘口径下「付费率」= 付费玩家 ÷ 付费玩家 ≡ 100%，按定义不适用；族层付费率 / ARPU 见族层增量表和分段表。</p>'
    def frw(k, label):
        r = frow[k]
        return [label, td(r["fam_win"], r["fam_win_per_day"]), f"{m(r['base_orig_per_day'])}/天", f"{r['lift']:.4f}", td(r["net"], r["net_per_day"]),
                td(r["cannibal_ref"], r["cannibal_ref_per_day"]),
                td(r["crowd"], r["crowd"] / fin["win_days"]) if r["crowd"] is not None else "未单算（同 C1/C2 主口径 0）",
                td(r["net_after_crowd"], r["net_after_crowd_per_day"]) if r["net_after_crowd"] is not None else td(r["net"], r["net_per_day"]) + "（族外挤压按 0）"]
    main_tbl = table(["基线", "窗内「原包 + 双倍包」合计", "基线期原包日均", "抬升系数", "净增（合计 − 基线×天数×系数）", "其中原包被替掉（已含在净增内，不重复扣）", "族外挤压（DID）", "扣族外挤压后净增"], [
        frw("c1", f"C1 主对照 {ni['windows']['c1']['from'][5:10]}~{ni['windows']['c1']['to'][5:10]}（4 天）"),
        frw("c2", f"C2 敏感性 {ni['windows']['c2']['from'][5:10]}~{ni['windows']['c2']['to'][5:10]}（5 天）"),
        frw("L28a", f"28 天长基线 A：{H.escape(lb['L28a']['why'])}（{lb['L28a']['days']} 天）"),
        frw("L28b", f"28 天长基线 B：{H.escape(lb['L28b']['why'])}")]) + \
        (f'<p class="note"><b>最终：「原包 + 双倍包」净增（扣族内已含 + 族外挤压后）{m(fin["lo"])}~{m(fin["hi"])}（日均 {m(fin["lo_per_day"])}~{m(fin["hi_per_day"])}/天）</b>，区间=C1/C2。'
         f'族 = 原包 + 双倍包，基线期只有原包（券包 11-21 才上）。28 天长基线作第三档敏感性：A {m(lb["L28a"]["adj"])} / B {m(lb["L28b"]["adj"])}，落在 C1/C2 区间内——差别小，因为原包日均在 $517~$590/天之间平稳，长基线 A 含万圣尾巴原包略高。'
         f'最坏情形（R 分层只取负向格，仅 C1 超R 领券未买 n={co["c1"]["by_r"]["超R"]["nonbuyer_claimed"]["n"]} 波动大）：C1 扣 {m(fin["worst_case"]["c1"]["crowd"])} 后 {m(fin["worst_case"]["c1"]["net"])}；C2 同格无挤出。付费率 / 付费玩家 ARPU 不适用：本表是族层收入的增量拆解，人群维度见第二章（分母 2,377）和挤压页签。</p>')

    def crow(k):
        c = co[k]; rows = []
        for lab, g in (("券包买家", c["buyer"]), ("领券未买（对照组，主）", c["nonbuyer_claimed"]), ("全部非买家（参考）", c["nonbuyer_all"])):
            rows.append([k.upper(), lab, n(g["n"]), f"{m(g['nf_ctl_per_day'])}/天", f"{m(g['nf_win_per_day'])}/天", f"×{g['ratio']:.3f}"])
        for rk, v in c["by_r"].items():
            bb, nn = v["buyer"], v["nonbuyer_claimed"]
            rows.append([k.upper(), f"{rk}：买家 ×{bb['ratio']:.3f}（n={bb['n']}） vs 领券未买 ×{nn['ratio']:.3f}（n={nn['n']}）" + ("（n&lt;15 波动大）" if v.get("small") else ""),
                         "—", "—", "—", f"差 {v.get('gap', 0):+.3f} → 挤出 {m(v.get('crowd_usd') or 0)}"])
        rows.append([k.upper(), "合并 DID：买家倍数 − 领券未买倍数", "—", "—", "—", f"{c['ratio_gap']:+.3f} → 挤出 {m(c['crowd_usd'])}（日均 {m(c['crowd_per_day'])}/天）"])
        return rows
    crowd_tbl = table(["对照窗", "人群（本窗与对照窗都付过费）", "人数", "对照窗 族外日均", "本窗 族外日均", "族外日均变化倍数"], crow("c1") + crow("c2")) + \
        (f'<p class="note">族外 = 全部付费 − 19 原包 − 19 双倍包。DID = 买家族外日均倍数 − 领券未买的人族外日均倍数；为负才算挤出，挤出 $ = |差| × 买家对照窗族外日均 × 本窗 {fin["win_days"]} 天。'
         f'族内挤压（原包被双倍包替掉）C1 {td(frow["c1"]["cannibal_ref"], frow["c1"]["cannibal_ref_per_day"])} / C2 {td(frow["c2"]["cannibal_ref"], frow["c2"]["cannibal_ref_per_day"])}，'
         f'= 基线原包日均×天数×系数 − 窗内原包实卖，已含在「原包 + 双倍包」净增里，不重复扣。两组是自选的（买家更头部、更活跃），只能说「没看到挤掉别处」，未验证因果。'
         f'付费率 / ARPU 不适用：本表人群按「两窗都付过费」筛选，付费率按定义=100%。</p>')

    chn = chapter("cn", "三·五、净增量（与折扣券一期同方法）",
                  f"「原包 + 双倍包」合计净增（扣族外挤压后）{m(fin['lo'])}~{m(fin['hi'])}（日均 {m(fin['lo_per_day'])}~{m(fin['hi_per_day'])}/天）：窗内合计 {td(frow['c1']['fam_win'], frow['c1']['fam_win_per_day'])}，基线期原包 {m(frow['c1']['base_orig_per_day'])}~{m(frow['c2']['base_orig_per_day'])}/天；原包被替掉 {m(opp_lo)}~{m(opp_hi)} 已含在内不重复扣；族外挤压 DID 主口径 $0（买家族外日均 ×{co['c1']['buyer']['ratio']:.2f}/×{co['c2']['buyer']['ratio']:.2f}，高于领券未买 ×{co['c1']['nonbuyer_claimed']['ratio']:.2f}/×{co['c2']['nonbuyer_claimed']['ratio']:.2f}）；28 天长基线 {m(lb['L28a']['adj'])}/{m(lb['L28b']['adj'])} 同量级。和旧数 {m(inc_lo)}~{m(inc_hi)} 差不多——抬升系数接近 1（c1 {nf['c1']['lift']:.2f} / c2 {nf['c2']['lift']:.2f}），旧数虽没乘系数但偏差不大。大盘层<b>判不出</b>：两个对照窗大盘差值一负一正（{p(nmk['c1']['raw_pct'])} / {p(nmk['c2']['raw_pct'])}），族增量只占流水 {p(nz['family_adj_share_of_window_total'])}，在 ±{m(nz['window_sum_95'])} 噪声带里。",
                  [("净增总表", f"🤖 四档基线净增都在 {m(min(r['net'] for r in frow.values()))}~{m(max(r['net'] for r in frow.values()))} → 👤 「原包 + 双倍包」合计净增稳，日均约 {m(fin['lo_per_day'])}~{m(fin['hi_per_day'])}/天 → 🔧 下期按同方法复算即可横比。", main_tbl),
                   ("挤压", f"🤖 合并 DID 差 C1 {co['c1']['ratio_gap']:+.3f} / C2 {co['c2']['ratio_gap']:+.3f}（为正=买家别处没少花）；只有 C1 超R 单格（领券未买 n={co['c1']['by_r']['超R']['nonbuyer_claimed']['n']}）为负，C2 同格无 → 👤 主口径不扣族外挤压，超R 单格作最坏情形 → 🔧 整期复跑时超R 再核。", crowd_tbl),
                   ("族层增量", f"🤖 调整增量 C1 {m(nf['c1']['adj'])} / C2 {m(nf['c2']['adj'])}，A 法稳健性 {m(ni['family_range']['a_method_lo'])}~{m(ni['family_range']['a_method_hi'])} 同量级 → 👤 族内净增稳，不随对照窗翻向 → 🔧 下期按同方法复算即可横比。", fam_tbl),
                   ("11-26~28 归因", "🤖 折扣券挂券 SKU 与 19 原包/券包零交集（Allowance 已核），族收入不重复计；两段分别用段内抬升系数，重叠段增量 $1.7k~$2.1k → 👤 重叠三天的族增量全归双倍券，大盘层不拆。", seg_tbl),
                   ("大盘层", f"🤖 大盘差值 C1 {p(nmk['c1']['raw_pct'])} / C2 {p(nmk['c2']['raw_pct'])} 随对照窗翻号；窗内累计 95% 噪声带 ±{m(nz['window_sum_95'])}（剔 W1 峰日 SD {m(nz['pre28_daily_sd_excl_w1_peak'])}×√8.67×1.96），约为族调整增量 {m(nmain)} 的 3 倍 → 👤 大盘净增判不出，别报。", mk_tbl)],
                  f"{win}。方法对齐 <code>X3_黑五_折扣券一期回归_20261130/口径统一.md</code> §2/§5：节日自然抬升系数 = 同 82 服「其他」付费（剔除 19 原包+19 券包、折扣券挂券 SKU、3735）本窗日均 ÷ 对照窗日均；粗增量 = 本窗 − 对照日均×本窗天数；调整增量 = 本窗 − 对照日均×天数×系数；A 法 = Σ本窗每日付费人数×(当日族 ARPU − 对照日均族 ARPU)。窗长不等故一律日均归一（折扣券一期是等长窗，直接相减等价）。对照窗：c1 主（{H.escape(ni['why']['c1'])}）；c2 敏感性（{H.escape(ni['why']['c2'])}）。增量区间只取 C1/C2 两个调整增量，A 法单列作稳健性、不进区间；多发道具不计成本，不算 ROI；等长前窗（11-12 16:00 起）在增量类口径中作废。<br>{src}")

    # ---- 章4 R级 × 价位 ----
    rl = g["rlevel"]
    rl_tbl = table(["R 级(11-20 快照)", "窗口付费玩家", "领券人", "买家", "付费率", "领券→买", "收入", "占比", "ARPU", "ARPPU", "人均单", "用券率"],
                   [[r["r"] + ("（n&lt;15 波动大）" if r["small"] else ""), n(r["window_payers"]), n(r["claimers"]), n(r["buyers"]),
                     p(r["payrate"]) if r["payrate"] is not None else "—", p(r["buy_of_claim"]) if r["buy_of_claim"] is not None else "—",
                     m(r["revenue"]), p(r["share"]), m(r["arpu"], 2) if r["arpu"] is not None else "—", m(r["arppu"], 2) if r["arppu"] else "—",
                     r["orders_per_buyer"] or "—", p(r["used_of_got"])] for r in rl])
    tr = g["tiers"]
    tier_tbl = table(["价位", "SKU", "券包单", "去重买家", "付费玩家付费率", "付费玩家ARPU", "ARPPU", "收入", "占比", "原包·对照等长窗（含节日前段·描述性，作废于增量）", "原包·窗内", "多发折钻名义 $（参考，不计成本）"],
                     [[t["tier"], t["skus"], n(t["orders"]), n(t["buyers"]), p(t["payrate"], 2), f"${t['arpu']:.3f}", f"${t['revenue']/t['buyers']:.2f}" if t["buyers"] else "—",
                       m(t["revenue"]), p(t["share"]), m(t["orig_pre_usd"]), m(t["orig_win_usd"]), m(t["cost_usd"])] for t in tr])
    rl_chart = bars([{"_l": r["r"][:6], "v": r["revenue"]} for r in rl], ["v"], ["#4f7cff"], ["券包收入"])
    tr_chart = bars([{"_l": t["tier"], "a": t["revenue"], "b": t["cost_usd"]} for t in tr], ["a", "b"], ["#4f7cff", "#f59e0b"], ["券包收入", "多发折钻名义$（参考）"], stacked=False)
    ch4 = chapter("c4", "四、按 R 级和价位拆",
                  f"中R 贡献最多（{p(rl[2]['share'])}），超R/大R 付费率最高（{p(rl[0]['payrate'])}/{p(rl[1]['payrate'])}）；小R 付费率 {p(rl[3]['payrate'])}、领券后只有 {p(rl[3]['buy_of_claim'])} 会买。$19.99 档拿走 {p(tr[3]['share'])} 收入，也是多发道具最多的一档。",
                  [("R 级", "🤖 越往头部付费率越高、人均单越多 → 👤 券被有付费习惯的人吃满，小R 和非R 大量领券不用 → 🔧 券量按 R 级定向。", rl_chart + rl_tbl),
                   ("价位档", "🤖 低价档单量最大但收入小，$19.99 档收入最高 → 👤 收入靠中高价档，单量靠治疗 $1.99。", tr_chart + tier_tbl)],
                  f"R 级=<code>dl_user_rlevel_all_info</code> partition 2026-11-20（开场前一天）；付费率分母=该 R 级窗口付费玩家；ARPU 同分母；无分级=快照里没有的人（多为非R/新号），其付费率分母只有快照外的窗口付费者。{win}；价位表去重买家按价位档内去重，跨档相加会重复计人；价位表付费率 / 付费玩家 ARPU 分母 = 全窗 82 服付费玩家 {n(o["window_payers"])}。<br>{src}")

    # ---- 章5 逐日 + 折扣券 ----
    dd = g["daily"]
    d_chart = bars([{"_l": d["day"][5:], "a": d["cp_usd"], "b": d["or_usd"]} for d in dd], ["a", "b"], ["#4f7cff", "#9aa3b2"], ["券包收入", "原包收入"])
    d_tbl = table(["日期", "82 服付费人数（当日分母）", "82 服流水", "券包收入", "券包买家", "当日付费玩家付费率", "当日付费玩家ARPU", "原包收入", "发券张", "折扣券用券张"],
                  [[d["day"] + ("（08:00 起 16h）" if d["day"] == g["params"]["S"][:10] else ""), n(d["payers"]), m(d["usd"]), m(d["cp_usd"]), n(d["cp_buyers"]),
                    f"{d['cp_buyers']/d['payers']*100:.1f}%", f"${d['cp_usd']/d['payers']:.2f}", m(d["or_usd"]), n(d["got"]), n(d["discount_used"])] for d in dd])
    ov_tbl = table(["11-21~25 买过券包的人", "人数", "11-26 后还买的", "继续率"], [
        ["11-26 起用过折扣券", n(dv["cont_base_disc"]), n(round(dv["cont_base_disc"] * dv["cont_rate_disc"] / 100)), p(dv["cont_rate_disc"])],
        ["没用过折扣券", n(dv["cont_base_nodisc"]), n(round(dv["cont_base_nodisc"] * dv["cont_rate_nodisc"] / 100)), p(dv["cont_rate_nodisc"])]])
    ch5 = chapter("c5", "五、逐日走势：前 3 天冲高后自然回落，折扣券没分流",
                  f"券包日收入 11-22 峰值后回落，11-22~25 日均 {m(dv['cp_usd_1122_1125_avg'])} → 11-26~28 日均 {m(dv['cp_usd_1126_1128_avg'])}；但同期发券从每天 7 千张掉到 1 千张，回落从 11-24 就开始。用过折扣券的老买家 11-26 后继续买的比例（{p(dv['cont_rate_disc'])}）反而高于没用的（{p(dv['cont_rate_nodisc'])}）。",
                  [("逐日收入", "🤖 券包收入随领券人数同步衰减，11-26 当天没有额外断崖 → 👤 回落是「券和需求被前几天吃完」，不是折扣券抢走。", d_chart),
                   ("折扣券重叠", f"🤖 折扣券用券 {n(dv['disc_users_total'])} 人里 {n(dv['disc_users_coupon_buyers'])} 人也是双倍券买家 → 👤 两张券打的是同一批人，但没有此消彼长（自选人群，未验证因果）。", ov_tbl),
                   ("逐日明细", "🤖 11-24 是 82 服整体低谷日（全服流水同步下跌），不是券的问题。", d_tbl)],
                  f"{win}；11-21 行只算 08:00 起；逐日付费率分母与全窗 2,377 不同口径，别直接比；当日付费率/ARPU 分母=当日 82 服付费人数；逐日先各自聚合再按日关联；折扣券=Item_1278/1279 buy_gift（103745 11-26~28，11-29 回收）。黑五礼包 3735 同窗日收入仅数百美元，挖孔 W2/钓鱼与本券无 SKU 重叠（原包无 Allowance、券包仅限专区），本章不拆其归因（未核）。<br>{src}")

    # ---- 章6 锁券 ----
    lk_tbl = table(["痕迹", "数值", "来源"], [
        ["券包单 vs 扣券逐单对账", f"{n(lk['recon']['orders'])} = {n(lk['recon']['debits'])}，0 差错", "③ recon"],
        ["11-23 GP 停摆期残留预占 GM 释放名单", f"{lk['gm_list_users']} 人 / {lk['gm_list_servers']} 服", "① 20261124_双倍券残留预占GM释放"],
        ["实际被释放的预占（真锁券）", f"{lk['released_users_total']} 人 / {lk['released_total_incl_trial']} 个", "① GM 14869 + 14870~14928 returnInfo"],
        ["名单 60 人中释放后（11-24 20:57 起）又买券包的", f"{n(lk['list_bought_after_release'])} 人 · {n(lk['list_orders_after_release'])} 单 · {m(lk['list_usd_after_release'],2)}", "③ lock_users"],
        ["名单 60 人中窗口终点仍有未用券", f"{n(lk['list_holding_unused_at_end'])} 人 · {n(lk['list_unused_coupons_at_end'])} 张", "③ lock_assets 余额"],
        ["4078 金砖不足反复 Prepare 无成交", f"{n(lk['healthcheck_repeat_no_order_users'])} 人（其中低余额 {n(lk['healthcheck_low_balance_users'])} 人）", f"① 体检报告 {H.escape(lk['healthcheck_window'])}"],
        ["2803199 退款案", "11-23 08:02~08:03 连续 6 笔 199 金砖扣款同刻无券包到账/扣券；11-24 21:02 iGame 补 1,999 金砖 + 1 券", "③ refund_2803199；处理口径见 case_board 11-24"],
        [">20 秒关窗残留锁券人数", "未核", "需生产日志 1010064 报错计数，数仓无事件"]])
    ch6 = chapter("c6", "六、锁券问题的影响面",
                  f"能实证的真锁券是 {lk['released_users_total']} 人 {lk['released_total_incl_trial']} 个预占（已 GM 释放），发货/扣券零差错；更大的面是 4078 金砖不足反复点无成交的 {n(lk['healthcheck_repeat_no_order_users'])} 人（截至 11-23 19:00），流失金额无法从数仓还原。",
                  [("影响面", "🤖 钱和券账都对上，问题在「买不了」不在「发错」→ 👤 影响是转化损失，量级以百人计、相对 1011 买家不小 → 🔧 下期上线前必须把预占 TTL/关窗释放修好。", lk_tbl)],
                  f"Prepare、1010064 只在生产日志（Loki），本案没有重跑，引用体检报告；数仓侧只能看到扣券/订单/余额。{win}（名单人员不限 82 服，按 uid 查）；GM 名单窗口=11-23 17:45~22:50 Loki Prepare；「释放后」=11-24 20:57 起。<br>{src}")

    # ---- 设计回溯 ----
    dz = table(["设计动作", "为什么这么设计", "实际发生", "判定"], [
        ["19 个原包做同价双倍新 SKU", "挽回衰减的原有物资包复购", f"族 ARPU ×{inc['arpu_family_window']/inc['arpu_family_pre']:.1f}，原包 {p(inc['orig_drop_vs_pre_pct'],0)}（均为对比作废的等长窗、描述性、未归一）", '<span class="b ok">生效</span>'],
        ["登录 1/2/3 天各 1 券", "让全员都有券、拉触达", f"领 3 张的 {n(dist['3'])} 人基本不用；整体用券率 {p(o['use_rate'])}", '<span class="b warn">部分错位</span>'],
        ["累充 $5/$20/$100 各 1 券", "付费人多拿券", f"≥4 张 {n(o['claimers_ge4'])} 人，买家集中在中R 以上", '<span class="b ok">生效</span>'],
        ["每 SKU 本期限购 1", "控送出量", f"人均 {o['avg_orders_per_buyer']} 单、最多 {o['max_user_orders']} 单", '<span class="b ok">生效</span>'],
        ["加速包核心道具 ×2", "覆盖高频消耗", f"多发÷售价 4~5×，折钻名义 {m(speed)}", '<span class="b warn">送得偏多</span>'],
        ["低价 $0.99–2.99 档", "入口款拉人", f"{n(tr[0]['orders'])} 单、收入占 {p(tr[0]['share'])}", '<span class="b ok">生效（拉单量）</span>'],
        ["$59.99/$99.99 美酒", "给头部深买", f"共 {n(tr[4]['orders'])} 单", '<span class="b warn">基本没人买</span>']])
    design = f'<section id="c7"><h2>七、设计回溯</h2><div class="bigcon"><a class="cl" href="#cn">→净增量</a> · 设计目的「挽回原包复购」达成；登录券和高价美酒是没打中的两处，加速包送得偏多（体验与经济平衡）。设计侧没有给数值预期，本表按材料反推（未与策划逐条确认，「没打中」类判定待用户点头）。</div>{dz}<p class="note">设计来源：<code>产出-数值设计/X3_11月黑五节日/第3包_20261030/</code> 礼包多倍券_白名单筛选_20261102、双倍礼包专页_20261109/新SKU配置代码方案_20261109、3740礼包多倍券开发交接_20261030。</p></section>'

    todo = '<section id="c8"><h2>八、待人工补充 / 未核</h2><ul>' + "".join(f"<li>{x}</li>" for x in [
        "大盘净增：券包日均约占 82 服流水 4%，阶段版无法从大盘波动里分离；整期后用 ITS 跑（周年 compute_its.py 范式）。",
        ">20 秒关窗残留锁券人数、4078 流失金额：需生产日志（Loki）1010064/Prepare 计数，本案未重跑。",
        "同窗挖孔 W2、钓鱼、黑五礼包 3735 对本券的分流：与券包无 SKU 重叠，本章只核了折扣券；其余未核。",
        "加速 5/1 分钟、硬木板钻石锚、祝福银币无锚：多发折钻名义值（仅参考，不计成本）对锚值敏感。",
        "设计回溯里「部分错位 / 基本没人买」判定：需用户/策划确认是否本就预期。",
        "券包计普通累充 900、不计节日 902：依实施 README，代码订阅者未逐行核。",
        "阶段版截至 11-29，活动到 12-02 07:59；11-30~12-02 的收入、活动结束回收的余券数待整期补。"]) + "</ul></section>"

    sug = table(["级别", "建议", "依据"], [
        ["P0", "复开前修锁券：预占加 TTL / 关窗主动释放，>20 秒关窗残留必须清零；上线前用 GM status 抽样核 pending", f"真锁券 {lk['released_users_total']} 人；4078 无成交 {n(lk['healthcheck_repeat_no_order_users'])} 人"],
        ["P0", "加速包改倍率（只翻 1h 或 1.5 倍）或移出白名单", f"加速 3 档多发折钻名义 {m(speed)}、达售价 4~5 倍；理由=体验和经济平衡"],
        ["P1", "券按 R 级/累充档定向：登录券降到 1 张，累充档保留；小R/非R 不发满", f"领 3 张的 {n(dist['3'])} 人几乎不用；小R 领→买 {p(rl[3]['buy_of_claim'])}"],
        ["P1", "保留治疗 $1.99、美酒 $19.99、加速 $4.99 作主力；$59.99/$99.99 美酒、海妖 $19.99 下架或换内容", f"高价美酒 {n(tr[4]['orders'])} 单；海妖 $19.99 {n(pr[12]['cp_n'])} 单"],
        ["P1", "复开不要紧贴原包高峰期，避免把原本会买的原包整片换成双倍", f"原包被吃 {m(opp_lo)}~{m(opp_hi)}"],
        ["P2", "折扣券和双倍券可继续同节日错开放", f"折扣券用户继续率 {p(dv['cont_rate_disc'])} ≥ 非用户 {p(dv['cont_rate_nodisc'])}"],
        ["P2", "数仓补 Prepare / 1010064 / 取消预约事件，免得锁券只能查 Loki", "本次锁券面只能引用日志报告"]])
    sug_s = f'<section id="c9"><h2>九、下期建议</h2>{sug}</section>'

    rerun = f'''<section id="c10"><h2>十、口径附录与复跑</h2><ul>
<li>完整口径见同目录 <code>口径统一.md</code>；ground truth = <code>ground_truth_{tag}.json</code>。</li>
<li>12-02 后补整期：<code>python query.py --end "2026-12-02 08:00:00" --tag full</code> → <code>python compute.py --tag full</code> → <code>python render.py --tag full</code> → 内嵌+隔离验证（README 有命令）。只改窗口终点 E 与 tag；对照等长窗、R 快照日自动跟随（R 快照仍是 11-20）。</li>
<li>收入 sum(pay_price)、pay_status=1 AND actual_charge&gt;0；1 USD=500 钻；服段=参与口径 {g['servers']} 服。</li></ul></section>'''

    nav = "".join(f'<a href="#c{i}">{t}</a>' for i, t in enumerate(["领券用券", "拉宽拉深", "多发道具", "R级价位", "逐日", "锁券", "设计回溯", "未核", "建议", "附录"], 1))
    nav = nav.replace('>多发道具</a>', '>多发道具</a><a href="#cn">净增量</a>')
    css = """:root{--bg:#f7f8fb;--fg:#1d2330;--mut:#5b6476;--card:#fff;--bd:#e3e7ef;--y:#fff7e0;--yb:#f2b705;--bl:#eef4ff;--bb:#4f7cff;--grid:#e6e9f0}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#12151c;--fg:#e6e9f0;--mut:#9aa3b2;--card:#1b2030;--bd:#2c3346;--y:#2d2610;--yb:#d9a404;--bl:#16213a;--bb:#6b8fff;--grid:#2c3346}}
:root[data-theme=dark]{--bg:#12151c;--fg:#e6e9f0;--mut:#9aa3b2;--card:#1b2030;--bd:#2c3346;--y:#2d2610;--yb:#d9a404;--bl:#16213a;--bb:#6b8fff;--grid:#2c3346}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.6 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif}
.wrap{max-width:1080px;margin:0 auto;padding:16px}h1{font-size:22px;margin:8px 0}h2{font-size:18px;margin:28px 0 10px}
.tag{display:inline-block;background:#ffefc2;color:#7a5600;border-radius:6px;padding:2px 8px;font-size:12px}
nav{position:sticky;top:0;background:var(--bg);padding:6px 0;display:flex;flex-wrap:wrap;gap:6px;z-index:2;border-bottom:1px solid var(--bd)}nav a{color:var(--bb);text-decoration:none;font-size:13px}
.one{background:var(--y);border-left:4px solid var(--yb);padding:12px;border-radius:6px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(220px,100%),1fr));gap:10px;margin:14px 0}.kpi{background:var(--card);border:1px solid var(--bd);border-radius:8px;padding:10px}
.kl{color:var(--mut);font-size:12px}.kv{font-size:22px;font-weight:700}.ks{color:var(--mut);font-size:12px}
.bigcon a.cl{margin-left:6px;font-size:12px;color:var(--bb)}.bigcon{background:var(--y);border-left:4px solid var(--yb);padding:10px 12px;border-radius:6px;margin-bottom:8px}
.vc{background:var(--bl);border-left:4px solid var(--bb);padding:8px 12px;border-radius:6px;margin:8px 0}
.chips{display:flex;gap:6px;flex-wrap:wrap}.chip{border:1px solid var(--bd);background:var(--card);color:var(--fg);border-radius:14px;padding:3px 12px;cursor:pointer}.chip.on{background:var(--bb);color:#fff;border-color:var(--bb)}
.view{display:none}.view.on{display:block}.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;background:var(--card);font-size:13px}th,td{border:1px solid var(--bd);padding:5px 7px;text-align:left;vertical-align:top}th{background:var(--bl)}
.note{color:var(--mut);font-size:12px}.chart{width:100%;height:auto;background:var(--card);border:1px solid var(--bd);border-radius:6px}.grid{stroke:var(--grid)}.ax{fill:var(--mut);font-size:11px}
.legend{font-size:12px;color:var(--mut);margin:4px 0}.lg{margin-right:12px}.lg i{display:inline-block;width:10px;height:10px;margin-right:4px;vertical-align:middle}
.b{border-radius:4px;padding:1px 6px;font-size:12px;color:#fff}.ok{background:#16a34a}.warn{background:#d97706}.bad{background:#dc2626}code{font-size:12px;word-break:break-all}.note,.one,.bigcon,.vc{overflow-wrap:anywhere}"""
    js = """document.querySelectorAll('.chips').forEach(function(g){g.addEventListener('click',function(e){var b=e.target.closest('.chip');if(!b)return;var id=b.dataset.v;g.querySelectorAll('.chip').forEach(function(x){x.classList.toggle('on',x===b)});var s=g.parentNode;s.querySelectorAll('.view').forEach(function(v){v.classList.toggle('on',v.id===id)})})});"""
    page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{H.escape(title)}</title><style>{css}</style></head>
<body><div class="wrap"><h1>{H.escape(title)}</h1><span class="tag">{"阶段版·数据截至 2026-11-29 完整日（北京），活动 12-02 07:59 结束，整期待复跑" if stage else "整期 FINAL"}</span>
<nav>{nav}</nav><p class="one">{one}</p><div class="kpis">{kpis}</div>{ch1}{ch2}{ch3}{chn}{ch4}{ch5}{ch6}{design}{todo}{sug_s}{rerun}
<p class="note">生成：render.py 只读 ground_truth_{tag}.json；未验证结论已行内标注。</p></div><script>{js}</script></body></html>"""
    name = "X3_黑五双倍券回归_阶段版_截至1129.html" if stage else "X3_黑五双倍券回归_整期_FINAL.html"
    (ROOT / name).write_text(page, encoding="utf-8")
    miss = sorted({a for a in AUD if a not in page})
    rep = {"html": name, "checked": len(set(AUD)), "missing": miss,
           "kpi_vs_json": {"revenue": o["revenue"], "buyers": o["buyers"], "inc_A": inc["inc_A"], "inc_B": inc["inc_B"], "extra_diamond_ref": c["diamond_total"], "net_family_lo": nlo, "net_family_hi": nhi}}
    (ROOT / f"render_audit_{tag}.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    print(rep)
    assert not miss


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--tag", default="stage")
    main(ap.parse_args().tag)
