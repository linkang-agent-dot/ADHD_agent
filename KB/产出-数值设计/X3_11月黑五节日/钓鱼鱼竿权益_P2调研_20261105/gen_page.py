# -*- coding: utf-8 -*-
"""P2 钓鱼鱼竿权益调研页：读 sku.json / rod.json / daily.json / x3_packs.json → 单文件 HTML。只读数仓结果，不改配置。"""
import json, os, html
D = os.path.dirname(os.path.abspath(__file__))
J = lambda n: json.load(open(os.path.join(D, n + '.json'), encoding='utf-8'))
sku = J('sku')['data']; rod = J('rod')['data']; daily = J('daily')['data']; x3 = J('x3_packs')
PER = ['春节', '深海']
WIN = {'春节': '2026-01-20 ~ 01-27（8 天）', '深海': '2026-06-24 ~ 07-01（8 天）'}
RL = ['1超R', '2大R', '3中R', '4小R', '5免费']
RN = {r: r[1:] for r in RL}

# P2 SKU 定义（配置：P2 item 1111 + activity_special 2121 快照 2026-10-29；内容：数仓 iap_pack 发放流水）
FAM = {}
for t in range(53, 61): FAM[f'20134500{t}'] = '钓鱼等级礼包'
for t in range(61, 66): FAM[f'20134500{t}'] = '鱼竿礼包'
for t in range(66, 72): FAM[f'20134500{t}'] = '鱼饵补给'
for t in range(72, 75): FAM[f'20134500{t}'] = '随机礼包'
FAM['2013450075'] = '钓鱼BP'
PRICE = {'2013450053': 1.99, '2013450054': 4.99, '2013450055': 9.99, '2013450056': 19.99, '2013450057': 29.99, '2013450058': 49.99,
         '2013450059': 99.99, '2013450060': 99.99, '2013450061': 4.99, '2013450062': 9.99, '2013450063': 19.99, '2013450064': 29.99,
         '2013450065': 49.99, '2013450066': 2.99, '2013450067': 4.99, '2013450068': 9.99, '2013450069': 19.99, '2013450070': 49.99,
         '2013450071': 99.99, '2013450072': 19.99, '2013450073': 49.99, '2013450074': 99.99, '2013450075': 9.99}
# 鱼竿：P2 activity_special 2121 actv_fishing_rod 行 status（buff 值，与 X3 ActvFishingGameRod 表一一对应）
RODS = [  # 等级, 礼包, 价格, 鱼竿道具, 判定区, 鱼币加成, 单次最多钓, 积分加成, 大鱼下限提升, X3 礼包
    (1, '免费默认', 0, '11112835', 30, 0, 1, 0, 3, '默认'),
    (2, '2013450061', 4.99, '11112836', 35, 20, 2, 20, 6, '4903071'),
    (3, '2013450062', 9.99, '11112837', 40, 40, 4, 40, 9, '4903072'),
    (4, '2013450063', 19.99, '11112838', 45, 60, 10, 60, 12, '4903073'),
    (5, '2013450064', 29.99, '11112839', 50, 80, 20, 80, 15, '4903074'),
    (6, '2013450065', 49.99, '11112841', 60, 100, 50, 100, 15, '4903075'),
]
ROD_BAIT = {'2013450061': 5, '2013450062': 10, '2013450063': 20, '2013450064': 50, '2013450065': 60}

def g(p, r, t, k):
    for x in sku:
        if x['p'] == p and x['r'] == r and x['tpl'] == t: return x[k]
    return 0

tot = {p: dict(part=g(p, 'ALL', 'ALL', 'part'), rev=g(p, 'ALL', 'ALL', 'rev'), buyers=g(p, 'ALL', 'ALL', 'buyers')) for p in PER}
fam_rev = {p: {} for p in PER}
for x in sku:
    if x['r'] == 'ALL' and x['tpl'] in FAM:
        f = FAM[x['tpl']]; fam_rev[x['p']].setdefault(f, [0, 0]); fam_rev[x['p']][f][0] += x['rev']
rodset = [f'20134500{t}' for t in range(61, 66)]
rodrev = {p: sum(g(p, 'ALL', t, 'rev') for t in rodset) for p in PER}

# rod.json：按最高鱼竿 × R 级（参与者口径）
def rsum(p, cond, k):
    return sum(x[k] for x in rod if x['p'] == p and cond(x))
rodbuyers = {p: rsum(p, lambda x: x['rod'] >= 2, 'users') for p in PER}
rod6 = {p: rsum(p, lambda x: x['rod'] == 6, 'users') for p in PER}
rod6rev = {p: rsum(p, lambda x: x['rod'] == 6, 'fishrev') for p in PER}
rodbuy_fishrev = {p: rsum(p, lambda x: x['rod'] >= 2, 'fishrev') for p in PER}
nonrod_payers = {p: rsum(p, lambda x: x['rod'] == 1, 'payers') for p in PER}
nonrod_rev = {p: rsum(p, lambda x: x['rod'] == 1, 'fishrev') for p in PER}
seq_ok = all(x['seq'] == x['users'] for x in rod if x['rod'] >= 2)

def usd(v): return f'${v:,.0f}'
def pct(a, b): return f'{a / b * 100:.1f}%' if b else '-'
E = html.escape

css = """
:root{--bg:#f7f8fa;--card:#fff;--ink:#1f2328;--mute:#656d76;--line:#d8dee4;--acc:#0b6bcb;--good:#1a7f37;--warn:#b35900;--bad:#cf222e;--hl:#fff8c5}
@media (prefers-color-scheme:dark){:root{--bg:#0d1117;--card:#161b22;--ink:#e6edf3;--mute:#8d96a0;--line:#30363d;--acc:#4493f8;--good:#3fb950;--warn:#d29922;--bad:#f85149;--hl:#3b2e00}}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.65 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif}
main{max-width:1100px;margin:0 auto;padding:24px 16px 64px}
h1{font-size:22px;margin:0 0 4px}h2{font-size:18px;margin:32px 0 10px;border-bottom:1px solid var(--line);padding-bottom:6px}
h3{font-size:15px;margin:18px 0 6px}.sub{color:var(--mute);margin:0 0 16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:14px 16px;margin:12px 0}
.verdict{border-left:4px solid var(--acc)}.verdict li{margin:4px 0}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 14px}.kpi b{font-size:22px;display:block}
.kpi span{color:var(--mute);font-size:12px}
.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13px;margin:6px 0}
th,td{border:1px solid var(--line);padding:5px 8px;text-align:right;white-space:nowrap}th{background:var(--bg)}
td.l,th.l{text-align:left}tr.hl td{background:var(--hl)}
.note{color:var(--mute);font-size:12px}.c{border-left:4px solid var(--good);background:var(--card);padding:8px 12px;margin:8px 0;border-radius:4px}
.w{border-left-color:var(--warn)}
"""
H = []
w = H.append
w(f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>P2 鱼竿权益调研</title><style>{css}</style></head><body><main>')
w('<h1>P2 钓鱼「鱼竿权益」卖得怎么样 · 对照 X3 精品鱼竿特卖</h1>')
w('<p class="sub">2026-11-05 · 只读调研（P2 数仓 v1041 + P2 配置快照 + P2 服务端代码 p2/gs；X3 配置 origin/dev_festival 3632a379b6e + X3 数仓 v1090）· 不改配置</p>')

# ---------- 结论
r1, r2 = rodrev['春节'], rodrev['深海']
w('<div class="card verdict"><b>结论</b><ul>')
w(f'<li><b>卖得不错，跨期很稳，是钓鱼第二大礼包类（仅次于钓鱼等级礼包）：</b>两期鱼竿礼包各卖 {usd(r1)} / {usd(r2)}，占当期钓鱼总收入 {pct(r1, tot["春节"]["rev"])} / {pct(r2, tot["深海"]["rev"])}；第二期参与人数少了 {pct(tot["春节"]["part"] - tot["深海"]["part"], tot["春节"]["part"])}，鱼竿收入只少 {pct(r1 - r2, r1)}。</li>')
w(f'<li><b>买的人不多，但都是大户：</b>买过任一档鱼竿的占钓鱼参与者 {pct(rodbuyers["春节"], tot["春节"]["part"])} / {pct(rodbuyers["深海"], tot["深海"]["part"])}；超R 里五成半到六成买、大R 里约三成买，小R 和免费玩家基本不买。</li>')
w(f'<li><b>最有效的是顶档 6 级竿（$49.99，唯一能自动钓鱼、单次钓 50 条）：</b>它是单 SKU 收入最高的一档；6 级竿玩家每期只有 {rod6["春节"]} / {rod6["深海"]} 人，却贡献当期钓鱼收入的 {pct(rod6rev["春节"], tot["春节"]["rev"])} / {pct(rod6rev["深海"], tot["深海"]["rev"])}。低档竿主要是通往 6 级竿的台阶，逐档留存 51~78%。</li>')
w('<li><b>X3 的「精品鱼竿特卖」就是 P2 原样：</b>5 档价格、每档权益数值、必须按顺序买、只有 6 级竿能自动钓，都和 P2 一致；差别只在礼包里的附赠物（P2 送联盟礼物和通用资源，X3 换成钻石 + VIP 点）。<b>X3 钓鱼还没上线</b>：截至 11-05，X3 数仓里钓鱼礼包 0 单、鱼饵 0 条流水，排期在黑五 W2（11-23~29，待张力确认），所以没有 X3 购买数据可比。</li>')
w('<li><b>对 X3 的建议：</b>鱼竿梯子不用改，照 P2 卖；要盯的是鱼饵的消耗深度（6 级竿玩家每期中位要消耗约 3,200 条鱼饵，是不买竿玩家的约 40 倍），以及 6 级竿的「自动钓鱼」入口和价值有没有在界面上讲清楚。详见第六节。</li>')
w('</ul></div>')

w('<div class="kpis">')
for p in PER:
    w(f'<div class="kpi"><span>{p}期 鱼竿收入 / 钓鱼总收入</span><b>{usd(rodrev[p])} / {usd(tot[p]["rev"])}</b><span>占比 {pct(rodrev[p], tot[p]["rev"])} · 窗口 {WIN[p]}</span></div>')
for p in PER:
    w(f'<div class="kpi"><span>{p}期 鱼竿买家 / 钓鱼参与者</span><b>{rodbuyers[p]:,} / {tot[p]["part"]:,}</b><span>购买率 {pct(rodbuyers[p], tot[p]["part"])}；人均鱼竿花费 {usd(rodrev[p] / rodbuyers[p])}</span></div>')
w('</div>')

# ---------- 一、是什么
w('<h2>一、P2 的「鱼竿权益」是什么</h2>')
w('<p>P2 钓鱼活动（节日钓鱼 21127700，配钓鱼 BP 21127701）里，鱼竿是唯一付费权益。默认送 1 级竿，2~6 级只能从「鱼竿礼包」拿，<b>一档一个礼包、每档限买 1 次、必须从低到高顺序买</b>（2 级 $4.99 → 6 级 $49.99，买满一共 $114.95）。玩家用的是买过的最高一档竿（服务端 <code>getPlayerCurFishingRodCfg</code> 取已买礼包里价格最高那档的鱼竿道具）。</p>')
w('<div class="tw"><table><tr><th>鱼竿</th><th class="l">P2 礼包</th><th>价格</th><th>判定区</th><th>鱼币加成</th><th>单次最多钓</th><th>排行积分加成</th><th>大鱼下限提升</th><th>自动钓鱼</th><th>礼包附送鱼饵</th><th class="l">X3 对应礼包</th></tr>')
for lv, pk, pr, it, a, b, c, d, e, x in RODS:
    w(f'<tr class="{"hl" if lv == 6 else ""}"><td>{lv} 级</td><td class="l">{pk}</td><td>{"免费" if not pr else "$" + str(pr)}</td><td>{a}%</td><td>+{b}%</td><td>{c} 条</td><td>+{d}%</td><td>+{e}%</td><td>{"✔" if lv == 6 else "-"}</td><td>{ROD_BAIT.get(pk, "-")}</td><td class="l">{x}</td></tr>')
w('</table></div>')
w('<p class="note">权益数值来源：P2 activity_special（2121）的 actv_fishing_rod 行 status（快照 2026-10-29），buff 含义按 p2/gs <code>gdconf/def_buff_property.go</code> 的钓鱼 buff 注释和 X3 <code>ActvFishingGameRod</code> 表头对上：判定区=命中区大小、鱼币加成=交易鱼币、单次最多钓=一次抛竿最多钓几条（每条耗 1 鱼饵）、积分加成=排行榜钓鱼积分、大鱼下限=钓到大鱼的重量下限。自动钓鱼只认常量配置里的 auto_fishing_rod=6 级竿。<br>说明：鱼竿不产出鱼饵（礼包只附 5~60 条，同价位的鱼饵补给包给 25~500 条），它卖的是「同样的鱼饵钓得更快、分更高、鱼币更多」。</p>')

# ---------- 二、各期 SKU
w('<h2>二、每期每个 SKU：买家、付费率、收入、占比</h2>')
w('<p>付费率分母 = 当期钓鱼参与者（窗口内用鱼饵钓过鱼的玩家，<code>ods_user_asset</code> 鱼饵 11112833 reason=fishing_drop 消耗）。占比分母 = 当期钓鱼全部礼包收入（2013450053~075）。</p>')
w('<div class="tw"><table><tr><th class="l">SKU</th><th>价格</th>')
for p in PER: w(f'<th>{p} 买家</th><th>{p} 付费率</th><th>{p} 逐档留存</th><th>{p} 收入</th><th>{p} 占钓鱼收入</th>')
w('</tr>')
for i, t in enumerate(rodset):
    w(f'<tr><td class="l">{t}（{i + 2} 级竿）</td><td>${PRICE[t]}</td>')
    for p in PER:
        b = g(p, 'ALL', t, 'buyers'); prev = g(p, 'ALL', rodset[i - 1], 'buyers') if i else None
        w(f'<td>{b:,}</td><td>{pct(b, tot[p]["part"])}</td><td>{pct(b, prev) if prev else "-"}</td><td>{usd(g(p, "ALL", t, "rev"))}</td><td>{pct(g(p, "ALL", t, "rev"), tot[p]["rev"])}</td>')
    w('</tr>')
w('<tr class="hl"><td class="l"><b>鱼竿合计</b></td><td>$114.95 满</td>')
for p in PER: w(f'<td>{rodbuyers[p]:,}</td><td>{pct(rodbuyers[p], tot[p]["part"])}</td><td>6级/2级 {pct(g(p, "ALL", rodset[-1], "buyers"), g(p, "ALL", rodset[0], "buyers"))}</td><td>{usd(rodrev[p])}</td><td>{pct(rodrev[p], tot[p]["rev"])}</td>')
w('</tr></table></div>')
w(f'<div class="c">结论：两期形态几乎一样——2 级竿买的人最多，往上每档大约一半人继续买，但价格翻倍，所以<b>越高档收入越高，6 级竿单档收入最高</b>。鱼竿礼包每档限购 1 次，<b>没有复购</b>（两期 5 个 SKU 买家数 = 订单数）。</div>')

w('<h3>同期钓鱼各类礼包对比</h3><div class="tw"><table><tr><th class="l">礼包类</th><th class="l">内容</th>')
for p in PER: w(f'<th>{p} 收入</th><th>{p} 占比</th>')
w('</tr>')
DESC = {'钓鱼等级礼包': '8 档 $1.99~$99.99，钓鱼等级到了才解锁（成就礼包），给鱼饵', '鱼竿礼包': '5 档 $4.99~$49.99，给鱼竿权益', '鱼饵补给': '6 档 $2.99~$99.99，主给鱼饵；$99.99 档限购 10 次', '随机礼包': '3 档 $19.99/$49.99/$99.99', '钓鱼BP': '$9.99 高级通行证'}
for f in ['钓鱼等级礼包', '鱼竿礼包', '鱼饵补给', '随机礼包', '钓鱼BP']:
    w(f'<tr class="{"hl" if f == "鱼竿礼包" else ""}"><td class="l">{f}</td><td class="l">{DESC[f]}</td>')
    for p in PER: v = fam_rev[p].get(f, [0])[0]; w(f'<td>{usd(v)}</td><td>{pct(v, tot[p]["rev"])}</td>')
    w('</tr>')
w('<tr><td class="l"><b>合计</b></td><td></td>')
for p in PER: w(f'<td><b>{usd(tot[p]["rev"])}</b></td><td>100%</td>')
w('</tr></table></div>')
w('<p class="note">复购只发生在「鱼饵补给」：$99.99 档（2013450071，限购 10 次）春节 15 人买 81 单、深海 25 人买 147 单，人均 5~6 单，是钓鱼里唯一的复购点；等级礼包、鱼竿礼包、随机礼包都是一人一单。</p>')

# ---------- 三、R 级
w('<h2>三、按 R 级拆</h2>')
w('<p>R 级 = 窗口开始前 30 天全游戏付费（超R ≥$1000 / 大R $200~999 / 中R $50~199 / 小R $1~49 / 免费 0）。下表人数都是钓鱼参与者。</p>')
w('<div class="tw"><table><tr><th class="l">R 级</th>')
for p in PER: w(f'<th>{p} 参与者</th><th>{p} 鱼竿买家</th><th>{p} 购买率</th><th>{p} 6 级竿</th><th>{p} 6 级竿率</th>')
w('</tr>')
for r in RL:
    w(f'<tr><td class="l">{RN[r]}</td>')
    for p in PER:
        n = rsum(p, lambda x: x['r'] == r, 'users'); b = rsum(p, lambda x: x['r'] == r and x['rod'] >= 2, 'users'); s6 = rsum(p, lambda x: x['r'] == r and x['rod'] == 6, 'users')
        w(f'<td>{n:,}</td><td>{b:,}</td><td>{pct(b, n)}</td><td>{s6}</td><td>{pct(s6, n)}</td>')
    w('</tr>')
w('</table></div>')
w('<div class="c">结论：鱼竿是大户产品。超R 购买率 55~61%、其中约两成直接买到 6 级竿；大R 约三成；中R 一成左右；小R 和免费玩家合计不到 3%。6 级竿玩家里八成以上是超R。</div>')

w('<h3>按最高鱼竿看：人数、R 级、钓鱼投入</h3>')
w('<p class="note">「首日买」= 鱼竿礼包第一单在活动第 1 天。「鱼饵中位」= 当期消耗鱼饵数的中位（钓鱼投入深度）。「钓鱼付费」= 这群人在当期钓鱼全部礼包的花费。</p>')
w('<div class="tw"><table><tr><th>最高鱼竿</th>')
for p in PER: w(f'<th>{p} 人数</th><th>{p} 其中超R</th><th>{p} 首日买</th><th>{p} 鱼饵中位</th><th>{p} 钓鱼付费</th><th>{p} 占钓鱼收入</th>')
w('</tr>')
for lv in range(1, 7):
    w(f'<tr class="{"hl" if lv == 6 else ""}"><td>{lv} 级{"（没买）" if lv == 1 else ""}</td>')
    for p in PER:
        xs = [x for x in rod if x['p'] == p and x['rod'] == lv]
        n = sum(x['users'] for x in xs); sr = sum(x['users'] for x in xs if x['r'] == '1超R'); d0 = sum(x['d0'] for x in xs)
        # 加权中位近似：取人数最多的 R 级中位不严谨，这里用各 R 级中位按人数加权
        med = sum(x['bait_p50'] * x['users'] for x in xs) / n if n else 0
        fr = sum(x['fishrev'] for x in xs)
        w(f'<td>{n:,}</td><td>{sr}</td><td>{"-" if lv == 1 else pct(d0, n)}</td><td>{med:,.0f}</td><td>{usd(fr)}</td><td>{pct(fr, tot[p]["rev"])}</td>')
    w('</tr>')
w('</table></div>')
w(f'<div class="c">结论：买过鱼竿的人（每期约 {rodbuyers["春节"]} / {rodbuyers["深海"]} 人）贡献了钓鱼收入的 {pct(rodbuy_fishrev["春节"], tot["春节"]["rev"])} / {pct(rodbuy_fishrev["深海"], tot["深海"]["rev"])}；没买竿但在钓鱼花过钱的 {nonrod_payers["春节"]} / {nonrod_payers["深海"]} 人只贡献 {pct(nonrod_rev["春节"], tot["春节"]["rev"])} / {pct(nonrod_rev["深海"], tot["深海"]["rev"])}。'
  f'6 级竿玩家的鱼饵消耗中位在 3,000 条以上，是没买竿玩家（约 70~80 条）的 40 倍左右。</div>')
w('<div class="c w">注意因果：鱼竿买家本来就是大户，这里不能说「买了鱼竿才多花钱」。能确定的是：<b>钓鱼的付费大户几乎全都买了鱼竿，6 级竿是他们的入场券</b>；鱼竿本身占钓鱼收入四分之一左右，钓鱼收入的其余部分也几乎全是这批人买鱼饵、等级礼包花的。</div>')

# ---------- 四、日分布
w('<h2>四、鱼竿什么时候卖</h2><div class="tw"><table><tr><th class="l">日期</th><th>钓鱼收入</th><th>其中鱼竿</th><th>鱼竿占当日</th></tr>')
for x in daily:
    if x['d'] < '2026-01-20': continue
    w(f'<tr><td class="l">{x["d"]}</td><td>{usd(x["rev"])}</td><td>{usd(x["rod"])}</td><td>{pct(x["rod"], x["rev"])}</td></tr>')
w('</table></div>')
w('<div class="c">结论：鱼竿收入集中在开局——第 1 天就卖掉全期鱼竿收入的 35~43%，之后逐日递减；钓鱼收入的后半段主要靠鱼饵补给和等级礼包撑。</div>')

# ---------- 五、X3 对比
w('<h2>五、X3「精品鱼竿特卖」对比</h2>')
w('<p>X3 钓鱼（AO 10072106，主配置 21219100，Jira 3749）的礼包 4903063~4903085 全部挂在这个活动上，其中 4903071~4903075 是鱼竿礼包。X3 服务端 <code>FishingGame/Catch.cs GetFishingRod</code> 写死 2013450061~65 → 4903071~75 的映射，Pack 表 Prepack 把 5 档串成必须顺序买。</p>')
w('<div class="tw"><table><tr><th>鱼竿</th><th>P2 礼包</th><th>X3 礼包</th><th>价格（两边相同）</th><th>权益数值</th><th>限购</th><th>顺序购买</th><th class="l">P2 附送（除鱼竿外）</th><th class="l">X3 附送（除鱼竿外）</th></tr>')
x3m = {o['pack']: o for o in x3}
P2EXTRA = {'2013450061': '鱼饵 5 + 联盟礼物 2 + 通用资源 1250×2', '2013450062': '鱼饵 10 + 螺号 1 + 联盟礼物 3 + 通用资源 2500×2', '2013450063': '鱼饵 20 + 螺号 2 + 联盟礼物 4 + 通用资源 5000×2', '2013450064': '鱼饵 50 + 螺号 4 + 联盟礼物 4 + 通用资源 7500×2', '2013450065': '鱼饵 60 + 螺号 6 + 联盟礼物 5 + 通用资源 12500×2'}
for lv, pk, pr, it, *_r, x in RODS[1:]:
    o = x3m[int(x)]
    extra = ' + '.join(f'{("鱼饵" if i == "9201070" else "螺号" if i == "9201071" else n)} {q:g}' for i, n, q in o['items'] if i not in ('9201073', '9201074', '9201075', '9201076', '9201078'))
    w(f'<tr><td>{lv} 级</td><td>{pk[-2:]}</td><td>{x}</td><td>${o["usd"]}</td><td>一致</td><td>1 / 1</td><td>是 / 是</td><td class="l">{P2EXTRA[pk]}</td><td class="l">{E(extra)}</td></tr>')
w('</table></div>')
w('<div class="c">配置结论：<b>鱼竿权益在 X3 是 1:1 照搬</b>——5 档价格、判定区/鱼币/单次钓数/积分/大鱼下限五项数值、默认 1 级竿、只有 6 级竿能自动钓、必须按顺序买、每档限买 1 次，全部一致。唯一差别是附赠物：P2 送联盟礼物 + 两种通用资源，X3 换成钻石 + VIP 点（按 1 美元 = 500 钻，X3 每档钻石 + VIP 点已经值 3 倍价格，鱼竿和鱼饵另算）。</div>')
w('<div class="c w">X3 购买数据：<b>暂无</b>。截至 2026-11-05，X3 数仓 <code>ods_user_order</code> 里 4903063~4903085 零订单，鱼饵 Item_9201070 自 10-20 起零流水——X3 钓鱼还没在线上开过。按 iGame 提单总表，钓鱼 4 个 AO（10072106~109）排在黑五 W2 11-23~29（周次顺延后），正式开法待张力确认。上线后可直接复用本目录 <code>q_sku.sql</code> / <code>q_rod.sql</code> 的口径（换成 X3 表和道具号）对比。</div>')

# ---------- 六、建议
w('<h2>六、对 X3 的建议</h2><div class="card"><ol>')
w('<li><b>鱼竿梯子照 P2 原样卖，不改档位和价格。</b>P2 两期都稳定占钓鱼收入的四分之一，第二期参与人数掉了两成多而鱼竿收入基本没掉，说明这套梯子对大户是成立的。</li>')
w('<li><b>真正的收入在鱼饵消耗，鱼竿只是入口。</b>买竿的人贡献了钓鱼约 95% 的收入，6 级竿玩家每期要消耗 3,000+ 条鱼饵。X3 要确认鱼饵的付费出口够深：P2 唯一的复购点是 $99.99 鱼饵补给（限购 10 次，人均 5~6 单）；X3 对应的 4903081 也是限购 10 次，这一档不要降。</li>')
w('<li><b>6 级竿的「自动钓鱼 + 单次 50 条」要在界面上讲清楚。</b>它是单档收入最高、也是大户的核心目标；X3 主界面的「精品鱼竿特卖」入口应直接展示到 6 级竿能自动钓，而不是只显示下一档。</li>')
w('<li><b>预期量级（按 P2 比例推，未验证）：</b>鱼竿购买率约为钓鱼参与者的 7~9%，人均鱼竿花费约 $28~29，鱼竿约占钓鱼礼包收入 24~28%。X3 付费盘子比 P2 小，绝对值要等 W2 上线后实测。</li>')
w('<li><b>不建议新增鱼竿权益种类或拆更多档。</b>现有五项权益是捆绑卖的，数据上分不出哪一项单独起作用；能分出来的是「价位」——$49.99 顶档最赚钱，$4.99 入口档买家最多（约占参与者 7~9%），中间三档是台阶。</li>')
w('</ol></div>')

# ---------- 口径
w('<h2>七、口径与来源</h2><div class="card note"><ul>')
w('<li>P2 数仓 TRINO_AWS v1041；时间全部北京时间（created_at / partition_date 已是北京时间，不做时区换算）。收入 = <code>sum(pay_price)</code>，<code>pay_status=1</code>；礼包按 <code>split_part(iap_id,\'_\',1)</code> 圈 2013450053~075（dim_iap 名称「钓鱼活动礼包」「钓鱼bp」）。2026-01-09~16 的零星单是测试服，未计入。</li>')
w('<li>窗口：从钓鱼礼包逐日收入断档切出两期——春节 2026-01-20~27、深海 2026-06-24~07-01，各 8 天；两期部署服不同，只比比率不比绝对值。</li>')
w('<li>参与者 = 窗口内消耗过鱼饵（11112833，reason=fishing_drop）的玩家；付费率分母都用它。</li>')
w('<li>R 级：窗口开始前 30 天全游戏付费分档（P2 无现成 R 级快照表）。</li>')
w('<li>礼包内容：数仓 <code>ods_user_asset</code> reason=iap_pack / inner_iap_pack 按 reason_sub_id 反查；道具名与鱼竿数值：P2 item(1111)、activity_special(2121) 快照 2026-10-29（<code>X3_11月黑五节日\\第3包_20261030\\_sources\\</code>）；鱼竿生效规则：p2/gs <code>game/play/internal/domain/actvdom/fishingdom/hfishing/fishing.go</code>。「钓鱼等级礼包」归类依据：2121 的 actv_fishing_lvl 行 arg3 = 2013450053~060。</li>')
w('<li>X3：配置 <code>origin/dev_festival</code> 3632a379b6e（Pack / ActvOnline / ActvFishingGameRod / ActvFishingGameCfg），价值按 <code>x3_pack_rate_compare.py</code> 锚点（1 USD = 500 钻）；数仓 TRINO_HF v1090。</li>')
w('<li>未核：P2 通用资源 11151001 / 11161002 的名字（不在本地道具快照里，不影响鱼竿结论）；「最高鱼竿」表里鱼饵中位是按 R 级中位加权的近似值。</li>')
w('<li>脚本：<code>q.py</code>（跑数）、<code>q_sku.sql</code>、<code>q_rod.sql</code>、<code>x3_cfg.py</code>、<code>gen_page.py</code>；结果 JSON 同目录。</li>')
w('</ul></div></main></body></html>')
open(os.path.join(D, 'P2钓鱼鱼竿权益调研_20261105.html'), 'w', encoding='utf-8').write('\n'.join(H))
print('ok', {p: (round(rodrev[p]), tot[p]['rev'], rodbuyers[p], rod6[p], round(rod6rev[p]), round(rodbuy_fishrev[p])) for p in PER})
