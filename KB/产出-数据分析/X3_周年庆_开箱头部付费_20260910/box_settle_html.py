# -*- coding: utf-8 -*-
"""吃 box_settle_raw.json 出自包含 HTML（纯表格，无外链资源）"""
import json, os, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
D = os.path.dirname(os.path.abspath(__file__))
r = json.load(open(os.path.join(D, "box_settle_raw.json"), encoding="utf-8"))
CFG, slots = r["cfg"], r["slots"]
packs = r.get("key_packs", {})
tiers = {int(k): v for k, v in CFG["rank_tiers"].items()}
cap = {int(k): v for k, v in CFG["rank_cap"].items()}

rows = []
for e in r["exchange"]:
    sid = e["reason_sub_id"].split("_")[-1]
    s = slots.get(sid, {})
    price = s.get("price", 0) or 1
    copies = e["medals"] // price
    lim = s.get("limit", 0)
    rows.append(dict(sid=sid, name=s.get("name") or s.get("item"), qty=s.get("qty", 1),
                     price=price, limit=lim, users=e["users"], medals=e["medals"],
                     copies=copies, per_user=copies / e["users"],
                     fill=(copies / e["users"] / lim * 100) if lim else None))
rows.sort(key=lambda x: -x["medals"])
spent = sum(x["medals"] for x in rows)
gain = {x["reason_id"]: x for x in r["medal_flow"] if x["change_type"] == "1"}
tot_gain = sum(x["amt"] for x in gain.values())
tot_spend = sum(x["amt"] for x in r["medal_flow"] if x["change_type"] == "2")
op = r["opens"][0]
rk = sorted(r["rank"], key=lambda x: -x["tier"])
for x in rk:
    x["box_usd"] = x["core_usd"] + x["bp_usd"] + x["bundle_usd"]
rk_users = sum(x["users"] for x in rk)
rk_all = sum(x["all_usd"] for x in rk)
rk_box = sum(x["box_usd"] for x in rk)
rk_opens = sum(x["opens"] for x in rk)
rk_bought = sum(x["keys_bought"] for x in rk)
rk_got = sum(x["keys_got"] for x in rk)
coh = {x["grp"]: x for x in r["cohort"]}
all_usd = sum(x["usd"] for x in r["cohort"])
all_payers = sum(x["payers"] for x in r["cohort"])
exch_users = [x for x in r["medal_flow"] if x["change_type"] == "2"][0]["users"]
ls = {x["grp"]: x for x in r["line_split"]}
line_usd = sum(x["usd"] for x in r["line_split"])
line_buyers = sum(x["buyers"] for x in r["line_split"])
ksrc = sorted(r["key_src"], key=lambda x: -x["amt"])
ktot = sum(x["amt"] for x in ksrc)
kbuy = sum(x["amt"] for x in ksrc if x["reason_id"] == "buy_gift")
LAYER = {}
for s_ in CFG["sku_core"]:   LAYER[s_] = "核心钥匙包"
for s_ in CFG["sku_bp"]:     LAYER[s_] = "福箱通行证"
for s_ in CFG["sku_bundle"]: LAYER[s_] = "捆绑顺带"

f = lambda n: "{:,}".format(int(n))
m = lambda n: "${:,.0f}".format(n)


def kpi(v, lab, sub=""):
    return ('<div class="k"><div class="kv">%s</div><div class="kl">%s</div>'
            '<div class="ks">%s</div></div>') % (v, lab, sub)


CSS = """
:root{--bg:#f7f8fa;--card:#fff;--ink:#1b1f24;--dim:#6b7480;--line:#e4e7ec;--hi:#b3261e;--ok:#1d7a3e;--warn:#9a6400;--acc:#2f5fd0}
@media(prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#14171a;--card:#1c2025;--ink:#e8eaed;--dim:#98a2ae;--line:#2c3239;--hi:#ff8a80;--ok:#5fd18a;--warn:#e0b050;--acc:#8ab0ff}}
:root[data-theme="dark"]{--bg:#14171a;--card:#1c2025;--ink:#e8eaed;--dim:#98a2ae;--line:#2c3239;--hi:#ff8a80;--ok:#5fd18a;--warn:#e0b050;--acc:#8ab0ff}
*{box-sizing:border-box}
body{margin:0;padding:24px 16px 60px;background:var(--bg);color:var(--ink);font:14px/1.6 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif}
.w{max-width:1120px;margin:0 auto}
h1{font-size:22px;margin:0 0 4px}
h2{font-size:16px;margin:32px 0 10px;padding-left:9px;border-left:3px solid var(--acc)}
.sub{color:var(--dim);font-size:13px;margin-bottom:18px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:14px 0}
.k{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.kv{font-size:21px;font-weight:650;letter-spacing:-.4px}
.kl{color:var(--dim);font-size:12px;margin-top:2px}
.ks{color:var(--dim);font-size:11px;margin-top:3px}
.tw{overflow-x:auto}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden;font-variant-numeric:tabular-nums}
th,td{padding:8px 10px;text-align:right;border-bottom:1px solid var(--line);white-space:nowrap}
th{background:rgba(127,127,127,.07);font-weight:600;color:var(--dim);font-size:12px}
td:first-child,th:first-child,td.l,th.l{text-align:left}
tr:last-child td{border-bottom:0}
tr.sum td{font-weight:650;background:rgba(127,127,127,.06)}
.hi{color:var(--hi);font-weight:600}
.ok{color:var(--ok)}
.warn{color:var(--warn)}
.note{background:var(--card);border:1px solid var(--line);border-left:3px solid var(--warn);border-radius:8px;padding:10px 14px;margin:12px 0;color:var(--dim);font-size:13px}
.note.red{border-left-color:var(--hi)}
.note b{color:var(--ink)}
code{background:rgba(127,127,127,.13);padding:1px 5px;border-radius:4px;font-size:12px}
"""

H = []
H.append('<!doctype html><html lang="zh"><head><meta charset="utf-8">'
         '<meta name="viewport" content="width=device-width,initial-scale=1">'
         '<title>周年福箱池1 兑换与榜单</title><style>' + CSS + '</style></head><body><div class="w">')

H.append("<h1>周年福箱 池1(凌霜) · 兑换商店 + 排行榜付费</h1>")
H.append('<div class="sub">窗口 %s ~ %s（池1 已于 09-14 结算）· 96 服 · AO 101031 / 兑换 AO 101346 / 榜 RankCfg 2010<br>'
         '收入口径 <code>sum(pay_price)</code>（美元标价，跨币种可加）· '
         '<b>「福箱线付费」＝只算给钥匙的 SKU；「全游戏付费」＝该玩家同窗口买的全部东西，两者别混用</b></div>'
         % (CFG["d1"], CFG["d2"]))

H.append('<div class="kpis">')
H.append(kpi(f(op["openers"]), "开箱玩家", "%s 服 · 共 %s 次" % (op["servers"], f(op["opens"]))))
H.append(kpi(m(line_usd), "福箱线全服收入", "%s 买家" % f(line_buyers)))
H.append(kpi("%.1f%%" % (ls["A_rank"]["usd"] / line_usd * 100), "榜上 %d 人占福箱线" % rk_users,
             "%s（全游戏口径只有 %.1f%%）" % (m(ls["A_rank"]["usd"]), rk_all / all_usd * 100)))
H.append(kpi("%.1f%%" % (exch_users / op["openers"] * 100), "兑换渗透", "%s 人用过勋章" % f(exch_users)))
H.append(kpi("%d/100" % rk_users, "榜单实际填充", "门槛 RankCondition=2500"))
H.append('</div>')

H.append('<div class="note red"><b>口径纠正（2026-09-16）</b>：初版把"榜上 54 人窗口内的<b>全游戏</b>付费 %s"'
         '当成了活动付费。实测这 54 人窗口内买了 <b>668 个不同 SKU</b>，福箱线只占 <b>%.0f%%</b>（%s）。'
         '本页两个口径分开列，判"榜的威力"请用<b>福箱线</b>口径。</div>'
         % (m(rk_all), rk_box / rk_all * 100, m(rk_box)))

# ---------- 一、勋章盘子 ----------
H.append("<h2>一、勋章盘子（产出 → 消耗 → 沉淀）</h2><div class=tw><table>"
         "<tr><th class=l>口径</th><th>数量</th><th>占比</th><th>人数</th></tr>")
for k, lab in [("activity_crafting_reward", "开箱直接产出"), ("activity_reward", "阶段奖(累计开箱档)"),
               ("buy_gift", "礼包附带"), ("igame", "GM/补发"),
               ("item_op_activity_unclaimed_reward", "活动关闭未领补发")]:
    if k in gain:
        g = gain[k]
        H.append("<tr><td class=l>%s</td><td>%s</td><td>%.1f%%</td><td>%s</td></tr>"
                 % (lab, f(g["amt"]), g["amt"] / tot_gain * 100, f(g["users"])))
H.append('<tr class=sum><td class=l>产出合计</td><td>%s</td><td>100%%</td><td>%s</td></tr>' % (f(tot_gain), f(op["openers"])))
H.append('<tr><td class=l>兑换消耗</td><td>%s</td><td>%.1f%%</td><td>%s</td></tr>'
         % (f(tot_spend), tot_spend / tot_gain * 100, f(exch_users)))
H.append('<tr class=sum><td class=l>期末沉淀（未花）</td><td class=hi>%s</td><td class=hi>%.1f%%</td><td>—</td></tr></table></div>'
         % (f(tot_gain - tot_spend), (tot_gain - tot_spend) / tot_gain * 100))
H.append('<div class="note"><b>沉淀不等于浪费</b>：期2 珍宝集市（AO 101347）沿用同一枚勋章 <code>Item_1227</code>，'
         '13 个兑换位与期1 完全同构、限购重置 ⇒ 这 %s 勋章可带到 W3-W4 再花，还能再买一轮限购位。</div>' % f(tot_gain - tot_spend))

# ---------- 二、兑换商店 ----------
H.append("<h2>二、兑换商店 13 个位（按吃掉的勋章排序）</h2><div class=tw><table>"
         "<tr><th class=l>兑换位</th><th class=l>商品</th><th>单价</th><th>限购</th><th>兑换人</th>"
         "<th>份数</th><th>人均</th><th>吃掉勋章</th><th>占比</th><th>限购达成</th></tr>")
for x in rows:
    cls = "hi" if (x["fill"] is not None and x["fill"] >= 95) else ("warn" if (x["fill"] is not None and x["fill"] >= 55) else "")
    fill = ('<span class="%s">%.0f%%</span>' % (cls, x["fill"])) if x["fill"] is not None else "—"
    H.append("<tr><td class=l>%s</td><td class=l>%s%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td>"
             "<td>%.1f</td><td>%s</td><td>%.1f%%</td><td>%s</td></tr>"
             % (x["sid"], x["name"], (" ×%d" % x["qty"]) if x["qty"] > 1 else "", f(x["price"]),
                x["limit"] if x["limit"] else "∞", f(x["users"]), f(x["copies"]), x["per_user"],
                f(x["medals"]), x["medals"] / spent * 100, fill))
H.append('<tr class=sum><td class=l colspan=7>合计</td><td>%s</td><td>100%%</td><td></td></tr></table></div>' % f(spent))
H.append('<div class="note"><b>怎么读“限购达成”</b>＝人均份数 ÷ 限购上限。'
         '<span class="hi">≈100%</span>＝被限购卡死（想买买不到，加量候选）；'
         '<span class="warn">55-65%</span>＝限购没卡住，是勋章不够；&lt;10% ＝限购形同虚设，玩家只是顺手买。</div>')

# ---------- 三、排行榜 ----------
H.append("<h2>三、排行榜 2010（跨服单组，96 服一个榜）· 09-14 真实结算名单</h2><div class=tw><table>"
         "<tr><th class=l>名次段</th><th>实际/名额</th><th>福箱线付费</th><th>其中核心钥匙包</th><th>通行证</th>"
         "<th>捆绑顺带</th><th>全游戏付费</th><th>福箱占比</th><th>人均开箱</th><th>钥匙靠买</th></tr>")
for x in rk:
    H.append("<tr><td class=l>%s</td><td>%d/%d</td><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td>"
             "<td>%s</td><td>%.0f%%</td><td>%s</td><td>%.0f%%</td></tr>"
             % (tiers.get(x["tier"], "?"), x["users"], cap.get(x["tier"], 0), m(x["box_usd"]),
                m(x["core_usd"]), m(x["bp_usd"]), m(x["bundle_usd"]), m(x["all_usd"]),
                x["box_usd"] / x["all_usd"] * 100, f(x["avg_opens"]),
                x["keys_bought"] / x["keys_got"] * 100 if x["keys_got"] else 0))
H.append('<tr class=sum><td class=l>合计</td><td>%d/100</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td>'
         '<td>%s</td><td>%.0f%%</td><td>%s</td><td>%.0f%%</td></tr></table></div>'
         % (rk_users, m(rk_box), m(sum(x["core_usd"] for x in rk)), m(sum(x["bp_usd"] for x in rk)),
            m(sum(x["bundle_usd"] for x in rk)), m(rk_all), rk_box / rk_all * 100,
            f(rk_opens / rk_users), rk_bought / rk_got * 100))
H.append('<div class="note"><b>名次段怎么来的（不是按花费估的）</b>：8 个名次段配了 8 种互不相同的加速数量'
         '（30/25/20/15/11/7/5/3），结算邮件 <code>MailTemplate 1000018</code> 把它发到玩家身上，'
         '所以 <code>Item_11015</code> 的到账数量就是名次段的唯一指纹 ⇒ 这是真实榜，不是按花费排序的代理。</div>')
H.append('<div class="note"><b>榜没填满</b>：<code>RankCfg 2010.RankCondition=2500</code> ＝ 上榜要 2500 积分。'
         '全服开箱 ≥2500 次的只有 <b>57</b> 人，领到奖的 <b>%d</b> 人 ⇒ 积分≈开箱次数口径成立；'
         '51-100 名这 50 个名额只坐了 7 个人，21-50 名坐了 27/30。'
         '<b>门槛按 2500 次（≈$625 的钥匙）设，把榜的下半截清空了。</b></div>' % rk_users)
H.append('<div class="note"><b>榜首不是被福箱榨出来的</b>：No.1 窗口内全游戏花了 %s，但福箱线只占 %s（%.0f%%）——'
         '他本来就是大 R，福箱只是他顺手玩的一条线。看"活动拉深了谁"要用福箱线口径，别拿全游戏付费邀功。</div>'
         % (m(rk[0]["all_usd"]), m(rk[0]["box_usd"]), rk[0]["box_usd"] / rk[0]["all_usd"] * 100))

# ---------- 三B、前 20 名逐名 ----------
TIERRANGE = {30: (1, 1), 25: (2, 2), 20: (3, 3), 15: (4, 5), 11: (6, 10),
             7: (11, 20), 5: (21, 50), 3: (51, 100)}
tp = r.get("top_players", [])
misfit = [n for n, x in enumerate(tp[:25], 1)
          if not (TIERRANGE[int(x["tier"])][0] <= n <= TIERRANGE[int(x["tier"])][1])]
if tp:
    H.append("<h2>三B、前 20 名逐名</h2>")
    H.append('<div class="note"><b>名次怎么定的</b>：段指纹只能定位到「段」（No.4-5 两人、No.6-10 五人…），'
             '段内顺序靠<b>开箱次数降序</b>。校验：把前 25 人按开箱次数排序后，每个人的段指纹都落在'
             '该序号应在的段里，<b>%s</b> ⇒ 积分＝开箱次数口径成立，逐名可信。</div>'
             % ("零错位" if not misfit else ("有 %d 个错位：序号 %s，段内名次仅供参考"
                                             % (len(misfit), ",".join(map(str, misfit))))))
    H.append('<div class=tw><table><tr><th class=l>名次</th><th class=l>服</th><th class=l>玩家ID</th>'
             '<th>开箱次数</th><th>买来的钥匙</th><th>买占比</th><th>锚点</th><th>连锁</th><th>抢购</th>'
             '<th>通行证</th><th>捆绑</th><th>福箱线</th><th>全游戏</th><th>福箱占比</th><th>每百把成本</th></tr>')
    T20 = tp[:20]
    agg = dict(opens=0, bought=0, got=0, anchor=0, chain=0, flash=0, bp=0, bundle=0, box=0, usd=0)
    for n, x in enumerate(T20, 1):
        gv = lambda k: float(x.get(k) or 0)
        core = gv("anchor") + gv("chain") + gv("flash")
        boxv = core + gv("bp") + gv("bundle")
        bought, got, usd = gv("bought"), gv("got"), gv("usd")
        for k, v in [("opens", gv("opens")), ("bought", bought), ("got", got), ("anchor", gv("anchor")),
                     ("chain", gv("chain")), ("flash", gv("flash")), ("bp", gv("bp")),
                     ("bundle", gv("bundle")), ("box", boxv), ("usd", usd)]:
            agg[k] += v
        H.append("<tr><td class=l>%d</td><td class=l>%s</td><td class=l>%s</td><td>%s</td><td>%s</td>"
                 "<td>%.0f%%</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td>"
                 "<td><b>%s</b></td><td>%s</td><td>%.0f%%</td><td>%s</td></tr>"
                 % (n, x["sid"], x["user_id"], f(gv("opens")), f(bought),
                    bought / got * 100 if got else 0, m(gv("anchor")), m(gv("chain")), m(gv("flash")),
                    m(gv("bp")), m(gv("bundle")), m(boxv), m(usd),
                    boxv / usd * 100 if usd else 0,
                    ("$%.1f" % (core / bought * 100)) if bought else "—"))
    H.append('<tr class=sum><td class=l colspan=3>Top20 合计</td><td>%s</td><td>%s</td><td>%.0f%%</td>'
             '<td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td>'
             '<td>%.0f%%</td><td>%s</td></tr></table></div>'
             % (f(agg["opens"]), f(agg["bought"]), agg["bought"] / agg["got"] * 100,
                m(agg["anchor"]), m(agg["chain"]), m(agg["flash"]), m(agg["bp"]), m(agg["bundle"]),
                m(agg["box"]), m(agg["usd"]), agg["box"] / agg["usd"] * 100,
                "$%.1f" % ((agg["anchor"] + agg["chain"] + agg["flash"]) / agg["bought"] * 100)))
    srvset = sorted(set(x["sid"] for x in T20))
    H.append('<div class="note"><b>入榜线</b>：No.20 开箱 %s 次、福箱线花 %s。'
             'Top20 合计开箱 %s 次＝全服 %.1f%%，福箱线 %s＝全服福箱收入的 %.1f%%、54 人的 %.1f%%。'
             '来自 <b>%d 个服</b>（%s）——没有扎堆，是真跨服竞争。</div>'
             % (f(float(T20[-1]["opens"])),
                m(sum(float(T20[-1].get(k) or 0) for k in ("anchor", "chain", "flash", "bp", "bundle"))),
                f(agg["opens"]), agg["opens"] / op["opens"] * 100, m(agg["box"]),
                agg["box"] / line_usd * 100, agg["box"] / rk_box * 100, len(srvset), ",".join(srvset)))
    _no1 = m(float(T20[0].get("usd") or 0))
    H.append('<div class="note"><b>两个值得看的分化</b>：'
             '①<b>「福箱占比」从 18% 到 90%</b>——No.1 全游戏花 ' + _no1 + ' 但福箱只占 18%（大 R 顺手玩），'
             '名次靠后的反而 80-90% 的钱都砸在福箱上（专为冲榜而来）。'
             '②<b>「每百把成本」$19.9~$24.5</b>（配置 4.0 把/$＝$25/百把）——差 23%，'
             '差在有没有吃连锁的免费位：榜上有人连锁一分没买、全靠无限购锚点顶（成本最高那几个），'
             '这类玩家是「买法吃亏」，也是客诉/补偿的高发人群。</div>')

# ---------- 四、福箱线收入结构 ----------
H.append("<h2>四、福箱线收入结构（全服 %s / %s 买家）</h2>" % (m(line_usd), f(line_buyers)))
H.append('<div class=tw><table><tr><th class=l>人群</th><th>买家</th><th>笔数</th><th>金额</th><th>占福箱线</th></tr>')
for k, lab in [("A_rank", "榜上 %d 人" % rk_users), ("B_other", "其余买家")]:
    if k in ls:
        c = ls[k]
        H.append("<tr><td class=l>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%.1f%%</td></tr>"
                 % (lab, f(c["buyers"]), f(c["orders"]), m(c["usd"]), c["usd"] / line_usd * 100))
H.append('<tr class=sum><td class=l>合计</td><td>%s</td><td>%s</td><td>%s</td><td>100%%</td></tr></table></div>'
         % (f(line_buyers), f(sum(x["orders"] for x in r["line_split"])), m(line_usd)))

H.append('<div class=tw style="margin-top:12px"><table>'
         '<tr><th class=l>SKU</th><th class=l>层</th><th class=l>配置备注</th><th>售价</th><th>给钥匙</th>'
         '<th>笔数</th><th>买家</th><th>服数</th><th>金额</th><th>占比</th></tr>')
for x in sorted(r["line_sku"], key=lambda y: -y["usd"]):
    p = packs.get(x["iap_id"], {})
    H.append("<tr><td class=l>%s</td><td class=l>%s</td><td class=l>%s</td><td>%s</td><td>%s</td>"
             "<td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%.1f%%</td></tr>"
             % (x["iap_id"], LAYER.get(x["iap_id"], "—"), (p.get("note") or "—")[:26],
                ("$" + p["usd"]) if p.get("usd") else "—", p.get("keys", "—"),
                f(x["orders"]), f(x["buyers"]), x["servers"], m(x["usd"]), x["usd"] / line_usd * 100))
H.append('<tr class=sum><td class=l colspan=8>合计</td><td>%s</td><td>100%%</td></tr></table></div>' % m(line_usd))
missing = [s_ for s_ in (CFG["sku_core"] + CFG["sku_bp"] + CFG["sku_bundle"])
           if s_ not in set(x["iap_id"] for x in r["line_sku"])]
if missing:
    H.append('<div class="note"><b>全服 0 笔（配置在但没卖出去）</b>：<code>%s</code>。'
             '同族兄弟档有成交 ⇒ 是这几档漏投放，不是整个活动没开。</div>' % ", ".join(missing))

# ---------- 四B、福箱线再拆细：族 × 名次段 + 逐档 ----------
TSVDIR = r"C:\x3\gdconfig-df\tsv"
FAM = [tuple(x) for x in CFG.get("families", [])]
srv = {x["iap_id"]: x for x in r["line_sku"]}
ts = {}
for x in r.get("tier_sku", []):
    ts.setdefault(int(x["tier"]), {})[x["iap_id"]] = x
fsl = {}
try:
    for line in open(os.path.join(TSVDIR, "ActvFlashSale__ActvFlashSalePack.tsv"), encoding="utf-8"):
        c = line.rstrip("\n").split("\t")
        if len(c) > 5 and c[0].isdigit() and c[2].isdigit():
            fsl[c[2]] = c[5]          # PackId -> GlobalLimit(全服限量/单场)
except Exception:
    pass

H.append("<h2>四B、福箱线再拆细（为什么「福箱线」大于「核心钥匙包」）</h2>")
H.append('<div class="note"><b>三层的定义</b>：福箱线 ＝ ①核心钥匙包（锚点＋连锁＋抢购，买它就是为了钥匙）'
         ' ＋ ②福箱通行证（BP，钥匙发在轨道里、不在礼包内容里）＋ ③捆绑顺带（每日礼包/装饰特惠，主体不是钥匙但附带给）。'
         '「核心钥匙包」只是福箱线的一部分，两个数本就不该相等。下面按族拆开。</div>')

H.append('<div class=tw><table><tr><th class=l>名次段</th>')
for n, _ in FAM:
    H.append("<th>%s</th>" % n)
H.append("<th>合计</th></tr>")
famtot = {n: 0.0 for n, _ in FAM}
for x in rk:
    row = ts.get(x["tier"], {})
    H.append("<tr><td class=l>%s</td>" % tiers.get(x["tier"], "?"))
    rs = 0.0
    for n, ids in FAM:
        v = sum(row.get(i, {}).get("usd", 0) for i in ids)
        famtot[n] += v
        rs += v
        H.append("<td>%s</td>" % (m(v) if v else "—"))
    H.append("<td><b>%s</b></td></tr>" % m(rs))
_g = sum(famtot.values()) or 1
H.append('<tr class=sum><td class=l>合计</td>')
for n, _ in FAM:
    H.append("<td>%s</td>" % m(famtot[n]))
H.append("<td>%s</td></tr>" % m(_g))
H.append('<tr class=sum><td class=l>占福箱线</td>')
for n, _ in FAM:
    H.append("<td>%.1f%%</td>" % (famtot[n] / _g * 100))
H.append("<td>100%</td></tr></table></div>")

H.append('<div class=tw style="margin-top:12px"><table>'
         '<tr><th class=l>SKU</th><th class=l>档位</th><th>售价</th><th>钥匙</th><th>把/$</th>'
         '<th>限购</th><th>榜上笔数</th><th>榜上金额</th><th>全服笔数</th><th>全服金额</th><th>榜占该档</th></tr>')
for n, ids in FAM:
    H.append('<tr class=sum><td class=l colspan=11>%s</td></tr>' % n)
    for i in ids:
        sv = srv.get(i)
        if not sv:
            continue
        pk = packs.get(i, {})
        agg = [0, 0.0]
        for t in ts:
            if i in ts[t]:
                agg[0] += ts[t][i]["orders"]
                agg[1] += ts[t][i]["usd"]
        usd = float(pk.get("usd") or 0)
        keys = pk.get("keys", 0)
        if not usd and sv["orders"]:
            usd = round(sv["usd"] / sv["orders"], 2)   # 抢购档价在 ActvFlashSalePack，按均价反推
        lim = fsl.get(i)
        limtxt = ("全服%s/场" % lim) if lim else (pk.get("buycount") or "—")
        H.append("<tr><td class=l>%s</td><td class=l>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td>"
                 "<td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%.0f%%</td></tr>"
                 % (i, (pk.get("note") or "—")[:24], ("$%.2f" % usd) if usd else "—",
                    keys or "—", ("%.1f" % (keys / usd)) if (usd and keys) else "—", limtxt,
                    f(agg[0]), m(agg[1]), f(sv["orders"]), m(sv["usd"]),
                    agg[1] / sv["usd"] * 100 if sv["usd"] else 0))
H.append("</table></div>")
H.append('<div class="note"><b>三条能直接用的</b>：'
         '①<b>档位越贵越是冲榜专用</b>——锚点 $4.99 档榜上只占 21%，$99.99 档占 93%；连锁同理 34%→94%。'
         '②<b>连锁卖得比锚点多</b>（$45.4k vs $26.0k），因为连锁带免费位、性价比高；'
         '玩家先把连锁限购买光，再上无限购的锚点续弹药 ⇒ 这就是 130067 榜上占比 93% 的原因。'
         '③<b>抢购钥匙档是全场最划算的 5.0 把/$（锚点/连锁都是 4.0），但受 <code>GlobalLimit</code> 全服限量</b>：'
         '211133 限 10 件/场、正好卖光 10 笔 ⇒ 不是没人买，是根本没几件可买。'
         '要给头部续弹药，这个阀门比调 ROI 直接。</div>')

# ---------- 五、钥匙来源 ----------
H.append('<h2>五、钥匙从哪来（判「靠买还是白给」）</h2><div class=tw><table>'
         "<tr><th class=l>来源</th><th>人数</th><th>钥匙数</th><th>占比</th></tr>")
SRC = {"activity_reward": "活动奖励(免费投放)", "buy_gift": "礼包购买(含免费位)",
       "activity_battle_pass_score_reward": "BP 积分奖励",
       "item_op_activity_unclaimed_reward": "关服未领补发",
       "activity_progress_pack_final_reward": "进度礼包终奖",
       "activity_exchange": "其他兑换", "item_op_activity_wishing_pool_reward": "许愿池", "igame": "GM"}
for x in ksrc:
    H.append("<tr><td class=l>%s</td><td>%s</td><td>%s</td><td>%.1f%%</td></tr>"
             % (SRC.get(x["reason_id"], x["reason_id"]), f(x["users"]), f(x["amt"]), x["amt"] / ktot * 100))
H.append('<tr class=sum><td class=l>全服合计</td><td>—</td><td>%s</td><td>100%%</td></tr></table></div>' % f(ktot))
H.append('<div class="note"><b>大盘 vs 冲榜段差一倍</b>：全服钥匙只有 <b>%.1f%%</b> 是买来的，'
         '但榜上 %d 人是 <b>%.0f%%</b> 靠买（%s / %s 把）⇒ 冲榜段才是真正吃付费钥匙的人群。'
         '⚠️ <code>buy_gift</code> 里含免费位，直接算"每美元几把"会偏高（实测 %.2f 把/$ vs 配置 4.0）。</div>'
         % (kbuy / ktot * 100, rk_users, rk_bought / rk_got * 100, f(rk_bought), f(rk_got),
            rk_bought / sum(x["core_usd"] + x["bundle_usd"] for x in rk)))

# ---------- 六、三人群（全游戏口径） ----------
H.append("<h2>六、三人群对照（全游戏口径，看活动拉动的是谁）</h2><div class=tw><table>"
         "<tr><th class=l>人群</th><th>付费人数</th><th>全游戏付费</th><th>占全服收入</th><th>ARPPU</th></tr>")
lbl = {"A_rank": "榜上 %d 人" % rk_users, "B_open_norank": "开箱但没上榜", "C_no_open": "完全没开箱"}
for k in ("A_rank", "B_open_norank", "C_no_open"):
    c = coh[k]
    H.append("<tr><td class=l>%s</td><td>%s</td><td>%s</td><td>%.1f%%</td><td>%s</td></tr>"
             % (lbl[k], f(c["payers"]), m(c["usd"]), c["usd"] / all_usd * 100, m(c["usd"] / c["payers"])))
H.append('<tr class=sum><td class=l>全服</td><td>%s</td><td>%s</td><td>100%%</td><td>%s</td></tr></table></div>'
         % (f(all_payers), m(all_usd), m(all_usd / all_payers)))
H.append('<div class="note">开箱人群 %s 人 → 付费率 <b>%.1f%%</b>，贡献全服收入 <b>%.1f%%</b>；'
         '榜上 %d 人只占全服付费玩家的 <b>%.2f%%</b>，却吃掉 <b>%.1f%%</b> 的开箱量。'
         '<b>这一节是全游戏口径，只能用来看"活动覆盖到谁"，不能当活动收入。</b></div>'
         % (f(op["openers"]), (coh["A_rank"]["payers"] + coh["B_open_norank"]["payers"]) / op["openers"] * 100,
            (coh["A_rank"]["usd"] + coh["B_open_norank"]["usd"]) / all_usd * 100, rk_users,
            rk_users / all_payers * 100, rk_opens / op["opens"] * 100))

H.append('<div class="sub" style="margin-top:34px">复跑：<code>box_settle_query.py</code>（拉数，改 CFG 换期）'
         ' → <code>box_settle_agg.py</code>（终端表）/ <code>box_settle_html.py</code>（本页）。'
         '生成于 2026-09-16。</div>')
H.append('</div></body></html>')

out = os.path.join(D, "福箱池1_兑换商店与排行榜_20260916.html")
io.open(out, "w", encoding="utf-8").write("".join(H))
print("saved:", out)
