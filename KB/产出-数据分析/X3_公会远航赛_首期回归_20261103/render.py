"""gt.json -> 远航赛首期回归_FINAL.html（只读 gt.json，不算新数）。Run: python -X utf8 render.py"""
import json, html
from pathlib import Path
ROOT = Path(__file__).resolve().parent
G = json.loads((ROOT / "gt.json").read_text(encoding="utf-8"))
OUT = ROOT / "远航赛首期回归_FINAL.html"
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
    return f'<div class="verdict">{b}<h2>{title}</h2>' + "".join(f"<p>{x}</p>" for x in paras) + f'<p class="scope">{SCOPE}；分层 = 10-28 R 级快照</p></div>'


SCOPE = "窗口 10-29 07:00 ~ 11-03 08:00 北京 · 108 服"


def sec(sid, num, title, body, src="", scope=None):
    s = f'<div class="src">来源：{src}</div>' if src else ""
    sc = f'<div class="scope">{scope or SCOPE}</div>'
    return f'<section id="{sid}"><div class="section-head"><h3><span class="num">{num}</span>{title}</h3></div>{sc}{body}{s}</section>'


def card(body, title=""):
    t = f'<div class="card-title">{title}</div>' if title else ""
    return f'<div class="chart-card">{t}{body}</div>'


def call(txt, k=""):
    return f'<div class="callout {k}">{txt}</div>'


# ---------- 派生量（只做除法/挑选，不取新数） ----------
join_rate = r1(A["join"], A["active"]) if has("join") else None
done_of_join = r1(A["done"], A["join"]) if has("join") else None
max_all = sc["全体"]["max"]
cap_full = pb["船长"]
ret_all = [r for r in G["retention"] if r["tier"] == "全体"]
churn_all = {c["bucket"]: c for c in G["churn"] if c["tier"] == "全体"}
ab = G["after_base"]
pc = G["pay_check"]
ps = G["pool_score"]
gbs = G["guild_by_size"]
gn = {x["node"]: x for x in G["guild_nodes"]}
gems = eng["全体"]["gems"]
GS = G["groups_summary"]
# 监控日表：全游戏 ARPU（活跃口径，引用监控已核数）
login_d = {x["day"]: x["active"] for x in G["monitor_daily"]["login"]}
rev_d = {x["day"]: x["usd"] for x in G["monitor_daily"]["order_all"]}
book_d = G["monitor_daily"]["books"]
base_days = [f"2026-10-{d}" for d in range(22, 29)]
live_days = ["2026-10-30", "2026-10-31", "2026-11-01", "2026-11-02"]
arpu = lambda ds: round(sum(rev_d[d] for d in ds) / sum(login_d[d] for d in ds), 3)
arpu_base, arpu_live = arpu(base_days), arpu(live_days)
dau_base = round(sum(login_d[d] for d in base_days) / 7)
dau_live = round(sum(login_d[d] for d in live_days) / 4)

# 漏斗步（按可用 Loki 步骤）
steps = [("active", "窗口内登录"), ("enter", "进远航赛界面"), ("join", "点参加（撕票）"), ("accept", "接过任务"), ("done", "完成过任务"), ("claimed", "领过奖"), ("lv10", "通行证 ≥10 级"), ("max", "通行证满级（20 级）")]
steps = [s for s in steps if s[0] in A]


def funnel(t):
    c = cov[t]
    rows = []
    prev = None
    for k, lab in steps:
        v = c[k]
        txt = f"{n(v)} · 占参与 {p(r1(v, c['done']), 2)}" if k == "max" else f"{n(v)} · {p(r1(v, c['active']))}" + (f" <span class='muted'>（上一步 {p(r1(v, prev))}）</span>" if prev else "")
        rows.append((lab, v, TC.get(t, "var(--a)"), txt))
        prev = v
    return bars(rows, maxv=c["active"])


# ---------- 总览 ----------
concl = []
bvn = G["buyer_vs_non"]
churn_10 = churn_all["10-14"]
concl.append(("g", "任务直接拉动了玩家养成和付费行为", (
    "按 10-31 已核的行为增长表（固定 2,481 名参与者，10-30 vs 10-22~28 日均）：做了加速任务的人加速净分钟 <b>+55.2%</b>（没做的 +0.1%）；招募任务组招募 <b>+63.2%</b>；"
    "礼包任务组 ≥$4.99 礼包订单 <b>+91.8%</b>（组外 -3.0%）；公会仓库捐献 <b>+33.4%</b>；海兽胜利参与 <b>+48.2%</b>。任务点到哪个行为，哪个行为就涨，增量几乎都来自做了该任务的人（有自选择，不当因果）。")))
concl.append(("g", "做进去的人留得住、肯花钱续", (
    f"做过 10~14 个任务的人期末 <b>{p(churn_10['still'])}</b> 还在做；首做后次日还登录游戏 {p(ret_all[1]['next_login'])}。"
    f"用满基础 15 次的人 <b>{p(r1(ab['bought'], ab['n']))}</b> 花钻续买次数，全期消耗 {n(gems)} 钻。"
    f"买了通行证的人人均做 <b>{n(bvn['买过通行证']['n_mean'], 1)}</b> 个任务（没买的 {n(bvn['没买']['n_mean'], 1)} 个）、平均活跃 {n(bvn['买过通行证']['days_mean'], 1)} 天（没买的 {n(bvn['没买']['days_mean'], 1)} 天）。问题在入口和门槛，不在玩法本身。")))
concl.append(("r", f"漏斗每一步都掉三成，非R 一半人没进过界面", (
    f"窗口内登录 {n(A['active'])} 人，" + (f"进过界面 {n(A['enter'])} 人（{p(r1(A['enter'], A['active']))}），" if has('enter') else "") +
    (f"点过参加 {n(A['join'])} 人（{p(join_rate)}），" if has('join') else "") +
    f"完成过任务 {n(A['done'])} 人（{p(eng['全体']['rate_of_active'])}）" +
    (f"；进界面→点参加 {p(r1(A['join'], A['enter']))}、点参加→接任务 {p(r1(A['accept'], A['join']))}、接任务→完成 {p(r1(A['done'], A['accept']))}，每步都掉三成左右，点参加后真去做的只剩 {p(done_of_join)}。非R 只有 {p(r1(cov['非R']['enter'], cov['非R']['active']))} 进过界面" if has('enter') and has('accept') else "") +
    f"。参与率随 R 级单调下降：超R {p(eng['超R']['rate_of_active'])} / 大R {p(eng['大R']['rate_of_active'])} / 中R {p(eng['中R']['rate_of_active'])} / 小R {p(eng['小R']['rate_of_active'])} / 非R {p(eng['非R']['rate_of_active'])}。")))
concl.append(("r", "公会两极：大盟吃满节点，六成公会只有 1~3 人在做", (
    f"有分公会 {n(gd['guilds'])} 个，每个公会做任务的人中位只有 {n(gd['players_per_guild_med'])} 人；≤3 人的公会 {n(gbs['1-3人']['guilds'])} 个（{p(r1(gbs['1-3人']['guilds'], gd['guilds']))}），公会分中位 {n(gbs['1-3人']['score_med'])}，"
    f"连第 1 档（2,500）都够不着；20 人以上的公会 {n(gbs['20人+']['guilds'])} 个，分中位 {n(gbs['20人+']['score_med'])}，全部过第 3 档。第 11、12 档（60,000 / 70,000）0 个公会达到，最高 {n(G['guild_score']['max'])}。"
    f"分组看：{n(GS['groups'])} 个组的「公会平均分」中位 {n(GS['med_of_mean'])}、「公会中位分」中位只有 {n(GS['med_of_med'])}；多公会组里 {n(GS['dominated'])} 组头名独占 ≥70% 组内积分，名次基本开赛即定。")))
concl.append(("r", f"通行证满级率 {p(sc['全体']['max_rate'])}：满级在设计上几乎到不了", (
    f"完成过任务的 {n(A['done'])} 人里只有 {n(max_all)} 人到 20 级（4,400 分）；买了船长通行证的 {n(cap_full['players'])} 人满级率也只有 {p(cap_full['max_rate'])}。"
    f"原因是次数和分值对不上：每人本期最多 24 次（基础 15 + 花钻买 6 + 通行证 3），破冰任务每个只给 60 分且同样占次数（人均做了 {n(ptp['ice_per_player'], 1)} 个），普通任务实际平均 {n(ptp['normal_avg'], 1)} 分；"
    f"用满 24 次理论约 {n(ptp['ice3_plus_21'])} 分 = {n(ptp['ice3_plus_21_lv'])} 级，满级要约 {n(ptp['normal_needed'], 0)} 个普通任务。满级的 {n(max_all)} 人都是买满次数、专挑高分任务的。")))
concl.append(("r", "买次数是本玩法最大的变现点：基础次数用满的人 9 成会花钻续", (
    f"用满基础 15 次的 {n(ab['n'])} 人里 {n(ab['bought'])} 人（{p(r1(ab['bought'], ab['n']))}）花钻买了次数，其中 {n(ab['bought6'])} 人买满 6 次（3,100 钻/人；全体参与者里买满 6 次共 {n(eng['全体']['buy6'])} 人）；"
    f"全期买次数共消耗 {n(gems)} 钻，约合 ${n(gems / 500, 0)}（按 500 钻 = $1 充值口径），是通行证收入 {money(pc['regatta_usd_total'])} 的 {n(gems / 500 / pc['regatta_usd_total'], 1)} 倍。卡点在前面：只有 {p(eng['全体']['base_used'])} 的参与者能用满 15 次。")))
concl.append(("r", "停做的人不是没次数，是浅尝即走", (
    f"10-31 及以前开始做的 {n(st['base'])} 人里，{n(st['n'])} 人（{p(r1(st['n'], st['base']))}）在 11-01、11-02 两天一个任务都没再做；其中只有 {n(st['exhausted'])} 人是次数用完，剩余次数中位 {n(st['left_chances_med'])} 次，"
    f"{p(r1(st['still_login'], st['n']))} 还在登录游戏。只做过 1~3 个任务的人 {p(100 - churn_all['1-3']['still'])} 停了，做过 10 个以上的 {p(100 - churn_all['10-14']['still'])} 停。首做次日还做任务约 {p(ret_all[1]['next_task'])}，次日还登录 {p(ret_all[1]['next_login'])}。")))
concl.append(("y", "通行证卖得窄：收入集中在超R / 大R，首日卖完就停", (
    f"通行证 {n(pc['buyers'])} 人 / {n(pc['orders'])} 单 / {money(pc['regatta_usd_total'])}，付费玩家购买率 {p(pay['全体']['buy_rate_payers'])}："
    f"超R {p(pay['超R']['buy_rate_payers'])}、大R {p(pay['大R']['buy_rate_payers'])}、中R {p(pay['中R']['buy_rate_payers'])}、小R {p(pay['小R']['buy_rate_payers'])}。"
    f"船长档 {n(pay['全体']['captain'])} 单占主体；{n(G['pass_buy_day'].get('2026-10-30', 0))} 人在 10-30 正式开赛当天买，之后每天只有个位数。同窗英雄手册 {n(pay['全体']['hero_book_buyers'])} 人买（付费玩家 {p(pay['全体']['hero_book_rate_payers'])}）。")))
concl.append(("y", "参与者行为涨了，但盘子小，大盘没被拉动", (
    f"完成过任务的只占登录的 {p(eng['全体']['rate_of_active'])}，上面的行为增长摊到全服不明显：108 服整体 DAU 10-30~11-02 日均 {n(dau_live)}，比 10-22~28 的 {n(dau_base)} 少 {p(r1(dau_base - dau_live, dau_base))}；全游戏 ARPU {money(arpu_live)} vs {money(arpu_base)}（同期有万圣节节日，不能直接归因远航赛）。")))
concl.append(("y", "上线过程有两次事故，参与率没被拖垮", (
    f"10-30 正式池 47 服因「提前投放后重启」公会侧误判活动结束，开赛半天无法做任务，热更后恢复；期内 AICS 客诉 8 条（同游票重名、DLC 回退、完成后没领奖导致不能接新任务等）。"
    f"最终灰度 6 服参与率 {p(G['pool']['灰度6服']['rate'])}、正式 102 服 {p(G['pool']['正式102服']['rate'])}，都没被拖垮（灰度多开 1 天、正式池 47 服故障约半天，窗口不等长，不比高低）。")))


PLAN = [
    "任务池补日常高频行为：制作商品、顾客加价、竞技场、黑市售卖；消耗类任务按钻石价拉齐积分（木板 / 金属 / 美酒降数量），内容类改为「消耗」。",
    "进去的人留得住，下期做减负不减量：中、长档任务按 2 / 4 / 10 小时工作量重排（只降不升），完成时限不变；已完成未领奖的任务进主界面直接弹领奖窗。",
    "开赛满 2 天个人积分不到 500 分（通行证 10 级）的玩家，弹推荐任务窗口：一键接任务或前往任务栏位；已完成未领的任务进主界面弹领奖，减少「点参加 → 完成」之间的流失。",
    "小公会不单独处理；公会节点整体 ×0.3（最高档 21,000 = P2 青铜最高档），段位升降线改为 3,000 / 6,000 / 10,000 / 15,000 / 20,000。",
    "通行证满级 4,400 → 1,200（首期 30% 参与者、90% 买家能到），高段位追加级每级 +200（1,400~2,200）；功勋军衔门槛同步缩到满级分以内。",
    "买次数改为最多 10 次：500 / 700 / 1,000，之后每次 1,000（买满 9,200 钻）；普通通行证送 5 次、船长送 10 次（船长分档要改代码）。",
    "任务变容易 + 推荐任务弹窗把剩余次数用起来；运营侧登录提示「你还有 N 次远航机会」、公会频道推「离下一档还差 X 分」。",
    "船阶段积分加成改为激活后补算公会之前的任务（要改代码），晚买船长不吃亏；买次数弹窗同步露出通行证（普通 +5 / 船长 +10 次）。",
    "大盘不作为远航赛目标；靠补高频行为任务扩参与面，下期按同口径看参与率。",
    "故障已热更修复（!4726 / !4738）；领奖卡住问题由领奖弹窗解决；下期按无故障完整 5 天复跑回归。",
]


JUMP = [("pay", "p4"), ("ret", "r2"), ("cov", "c1"), ("cov", "c3"), ("bp", "b2"), ("eng", "e1"), ("ret", "r2"), ("pay", "p1"), ("pay", "p3"), ("ops", "o1")]


def concl_html():
    out = []
    for i, (b, t, body) in enumerate(concl):
        body = body + f' <a class="jump" href="#{JUMP[i][1]}" data-jump="{JUMP[i][0]}">看明细 →</a>'
        tag = {"r": '<span class="grade-badge inline g-crit">🔴 显著</span>', "y": '<span class="grade-badge inline g-lean">🟡 倾向性</span>', "g": '<span class="grade-badge inline g-report">🟢 正向</span>'}[b]
        plan = f'<p style="margin-top:6px;padding:8px 12px;border-left:3px solid var(--a);background:var(--a-soft);border-radius:6px"><b>修改方案：</b>{PLAN[i]}</p>' if i < len(PLAN) else ""
        if t.startswith("漏斗每一步都掉三成"):
            plan += ('<p style="margin:10px 0 4px;font-size:12.5px;color:var(--ink-2)"><b style="color:var(--ink)">实机效果</b>（11-04 本地服截图，代码未合入；「开赛满 2 天」门槛截图时临时调 0）</p>'
                     '<div style="display:flex;flex-wrap:wrap;gap:12px">' + popup_figs(200) + '</div>')
        out.append(f'<div class="concl"><div class="cn">{"①②③④⑤⑥⑦⑧⑨⑩"[i]}</div><div><b>{t}</b>{tag}<p>{body}</p>{plan}</div></div>')
    return "".join(out)


def rtable():
    rows = []
    defs = [
        ("窗口内登录", lambda t: n(cov[t]["active"])),
        ("完成过任务（÷登录）", lambda t: p(eng[t]["rate_of_active"])),
        ("人均完成任务（均值 / 中位）", lambda t: f"{n(eng[t]['n_mean'], 1)} / {n(eng[t]['n_med'])}"),
        ("只做过 1~3 个", lambda t: p(eng[t]["dist"]["1-3"])),
        ("用满基础 15 次", lambda t: p(eng[t]["base_used"])),
        ("花钻买过次数（÷参与）", lambda t: p(eng[t]["buy_rate"])),
        ("个人积分中位", lambda t: n(sc[t]["pscore_med"])),
        ("通行证 ≥15 级（÷参与）", lambda t: p(sc[t]["lv15"])),
        ("通行证满级 人数 / 率", lambda t: f"{n(sc[t]['max'])} / {p(sc[t]['max_rate'])}"),
        ("付费玩家", lambda t: n(pay[t]["payers"])),
        ("通行证买家 / 付费玩家购买率", lambda t: f"{n(pay[t]['buyers'])} / {p(pay[t]['buy_rate_payers'])}"),
        ("通行证收入", lambda t: money(pay[t]["rev"])),
        ("付费玩家 ARPU（通行证）", lambda t: money(pay[t]["arpu_payer_regatta"] or 0)),
        ("买次数钻石", lambda t: n(pay[t]["gems"])),
    ]
    for lab, f in defs:
        rows.append([lab] + [f(t) for t in TIERS + ["全体"]])
    return table(["指标"] + TIERS + ["全体"], rows,
                 "R 级取 10-28 快照（dl_user_rlevel_all_info），快照没有的按上线前累充估档，零充 = 非R。参与相关指标分母 = 该层完成过任务的人；付费玩家 = 窗口内有有效订单的人；付费玩家 ARPU = 通行证收入 ÷ 该层付费玩家（含没买通行证的）。", "rt")


acts = [
    ("risk", "P0 · 数值", "下调通行证满级门槛",
     f"满级 4,400 分要约 {n(ptp['normal_needed'], 0)} 个普通任务，本期满级率只有 {p(sc['全体']['max_rate'])}，船长通行证 $29.99 的买家 {p(100 - cap_full['max_rate'])} 拿不到满级奖励。已定：20 级满级 4,400 → <b>1,200</b>（首期 30% 参与者、90% 通行证买家能到），见「下期改动」。"),
    ("act", "P1 · 客户端", "落后玩家推荐任务：弹窗直接接任务",
     (f"点过参加 {n(A['join'])} 人，完成过任务只有 {n(A['done'])} 人（{p(done_of_join)}）。" if has('join') else "") +
     "方向：本期开赛满 2 天、个人积分仍未达到500 分（通行证 10 级）的玩家，新增推荐任务机制——弹窗推荐一个可接任务，按钮①直接接取 ②前往任务栏位。"),
    ("act", "P1 · 客户端", "已完成未领奖：进主界面弹领奖窗口直接领",
     "AICS 里 3 张「一次只能执行一个任务 / 接不了新任务」单都是任务完成后没点领奖。方向：进远航赛主界面时，有已完成未领的任务就弹领奖窗口，一键领取，领完可直接接下一个，减少转化路径。"),
    ("act", "P1 · 运营", "浅尝即停的人：用剩余次数做召回",
     f"停做 {n(st['n'])} 人里 {p(r1(st['still_login'], st['n']))} 还在玩游戏，剩余次数中位 {n(st['left_chances_med'])}。方向：登录时提示「你还有 N 次远航机会」，公会频道推「本盟离下一档还差 X 分」。"),
    ("watch", "P2 · 付费", "通行证首日后断档：加中后期购买理由",
     f"{n(G['pass_buy_day'].get('2026-10-30', 0))}/{n(pc['buyers'])} 买家在 10-30 当天买。买次数的人很多（{n(eng['全体']['buy6'])} 人买满 6 次），但通行证只 {n(pc['buyers'])} 人。方向：在第 15 次用完、弹买次数时同步露出通行证（下期普通 +5 次 / 船长 +10 次 + 积分档奖励）。"),
    ("watch", "P2 · 观察", "下期验证：活跃度加成清零后、无故障的完整 5 天",
     "本期 10-29 灰度、10-30 正式池 47 服故障半天、活跃度加成中途清 0，数据偏保守。下期按同口径复跑 collect.py / compute.py，重点看满级率、点参加→完成转化、推荐任务 / 领奖弹窗的点击。"),
]


def acts_html():
    return '<div class="recs">' + "".join(f'<div class="rec {k}"><span class="tag">{tg}</span><h4>{h}</h4><p>{b}</p></div>' for k, tg, h, b in acts) + "</div>"


POPUP_DIR = Path(r"C:\ADHD_agent\KB\产出-数值设计\X3_联盟总动员\进界面弹窗_20261104\shots")
POPUP_SHOTS = [("1_推荐任务弹窗.png", "① 推荐任务弹窗", "开赛满 2 天、积分不到 500、手上没任务时进主界面弹出；按钮：前往任务栏位 / 接取任务"),
               ("2_前往任务栏位_选中.png", "② 点「前往任务栏位」", "打开任务板并直接选中推荐的那一格，详情面板展开"),
               ("3_领奖弹窗.png", "③ 已完成未领奖弹窗", "任务完成未领时进主界面弹出；点「领取」积分直接到账（录屏中 138 → 241）")]


_POPUP_SRC = {}


def popup_figs(maxw=260):
    import base64, io
    from PIL import Image
    figs = []
    for f, t, d in POPUP_SHOTS:
        if f not in _POPUP_SRC:
            im = Image.open(POPUP_DIR / f).convert("RGB")
            im.thumbnail((540, 960))
            buf = io.BytesIO(); im.save(buf, "JPEG", quality=82)
            _POPUP_SRC[f] = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
        src = _POPUP_SRC[f]
        figs.append(f'<figure style="margin:0;flex:1 1 160px;max-width:{maxw}px"><img src="{src}" alt="{t}" style="width:100%;border-radius:8px;border:1px solid var(--rule)">'
                    f'<figcaption style="font-size:12.5px;line-height:1.55;color:var(--ink-2);margin-top:6px"><b style="color:var(--ink)">{t}</b><br>{d}</figcaption></figure>')
    return "".join(figs)


def popup_html():
    return ('<div class="rec act" style="margin-top:14px"><span class="tag">漏斗优化 · 下期客户端</span>'
            '<h4>补「点参加 → 完成 → 领奖」两截：推荐任务弹窗 + 领奖弹窗（本地服实机截图）</h4>'
            '<p>11-04 本地服实机跑通并录屏（客户端代码未合入，待提交 MR）。截图里「开赛满 2 天」门槛为录屏临时调成 0，其余条件真实。</p>'
            '<div style="display:flex;flex-wrap:wrap;gap:16px;margin-top:12px">' + popup_figs() + '</div></div>')



CHANGES = [
    ("段位升 / 降线", "青铜 40,000 / 白银 55,000 / 黄金 65,000 / 史诗 75,000", "青铜 <b>3,000</b> / 白银 <b>6,000</b> / 黄金 <b>10,000</b> / 史诗 <b>15,000</b> / 传说 <b>20,000</b>（升段线 = 降段线）",
     "首期 506 个公会只有 2 个到 40,000，公会分中位 1,630。原线按「每个公会 20 人在做」定，实际中位只有 2 人（P2 帮派运动会同样是 2 人）", "配置已改"),
    ("公会节点积分", "2,500 … 70,000（高段位加档到 150,000）", "全部 ×0.3：<b>750 … 21,000</b>（高段位加档到 45,000）",
     "首期第 1 档只有 45% 的公会拿到，第 9 档以上几乎没人；×0.3 后最高档 = P2 青铜最高档 21,000", "配置已改"),
    ("个人通行证 20 级", "100 … 4,400", "<b>50 … 1,200</b>（整百 / 整五十）",
     "首期满级率 0.16%；按首期实际进度，新满级线 30% 参与者能到、通行证买家 90% 能到", "配置已改"),
    ("高段位追加通行证级", "4,700 … 5,900", "每级 +200：白银 <b>1,400</b> / 黄金 <b>1,600</b> / 史诗 <b>1,800</b> / 传说 <b>2,000、2,200</b>",
     "高段位更难拿满；按首期积分，传说最后一级参与者 12%、买家 59% 能到", "配置已改"),
    ("称号（功勋军衔）门槛", "350 … 3,950（高段位到 4,750）", "顶档 = 本段位通行证满级分：青铜 100/300/600/900/<b>1,200</b> · 白银 150/400/700/1,050/<b>1,400</b> · 黄金 150/450/850/1,200/<b>1,600</b> · 史诗 150/500/950/1,350/<b>1,800</b> · 传说 200/600/1,150/1,650/<b>2,200</b>",
     "原门槛高于新的通行证满级分，不缩就没人能拿最高称号", "配置已改"),
    ("买次数价格", "100 / 200 / 300 / 500 / 800 / 1,200，最多 6 次", "<b>500 / 700 / 1,000，之后每次 1,000</b>，最多 10 次（买满 9,200 钻）",
     "用满 15 次基础次数的人 90.6% 花钻续买，267 人买满 6 次，上限不够用；价格封顶 1,000，好理解", "配置已改"),
    ("通行证送次数", "两种通行证都送 3 次", "普通通行证送 <b>5</b> 次，船长通行证送 <b>10</b> 次",
     "拉开两档通行证的差别；首期通行证付费玩家购买率只有 1.8%", "要改代码"),
    ("船阶段积分加成", "只算升阶之后领的任务", "<b>加成激活后，公会之前做过的任务也按新加成算</b>",
     "晚买船长前面的分没有加成，买得晚就亏；首期 26 人在 10-30 当天才买", "要改代码"),
    ("任务池新增 4 种任务", "36 种任务，日常任务里制作、顾客、竞技场、黑市售卖没覆盖", "新增 <b>制作商品 / 顾客加价</b>（酒馆，白嫖行为给低分 50 / 130；顾客闲聊、打折与加价同类不重复加）+ <b>竞技场 / 黑市售卖</b>，每种一短一长两档，4 个任务池共 32 行（招募英雄、升级英雄已由「使用英雄美酒 / 异国美酒」「使用冒险阅历」覆盖，不重复加）",
     "都是日常任务现成的类型，每天 5,600~13,800 人在做（全服资源流水估算），和已覆盖的售卖、帮助、加速同量级；档位按每天做的中位数 / 高位数定", "配置已改"),
    ("任务数量按工作量重排", "短 / 中 / 长三档比例不统一，中、长档首期完成率低（权重占 37%，完成只占 28%）", "短档 ≈ 玩 2 小时的量不动，<b>中档 = 短档 ×2、长档 = 短档 ×5</b>（≈4 小时 / 10 小时，只降不升）；完成时限 8 / 24 / 48 小时不变。例：采集 500 / <b>1,000 / 2,500</b> 分钟、加速 380 / <b>760</b> / 1,900 分钟",
     "首期 8 小时档占权重 62.5%、完成占 71.9%；24 / 48 小时档权重 24% / 13%，完成只有 19% / 9%，长任务做不完容错低", "配置已改"),
    ("消耗类任务积分 ROI 拉齐", "高级木板 / 神秘金属 / 英雄美酒每千钻只给 3 / 4 / 12 分，其他消耗任务 20~40 分", "木板 <b>20 / 40 / 100</b>（原 160 / 530 / 750）、金属 <b>10 / 20 / 50</b>（原 60 / 210 / 300）、美酒 <b>2 / 4 / 10 瓶、120 / 250 / 360 分</b>（原 5 / 15 / 25 瓶、90 / 210 / 300 分）；异国美酒 <b>1 / 2 / 5 瓶</b>（原 5 / 15 / 25）；删除同游票、低温蜡烛任务；消耗类任务内容类改为「消耗」",
     "按钻石商店价折算，三项拿同样的分要花别的任务 5~10 倍资源，首期短档只完成 35 / 11 / 78 次；异国美酒 5 天内 5,866 人在用、人均约 1 瓶 / 天，原 5 瓶 / 8 小时太难（首期只完成 2 次）；同游票、低温蜡烛是节日道具，首期完成 0 / 15 次", "配置已改"),
]


def changes_html():
    rows = [[f"<b>{a}</b>", b, c, d, f'<span class="grade-badge {"g-report" if e == "配置已改" else "g-lean"}">{e}</span>'] for a, b, c, d, e in CHANGES]
    return card(table(["改了啥", "原来", "现在", "改动原因", "状态"], rows,
                      "原因里的数都来自本报告首期数据；P2 对照见 档位重定/档位重定_对照P2_20261103.md。改后次数上限：不买通行证 15 / 25、普通通行证 20 / 30、船长通行证 25 / 35（不买次数 / 买满）。")) + \
        call("<b>一句话：门槛是按「每个公会 20 人在做」定的，实际中位只有 2 人，任务积分本身没问题。</b>所以段位线、节点、通行证、称号一起降到首期真实进度能够到的位置，再用次数和加成补算拉付费。", "neg")


# ---------- 各章 ----------
V = {}
V["global"] = f"""
<div class="page-hero"><div class="eyebrow">X3 · 公会远航赛（联盟总动员）· 首期 10-29 ~ 11-02</div>
<h1>远航赛首期回归 <span class="accent">· 按 R 级</span></h1>
<p class="lead">完成过任务 {n(A['done'])} 人（占登录 {p(eng['全体']['rate_of_active'])}）；通行证满级率 {p(sc['全体']['max_rate'])}；花钻买次数 {n(gems)} 钻，通行证收入 {money(pc['regatta_usd_total'])}。</p>
<div class="metabar"><span>窗口 <strong>{G['meta']['window']}</strong></span><span>服段 <strong>108 服（灰度 6 + 正式 102）</strong></span><span>比赛日 <strong>北京 08:00 切天</strong></span><span>数据源 <strong>v1090 数仓 + 线上请求日志</strong></span><span>生成 <strong>{G['meta']['generated']}</strong></span></div></div>
{kpis([("完成过任务", n(A['done']), f"占窗口登录 {p(eng['全体']['rate_of_active'])}；公会 {n(gd['guilds'])} 个 / 组 {n(gd['groups'])} 个", "a"),
       ("通行证满级率", p(sc['全体']['max_rate']), f"{n(max_all)} 人满级；船长通行证买家 {p(cap_full['max_rate'])}", "neg"),
       ("买次数钻石", n(gems), f"全体 {n(eng['全体']['buy6'])} 人买满 6 次；约合 ${n(gems / 500, 0)}", "b"),
       ("通行证收入", money(pc['regatta_usd_total']), f"{n(pc['buyers'])} 人 / {n(pc['orders'])} 单；付费玩家购买率 {p(pay['全体']['buy_rate_payers'])}", "warn")])}
<div class="chart-card"><div class="card-title">核心结论</div>{concl_html()}</div>
{sec('g1', '01', 'R 级对比', card(rtable()), '①首次上线无往期；②ActvGuildRegatta 配置 @master 18709a4、ActivityMeta.GuildRegatta.cs；③collect.py 11-03 跑数（u_task / u_order / u_gem / u_rlevel）')}
{sec('g2', '02', '行动清单', acts_html())}
{sec('g3', '03', '下期改动（11-04 定）', changes_html() + '<p style="margin-top:10px"><a class="jump" href="#d1" data-jump="chg">逐表逐任务的改前 / 改后明细 →</a></p>', '首期数据 = 本报告；配置 = ActvGuildRegatta 主表 / League / Node / Pass 四张表（临时分支 feature/regatta-tier-rescale-master-20261103，未提交）；P2 = v1041 帮派运动会 10-27~11-01', scope='改动对下一期生效')}
"""

V["cov"] = verdict("r", f"进过界面的占 {p(r1(A['enter'], A['active']))}，真正做任务的只有登录的 {p(eng['全体']['rate_of_active'])}；每一步都掉三成", [
    (f"点过参加 {n(A['join'])} 人（{p(join_rate)}），点参加 → 完成任务只剩 {p(done_of_join)}，是漏斗里最大的一截。" if has('join') else "") +
    f"非R 占登录的 {p(r1(cov['非R']['active'], A['active']))}，但只有 {p(eng['非R']['rate_of_active'])} 做过任务，拉低整体。",
    f"公会层面：{n(gd['guilds'])} 个公会有分、分在 {n(gd['groups'])} 个组（{n(gd['cross_server_groups'])} 个跨服组），每组 1~6 个有分公会，{n(gd['guilds_per_group'].get('1', 0))} 个组只有 1 个公会在动。"]) + \
    sec("c1", "01", "触达漏斗", card(funnel("全体"), "全体 · 逐层人数（占登录 / 上一步）") +
        card("".join(f'<div class="mini-title">{t}</div>' + funnel(t) for t in TIERS), "分 R 级") +
        call("前几步取线上服请求日志（Loki，按玩家去重）：进界面 = GuildRegattaGroupInfoReq，点参加 = GuildRegattaJoinReq，接任务 = GuildRegattaTaskOpReq op=0；完成 = 数仓 activity_type=20；领奖 = guild_regatta_reward 道具流水。" +
             ("" if has("enter") and has("accept") else " <b>本版缺 " + "、".join(x for x in ["进界面" if not has("enter") else "", "接任务" if not has("accept") else ""] if x) + " 这一步（日志仍在拉取），漏斗按已有步骤画。</b>"), "us") + popup_html(),
        "②协议名取自 ActivityMeta.GuildRegatta.cs；③Loki prod PlayService + v1090.ods_user_activity / ods_user_asset") + \
    sec("c2", "02", "公会与分组", card(table(["公会做任务人数", "公会数", "公会分中位", "过第 3 档（10,000）", "过第 12 档"],
        [[k, n(gbs[k]["guilds"]), n(gbs[k]["score_med"]), p(gbs[k]["node3"]), n(gbs[k]["node12"])] for k in ["1-3人", "4-9人", "10-19人", "20人+"] if k in gbs],
        "公会分 = 本期该公会成员完成任务 finalScore 之和（同 advanced_data 口径）。")) +
        card(bars([(f"{k} 个有分公会", v, "var(--a)", f"{n(v)} 组") for k, v in sorted(gd["guilds_per_group"].items(), key=lambda z: int(z[0]))]), "每组有几个公会在动") +
        call(f"灰度 6 服参与率 {p(G['pool']['灰度6服']['rate'])}（人均 {n(G['pool']['灰度6服']['avg_n'], 1)} 个任务），正式 102 服 {p(G['pool']['正式102服']['rate'])}（人均 {n(G['pool']['正式102服']['avg_n'], 1)} 个）：没被 10-30 的 47 服故障拖垮。两边窗口不等长（灰度 10-29 开赛多 1 天，正式池 47 服故障约半天），只作「没被拖垮」的判断，不比高低。"),
        "③g_score（activity × group × union 聚合）") + \
    sec("c3", "03", "分组实况：各组平均分 / 中位分", card(kpis([
        ("组数", n(GS["groups"]), f"其中 {n(GS['single_guild'])} 组只有 1 个公会有分", "a"),
        ("各组公会平均分 · 中位", n(GS["med_of_mean"]), f"各组均值再取平均 {n(GS['mean_of_mean'], 0)}", "b"),
        ("各组公会中位分 · 中位", n(GS["med_of_med"]), "组内多数公会只有几千分", "warn"),
        ("头名公会占组内积分 · 中位", p(GS["top_share_med"]), f"{n(GS['dominated'])} 组头名 ≥70%", "neg")])) +
        card(bars([(k, v, "var(--a)", f"{n(v)} 组") for k, v in GS["mean_buckets"].items()]), "各组「公会平均分」分布（对照节点：2,500 / 6,000 / 10,000）") +
        call(f"组内人均分（组总分 ÷ 组内做任务人数）中位 {n(GS['per_player_med'])}。<b>组内悬殊</b>：有 2 个以上公会的 {n(GS['groups'] - GS['single_guild'])} 组里，{n(GS['dominated'])} 组（{p(r1(GS['dominated'], GS['groups'] - GS['single_guild']))}）头名公会独占 ≥70% 的组内积分——一个大盟 + 几个 1~3 人小盟，名次基本开赛即定。分组按段位 + 战力轮流发，没看公会活跃人数。", "neg") +
        card(f'<details><summary>展开全部 {n(GS["groups"])} 组明细（按公会平均分降序）</summary>' + table(
            ["#", "池", "组（尾号）", "有分公会", "跨服数", "做任务人数", "组总分", "公会平均分", "公会中位分", "头名", "末名", "头名占比", "组内人均分"],
            [[str(i + 1), x["pool"], x["group"], n(x["guilds"]), n(x["servers"]), n(x["players"]), n(x["total"]), n(x["mean"]), n(x["med"]), n(x["top"]), n(x["last"]), p(x["top_share"]), n(x["per_player"])] for i, x in enumerate(G["groups"])],
            "公会分 = 该公会成员本期完成任务 finalScore 之和；只统计有分的公会（报了名但 0 分的公会不在数仓里，组内实际公会数可能更多，未核）。") + "</details>"),
        "②分组规则 CrossServerActivityGuildRegattaMeta（段位内按战力轮流发组，组上限 12）；③g_score")

DIST = ["1-3", "4-9", "10-14", "15", "16-21", "22-24"]
tt_all = G["task_types"]["全体"][:15]
tt_full = G["task_types"]["全体"]
V["eng"] = verdict("r", f"人均只做 {n(eng['全体']['n_mean'], 1)} 个任务；用满基础次数的人几乎都会花钻续", [
    f"参与者 {p(eng['全体']['dist']['1-3'])} 只做了 1~3 个，用满基础 15 次的只有 {p(eng['全体']['base_used'])}；但这 {n(ab['n'])} 人里 {p(r1(ab['bought'], ab['n']))} 花钻买次数，其中 {n(ab['bought6'])} 人买满 6 次（全体参与者买满 6 次共 {n(eng['全体']['buy6'])} 人）。",
    f"R 级越高做得越多：超R / 大R 人均 {n(eng['超R']['n_mean'], 1)} / {n(eng['大R']['n_mean'], 1)} 个，非R {n(eng['非R']['n_mean'], 1)} 个。完成量里 {p(eng['全体']['guild_share'])} 是公会任务。"]) + \
    sec("e1", "01", "每人做了几个任务", card(gbars([d + " 个" for d in DIST], [(t, TC[t], [eng[t]["dist"][d] for d in DIST]) for t in TIERS]), "参与者按完成任务数分档（各 R 级内占比）") +
        card(table(["R 级", "参与人数", "人均（均值/中位）", "参与天数（均）", "公会任务占比", "用满基础 15 次", "其中买了次数", "买满 6 次（人）"],
                   [[t, n(eng[t]["players"]), f"{n(eng[t]['n_mean'], 1)} / {n(eng[t]['n_med'])}", n(eng[t]["days_mean"], 2), p(eng[t]["guild_share"]), p(eng[t]["base_used"]), p(eng[t]["buy_rate_of_base_used"]), n(eng[t]["buy6"])] for t in TIERS + ["全体"]],
                   "次数规则（GetMaxTimes）：本期基础 15 次（青铜），花钻可买 6 次（100/200/300/500/800/1200 钻），买通行证 +3 次；个人和公会任务共用。分母 = 该层完成过任务的人。")),
        "②ActvGuildRegatta.BuyChancePrices / League.UseTimes / VoyageExtraChance @master；③u_task、u_gem（reason guild_regatta，Item_1002 扣减）") + \
    sec("e2", "02", "做的是什么任务", card(bars([(E(x["name"]), x["share"], "var(--a)", f"{n(x['n'])} 次 · {p(x['share'])} · {n(x['players'])} 人") for x in tt_full]), f"全部 {len(tt_full)} 种任务的完成次数 / 占比 / 完成人数（全体；同类行为不同数量已合并）") +
        card(table(["任务池", "完成次数", "占比", "实际平均分", "配置加权平均分", "做过的人"],
                   [[k, n(v["n"]), p(v["share"]), n(v["avg"], 1), n(v["cfg_weighted_avg"], 1), n(v["players"])] for k, v in ps.items()],
                   "破冰池 9315 每个 60 分，新玩家前 3 次个人槽优先出；它和普通任务一样占次数。")) +
        call(f"加速类三项（科技 / 建筑 / 招募加速）合计占完成次数约 {p(sum(x['share'] for x in tt_all[:3]))}；礼包任务（购买 ≥$X 礼包）{n(next((x['n'] for x in tt_all if '礼包' in x['name']), 0))} 次，是唯一直接带付费的任务。"),
        "②ActvGuildRegattaTask.tsv（Pool / Weight / Score）；③u_taskcfg") + \
    sec("e3", "03", "每日趋势", card(table(["比赛日", "当天做任务人数", "其中首次", "完成次数", "当天登录（108 服）", "做任务 ÷ 登录"],
        [[d["day"][5:], n(d["players"]), n(d["new"]), n(d["completions"]), n(d["active"]), p(r1(d["players"], d["active"]))] for d in G["daily"]],
        "比赛日按北京 08:00 切（任务次数/刷新在 UTC 0 点重置）。10-29 只有灰度 6 服开赛；10-30 起正式 102 服加入。")) +
        call(f"10-30 正式开赛当天 {n(G['daily'][1]['players'])} 人做任务，之后逐日回落到 11-02 的 {n(G['daily'][4]['players'])} 人；新增在 10-31 后基本吃完。"),
        "③u_task_day / u_login")

lvd = G["level_dist"]
V["bp"] = verdict("r", f"通行证满级率 {p(sc['全体']['max_rate'])}，买了船长通行证也只有 {p(cap_full['max_rate'])}", [
    f"20 级满级要个人积分 4,400。参与者积分中位 {n(sc['全体']['pscore_med'])}（约 {n(sc['全体']['lv_mean'], 1)} 级），P90 {n(sc['全体']['p90'])}；≥15 级 {p(sc['全体']['lv15'])}。",
    f"<b>满级在次数上限内基本到不了</b>：本期每人最多 24 次，其中破冰 3 次 × 60 分，其余普通任务实际平均 {n(ptp['normal_avg'], 1)} 分 → 用满理论约 {n(ptp['ice3_plus_21'])} 分（{n(ptp['ice3_plus_21_lv'])} 级）。满级要约 {n(ptp['normal_needed'], 0)} 个普通任务，只有专挑高分任务（单个最高 {n(ptp['max_task_score'])} 分）才可能。"]) + \
    sec("b1", "01", "满级率", card(table(["", "参与人数", "积分中位", "平均等级", "≥10 级", "≥15 级", "满级人数", "满级率"],
        [[t, n(sc[t]["players"]), n(sc[t]["pscore_med"]), n(sc[t]["lv_mean"], 1), p(sc[t]["lv10"]), p(sc[t]["lv15"]), n(sc[t]["max"]), p(sc[t]["max_rate"])] for t in TIERS + ["全体"]],
        "分母 = 完成过任务的人；个人积分 = 本期 max(personalScore)（个人 + 公会任务都计）。首期全部公会在青铜段，通行证组 9351（20 级 4,400）。")) +
        card(table(["通行证", "参与人数", "人均任务", "买过次数", "积分中位", "平均等级", "≥15 级", "满级人数", "满级率"],
        [[k, n(v["players"]), n(v["n_mean"], 1), p(v["buy_chance"]), n(v["pscore_med"]), n(v["lv_mean"], 1), p(v["lv15"]), n(v["max"]), p(v["max_rate"])] for k, v in pb.items()],
        "远航 = 939101 $9.99；船长 = 939102 $29.99 或 939103 升级 $19.99。")),
        "②ActvGuildRegattaPass 9351 @master；③u_task.pscore、u_order") + \
    sec("b2", "02", "为什么满不了", card(bars([
        ("基础 15 次（3 破冰 + 12 普通）", round(3 * 60 + 12 * ptp["normal_avg"]), "var(--t4)", f"约 {n(round(3 * 60 + 12 * ptp['normal_avg']))} 分"),
        ("+ 买满 6 次", round(3 * 60 + 18 * ptp["normal_avg"]), "var(--t3)", f"约 {n(round(3 * 60 + 18 * ptp['normal_avg']))} 分"),
        ("+ 通行证 3 次（24 次用满）", ptp["ice3_plus_21"], "var(--t2)", f"约 {n(ptp['ice3_plus_21'])} 分 · {n(ptp['ice3_plus_21_lv'])} 级"),
        ("满级门槛（20 级）", 4400, "var(--crit)", "4,400 分"),
        ], maxv=4400), "按实际平均分推算的可达积分（用满次数）") +
        card(table(["满级玩家", "R 级", "完成任务", "个人积分", "通行证", "买次数"],
                   [[str(i + 1), x["tier"], n(x["n"]), n(x["pscore"]), x["pass"], n(x["buy"])] for i, x in enumerate(G["max_players"])],
                   f"完成 ≥22 个任务的 {n(G['full_users_score']['n'])} 人积分中位 {n(G['full_users_score']['med'])}，其中 {n(G['full_users_score']['reach_max'])} 人满级。")),
        "②Pass / Task.Score / 破冰池 9315 @master；③u_taskcfg") + \
    sec("b3", "03", "等级分布", card(bars([(f"{l} 级", lvd[str(l)], "var(--a)", f"{n(lvd[str(l)])} 人") for l in range(0, 21)]), "参与者最终通行证等级（0 级 = 不足 100 分）"))

ret_rows = [r for r in G["retention"]]
V["ret"] = verdict("r", f"停做的 {n(st['n'])} 人里 {p(r1(st['still_login'], st['n']))} 还在玩游戏，只有 {n(st['exhausted'])} 人是次数用完", [
    f"首次做任务次日还做：10-30 组 {p(ret_all[1]['next_task'])}、10-31 组 {p(ret_all[2]['next_task'])}、11-01 组 {p(ret_all[3]['next_task'])}；同组次日登录游戏都在 94% 以上。",
    f"只做过 1~3 个任务的 {n(churn_all['1-3']['n'])} 人，{p(100 - churn_all['1-3']['still'])} 后两天没再做（{p(churn_all['1-3']['stop_play'])} 还在玩游戏）；做过 10~14 个的只有 {p(100 - churn_all['10-14']['still'])} 停。停做是前几个任务没抓住人，不是次数墙。"]) + \
    sec("r1", "01", "功能留存", card(gbars([f"{r} 首做" for r in ["10-29", "10-30", "10-31", "11-01"]],
        [(t, TC[t], [next((x["next_task"] for x in ret_rows if x["cohort"] == f"2026-{c}" and x["tier"] == t), None) for c in ["10-29", "10-30", "10-31", "11-01"]]) for t in ["全体"] + TIERS]),
        "按首次做任务的比赛日分组：次日还做任务的比例") +
        card(table(["首做日", "层", "人数", "次日还做任务", "次日还登录"],
                   [[x["cohort"][5:], x["tier"], n(x["n"]), p(x["next_task"]), p(x["next_login"])] for x in ret_rows],
                   "10-29 组只有灰度 6 服；样本 <50 的层只看方向。")), "③u_task.gdays / u_login.gdays") + \
    sec("r2", "02", "停做去向", card(table(["R 级", "累计任务", "人数", "还在做", "停做但还在玩", "游戏也没上", "停做者里次数已用完"],
        [[c["tier"], c["bucket"], n(c["n"]), p(c["still"]), p(c["stop_play"]), p(c["stop_gone"]), p(c["stop_exhausted"])] for c in G["churn"]],
        "对象 = 10-31 及以前开始做任务的人；停做 = 11-01、11-02 两个比赛日都没完成任务；次数已用完 = 完成数 ≥ 15 + 买次数 + 通行证 3（完成 ≤ 接取，略低估用完的人）。"))) + \
    sec("r3", "03", "基础次数什么时候用完", card(bars([(d[5:], v, "var(--b)", f"{n(v)} 人") for d, v in G["base_exhaust_day"].items()]), "第 15 个任务完成在哪个比赛日") +
        call(f"用满 15 次的 {n(ab['n'])} 人里，在最后两天（11-01、11-02）才用满的占 {p(r1(G['base_exhaust_day'].get('2026-11-01', 0) + G['base_exhaust_day'].get('2026-11-02', 0), ab['n']))}；次数是整期共用、不按天发，所以大多数人到期末也没用完。"))

bk = G["monitor_daily"]["books"]
book_sum = {}
for x in bk:
    if x["day"] >= "2026-10-29":
        book_sum.setdefault(x["product"], [0, 0])
        book_sum[x["product"]][0] += x["usd"] or 0
buyers_d = {x["day"]: x["buyers"] for x in G["monitor_daily"]["order_all"]}
V["pay"] = verdict("y", f"通行证 {money(pc['regatta_usd_total'])}，买次数 {n(gems)} 钻；大头钱在钻石，不在礼包；大盘没被拉动", [
    f"通行证付费玩家购买率 {p(pay['全体']['buy_rate_payers'])}，超R {p(pay['超R']['buy_rate_payers'])} / 大R {p(pay['大R']['buy_rate_payers'])} 撑起 {p(r1(pay['超R']['rev'] + pay['大R']['rev'], pay['全体']['rev']))} 的收入；小R 只有 {n(pay['小R']['buyers'])} 人、非R 0 人。",
    f"买次数覆盖面广得多：{n(pay['全体']['chance_buyers'])} 人花过钻（参与者的 {p(eng['全体']['buy_rate'])}），其中非R {n(pay['非R']['chance_buyers'])} 人、小R {n(pay['小R']['chance_buyers'])} 人。"]) + \
    sec("p1", "01", "通行证按 R 级", card(table(["R 级", "付费玩家", "通行证买家", "付费玩家购买率", "参与者购买率", "远航 / 船长 / 升级（单）", "收入", "付费玩家 ARPU", "买家 ARPPU"],
        [[t, n(pay[t]["payers"]), n(pay[t]["buyers"]), p(pay[t]["buy_rate_payers"]), p(pay[t]["buy_rate_part"]), f"{n(pay[t]['voyage'])} / {n(pay[t]['captain'])} / {n(pay[t]['upgrade'])}", money(pay[t]["rev"]), money(pay[t]["arpu_payer_regatta"] or 0), money(pay[t]["arppu_regatta"]) if pay[t]["arppu_regatta"] else "—"] for t in TIERS + ["全体"]],
        "收入 = sum(pay_price)，pay_status=1 且 actual_charge>0；iap 939101/939102/939103；付费玩家 ARPU 分母 = 该层窗口内全部付费玩家；参与者购买率 = 完成过任务的买家（{n(pc['buyers'] - pc['buyers_not_participant'])} 人）÷ 该层参与者。")) +
        card(bars([(d[5:], v, "var(--b)", f"{n(v)} 人") for d, v in G["pass_buy_day"].items()]), "通行证首次购买在哪个比赛日") +
        call(f"{n(pc['buyers_not_participant'])} 名买家没有完成过任务。对照：同窗英雄手册买家 {n(pay['全体']['hero_book_buyers'])} 人（付费玩家 {p(pay['全体']['hero_book_rate_payers'])}），手册有已购 / 解锁限制，不能当随机对照。"),
        "②Pack 939101-939103 @master；③u_order（与监控 order_period 对账：41 人 / 43 单 / $1,129.57 一致）") + \
    sec("p2", "02", "买次数钻石", card(table(["R 级", "参与者", "买过次数（人）", "÷参与", "买满 6 次（人）", "钻石合计", "人均（买过的人）"],
        [[t, n(eng[t]["players"]), n(pay[t]["chance_buyers"]), p(eng[t]["buy_rate"]), n(eng[t]["buy6"]), n(eng[t]["gems"]), n(eng[t]["gems"] / pay[t]["chance_buyers"], 0) if pay[t]["chance_buyers"] else "—"] for t in TIERS + ["全体"]],
        "reason_id = guild_regatta，Item_1002（钻石）扣减；6 档价格合计 3,100 钻。")), "②ActivityMeta.GuildRegatta.cs OnGuildRegattaBuyChanceReq；③u_gem") + \
    sec("p3", "03", "全游戏大盘", card(table(["日期", "活跃", "付费人数", "付费率（÷活跃）", "全游戏收入", "付费玩家 ARPU", "活跃 ARPU", "通行证收入"],
        [[d[5:], n(login_d[d]), n(buyers_d[d]), p(r1(buyers_d[d], login_d[d])), money(rev_d[d]), money(round(rev_d[d] / buyers_d[d], 2)), money(round(rev_d[d] / login_d[d], 3)), money(next((x["usd"] for x in G["monitor_daily"]["activity"] if x["day"] == d), 0))] for d in base_days + ["2026-10-29"] + live_days],
        f"按北京自然日；付费人数 = 当日有效订单去重人数。引用持续监控 state（截止 {G['monitor_daily']['cutoff']}）。基线 10-22~28 ARPU {money(arpu_base)}，10-30~11-02 {money(arpu_live)}。同期有万圣节节日活动，属观察性变化，不归因远航赛。")) +
        call(f"<b>结论：大盘没被远航赛拉起来。</b>10-30~11-02 日均活跃 {n(dau_live)}，比基线 {n(dau_base)} 少 {p(r1(dau_base - dau_live, dau_base))}；活跃 ARPU {money(arpu_live)} vs 基线 {money(arpu_base)}。通行证每天只贡献几十美元，大盘变化主要来自同期节日，不能算到远航赛头上。", "neg"),
        scope="北京自然日 10-22 ~ 11-02 · 108 服") + \
    sec("p4", "04", "养成行为拉动（引用 10-31 已核表）", card(table(["行为", "任务组人数", "任务组增长", "其他参与者", "增长贡献率"], [
        ["加速道具净分钟", "1,369", "+55.2%", "+0.1%", "99.9%"], ["招募水手", "294", "+63.2%", "+3.4%", "74.0%"],
        ["≥$4.99 礼包订单", "171", "+91.8%", "-3.0%", "106.9%"], ["公会仓库捐献", "330", "+33.4%", "-3.7%", "178.9%"],
        ["海兽胜利参与", "157", "+48.2%", "-0.7%", "119.3%"], ["钻石消耗", "104", "+142.5%", "+74.0%", "10.1%"]],
        "来源：灰度监控/上线行为持续监控/任务行为增长总表_20261031（固定 2,481 名参与者，10-30 完整日 vs 10-22~28 日均）。任务完成分组有自选择，贡献率不是因果新增。本版未按 R 级重算（未核）。")) +
        call("<b>结论：任务把对应行为拉起来了，增量几乎都来自做了该任务的人。</b>加速净分钟增量的 99.9% 来自完成加速任务的 1,369 人；礼包任务组 ≥$4.99 订单 +91.8%，组外 -3.0%。这是 10-30 一天的观察，且本来活跃的人更会去做任务，只能说「任务和行为一起涨」，不能当因果增量。", "pos"),
        scope="固定 2,481 名参与者 · 10-30 完整日 vs 10-22~28 日均 · 108 服")

V["ops"] = verdict("y", "上线事故与客诉都已定位，没有拖垮参与", [
    "10-30 正式池 47 服：提前投放后重启 → 公会侧误置活动结束 → 能点参加但接不了任务；!4726 / !4738 热更恢复。合服迁入公会结算回拉修复待开 MR。",
    "AICS 8 条：同游票与纪念票外语重名（!4852 已合 master）、DLC 回退导致入口消失（2 条）、完成后没点领奖导致「一次只能执行一个任务」（非 BUG，体验问题）、买满 6 次「+」消失（改置灰提示，待 MR）。"]) + \
    sec("o1", "01", "口径与三方来源", card(table(["项", "①历史", "②代码 / 配置", "③数仓 / 日志"], [
        ["参与", "首次上线，无往期", "只有完成任务打点 BIUserActivity.GuildRegattaTask", "ods_user_activity type=20, cfg 109401"],
        ["触达前三步", "灰度监控 README 触达漏斗段", "GroupInfoReq / JoinReq / TaskOpReq op=0", "Loki prod PlayService，按 ServerPlayer 去重"],
        ["积分 / 等级", "持续监控 score_depth.json", "Pass 9351（20 级 4,400），Node 9321", "max(personalScore)，公会 = finalScore 之和"],
        ["次数", "—", "GetMaxTimes = UseTimes 15 + buyTimes + 通行证 3", "u_gem 行数 = 买次数次数"],
        ["期末名次 / 段位", "—", "ApplyGuildRegattaSettle 发 UnionRankMail", "<b>未核</b>：线上日志查不到 settle 行；本版不报名次与升降段"],
        ["付费", "持续监控 01_付费监控", "Pack 939101/2/3", "ods_user_order，与监控对账一致"],
        ["R 级", "—", "—", f"10-28 快照 {n(G['meta']['r_source'].get('快照', 0))} 人 + 累充估档 {n(G['meta']['r_source'].get('累充估档', 0))} 人 + 零充 {n(G['meta']['r_source'].get('零充=非R', 0))} 人"]],
        "已知测试号 2105947 剔除。窗口内登录 = 比赛日 10-28(07:00 预告)~11-02 有登录。")))


# ---------- 下期改动明细（读 档位重定/changes.json，由 changes_dump.py 从 origin/master vs WT 生成） ----------
import re as _re
CJ = json.loads((ROOT / "档位重定" / "changes.json").read_text(encoding="utf-8"))
_CLS = {"1": "活跃", "3": "消耗", "": "—"}


def _num(v):
    return f"{int(v):,}"


def _arr(s):
    return " / ".join(_num(x) for x in s.split("|")) if s else "—"


def _diff(a, b, f=lambda x: x):
    return f(a) if a == b else f'<span style="color:var(--ink-3);text-decoration:line-through">{f(a)}</span> → <b>{f(b)}</b>'


def _tiers(t):
    return "<br>".join(f"{m // 60}h：{_num(c)}（{s} 分）" for m, c, s in t) or "—"


def detail_html():
    lg = table(["段位", "升段积分", "降段积分", "功勋军衔门槛"],
               [[x["league"], _diff(x["up"][0], x["up"][1], lambda v: _num(v) if v != "0" else "—"),
                 _diff(x["down"][0], x["down"][1], lambda v: _num(v) if v != "0" else "—"),
                 _diff(x["title"][0], x["title"][1], _arr)] for x in CJ["league"]],
               "升段线 = 降段线；青铜不降段、传说不升段。")
    mn = table(["项", "原来", "现在"], [
        ["买次数价格（第 1 次起）", _arr(CJ["main"]["prices"][0]), "<b>" + _arr(CJ["main"]["prices"][1]) + "</b>"],
        ["最多买几次", str(len(CJ["main"]["prices"][0].split("|"))), f"<b>{len(CJ['main']['prices'][1].split('|'))}</b>"],
        ["买满共花钻石", _num(sum(int(x) for x in CJ["main"]["prices"][0].split("|"))), "<b>" + _num(sum(int(x) for x in CJ["main"]["prices"][1].split("|"))) + "</b>"],
        ["通行证送参赛次数", f"两种都 {CJ['main']['extra'][0]} 次", f"<b>普通 {CJ['main']['extra'][1]} 次 / 船长 {int(CJ['main']['extra'][1]) * 2} 次</b>（船长 ×2 要改代码）"],
        ["次数上限（不买 / 买满）", "不买证 15 / 21 · 有证 18 / 24", "<b>不买证 15 / 25 · 普通 20 / 30 · 船长 25 / 35</b>"]])
    LGN = {"9321": "青铜", "9322": "白银", "9323": "黄金", "9324": "史诗", "9325": "传说"}
    nd = table(["段位", "公会节点积分（原来）", "现在（×0.3）"],
               [[LGN.get(g, g), " / ".join(_num(x) for x in v[0]), "<b>" + " / ".join(_num(x) for x in v[1]) + "</b>"] for g, v in CJ["node"].items()],
               "个人下限不动。")
    PGN = {"9351": "青铜", "9352": "白银", "9353": "黄金", "9354": "史诗", "9355": "传说"}
    ps = table(["段位", "级数", "原来", "现在"],
               [[PGN.get(g, g), str(len(v[1])), " / ".join(_num(x) for x in v[0]), "<b>" + " / ".join(_num(x) for x in v[1]) + "</b>"] for g, v in CJ["pass"].items()],
               "前 20 级五个段位相同；满级 1,200 = 首期 30% 参与者能到。")
    rows = []
    for r in CJ["task"]:
        name = _re.sub(r"\$\s*N", "$", _re.sub(r"\d[\d,]*", "N", r["name"]).replace("$N.N", "$X"))
        if r["param"] == "105": name = "购买 1 个 $4.99 及以上礼包"
        if r["param"] == "107": name = "购买 1 个 $9.99 及以上礼包"
        lo, hi = (r["union"], r["union_high"]) if r["union_only"] else (r["low"], r["high"])
        st = r["status"] or ("改" if lo[0] != lo[1] or hi[0] != hi[1] or r["cls"][0] != r["cls"][1] else "不动")
        badge = {"新增": "g-report", "删除": "g-crit", "改": "g-lean", "不动": "g-none"}[st]
        rows.append([f"<b>{name}</b>" + ("<br><small>仅公会任务池</small>" if r["union_only"] else ""),
                     _diff(_CLS[r["cls"][0]], _CLS[r["cls"][1]]),
                     _tiers(lo[0]), _tiers(lo[1]), _tiers(hi[0]), _tiers(hi[1]),
                     f'<span class="grade-badge {badge}">{st}</span>'])
    tk = table(["任务", "内容类", "低段位 原来", "低段位 现在", "高段位 原来", "高段位 现在", "状态"], rows,
               f"h = 完成时限（8 / 24 / 48 小时，未改）；括号内为积分。规则：短档 ≈ 2 小时工作量不动，中档 ≤ 短档 ×2、长档 ≤ 短档 ×5；木板 / 金属 / 美酒按积分 ROI 拉到 ≈20~40 分 / 千钻。任务行数 {CJ['task_rows'][0]} → {CJ['task_rows'][1]}（不含破冰池）。")
    code = table(["改动", "现在", "改成", "状态"], [
        ["通行证送次数分档", "两种通行证送同样次数", "普通送 5 次、船长送 10 次", '<span class="grade-badge g-lean">要改代码</span>'],
        ["船阶段积分加成补算", "加成只算升阶之后领的任务", "加成激活后，公会之前做过的任务也按新加成补算", '<span class="grade-badge g-lean">要改代码</span>']])
    return (sec("d1", "01", "段位升降线与功勋军衔", card(lg), f"ActvGuildRegattaLeague @ origin/master {CJ['base']} → 临时分支 feature/regatta-tier-rescale-master-20261103（未提交）", scope="下一期生效") +
            sec("d2", "02", "参赛次数", card(mn), "ActvGuildRegatta 主表 9301 BuyChancePrices / VoyageExtraChance", scope="下一期生效") +
            sec("d3", "03", "公会节点", card(nd), "ActvGuildRegattaNode Owner=2", scope="下一期生效") +
            sec("d4", "04", "个人通行证", card(ps), "ActvGuildRegattaPass", scope="下一期生效") +
            sec("d5", "05", "任务池（逐项）", card(tk), "ActvGuildRegattaTask 9311~9314；数量依据见 档位重定/任务积分ROI_20261104.md、任务池覆盖缺口_日常任务_20261104.md", scope="下一期生效") +
            sec("d6", "06", "要改代码的两项", card(code), "GuildRegattaUtils.GetMaxTimes；UnionActivityMeta.GuildRegatta 领分处", scope="未开工"))


V["chg"] = verdict("y", "下期改动：门槛降到首期真实进度够得到的位置，任务按工作量和 ROI 重排", [
    "门槛按「每个公会 20 人在做」定的，实际中位 2 人；段位线、节点、通行证、称号一起降。任务量按 2 / 4 / 10 小时工作量重排，消耗类按钻石价拉齐积分。配置 5 张表已在临时分支改好、本地导表通过，未提交；另有 2 项要改代码。"]) + detail_html()


TABS = [("global", "总览与结论", [("g1", "R 级对比"), ("g2", "行动清单"), ("g3", "下期改动")]),
        ("chg", "下期改动明细", [("d1", "段位与军衔"), ("d2", "参赛次数"), ("d3", "公会节点"), ("d4", "个人通行证"), ("d5", "任务池逐项"), ("d6", "要改代码")]),
        ("cov", "覆盖与触达", [("c1", "触达漏斗"), ("c2", "公会与分组"), ("c3", "分组实况")]),
        ("eng", "任务参与", [("e1", "每人做了几个任务"), ("e2", "做的是什么任务"), ("e3", "每日趋势")]),
        ("bp", "通行证满级", [("b1", "满级率"), ("b2", "为什么满不了"), ("b3", "等级分布")]),
        ("ret", "留存与流失", [("r1", "功能留存"), ("r2", "停做去向"), ("r3", "基础次数什么时候用完")]),
        ("pay", "付费与养成", [("p1", "通行证按 R 级"), ("p2", "买次数钻石"), ("p3", "全游戏大盘"), ("p4", "养成行为拉动")]),
        ("ops", "稳定性与口径", [("o1", "口径与三方来源")])]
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
tabmap = "window.__TAB_LABELS__=" + json.dumps({k: l for k, l, _ in TABS}, ensure_ascii=False) + ";window.__STORAGE_KEY__='regatta-s1-review';window.__TAB_KEY_MAP__=" + json.dumps({str(i + 1): k for i, (k, _, _) in enumerate(TABS)}) + ";"
page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>远航赛首期回归</title><style>{base_css}{extra_css}</style></head><body><div class="app">
<aside class="sidebar"><div class="sb-brand"><div class="sb-logo">X3</div><div><div class="sb-name">公会远航赛 · 首期回归</div><div class="sb-sub">联盟总动员 · 按 R 级</div></div></div>
<nav class="sb-nav">{nav}</nav>
<div class="sb-foot"><div class="sb-foot-row"><span>窗口</span><strong>10-29 ~ 11-03 08:00</strong></div><div class="sb-foot-row"><span>服段</span><strong>108 服</strong></div><div class="sb-foot-row"><span>参与者</span><strong>{n(A['done'])}</strong></div><div class="sb-foot-row"><span>生成</span><strong>{G['meta']['generated']}</strong></div></div></aside>
<div class="main"><div class="topbar"><div class="breadcrumb"><span class="bc-item">远航赛首期回归</span><span>›</span><span class="bc-item bc-current" id="bcTab">总览与结论</span><span>›</span><span class="bc-item" id="bcSection">概览</span></div><div class="topbar-spacer"></div>
<button class="tb-btn" id="btnPrev" type="button">上一节 <span class="tb-kbd">K</span></button><button class="tb-btn" id="btnNext" type="button">下一节 <span class="tb-kbd">J</span></button><button class="tb-btn" id="themeToggle" type="button">主题 <span id="themeLabel">Auto</span></button></div>
<div class="content">{views}<div class="signoff"><span class="mark">X3 · 公会远航赛首期回归</span><span>数值全部来自 gt.json（compute.py）；渲染审计见 audit.py</span></div></div></div></div>
<script>{shim}{tabmap}{nav_js}
document.querySelectorAll("a.jump").forEach(a=>a.addEventListener("click",e=>{{e.preventDefault();activateTab(a.dataset.jump);const el=document.getElementById(a.getAttribute("href").slice(1));if(el)setTimeout(()=>scrollToEl(el),60);}}));</script></body></html>"""
OUT.write_text(page, encoding="utf-8")
(ROOT / "_render_used.json").write_text(json.dumps([x for x in USED if isinstance(x, (int, float))], default=str), encoding="utf-8")
print("written", OUT, len(page))
