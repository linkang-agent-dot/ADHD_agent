"""gt.json(二期) + 首期 gt.json -> 远航赛二期回归_FINAL.html（只读两份 gt，不算新数）。Run: python -X utf8 render.py"""
import json, html
from pathlib import Path
ROOT = Path(__file__).resolve().parent
G = json.loads((ROOT / "gt.json").read_text(encoding="utf-8"))
OUT = ROOT / "远航赛二期回归_FINAL.html"
G1 = json.loads((ROOT.parent / "X3_公会远航赛_首期回归_20261103" / "gt.json").read_text(encoding="utf-8"))
TIERS = ["超R", "大R", "中R", "小R", "非R"]
TC = {"超R": "var(--t1)", "大R": "var(--t2)", "中R": "var(--t3)", "小R": "var(--t4)", "非R": "var(--t5)", "全体": "var(--a)"}
USED = []  # 渲染用到的数，供 audit


def n(v, d=0):
    USED.append(v)
    if v is None:
        return "—"
    return f"{v:,.{d}f}"


def p(v, d=1):
    USED.append(v)
    return "—" if v is None else f"{v:.{d}f}%"


def money(v):
    USED.append(v)
    return f"${v:,.2f}"


def r1(a, b):
    return round(100 * a / b, 1) if b else None


E = html.escape
cov, eng, sc, pay, pb = G["coverage"], G["engagement"], G["score"], G["pay"], G["pass_by_type"]
gd, pt, ptp, st = G["guild"], G["pass_theory"], G["pass_theory_pool"], G["stoppers"]
has = lambda k: k in G["coverage"]["全体"]
A = cov["全体"]


# ---------- 组件 ----------
def bars(rows, maxv=None, unit="%", note=""):
    """rows: [(label, value, color, text)]"""
    mx = maxv or max([r[1] or 0 for r in rows] + [1])
    out = ['<div class="bars">']
    for lab, v, col, txt in rows:
        w = 0 if not v else max(0.6, 100 * v / mx)
        out.append(f'<div class="bar-row"><div class="bar-lab">{lab}</div><div class="bar-track"><div class="bar-fill" style="width:{w:.1f}%;background:{col}"></div></div><div class="bar-val">{txt}</div></div>')
    out.append("</div>")
    if note:
        out.append(f'<div class="cap">{note}</div>')
    return "".join(out)


def gbars(cats, series, fmt=lambda v: p(v), note="", legend=True):
    """分组柱：cats=[类别]，series=[(名称,颜色,[值...])]"""
    mx = max([v or 0 for _, _, vs in series for v in vs] + [1])
    out = []
    if legend:
        out.append('<div class="legend">' + "".join(f'<span><i style="background:{c}"></i>{s}</span>' for s, c, _ in series) + "</div>")
    out.append('<div class="gbars">')
    for i, c in enumerate(cats):
        out.append(f'<div class="gb-cat"><div class="gb-lab">{c}</div>')
        for s, col, vs in series:
            v = vs[i]
            w = 0 if not v else max(0.6, 100 * v / mx)
            out.append(f'<div class="bar-row sm"><div class="bar-track"><div class="bar-fill" style="width:{w:.1f}%;background:{col}" title="{E(s)} · {E(c)}"></div></div><div class="bar-val">{fmt(v)}</div></div>')
        out.append("</div>")
    out.append("</div>")
    if note:
        out.append(f'<div class="cap">{note}</div>')
    return "".join(out)


def table(head, rows, note="", cls=""):
    h = "".join(f"<th>{x}</th>" for x in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tbl-wrap"><table class="tbl {cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>' + (f'<div class="cap">{note}</div>' if note else "")


def kpis(items):
    return '<div class="kpi-row">' + "".join(f'<div class="kpi {c}"><div class="lbl">{l}</div><div class="val">{v}</div><div class="note">{nt}</div></div>' for l, v, nt, c in items) + "</div>"


def verdict(badge, title, paras):
    b = {"r": '<span class="grade-badge g-crit">🔴 显著</span>', "y": '<span class="grade-badge g-lean">🟡 倾向性</span>', "g": '<span class="grade-badge g-report">🟢 正常</span>'}[badge]
    return f'<div class="verdict">{b}<h2>{title}</h2>' + "".join(f"<p>{x}</p>" for x in paras) + f'<p class="scope">{SCOPE}；分层 = 开赛前一天 R 级快照（二期 11-13 / 首期 10-28）</p></div>'


SCOPE = "二期窗口 11-14 07:00 ~ 11-19 08:00 北京 · 103 服（iGame 15461）｜首期 10-29 07:00 ~ 11-03 08:00 · 108 服 · ⚠ 首期含灰度日 + 47 服故障约半天，窗口不等长，跨期比率仅参考"
VC = {}


def sec(sid, num, title, body, src="", scope=None):
    s = f'<div class="src">来源：{src}</div>' if src else ""
    sc = f'<div class="scope">{scope or SCOPE}</div>'
    v = f'<div class="vc"><b>结论</b>　{VC[sid]}</div>' if sid in VC else ""
    return f'<section id="{sid}"><div class="section-head"><h3><span class="num">{num}</span>{title}</h3></div>{sc}{v}{body}{s}</section>'


def card(body, title=""):
    t = f'<div class="card-title">{title}</div>' if title else ""
    return f'<div class="chart-card">{t}{body}</div>'


def call(txt, k=""):
    return f'<div class="callout {k}">{txt}</div>'



# ---------- 二期 vs 首期：派生量（只做除法/挑选） ----------
A1 = G1["coverage"]["全体"]
e1, s1, p1g = G1["engagement"], G1["score"], G1["pay"]
cr, cf = G["cross"], G["cap_fingerprint"]
pc, pc1 = G["pay_check"], G1["pay_check"]
GS, GS1 = G["groups_summary"], G1["groups_summary"]
gbs, gbs1 = G["guild_by_size"], G1["guild_by_size"]
ab, ab1 = G["after_base"], G1["after_base"]
st1 = G1["stoppers"]
gems, gems1 = eng["全体"]["gems"], e1["全体"]["gems"]
ret_all = [r for r in G["retention"] if r["tier"] == "全体"]
ret_all1 = [r for r in G1["retention"] if r["tier"] == "全体"]
churn_all = {c["bucket"]: c for c in G["churn"] if c["tier"] == "全体"}
gn = {x["node"]: x for x in G["guild_nodes"]}
gn1 = {x["node"]: x for x in G1["guild_nodes"]}
loki2 = all(k in A for k in ("enter", "join", "accept"))
MAIL = G.get("settle_check", {})


def d(a, b, k="p"):
    """二期相对首期的变化：p=百分点，r=相对%"""
    if a is None or b is None:
        return "—"
    if k == "p":
        v = round(b - a, 1)
        return f'<span class="{"up" if v > 0 else "dn" if v < 0 else ""}">{v:+.1f}pt</span>'
    v = round(100 * (b - a) / a, 1) if a else None
    return "—" if v is None else f'<span class="{"up" if v > 0 else "dn" if v < 0 else ""}">{v:+.1f}%</span>'


def cmp_table(rows, note=""):
    """rows: (指标, 首期文本, 二期文本, 变化文本)"""
    return table(["指标", "首期（10-29~11-03）", "二期（11-14~11-19）", "变化"], rows, note)


mr1 = round(100 * s1["全体"]["max"] / s1["全体"]["players"], 2)  # 首期 6/3746，1 位小数会显示成 0.2%
# ---------- 核心结论 ----------
concl = []
concl.append(("r", "联盟升降段和联盟榜名次奖两期都没生效（P0，下期开赛前必须修）", (
    f"Center 11-19 07:59:59 打了「GuildRegatta Settle done groups:131」，个人组榜名次奖（邮件 1000063）结算后已有 <b>{n(MAIL.get('personal_mail_users'))}</b> 人领取；"
    f"但公会侧落地日志「GuildRegatta settle union」两期都是 <b>0</b> 条，联盟榜名次奖邮件 1000062 领取 <b>0</b> 人。"
    f"首期公会分 ≥40,000 的 2 个公会（当时青铜升段线 40,000）二期仍在青铜，二期 {n(G['guild']['guilds'])} 个公会全部是青铜。"
    "代码定位：公会侧活动条目的展示期只对 catalog 16 的榜生效，远航赛联盟榜 2094 是 catalog 18，条目在 endTime 当刻就被删了；Center 恰好在 endTime 才结算，结算结果回来时公会侧找不到条目，直接 return，没有报错。")))
concl.append(("g", f"参与面扩大：完成任务 {n(A1['done'])} → {n(A['done'])} 人，参与率 {p(e1['全体']['rate_of_active'])} → {p(eng['全体']['rate_of_active'])}", (
    f"各 R 级都涨：超R {p(e1['超R']['rate_of_active'])}→{p(eng['超R']['rate_of_active'])}、大R {p(e1['大R']['rate_of_active'])}→{p(eng['大R']['rate_of_active'])}、中R {p(e1['中R']['rate_of_active'])}→{p(eng['中R']['rate_of_active'])}、"
    f"小R {p(e1['小R']['rate_of_active'])}→{p(eng['小R']['rate_of_active'])}、非R {p(e1['非R']['rate_of_active'])}→{p(eng['非R']['rate_of_active'])}。"
    f"首期参与者 {n(cr['p1_participants'])} 人里 {n(cr['p1_back_task'])} 人（{p(r1(cr['p1_back_task'], cr['p1_participants']))}）二期还在做，另有 {n(cr['p2_new_participants'])} 个新人。"
    + (f"漏斗里涨得最多的是点参加 → 接任务 {p(r1(A1['accept'], A1['join']))} → {p(r1(A['accept'], A['join']))}，进界面 → 点参加 {p(r1(A1['join'], A1['enter']))} → {p(r1(A['join'], A['enter']))}。" if loki2 else "") +
    "要注意：首期有 1 天只开了灰度 6 服，正式池 47 服还故障了约半天，二期是完整 5 天无故障，所以涨幅里有一部分是窗口更完整带来的。")))
concl.append(("g", f"通行证满级率 {p(mr1, 2)} → {p(sc['全体']['max_rate'])}，达到 30% 的设计目标", (
    f"满级 4,400 → 1,200 分以后，{n(sc['全体']['max'])} 人满级。分 R 级：超R {p(sc['超R']['max_rate'])} / 大R {p(sc['大R']['max_rate'])} / 中R {p(sc['中R']['max_rate'])} / 小R {p(sc['小R']['max_rate'])} / 非R {p(sc['非R']['max_rate'])}；"
    f"船长通行证买家满级率 {p(pb['船长']['max_rate'])}（首期 {p(G1['pass_by_type']['船长']['max_rate'])}）。"
    f"用满基础 15 次理论约 {n(pt['base15'])} 分，不花钱也能到 20 级；做 {n(pt['tasks_needed'], 1)} 个任务（按实际平均分）就能满级。")))
concl.append(("g", "公会节点够得着了：中小公会开始拿到中段奖励", (
    f"节点整体 ×0.3 以后，第 3 档达成率 {p(gn1[3]['rate'])}（10,000 分）→ {p(gn[3]['rate'])}（3,000 分），最高档 {p(gn1[12]['rate'])} → {p(gn[12]['rate'])}（{n(gn[12]['guilds'])} 个公会）。"
    f"4~9 人公会过第 3 档 {p(gbs1['4-9人']['node3'])} → {p(gbs['4-9人']['node3'])}；1~3 人公会仍然只有 {p(gbs['1-3人']['node3'])}，占全部公会的 {p(r1(gbs['1-3人']['guilds'], G['guild']['guilds']))}。"
    f"组内一家独大有所缓和：多公会组里头名独占 ≥70% 的组 {n(GS1['dominated'])}/{n(GS1['groups'] - GS1['single_guild'])} → {n(GS['dominated'])}/{n(GS['groups'] - GS['single_guild'])}，头名份额中位 {p(GS1['top_share_med'])} → {p(GS['top_share_med'])}。")))
concl.append(("y", f"买次数钻石消耗 ×{n(gems / gems1, 1)}，但买的人变少了", (
    f"全期买次数消耗 {n(gems1)} → <b>{n(gems)}</b> 钻（按 500 钻 = $1 约合 ${n(gems / 500, 0)}，是通行证收入的 {n(gems / 500 / pc['regatta_usd_total'], 1)} 倍）。"
    f"涨在单价和上限：首次买次数 100 → 500 钻，上限 6 → 10 次。代价是买的人比例下降：参与者买过次数 {p(e1['全体']['buy_rate'])} → {p(eng['全体']['buy_rate'])}，"
    f"用满基础 15 次后续买 {p(r1(ab1['bought'], ab1['n']))} → {p(r1(ab['bought'], ab['n']))}；买过的人平均买 {n(e1['全体']['buy_times_mean'], 2)} → {n(eng['全体']['buy_times_mean'], 2)} 次，全体参与者买满 10 次的 {n(eng['全体']['buy_max'])} 人。")))
concl.append(("r", f"通行证收入没涨：{money(pc1['regatta_usd_total'])} → {money(pc['regatta_usd_total'])}", (
    f"买家 {n(pc1['buyers'])} → {n(pc['buyers'])} 人，付费玩家购买率 {p(p1g['全体']['buy_rate_payers'])} → {p(pay['全体']['buy_rate_payers'])}；"
    f"超R {p(p1g['超R']['buy_rate_payers'])}→{p(pay['超R']['buy_rate_payers'])}、大R {p(p1g['大R']['buy_rate_payers'])}→{p(pay['大R']['buy_rate_payers'])}、中R {p(p1g['中R']['buy_rate_payers'])}→{p(pay['中R']['buy_rate_payers'])}、小R {p(p1g['小R']['buy_rate_payers'])}→{p(pay['小R']['buy_rate_payers'])}。"
    f"参与人数涨了 {d(A1['done'], A['done'], 'r')}，买通行证的人数基本没变。不买的人也有 {p(pb['未购']['max_rate'])} 满了免费线，通行证只多给奖励列和 +5/+10 次，对中小 R 不够有吸引力（未验证）。")))
concl.append(("y", "流失结构没变：浅尝即走仍是主体", (
    f"11-16 及以前开始做的 {n(st['base'])} 人里 {n(st['n'])} 人（{p(r1(st['n'], st['base']))}，首期 {p(r1(st1['n'], st1['base']))}）最后两天一个任务都没再做；"
    f"其中次数用完的只有 {n(st['exhausted'])} 人，{p(r1(st['still_login'], st['n']))} 还在登录游戏；只做过 1~3 个任务就停的 {n(st['le3'])} 人。"
    f"首日开始做的人次日还做任务 {p(ret_all[0]['next_task'])}（首期正式开赛日 {p(ret_all1[1]['next_task'])}），每日完成数 {n(G['daily'][0]['completions'])} → {n(G['daily'][-1]['completions'])} 逐日下滑。")))

# ---------- 改动兑现对账 ----------
CHK = [
    ("段位升降线 3,000 / 6,000 / 10,000 / 15,000 / 20,000", "配置已上线（League @78e72b6b1e1）", "🔴 没生效：公会侧结算没落地，全部公会仍是青铜", "bug", "s1"),
    ("公会节点 ×0.3（最高档 21,000）", "已上线（Node 9321）", f"🟢 第 3 档 {p(gn1[3]['rate'])} → {p(gn[3]['rate'])}，最高档 {p(gn[12]['rate'])}", "node", "n1"),
    ("通行证满级 4,400 → 1,200", "已上线（Pass 9351）", f"🟢 满级率 {p(mr1, 2)} → {p(sc['全体']['max_rate'])}（目标 30%）", "bp", "b1"),
    ("买次数 10 档 500 / 700 / 1,000…", "已上线：数仓里单价只有 500 / 700 / 1,000，单人最多 10 次", f"🟡 钻石 ×{n(gems / gems1, 1)}，买的人比例 {p(e1['全体']['buy_rate'])} → {p(eng['全体']['buy_rate'])}", "pay", "p2"),
    ("通行证送次数 远航 +5 / 船长 +10", "已上线：单人最多完成 船长 %s / 远航 %s / 未购 %s 次，没有人超过上限" % (cf["max_n_by_pass"].get("船长"), cf["max_n_by_pass"].get("远航"), cf["max_n_by_pass"].get("未购")), f"🔴 通行证买家 {n(pc1['buyers'])} → {n(pc['buyers'])}，没拉动购买", "pay", "p1"),
    ("任务池补高频行为、中长档减负、消耗类内容改「消耗」", "已上线（Task 表；数仓 contentClass=3 出现）", f"🟡 人均任务数 {n(e1['全体']['n_mean'], 2)} → {n(eng['全体']['n_mean'], 2)}，没变", "eng", "e2"),
    ("进界面弹窗：已完成未领奖 → 领奖窗；开赛满 2 天积分 <500 → 推荐任务窗", "代码在 master（2733646376d），随 DLC 发布", f"🟡 首日开做次日继续 {p(ret_all1[1]['next_task'])} → {p(ret_all[0]['next_task'])}；弹窗曝光没有打点（未核）", "ret", "r1"),
    ("个人榜改整组排名（!5122）", "已上线：邮件 1000063「本组第 N 名」", f"🟢 结算后 {n(MAIL.get('personal_mail_users'))} 人领了组榜奖", "bug", "s1"),
    ("船阶段加成补算之前任务", "未做（要改代码）", "—", "", ""),
]


def chk_html():
    rows = []
    for a, b, c, tab, sid in CHK:
        j = f' <a class="jump" href="#{sid}" data-jump="{tab}">看数据 →</a>' if tab else ""
        rows.append([a, b, c + j])
    return table(["11-04 定的改动", "上线情况（三方确证）", "二期结果"], rows, "上线情况：配置看 master@78e72b6b1e1（11-13 20:00 前最后一个提交）+ 数仓指纹（买次数单价、次数上限、contentClass）；首期数据见首期回归 FINAL。", "wrap")


ACT = [
    ("P0", "修联盟结算落地：远航赛（ActvType 93）公会条目保留到展示期结束（或结算不依赖条目）；修好后按两期公会分离线重算名次 / 升降段，用现成 GM「联盟域设段位」补段位，联盟榜奖走批量补发邮件。下一期开赛前必须修好，否则段位体系一直不生效。"),
    ("P1", "通行证：免费线满级以后，付费线要多给明确的独占物（称号 / 外显），并在买次数弹窗、满级时露出；下期单看中R / 小R 购买率。"),
    ("P1", "买次数：首次 500 钻把一部分人挡在外面（买的人比例 −5.7pt），可以试首次 200~300 钻、后面档位不变，看总钻石消耗会不会掉。"),
    ("P2", "1~3 人小公会（占 56%）仍然拿不到节点：考虑按公会实际参与人数调节点，或者给个人通行证追加小公会补偿。"),
    ("P2", "推荐任务 / 领奖弹窗加曝光和点击打点，下期才能评估弹窗本身的效果。"),
]

VC.update({
    "c1": (f"二期完成任务 {n(A['done'])} 人，占登录 {p(eng['全体']['rate_of_active'])}（首期 {p(e1['全体']['rate_of_active'])}）；"
           + (f"点参加后真去做完的 {p(r1(A['done'], A['join']))}（首期 {p(r1(A1['done'], A1['join']))}）；" if loki2 else "") + f"非R 参与率 {p(e1['非R']['rate_of_active'])} → {p(eng['非R']['rate_of_active'])}。"),
    "c2": f"二期 1 个池 {n(G['guild']['groups'])} 组，每组公会更多（只有 1 个公会的组 {n(GS1['single_guild'])} → {n(GS['single_guild'])}），头名份额中位 {p(GS1['top_share_med'])} → {p(GS['top_share_med'])}。",
    "c3": f"首期参与者 {p(r1(cr['p1_back_task'], cr['p1_participants']))} 二期还在做；超R / 大R 回流 {p(r1(cr['back_by_tier']['超R']['back_task'], cr['back_by_tier']['超R']['p1']))} / {p(r1(cr['back_by_tier']['大R']['back_task'], cr['back_by_tier']['大R']['p1']))}，非R {p(r1(cr['back_by_tier']['非R']['back_task'], cr['back_by_tier']['非R']['p1']))}。",
    "e1": f"人均完成 {n(e1['全体']['n_mean'], 2)} → {n(eng['全体']['n_mean'], 2)} 个，基本没变；用满基础 15 次的比例 {p(e1['全体']['base_used'])} → {p(eng['全体']['base_used'])}。参与的人多了，每人做的量没变。",
    "e2": f"前 5 类都是加速 / 招募 / 治疗这类日常高频行为，合计 {p(round(sum(x['share'] for x in G['task_types']['全体'][:5]), 1))} 的完成量。",
    "e3": f"首日 {n(G['daily'][0]['players'])} 人做任务，之后逐日降到 {n(G['daily'][-1]['players'])} 人；每日新开始的人 {n(G['daily'][1]['new'])} → {n(G['daily'][-1]['new'])}。",
    "b1": f"满级率随 R 级下降：超R {p(sc['超R']['max_rate'])}，非R {p(sc['非R']['max_rate'])}；全体 {p(sc['全体']['max_rate'])}，首期 {p(mr1, 2)}。",
    "b2": f"船长买家满级率 {p(pb['船长']['max_rate'])}，没买的人 {p(pb['未购']['max_rate'])}；满级线低于基础次数能拿到的分，买不买通行证已经不影响能不能满级。",
    "b3": f"≥10 级 {p(sc['全体']['lv10'])}、≥15 级 {p(sc['全体']['lv15'])}，20 级有一个高峰（{n(G['level_dist']['20'])} 人）。",
    "n1": f"二期第 1 档（750）{p(gn[1]['rate'])} 的公会达到，最高档（21,000）{p(gn[12]['rate'])}；首期第 1 档 {p(gn1[1]['rate'])}，最高档 {p(gn1[12]['rate'])}。",
    "n2": f"20 人以上公会过最高档 {n(gbs['20人+']['node12'])}/{n(gbs['20人+']['guilds'])}；1~3 人公会分中位 {n(gbs['1-3人']['score_med'])}，第 1 档 750 都不到。",
    "n3": f"公会过了第 9 档（12,600）但个人分低于 250 被挡的成员 {p(next(x['rate'] for x in G['node_block'] if x['node'] == 9))}，前 4 档几乎不挡人。",
    "r1": f"首日开做的人次日继续做 {p(ret_all[0]['next_task'])}（首期正式开赛日 {p(ret_all1[1]['next_task'])}），次日登录 {p(ret_all[0]['next_login'])}；越晚开始做的人次日继续率越低。",
    "r2": f"只做 1~3 个任务的人期末还在做的只有 {p(churn_all['1-3']['still'])}；停做的人里次数用完的很少，不是次数不够。",
    "p1": f"付费玩家购买率 {p(p1g['全体']['buy_rate_payers'])} → {p(pay['全体']['buy_rate_payers'])}，付费玩家 ARPU ${n(p1g['全体']['arpu_payer_regatta'], 3)} → ${n(pay['全体']['arpu_payer_regatta'], 3)}；大R 购买率 {p(p1g['大R']['buy_rate_payers'])} → {p(pay['大R']['buy_rate_payers'])}。",
    "p2": f"钻石 {n(gems1)} → {n(gems)}；各 R 级钻石都翻倍以上，买过次数的比例都下降。",
    "o1": "二期配置和首期不同（满级、节点、升段线、次数上限都改了），跨期只比比率和人数，不直接比分数。",
    "g2": "9 项改动：3 项结果正向、3 项部分兑现、2 项没达到（升降段没生效，是代码问题不是配置问题；通行证送次数没拉动购买）、1 项没做。",
    "g3": "P0 只有一条：修联盟结算落地，补发两期联盟榜奖励。",
})
# ---------- 页面 ----------
V = {}
kp = kpis([
    ("完成任务人数", n(A["done"]), f"首期 {n(A1['done'])} · {d(A1['done'], A['done'], 'r')}", ""),
    ("参与率（占登录）", p(eng["全体"]["rate_of_active"]), f"首期 {p(e1['全体']['rate_of_active'])} · {d(e1['全体']['rate_of_active'], eng['全体']['rate_of_active'])}", ""),
    ("通行证满级率", p(sc["全体"]["max_rate"]), f"首期 {p(mr1, 2)} · 目标 30%", ""),
    ("买次数钻石", n(gems), f"首期 {n(gems1)} · ≈${n(gems / 500, 0)}", ""),
    ("通行证收入", money(pc["regatta_usd_total"]), f"首期 {money(pc1['regatta_usd_total'])} · {n(pc['buyers'])} 人", ""),
])
CJ = [("bug", "s1"), ("cov", "c1"), ("bp", "b1"), ("node", "n1"), ("pay", "p2"), ("pay", "p1"), ("ret", "r2")]
cl = "".join(f'<div class="concl"><div class="cn">{i + 1}</div><div><b>{"🔴" if k == "r" else "🟡" if k == "y" else "🟢"} {t}</b> <a class="jump" href="#{CJ[i][1]}" data-jump="{CJ[i][0]}">看数据 →</a><p>{x}</p></div></div>' for i, (k, t, x) in enumerate(concl))
V["global"] = (
    sec("g1", "01", "核心结论", verdict("r", "二期改动大部分兑现：参与、满级、节点都上来了；联盟段位结算没生效，通行证没卖动",
                                       [f"一句话：配置改动让玩家玩得进去（参与率 {p(e1['全体']['rate_of_active'])} → {p(eng['全体']['rate_of_active'])}，满级率 {p(mr1, 2)} → {p(sc['全体']['max_rate'])}），"
                                        f"买次数钻石 ×{n(gems / gems1, 1)}；但联盟升降段和联盟榜奖励两期都没落地，通行证收入基本持平。 <a class='jump' href='#s1' data-jump='bug'>看联盟结算证据 →</a> <a class='jump' href='#g2' data-jump='global'>看改动对账 →</a>"]) + kp + card(cl)) +
    sec("g2", "02", "11-04 定的改动：兑现对账", chk_html()) +
    sec("g3", "03", "行动清单", table(["优先级", "建议"], [[a, b] for a, b in ACT], cls="wrap")))

# 结算问题
sc_rows = [
    ["Center 结算（期末）", "Loki「GuildRegatta Settle done」", "11-19 07:59:59 北京 1 条，groups:131", "✅"],
    ["首期 Center 结算", "同上，11-03 07:59:59 北京", "只有灰度实例 1 条（groups:21）；正式池实例（138 组）没有结算日志（未核）", "🟡"],
    ["个人组榜名次奖", "数仓 Mail 1000063 领取（change_type=1）", f"{n(MAIL.get('personal_mail_users'))} 人 / {n(MAIL.get('personal_mail_rows'))} 行（11-19~11-26）", "✅"],
    ["公会侧结算落地", "Loki「GuildRegatta settle union」（UnionActivityMeta.ApplyGuildRegattaSettle）", "首期 0 条；二期 0 条", "🔴"],
    ["联盟榜名次奖", "数仓 Mail 1000062 领取", "0 人", "🔴"],
    ["升降段", "数仓 ods_user_activity.attribute1.league", f"二期 {n(G['guild']['guilds'])} 个公会全部 league=1；首期 ≥40,000 分的 2 个公会（{', '.join(str(x['p1_score']) for x in cr['p1_ge40000_unions'])}）二期仍是 1", "🔴"],
]
V["bug"] = sec("s1", "01", "联盟结算没落地：证据链", verdict("r", "Center 算完了，公会侧没收到：段位和联盟榜奖励都没发", [
    "代码路径：Center Settle() 给每个公会写 newLeague / settleRank，发个人组榜奖，然后 NotifyStage；游戏服公会侧收到 Settled 阶段且 newLeague>0 才调用 ApplyGuildRegattaSettle（写段位历史、打日志、发联盟榜奖）。",
    "根因（代码定位）：UnionActivityMeta 建条目时 actvEndShowTime = endTime，只有 MainRankID ∈ ActivitySelfUnionRankTypes（RankCfg catalog 16）才加 24 小时展示期；109401 的 MainRankID = 2094 是 catalog 18（UNION_CROSS_RANK），所以活动一到 endTime，RemoveActivity 判 now ≥ actvEndShowTime 立刻 RealRemoveActivity。Center 在 OnActivityTimeEnd（同一个 endTime）才 Settle → 通知 → 游戏服回拉 → OnGuildRegattaMatchResult，此时 GetActivityData 已是 null，直接 return，无报错；5 分钟兜底回拉也救不回来。个人组榜奖由 Center 直接发邮件，不经公会条目，所以正常。", "测试为什么没发现：本地联调用 GM「立即结算」，在 endTime 之前结算，条目还在。线上只有真实到期结算才触发。下期开赛分组按旧段位，所有公会一直在青铜。"]) +
    table(["环节", "查法", "结果", ""], sc_rows, cls="wrap", note="来源：②代码 server/CenterServer.Hotfix/CrossServerActivityMeta/CrossServerActivityGuildRegattaMeta.cs Settle() · server/GameServer.Hotfix/UnionMeta/Activity/UnionActivityMeta.GuildRegatta.cs @78e72b6b1e1；③Loki prod 11-18 23:00~11-20 00:00 UTC，数仓 ods_user_asset reason_id=Mail（11-26 跑数）。根因由代码链定位（UnionActivityMeta.cs 建条目 / RemoveActivity、RankConst.cs ActivitySelfUnionRankTypes、Rank__RankCfg 2094 catalog 18）；公会侧删除日志是 Debug 级，线上无日志直证。"))

# 覆盖与触达
steps = [("active", "窗口内登录"), ("enter", "进远航赛界面"), ("join", "点参加（撕票）"), ("accept", "接过任务"), ("done", "完成过任务"), ("lv10", "通行证 ≥10 级"), ("max", "通行证满级（20 级）")]
fun_rows = []
for k, lab in steps:
    if k in A and k in A1:
        dg = 2 if k == "max" else 1
        a1, a2 = round(100 * A1[k] / A1["active"], dg), round(100 * A[k] / A["active"], dg)
        fun_rows.append([lab, f"{n(A1[k])} · {p(a1, dg)}", f"{n(A[k])} · {p(a2, dg)}", d(a1, a2)])
tier_rows = [[t, p(e1[t]["rate_of_active"]), p(eng[t]["rate_of_active"]), d(e1[t]["rate_of_active"], eng[t]["rate_of_active"]), n(G["tier_sizes"].get(t))] for t in TIERS]
V["cov"] = (
    sec("c1", "01", "触达漏斗（二期 vs 首期）", cmp_table(fun_rows, "占比分母 = 窗口内登录。进界面 / 点参加 / 接任务取 Loki（prod PlayService，按 ServerPlayer 去重）；完成 = ods_user_activity 有完成记录。满级门槛首期 4,400、二期 1,200。") +
        card(table(["R 级", "首期参与率", "二期参与率", "变化", "二期登录人数"], tier_rows, "参与率 = 完成过任务 ÷ 窗口内登录；R 级 = 开赛前一天快照，未命中按累充估档。"), "分 R 级参与率") +
        (call(f"二期进界面 → 点参加 {p(r1(A['join'], A['enter']))}（首期 {p(r1(A1['join'], A1['enter']))}），点参加 → 接任务 {p(r1(A['accept'], A['join']))}（首期 {p(r1(A1['accept'], A1['join']))}），接任务 → 完成 {p(r1(A['done'], A['accept']))}（首期 {p(r1(A1['done'], A1['accept']))}）。") if loki2 else call("Loki 漏斗三步本版未取到，只比完成人数。", "warn"))) +
    sec("c2", "02", "公会与分组", cmp_table([
        ["有分公会", n(G1["guild"]["guilds"]), n(G["guild"]["guilds"]), d(G1["guild"]["guilds"], G["guild"]["guilds"], "r")],
        ["组数", n(G1["guild"]["groups"]), n(G["guild"]["groups"]), d(G1["guild"]["groups"], G["guild"]["groups"], "r")],
        ["每公会做任务人数（中位）", n(G1["guild"]["players_per_guild_med"]), n(G["guild"]["players_per_guild_med"]), ""],
        ["1~3 人公会", n(G1["guild"]["guild_1_3_players"]), n(G["guild"]["guild_1_3_players"]), ""],
        ["只有 1 个公会的组", n(GS1["single_guild"]), n(GS["single_guild"]), ""],
        ["组内头名份额（中位）", p(GS1["top_share_med"]), p(GS["top_share_med"]), d(GS1["top_share_med"], GS["top_share_med"])],
        ["头名独占 ≥70% 的组", n(GS1["dominated"]), n(GS["dominated"]), ""],
        ["各组「公会平均分」中位", n(GS1["med_of_mean"]), n(GS["med_of_mean"]), "（节点已 ×0.3，不直接比）"],
    ], "首期分灰度 + 正式两个池（2 个实例），二期 103 服一个池；二期组数少、每组公会多（中位 5 个）。")) +
    sec("c3", "03", "跨期回流", cmp_table([
        ["首期参与者", n(cr["p1_participants"]), "", ""],
        ["其中二期还登录", "", f"{n(cr['p1_back_login'])} · {p(r1(cr['p1_back_login'], cr['p1_participants']))}", ""],
        ["其中二期还做任务", "", f"{n(cr['p1_back_task'])} · {p(r1(cr['p1_back_task'], cr['p1_participants']))}", ""],
        ["二期新参与者", "", n(cr["p2_new_participants"]), ""],
        ["首期公会二期还在", n(cr["p1_unions"]), f"{n(cr['p1_unions_back'])} · {p(r1(cr['p1_unions_back'], cr['p1_unions']))}", ""],
        ["二期新公会", "", n(cr["p2_unions_new"]), ""],
    ] + [[f"首期 {t} 参与者回流做任务", n(cr["back_by_tier"][t]["p1"]), p(r1(cr["back_by_tier"][t]["back_task"], cr["back_by_tier"][t]["p1"])), ""] for t in TIERS],
        "按 user_id / unionId 跨期匹配；R 级取二期快照。")))

# 任务参与
BK1 = ["1-3", "4-9", "10-14", "15", "16-21", "22-24"]
BK2 = ["1-3", "4-9", "10-14", "15", "16-25", "26-35"]
dist_rows = [[f"{a} / {b}", p(e1["全体"]["dist"][a]), p(eng["全体"]["dist"][b])] for a, b in zip(BK1, BK2)]
tt = G["task_types"]["全体"][:15]
V["eng"] = (
    sec("e1", "01", "每人做了几个任务", cmp_table([
        ["人均完成", n(e1["全体"]["n_mean"], 2), n(eng["全体"]["n_mean"], 2), d(e1["全体"]["n_mean"], eng["全体"]["n_mean"], "r")],
        ["中位", n(e1["全体"]["n_med"]), n(eng["全体"]["n_med"]), ""],
        ["人均活跃天数", n(e1["全体"]["days_mean"], 2), n(eng["全体"]["days_mean"], 2), ""],
        ["用满基础 15 次", p(e1["全体"]["base_used"]), p(eng["全体"]["base_used"]), d(e1["全体"]["base_used"], eng["全体"]["base_used"])],
        ["次数全部用完", p(e1["全体"]["exhausted"]), p(eng["全体"]["exhausted"]), d(e1["全体"]["exhausted"], eng["全体"]["exhausted"])],
        ["公会任务占比", p(e1["全体"]["guild_share"]), p(eng["全体"]["guild_share"]), ""],
    ]) + card(table(["完成数段（首期 / 二期）", "首期", "二期"], dist_rows, "次数上限首期 24（15+6+3），二期 35（15+10+船长 10），尾部两段分档不同。"), "完成数分布")) +
    sec("e2", "02", "做的是什么任务（二期 Top 15）", table(["任务（同类合并）", "完成次数", "占比", "人数"], [[E(x["name"]), n(x["n"]), p(x["share"]), n(x["players"])] for x in tt],
        "按 Task 表备注合并同类（数字替换为 N）；任务表 @78e72b6b1e1。")) +
    sec("e3", "03", "每日趋势", table(["比赛日", "做任务人数", "当日新开始", "完成任务数", "登录人数"], [[x["day"], n(x["players"]), n(x["new"]), n(x["completions"]), n(x["active"])] for x in G["daily"]],
        "比赛日按北京 08:00 切天（UTC 0 点重置）。")))

# 通行证满级
bp_rows = [[t, p(round(100 * s1[t]["max"] / s1[t]["players"], 2), 2), p(sc[t]["max_rate"]), p(s1[t]["lv10"]), p(sc[t]["lv10"]), n(sc[t]["pscore_med"])] for t in TIERS + ["全体"]]
pbt = [[k, n(G1["pass_by_type"][k]["players"]), p(G1["pass_by_type"][k]["max_rate"]), n(pb[k]["players"]), p(pb[k]["max_rate"]), n(pb[k]["n_mean"], 2)] for k in ["未购", "远航", "船长"]]
ld = G["level_dist"]
V["bp"] = (
    sec("b1", "01", "满级率按 R 级", table(["R 级", "首期满级率（4,400）", "二期满级率（1,200）", "首期 ≥10 级", "二期 ≥10 级", "二期个人分中位"], bp_rows, "分母 = 完成过任务的人。Pass 9351 @78e72b6b1e1：20 级 1,200 分。")) +
    sec("b2", "02", "按通行证档位", table(["档位", "首期人数", "首期满级率", "二期人数", "二期满级率", "二期人均任务"], pbt, "船长 = 买过 939102 或 939103 升级；远航 = 只买 939101。") +
        call(f"二期按实际平均每任务 {n(pt['score_per_task'], 1)} 分算：用满基础 15 次 ≈ {n(pt['base15'])} 分，满级只要约 {n(pt['tasks_needed'], 1)} 个任务。满级线已经低于基础次数能拿到的分，后面的次数和通行证对「满级」不再有增量。")) +
    sec("b3", "03", "等级分布（二期）", bars([(f"{k} 级", v, "var(--a)", n(v)) for k, v in ld.items()], note="分母 = 完成过任务的人；0 级 = 不到 50 分。")))

# 公会节点
node_rows = [[f"第 {i} 档", f"{n(gn1[i]['score'])} · {p(gn1[i]['rate'])}", f"{n(gn[i]['score'])} · {p(gn[i]['rate'])}", n(gn[i]["pmin"]), n(gn[i]["guilds"])] for i in range(1, 13)]
size_rows = [[k, n(gbs1.get(k, {}).get("guilds")), n(gbs[k]["guilds"]), n(gbs1.get(k, {}).get("score_med")), n(gbs[k]["score_med"]), p(gbs1.get(k, {}).get("node3")), p(gbs[k]["node3"]), n(gbs[k]["node12"])] for k in ["1-3人", "4-9人", "10-19人", "20人+"]]
V["node"] = (
    sec("n1", "01", "节点达成", table(["节点", "首期 门槛 · 达成率", "二期 门槛 · 达成率", "二期个人下限", "二期达成公会数"], node_rows, "分母 = 有分公会（首期 506 / 二期 600）。Node 9321 @78e72b6b1e1。")) +
    sec("n2", "02", "按公会规模", table(["做任务人数", "首期公会数", "二期公会数", "首期分中位", "二期分中位", "首期过第 3 档", "二期过第 3 档", "二期过最高档"], size_rows, "第 3 档首期 10,000 / 二期 3,000；最高档首期 70,000 / 二期 21,000。")) +
    sec("n3", "03", "个人下限卡人", table(["节点", "门槛", "个人下限", "公会达标的成员", "被个人下限挡住", "占比"], [[f"第 {x['node']} 档", n(x["score"]), n(x["pmin"]), n(x["members"]), n(x["blocked"]), p(x["rate"])] for x in G["node_block"]],
        "成员 = 该公会完成过任务的人；被挡 = 公会过线但个人分低于下限。")))

# 留存与流失
V["ret"] = (
    sec("r1", "01", "功能留存", table(["首做日", "人数", "次日还做任务", "次日还登录"], [[x["cohort"], n(x["n"]), p(x["next_task"]), p(x["next_login"])] for x in ret_all],
        f"首期正式开赛日（10-30）首做 {n(ret_all1[1]['n'])} 人，次日还做 {p(ret_all1[1]['next_task'])}、还登录 {p(ret_all1[1]['next_login'])}。")) +
    sec("r2", "02", "停做去向", table(["完成数段", "人数", "期末两天还在做", "停做但还登录", "停做且没登录", "停做里次数用完"], [[b, n(c["n"]), p(c["still"]), p(c["stop_play"]), p(c["stop_gone"]), p(c["stop_exhausted"])] for b, c in churn_all.items()],
        "人群 = 11-16 及以前开始做的人；期末两天 = 11-17、11-18 比赛日。")))

# 付费
pay_rows = [[t, n(p1g[t]["payers"]), n(pay[t]["payers"]), n(p1g[t]["buyers"]), n(pay[t]["buyers"]), p(p1g[t]["buy_rate_payers"]), p(pay[t]["buy_rate_payers"]), money(p1g[t]["rev"]), money(pay[t]["rev"]),
             "$" + n(p1g[t]["arpu_payer_regatta"], 3), "$" + n(pay[t]["arpu_payer_regatta"], 3), ("$" + n(pay[t]["arppu_regatta"], 2)) if pay[t]["arppu_regatta"] else "—"] for t in TIERS + ["全体"]]
gem_rows = [[t, n(e1[t]["gems"]), n(eng[t]["gems"]), p(e1[t]["buy_rate"]), p(eng[t]["buy_rate"]), n(e1[t]["buy_times_mean"], 2), n(eng[t]["buy_times_mean"], 2)] for t in TIERS + ["全体"]]
V["pay"] = (
    sec("p1", "01", "通行证按 R 级", table(["R 级", "首期付费玩家", "二期付费玩家", "首期买家", "二期买家", "首期购买率", "二期购买率", "首期收入", "二期收入", "首期付费玩家 ARPU", "二期付费玩家 ARPU", "二期 ARPPU"], pay_rows,
        "收入 = sum(pay_price)，pay_status=1 且 actual_charge>0，iap 939101 / 939102 / 939103；购买率与 ARPU 分母 = 该层窗口内全部付费玩家。") +
        call(f"二期 {n(pc['buyers'])} 人 / {n(pc['orders'])} 单 / {money(pc['regatta_usd_total'])}；按天首购：" + "、".join(f"{k[5:]} {v} 人" for k, v in G["pass_buy_day"].items()) + "。")) +
    sec("p2", "02", "买次数钻石", table(["R 级", "首期钻石", "二期钻石", "首期买过次数", "二期买过次数", "首期人均买", "二期人均买"], gem_rows,
        "ods_user_asset reason_id='guild_regatta'，Item_1002 扣减，一行 = 一次；买过次数占比分母 = 该层参与者。二期单价 500 / 700 / 1,000（之后每次 1,000），上限 10 次。") +
        call(f"用满基础 15 次的 {n(ab['n'])} 人里 {n(ab['bought'])} 人续买（{p(r1(ab['bought'], ab['n']))}，首期 {p(r1(ab1['bought'], ab1['n']))}），其中买满 10 次 {n(ab['bought_max'])} 人（全体参与者买满 {n(eng['全体']['buy_max'])} 人）。")) +
    sec("p3", "03", "全游戏大盘", call("二期窗口和黑五第一周（11-13 起）重叠，本版不评估远航赛对全游戏收入 / DAU 的拉动；参与者行为增长没有重算。", "warn")))

V["ops"] = sec("o1", "01", "口径与三方来源", table(["项", "二期口径"], [
    ["服段 / 窗口", "iGame 15461（cfg 109401）103 服一个池；北京 11-14 07:00（含 60 分钟预告期）~ 11-19 08:00；比赛日按北京 08:00 切天。首期 108 服。剔除测试号 2105947。"],
    ["配置版本", "master@78e72b6b1e1（11-13 20:00 前最后一个提交），快照在 config/；线上生效靠数仓指纹核实（买次数单价、次数上限、contentClass）。"],
    ["R 级", "dl_user_rlevel_all_info 2026-11-13 快照；未命中按上线前累充估档（≥$1500 超R / ≥$500 大R / ≥$50 中R / >0 小R），零充 = 非R。"],
    ["参与 / 积分", "ods_user_activity activity_type=20 且 attribute1.activityCfgID=109401；个人分 = max(personalScore)；公会分 = 成员 finalScore 之和。"],
    ["次数上限", "15（青铜）+ 买次数（≤10）+ 通行证（远航 5 / 船长 10），GuildRegattaUtils.GetMaxTimes @78e72b6b1e1；没有人超过上限。"],
    ["付费", "sum(pay_price)，pay_status=1 且 actual_charge>0；iap 939101 / 939102 / 939103。"],
    ["结算核查", "Loki prod「GuildRegatta Settle done」/「GuildRegatta settle union」；数仓 Mail 1000063（个人组榜）/ 1000062（联盟榜）领取。"],
    ["三方来源", "①首期回归 FINAL + 口径统一.md ②config/ 下 tsv @78e72b6b1e1 + Center / Union 结算代码 ③collect.py / loki_funnel.py（11-26 跑数）"],
    ["未核", "弹窗曝光（无打点）；联盟结算没落地的根因；全游戏大盘拉动（与黑五重叠）。"],
], cls="wrap"))

TABS = [("global", "总览与结论", [("g1", "核心结论"), ("g2", "改动兑现对账"), ("g3", "行动清单")]),
        ("bug", "🔴 联盟结算", [("s1", "证据链")]),
        ("cov", "覆盖与触达", [("c1", "触达漏斗"), ("c2", "公会与分组"), ("c3", "跨期回流")]),
        ("eng", "任务参与", [("e1", "每人做了几个"), ("e2", "做的是什么"), ("e3", "每日趋势")]),
        ("bp", "通行证满级", [("b1", "满级率"), ("b2", "按通行证档位"), ("b3", "等级分布")]),
        ("node", "公会节点", [("n1", "节点达成"), ("n2", "按公会规模"), ("n3", "个人下限卡人")]),
        ("ret", "留存与流失", [("r1", "功能留存"), ("r2", "停做去向")]),
        ("pay", "付费", [("p1", "通行证"), ("p2", "买次数钻石"), ("p3", "全游戏大盘")]),
        ("ops", "口径", [("o1", "口径与三方来源")])]


nav = "".join(f'<div class="sb-group{" active" if i == 0 else ""}" data-group="{k}"><button class="sb-tab{" active" if i == 0 else ""}" data-tab="{k}" type="button">{lab}<span class="sb-count">{len(s)}</span></button><div class="sb-sections">' +
              "".join(f'<a href="#{a}" data-tab="{k}" data-sec="{b}"><span class="sb-num">{j + 1:02d}</span>{b}</a>' for j, (a, b) in enumerate(s)) + "</div></div>" for i, (k, lab, s) in enumerate(TABS))
views = "".join(f'<div class="view{" active" if i == 0 else ""}" data-view="{k}">{V[k]}</div>' for i, (k, _, _) in enumerate(TABS))
base_css = (ROOT / "_style_base.css").read_text(encoding="utf-8")
extra_css = """
:root{--t1:#7C3AED;--t2:#DC2626;--t3:#EA580C;--t4:#2563EB;--t5:#94A3B8}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--t1:#A78BFA;--t2:#F87171;--t3:#FB923C;--t4:#60A5FA;--t5:#64748B}}
:root[data-theme="dark"]{--t1:#A78BFA;--t2:#F87171;--t3:#FB923C;--t4:#60A5FA;--t5:#64748B}
.grade-badge.g-crit{background:var(--crit-soft);color:var(--crit);border-color:transparent}
.card-title{font-size:13px;font-weight:700;color:var(--ink-2);margin-bottom:14px}
.mini-title{font-size:12.5px;font-weight:700;color:var(--ink-3);margin:14px 0 6px}
.bars{display:flex;flex-direction:column;gap:7px}
.bar-row{display:grid;grid-template-columns:minmax(120px,240px) 1fr minmax(90px,auto);gap:10px;align-items:center;font-size:12.5px}
.bar-row.sm{grid-template-columns:1fr 64px}
.bar-lab{color:var(--ink-2);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.bar-track{background:var(--surface-2);border-radius:4px;height:14px;overflow:hidden}
.bar-fill{height:100%;border-radius:4px}
.bar-val{color:var(--ink-2);font-weight:600;white-space:nowrap}
.muted{color:var(--muted);font-weight:500}
.gbars{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:14px}
.gb-cat{display:flex;flex-direction:column;gap:3px}
.gb-lab{font-size:12.5px;font-weight:700;color:var(--ink-2);margin-bottom:2px}
.legend{display:flex;flex-wrap:wrap;gap:12px;font-size:12px;color:var(--ink-3);margin-bottom:12px}
.legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:-1px}
.cap{font-size:12px;color:var(--muted);margin-top:10px;line-height:1.6}
.jump{font-size:12px;font-weight:700;color:var(--a);text-decoration:none;white-space:nowrap}
.scope{font-size:12px;color:var(--ink-3);background:var(--surface-2);display:inline-block;padding:3px 10px;border-radius:999px;margin:0 0 12px}
.src{font-size:11.5px;color:var(--muted-2);margin-top:6px}
.tbl-wrap{overflow-x:auto}
.tbl{border-collapse:collapse;width:100%;font-size:12.5px}
.tbl th{text-align:right;font-weight:700;color:var(--ink-3);padding:8px 10px;border-bottom:2px solid var(--rule-2);white-space:nowrap}
.tbl td{text-align:right;padding:7px 10px;border-bottom:1px solid var(--rule);color:var(--ink-2);white-space:nowrap}
.tbl th:first-child,.tbl td:first-child{text-align:left}
.tbl.wrap td,.tbl.wrap th{white-space:normal;text-align:left;min-width:110px;line-height:1.55}
.vc{background:var(--a-soft);border-left:3px solid var(--a);padding:10px 14px;border-radius:6px;font-size:13.5px;color:var(--ink-2);margin:0 0 14px;line-height:1.65}
.up{color:#16A34A;font-weight:700}.dn{color:#DC2626;font-weight:700}
.tbl.rt td:last-child,.tbl.rt th:last-child{background:var(--a-soft);font-weight:700}
.concl{display:grid;grid-template-columns:28px 1fr;gap:10px;padding:12px 0;border-bottom:1px solid var(--rule)}
.concl:last-child{border-bottom:none}
.concl .cn{font-size:18px;color:var(--a);font-weight:800}
.concl b{font-size:14.5px;color:var(--ink)}
.concl p{margin:4px 0 0;font-size:13.5px;color:var(--ink-2)}
.main,.content,.concl>div,.kpi,.chart-card,.gb-cat,.bar-lab{min-width:0}
.tbl-wrap{max-width:100%}
details summary{cursor:pointer;font-size:13px;font-weight:700;color:var(--a)}
@media (max-width:860px){.tb-btn{display:none}.app{max-width:100vw;overflow-x:hidden}.sidebar{max-width:100vw}.breadcrumb{max-width:100%}}
@media (max-width:600px){.bar-row{grid-template-columns:84px minmax(0,1fr) auto}.content{padding:16px 16px 60px}.metabar span{white-space:normal}}
"""
nav_js = (ROOT / "_nav.js").read_text(encoding="utf-8").replace("localStorage.getItem(", "LSget(").replace("localStorage.setItem(", "LSset(")
shim = "function LSget(k){try{return localStorage.getItem(k)}catch(e){return null}}function LSset(k,v){try{localStorage.setItem(k,v)}catch(e){}}"
tabmap = "window.__TAB_LABELS__=" + json.dumps({k: l for k, l, _ in TABS}, ensure_ascii=False) + ";window.__STORAGE_KEY__='regatta-s2-review';window.__TAB_KEY_MAP__=" + json.dumps({str(i + 1): k for i, (k, _, _) in enumerate(TABS)}) + ";"
page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>远航赛二期回归</title><style>{base_css}{extra_css}</style></head><body><div class="app">
<aside class="sidebar"><div class="sb-brand"><div class="sb-logo">X3</div><div><div class="sb-name">公会远航赛 · 二期回归</div><div class="sb-sub">联盟总动员 · 对照首期</div></div></div>
<nav class="sb-nav">{nav}</nav>
<div class="sb-foot"><div class="sb-foot-row"><span>窗口</span><strong>11-14 ~ 11-19 08:00</strong></div><div class="sb-foot-row"><span>服段</span><strong>103 服</strong></div><div class="sb-foot-row"><span>参与者</span><strong>{n(A['done'])}</strong></div><div class="sb-foot-row"><span>生成</span><strong>{G['meta']['generated']}</strong></div></div></aside>
<div class="main"><div class="topbar"><div class="breadcrumb"><span class="bc-item">远航赛二期回归</span><span>›</span><span class="bc-item bc-current" id="bcTab">总览与结论</span><span>›</span><span class="bc-item" id="bcSection">概览</span></div><div class="topbar-spacer"></div>
<button class="tb-btn" id="btnPrev" type="button">上一节 <span class="tb-kbd">K</span></button><button class="tb-btn" id="btnNext" type="button">下一节 <span class="tb-kbd">J</span></button><button class="tb-btn" id="themeToggle" type="button">主题 <span id="themeLabel">Auto</span></button></div>
<div class="content">{views}<div class="signoff"><span class="mark">X3 · 公会远航赛二期回归</span><span>数值全部来自 gt.json（compute.py）与首期 gt.json；渲染审计见 audit.py</span></div></div></div></div>
<script>{shim}{tabmap}{nav_js}
document.querySelectorAll("a.jump").forEach(a=>a.addEventListener("click",e=>{{e.preventDefault();activateTab(a.dataset.jump);const el=document.getElementById(a.getAttribute("href").slice(1));if(el)setTimeout(()=>scrollToEl(el),60);}}));</script></body></html>"""
OUT.write_text(page, encoding="utf-8")
(ROOT / "_render_used.json").write_text(json.dumps([x for x in USED if isinstance(x, (int, float))], default=str), encoding="utf-8")
print("written", OUT, len(page))
