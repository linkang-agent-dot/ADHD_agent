"""只读 gt.json / prefs.json → X3万圣_分R投放偏好_FINAL.html + rendered.json（审计用）"""
import json, collections, html, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
gt = json.load(open("gt.json", encoding="utf-8")); pf = json.load(open("prefs.json", encoding="utf-8"))
RS = ["超R", "大R", "中R", "小R"]


def cat(n, price):
    if "尾档" in n: return "纪念卡·低价档"
    if "纪念卡" in n: return "纪念卡·正价档"
    if "返场" in n: return "返场外显"
    if any(h in n for h in ("阿米娜", "哈妮", "露娜", "战斧女王")): return "英雄皮肤"
    if "互动信物" in n: return "互动信物"
    if "万能传奇信物" in n: return "传奇信物·折扣档" if ("五折" in n or price == 100) else "传奇信物·正价档"
    if "龙骸" in n: return "船只装备材料（龙骸）"
    if any(k in n for k in ("钥匙", "庆典弹珠", "朗姆酒券", "放大镜", "兑弹珠币")): return "抽奖/玩法道具"
    if any(k in n for k in ("头像框", "家具", "弹珠造型")): return "头像框·装饰"
    if "装备宝箱" in n: return "英雄装备宝箱"
    if "技能书" in n or "通用技能碎片" in n: return "英雄技能"
    if any(k in n for k in ("疾风远航", "集结号", "同舟共济")): return "船只技能碎片"
    return "资源·加速"


COL = {"英雄皮肤": "#d9485f", "返场外显": "#f08c9b", "互动信物": "#7048e8", "纪念卡·正价档": "#1c7ed6", "纪念卡·低价档": "#74c0fc",
       "传奇信物·折扣档": "#f59f00", "传奇信物·正价档": "#ffd43b", "船只装备材料（龙骸）": "#0ca678", "船只技能碎片": "#63e6be",
       "英雄装备宝箱": "#868e96", "英雄技能": "#adb5bd", "抽奖/玩法道具": "#e8590c", "头像框·装饰": "#da77f2", "资源·加速": "#ced4da"}
GROUPS = [("大富翁集市（4 期合并，航海代币）", ["101353", "101354", "101355", "101356"]), ("福箱集市（万圣纪念勋章）", ["101352"]),
          ("弹珠店（弹珠币）", ["1721"]), ("弹珠高级店（高级兑换券）", ["1722"]), ("猜酒杯店", ["1711"])]
raw = collections.defaultdict(float); tot = collections.defaultdict(float); price = {}
for sh, rows in pf["rows"].items():
    for r in rows: price[r["slot"]] = (r["name"], r["price"])
for r in gt["ex"]:
    n, p = price.get(r["slot"], ("?", 0)); gi = next(i for i, (_, s) in enumerate(GROUPS) if r["shop"] in s)
    raw[(gi, r["rb"], cat(n, p))] += r["amt"]; tot[(gi, r["rb"])] += r["amt"]
share = {gi: {R: {c: round(100 * raw[(gi, R, c)] / tot[(gi, R)], 1) for c in COL if raw.get((gi, R, c))} for R in RS} for gi in range(len(GROUPS))}
shopu = collections.defaultdict(dict)
for r in gt["ex_shop"]: shopu[r["shop"]][r["rb"]] = r["u"]
act = pf["active"]
LB = [("a<200", "不到 $200"), ("b200-500", "$200–500"), ("c500-1k", "$500–1,000"), ("d1k-2k", "$1,000–2,000"), ("e2k+", "$2,000 以上")]
q2b = {(r["rb"], r["lb"]): r for r in gt["q2_ltv_bucket"]}
q2g = {(r["rb"], r["cos_buyer"]): r for r in gt["q2_groups"]}
LN = gt["lines"]
E = html.escape


def g(gi, R, c): return share[gi][R].get(c, 0)


def bar(gi):
    o = []
    for R in RS:
        segs = "".join('<div style="width:%s%%;background:%s" title="%s %s%%">%s</div>' % (v, COL[c], c, v, ("%d%%" % round(v)) if v >= 7 else "")
                       for c, v in sorted(share[gi][R].items(), key=lambda x: list(COL).index(x[0])))
        o.append('<div class="br"><span class="rl">%s</span><div class="bb">%s</div></div>' % (R, segs))
    return "".join(o)


def cattable(gi):
    cs = [c for c in COL if any(share[gi][R].get(c) for R in RS)]
    h = "<table><tr><th>类别（币占比）</th>" + "".join("<th>%s</th>" % R for R in RS) + "</tr>"
    for c in cs:
        h += '<tr><td><i style="background:%s"></i>%s</td>' % (COL[c], c) + "".join("<td>%s%%</td>" % g(gi, R, c) for R in RS) + "</tr>"
    return h + "</table>"


def fmt(v):
    if not v: return "—"
    return "%s%% / %s%% / %s<small> n=%s</small>" % (v["upct"], v["cpct"], "—" if v["fill"] is None else "%d%%" % v["fill"], v["u"])


def slottable(shops):
    h = ""
    for sh in shops:
        h += "<p class='note'>%s（%s）· 兑换人数 / 窗口活跃人数：" % (pf["shops"][sh], sh) + "，".join("%s %s/%s" % (R, shopu[sh].get(R, 0), act.get(R, 0)) for R in RS) + "</p>"
        h += "<table><tr><th>兑换位</th><th>单价</th><th>限购</th>" + "".join("<th>%s<br>换的人占比 / 币占比 / 限购用掉</th>" % R for R in RS) + "</tr>"
        for r in pf["rows"][sh]:
            h += "<tr><td>%s</td><td>%s</td><td>%s</td>" % (E(r["name"]), r["price"], r["limit"] or "—") + "".join("<td>%s</td>" % fmt(r[R]) for R in RS) + "</tr>"
        h += "</table>"
    return h


legend = "".join('<span><i style="background:%s"></i>%s</span>' % (c, k) for k, c in COL.items())
t2 = "<table><tr><th>节前累计充值</th><th>中R 付费人数（分母）</th><th>买了外显直售</th><th>购买率</th><th>外显收入</th><th>每付费人外显花费</th><th>买家人均</th></tr>"
r2 = {}
zs = []
for k, lab in LB:
    x = q2b.get(("中R", k))
    if not x: continue
    zs.append(x); rate = round(100 * x["cos"] / x["payers"], 1); r2[k] = rate
    t2 += "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s%%</td><td>$%s</td><td>$%.1f</td><td>%s</td></tr>" % (
        lab, x["payers"], x["cos"], rate, format(x["cosrev"], ",.0f"), x["cosrev"] / x["payers"], ("$%.0f" % (x["cosrev"] / x["cos"])) if x["cos"] else "—")
sp, sc, sr = sum(x["payers"] for x in zs), sum(x["cos"] for x in zs), sum(x["cosrev"] for x in zs)
t2 += "<tr class='sum'><td>中R 合计</td><td>%s</td><td>%s</td><td>%.1f%%</td><td>$%s</td><td>$%.1f</td><td>$%.0f</td></tr></table>" % (sp, sc, 100 * sc / sp, format(sr, ",.0f"), sr / sp, sr / sc)
t3 = "<table><tr><th>R 级</th><th>人群</th><th>人数</th><th>节前累充中位</th><th>节日花费中位</th><th>节日花费人均</th><th>节日花费合计</th>" + "".join("<th>%s<br>买的人 / 收入</th>" % l for l in LN) + "</tr>"
for R in RS:
    for cb, lab in ((True, "买了外显直售"), (False, "没买外显、买了其他节日内容")):
        x = q2g.get((R, cb))
        if not x: continue
        t3 += "<tr><td>%s</td><td>%s</td><td>%s</td><td>$%s</td><td>$%s</td><td>$%s</td><td>$%s</td>" % (
            R, lab, x["n"], format(x["ltv50"], ",.0f"), format(x["fest50"], ",.0f"), format(x["fest_avg"], ",.0f"), format(x["fest_sum"], ",.0f"))
        t3 += "".join("<td>%s / $%s</td>" % (x["n%d" % i], format(x["rev%d" % i], ",.0f")) for i in range(len(LN))) + "</tr>"
t3 += "</table>"
zb, zn = q2g[("中R", True)], q2g[("中R", False)]
zshare = round(100 * zb["fest_sum"] / (zb["fest_sum"] + zn["fest_sum"]))
zpct = round(100 * zb["n"] / (zb["n"] + zn["n"]))
hi2k = q2b[("中R", "e2k+")]["payers"]
maxdraw = max(g(0, R, "抽奖/玩法道具") for R in RS)
ren = {"share": share, "q2_rate": r2, "zhongR_buyer": {"n": zb["n"], "ltv50": zb["ltv50"], "fest50": zb["fest50"], "fest_sum": zb["fest_sum"]},
       "zhongR_non": {"n": zn["n"], "ltv50": zn["ltv50"], "fest50": zn["fest50"]}, "zshare": zshare, "zpct": zpct, "zhongR_2k": hi2k, "maxdraw": maxdraw}
json.dump(ren, open("rendered.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

CSS = """body{font:15px/1.65 "Microsoft YaHei",system-ui,sans-serif;max-width:1080px;margin:0 auto;padding:20px 16px 60px;color:#212529;background:#fff}
h1{font-size:24px;margin:0 0 4px}h2{font-size:19px;margin:34px 0 8px;border-left:4px solid #d9485f;padding-left:10px}h3{font-size:16px;margin:20px 0 6px}
.sub{color:#868e96;font-size:13px}.one{background:#fff4e6;border-left:5px solid #f59f00;padding:12px 16px;margin:14px 0;font-size:16px}
.big{background:#fff9db;border-left:5px solid #fab005;padding:10px 14px;margin:10px 0}.small{background:#e7f5ff;border-left:5px solid #339af0;padding:8px 14px;margin:10px 0}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px;margin:12px 0}.kpi div{border:1px solid #dee2e6;border-radius:8px;padding:10px 12px}.kpi b{display:block;font-size:24px}.kpi span{font-size:13px;color:#495057}
.br{display:flex;align-items:center;margin:5px 0}.rl{width:44px;font-weight:700}.bb{flex:1;display:flex;height:28px;border-radius:4px;overflow:hidden}.bb div{color:#fff;font-size:12px;text-align:center;line-height:28px;overflow:hidden;white-space:nowrap}
.lg{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12.5px;margin:8px 0}i{display:inline-block;width:11px;height:11px;border-radius:2px;margin-right:5px}
table{border-collapse:collapse;width:100%;font-size:13px;margin:8px 0}th,td{border:1px solid #dee2e6;padding:5px 7px;text-align:left;vertical-align:top}th{background:#f1f3f5}tr.sum td{font-weight:700;background:#f8f9fa}
small{color:#868e96}.note{font-size:12.5px;color:#495057}details{margin:8px 0}summary{cursor:pointer;color:#1c7ed6}.wrap{overflow-x:auto}"""

P = []
A = P.append
A('<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>X3 万圣 · 各 R 级投放偏好</title><style>%s</style>' % CSS)
A('<h1>X3 万圣 · 各 R 级投放偏好</h1><div class="sub">窗口 10-16 08:00 ~ 11-07 08:00（兑换延到 11-09 08:00）· 万圣 102 服 · R 级 = 10-15 官方快照（快照漏掉的按累充兜底）· 跑数 2026-11-11 · 用途：给「累充线投什么」提供依据</div>')
A('<div class="one"><b>各 R 级吃的东西不一样，而且中R 不是不要外显。</b>玩家自己选兑换时：中R、大R 把最多的币花在英雄皮肤上（%s%% / %s%%），超R 花在互动信物、纪念卡和皮肤上，小R 花在低价纪念卡和折扣信物上；别的玩法的抽奖道具（钥匙、弹珠）各 R 级都很少换，正在玩的玩法自己的门票则九成人会换。<a href="#c1">看第一章</a>中R 直购外显的人少，是因为「中R」标签里主要只有节前累充 $2,000 以上的那批人在买。<a href="#c2">看第二章</a></div>' % (g(0, "中R", "英雄皮肤"), g(0, "大R", "英雄皮肤")))
A('<div class="kpi"><div><b>%s%%</b><span>中R 在大富翁集市的币花在英雄皮肤上（各类别第一）</span></div>' % g(0, "中R", "英雄皮肤"))
A('<div><b>%s%%</b><span>超R 在福箱集市的勋章花在互动信物上，18 人平均换到限购的 83%%</span></div>' % g(1, "超R", "互动信物"))
A('<div><b>%s%% 对 %s%%</b><span>中R 外显直购率：节前累充 $2,000 以上 对 $200–500</span></div>' % (r2.get("e2k+"), r2.get("b200-500")))
A('<div><b>%s%%</b><span>中R 节日花费里来自 %s 个外显买家的占比（他们只占中R 节日买家的 %s%%）</span></div></div>' % (zshare, zb["n"], zpct))

A('<h2 id="c1">一、玩家自己选的时候，各 R 级把币花在哪</h2>')
A('<div class="big"><b>英雄皮肤是中R、大R 的第一选择，超R 更要互动信物和纪念卡，别的玩法的抽奖道具很少人换。</b>判断依据是「币占比」：一个 R 级在这家店花掉的全部兑换币里，各类东西各占多少。</div>')
A('<div class="lg">%s</div>' % legend)
A('<p class="note">本章各店窗口均为 10-16 08:00 ~ 11-09 08:00、万圣 102 服。换的人占比的分母 = 该 R 级在本店兑换过的人数；币占比的分母 = 该 R 级在本店花掉的全部币；活跃人数 = 10-16 ~ 11-07 登录过的人数。非R 在各店兑换人数最多但单人币少，本页只比较四档付费 R 级，未列非R。</p>')
A('<h3>大富翁集市（4 期合并）<span class="sub">　10-16 08:00 ~ 11-09 08:00 · 万圣 102 服</span></h3><div class="small"><b>皮肤通吃中段，纪念卡分层。</b>英雄皮肤占币：超R %s%% / 大R %s%% / 中R %s%% / 小R %s%%。纪念卡正价档主要是超R、大R 在追（%s%% / %s%%），低价档小R 占 %s%%。别的玩法的抽奖道具（万圣夜钥匙、庆典弹珠）各 R 级占币都不超过 %s%%，换的人占 10–15%%。</div>' % (
    g(0, "超R", "英雄皮肤"), g(0, "大R", "英雄皮肤"), g(0, "中R", "英雄皮肤"), g(0, "小R", "英雄皮肤"), g(0, "超R", "纪念卡·正价档"), g(0, "大R", "纪念卡·正价档"), g(0, "小R", "纪念卡·低价档"), maxdraw))
A(bar(0) + '<details><summary>展开详细数据</summary><div class="wrap">%s%s</div></details>' % (cattable(0), slottable(GROUPS[0][1])))
A('<h3>福箱集市<span class="sub">　10-16 08:00 ~ 11-09 08:00 · 万圣 102 服</span></h3><div class="small"><b>互动信物是超R、大R 专属需求。</b>占币：超R %s%% / 大R %s%% / 中R %s%%。超R 18 人平均换到限购的 83%%，是这家店里高价位中最接近被限购卡住的。小R 的勋章最大一块进了折扣档传奇信物（%s%%）和英雄装备宝箱（%s%%）；中R 分散在头像框装饰（%s%%）、装备宝箱（%s%%）和传奇信物上。</div>' % (
    g(1, "超R", "互动信物"), g(1, "大R", "互动信物"), g(1, "中R", "互动信物"), g(1, "小R", "传奇信物·折扣档"), g(1, "小R", "英雄装备宝箱"), g(1, "中R", "头像框·装饰"), g(1, "中R", "英雄装备宝箱")))
A(bar(1) + '<details><summary>展开详细数据</summary><div class="wrap">%s%s</div></details>' % (cattable(1), slottable(GROUPS[1][1])))
A('<h3>弹珠店（弹珠币）<span class="sub">　10-16 08:00 ~ 11-09 08:00 · 万圣 102 服</span></h3><div class="small"><b>超R 先换养成大件，小R 的币近一半进折扣信物。</b>龙骸占币：超R %s%% / 大R %s%% / 中R %s%%；折扣档传奇信物：小R %s%% / 中R %s%% / 超R %s%%。</div>' % (
    g(2, "超R", "船只装备材料（龙骸）"), g(2, "大R", "船只装备材料（龙骸）"), g(2, "中R", "船只装备材料（龙骸）"), g(2, "小R", "传奇信物·折扣档"), g(2, "中R", "传奇信物·折扣档"), g(2, "超R", "传奇信物·折扣档")))
A(bar(2) + '<details><summary>展开详细数据</summary><div class="wrap">%s%s</div></details>' % (cattable(2), slottable(GROUPS[2][1])))
A('<h3>弹珠高级店（高级兑换券）<span class="sub">　10-16 08:00 ~ 11-09 08:00 · 万圣 102 服</span></h3><div class="small"><b>超R、大R 换互动信物和返场外显，中小R 换船只技能碎片。</b>互动信物加返场外显占币：超R %s%% / 大R %s%% / 中R %s%%；船只技能碎片：中R %s%% / 小R %s%%。超R 只有 25 人在这家店换过，单项人数很少，波动大。</div>' % (
    round(g(3, "超R", "互动信物") + g(3, "超R", "返场外显"), 1), round(g(3, "大R", "互动信物") + g(3, "大R", "返场外显"), 1), round(g(3, "中R", "互动信物") + g(3, "中R", "返场外显"), 1), g(3, "中R", "船只技能碎片"), g(3, "小R", "船只技能碎片")))
A(bar(3) + '<details><summary>展开详细数据</summary><div class="wrap">%s%s</div></details>' % (cattable(3), slottable(GROUPS[3][1])))
A('<h3>猜酒杯店（猜酒杯币）<span class="sub">　10-16 08:00 ~ 11-09 08:00 · 万圣 102 服</span></h3><div class="small"><b>本玩法的门票九成人会换，剩下的币因为没有大件只能换资源。</b>朗姆酒券（猜酒杯自己的门票）各 R 级都有 91–92%% 的人换；资源和加速占币：超R %s%% / 大R %s%% / 中R %s%% / 小R %s%%，这家店没有外显和养成大件。</div>' % (
    g(4, "超R", "资源·加速"), g(4, "大R", "资源·加速"), g(4, "中R", "资源·加速"), g(4, "小R", "资源·加速")))
A(bar(4) + '<details><summary>展开详细数据</summary><div class="wrap">%s%s</div></details>' % (cattable(4), slottable(GROUPS[4][1])))

A('<h2 id="c2">二、中R 里买外显直售的是谁</h2>')
A('<div class="big"><b>是「中R」标签里的老付费玩家。</b>中R 外显直购率随节前累充单调上升：$200–500 的 %s%%，$2,000 以上的 %s%%。%s 个买家节前累充中位 $%s，节日花费中位 $%s；没买外显的中R 节日买家是 $%s 和 $%s。</div>' % (
    r2.get("b200-500"), r2.get("e2k+"), zb["n"], format(zb["ltv50"], ",.0f"), format(zb["fest50"], ",.0f"), format(zn["ltv50"], ",.0f"), format(zn["fest50"], ",.0f")))
A('<div class="wrap">%s</div><p class="note">窗口 = 节日全窗；分母 = 窗口内该档中R 的全游戏付费人数。官方 R 级不是按累计充值划的，中R 标签下有 %s 人节前累充已超过 $2,000。</p>' % (t2, hi2k))
A('<div class="small"><b>每个 R 级里，买外显的人都是花得最深的那批。</b>这是相关关系，不能说明是外显让他们多花（未验证）。</div>')
A('<details><summary>展开详细数据</summary><div class="wrap">%s<p class="note">人数 = 节日买家；各线列 = 该人群里买这条线的人数 / 收入。</p></div></details>' % t3)

A('<h2>三、对累充线奖励的含义</h2><div class="wrap"><table><tr><th>R 级</th><th>自选时最吃</th><th>累充奖励建议</th><th>不建议</th></tr>')
A('<tr><td>超R</td><td>互动信物、纪念卡正价档、龙骸</td><td>高档位放互动信物和纪念卡，量给到现在限购之上</td><td>别的玩法的抽奖道具</td></tr>')
A('<tr><td>大R</td><td>英雄皮肤、互动信物、纪念卡</td><td>中高档位放一件英雄皮肤，再接互动信物</td><td>资源、加速</td></tr>')
A('<tr><td>中R</td><td>英雄皮肤、低价纪念卡、折扣信物</td><td>目标档放一件集市级英雄皮肤；低档放纪念卡</td><td>只放别的玩法的抽奖道具</td></tr>')
A('<tr><td>小R</td><td>低价纪念卡、折扣信物；换得起的人也换皮肤（占币 %s%%）</td><td>低档放纪念卡和少量信物</td><td>把皮肤只放在高档位（多数人够不着）</td></tr>' % g(0, "小R", "英雄皮肤"))
A('</table></div>')
A('<p class="note">奖励自选可以直接复用这组偏好：同一档给「皮肤 / 互动信物 / 纪念卡」选一，各 R 级会自己分流。</p>')

A('<h2>口径与局限</h2><ul class="note">')
A("<li>兑换 = ods_user_asset change_type='2'，reason_id = activity_exchange（101352–101356）或 shopitem_buy_item（1711 / 1721 / 1722），按 reason_sub_id 拆兑换位；份数 = 消耗 ÷ 单价，限购用掉 = 人均份数 ÷ 限购。单价、限购读 dev_festival@2d03ca25132 的 ActvExchange / ShopItemCfg；商店表的限购列未取，标「—」。</li>")
A('<li>非R（快照档位为非R 的玩家）未列入各表；限购写 9999 的兑换位等于不限购，「限购用掉」一栏对它们没有意义。猜酒杯店的币是 Item_9201003，是否只在猜酒杯里产出未核。</li>')
A('<li>币占比受定价和限购影响：限购 1 件的东西占比有上限，便宜的东西人多币少。它反映的是「在这套定价下的选择」，不是脱离价格的偏好。</li>')
A('<li>兑换币多数由付费带出，花得多的人币多、可选范围大；小R 没换皮肤可能是换不起（未验证）。</li>')
A('<li>收入 = sum(pay_price)，pay_status=1 且 actual_charge&gt;0；外显直售包 = 整体回归 line_r.json 的「外显直售」线。节前累充 = 截至 10-15 的历史累充。</li>')
A('<li>没有回答的问题：累充奖励放这些东西后玩家会不会多花。兑换数据只说明「给了会不会要」，不说明「会不会为它多充」。</li>')
A('<li>来源：① 历史 = X3_万圣_整体回归_20261109（口径统一.md、line_r.json）、X3_周年庆_付费结构_20260923 的 q4_ex.py（方法）② 配置 = ActvExchange / ShopItemCfg / ActvOnline @2d03ca25132；兑换结算代码未核 ③ 数仓 = 本目录 compute.py，2026-11-11。</li></ul></html>')
open("X3万圣_分R投放偏好_FINAL.html", "w", encoding="utf-8").write("\n".join(P))
open("gen_summary.json", "w", encoding="utf-8").write(json.dumps({"share": share, "q2": r2, "zshare": zshare, "zpct": zpct, "zb": ren["zhongR_buyer"], "zn": ren["zhongR_non"], "hi2k": hi2k, "maxdraw": maxdraw}, ensure_ascii=False, indent=1))
print("ok")
