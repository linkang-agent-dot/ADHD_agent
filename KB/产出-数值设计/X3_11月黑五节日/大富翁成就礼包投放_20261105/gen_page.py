# -*- coding: utf-8 -*-
"""大富翁成就礼包投放对比页（单文件）。输入：ach_config.json（ach_config.py 产出）、q_tier_rlevel.json / q_full.json / q_part.json（数仓）。"""
import json, os, html, collections
D = os.path.dirname(os.path.abspath(__file__))
def ld(f):
    t = open(os.path.join(D, f), encoding='utf-8', errors='replace').read(); return json.loads(t[t.find('{'):])['data'] if f.startswith('q_') else json.loads(t)
cfg = ld('ach_config.json'); tier = ld('q_tier_rlevel.json'); full = ld('q_full.json'); part = ld('q_part.json')
PER = [('W1', 2801030), ('W2', 2801041), ('W3', 2801052), ('W4', 2801063), ('P1', 2801101), ('P2', 2801107), ('P3', 2801113), ('P4', 2801119)]
NAME = {'W1': '周年 W1 凌霜', 'W2': '周年 W2 赛米拉', 'W3': '周年 W3 柳柳', 'W4': '周年 W4 海盗', 'P1': '万圣 P1 夜玫瑰', 'P2': '万圣 P2 哈妮', 'P3': '万圣 P3 露娜', 'P4': '万圣 P4 阿迪娜（进行中）'}
pk2 = {str(a + k): (p, k + 1) for p, a in PER for k in range(6)}
T = collections.defaultdict(collections.Counter)
for r in tier:
    p, k = pk2[r['pk']]; T[(p, k)][r['lv']] += r['u']; T[(p, k)]['all'] += r['u']
F = collections.defaultdict(collections.Counter)
for r in full:
    F[r['per']][r['lv']] += r['full6']; F[r['per']]['buy_' + r['lv']] += r['buyers']
# 参与者：按排序第一组是「万圣」，第二组是「周年」（列名 fest 在终端编码里乱码，按 SQL 顺序取）
fests = []
for r in part:
    if r['fest'] not in fests: fests.append(r['fest'])
PART = {'万圣': collections.Counter(), '周年': collections.Counter()}
for r in part:
    PART['万圣' if r['fest'] == fests[0] else '周年'][r['lv']] += r['n']
price = {1: 1.99, 2: 4.99, 3: 9.99, 4: 19.99, 5: 49.99, 6: 99.99}
LV = [('chaoR', '超R'), ('daR', '大R'), ('zhongR', '中R'), ('xiaoR', '小R')]

# 1) 配置表：取一组代表（黑五 P1）+ 标出与万圣/周年的差异
def cfgrows(fest, per):
    return [c for c in cfg if c['fest'] == fest and c['period'].startswith(per)]
bf = cfgrows('黑五', 'P1'); hw = cfgrows('万圣', 'P1'); w1 = cfgrows('周年', 'W1'); w2 = cfgrows('周年', 'W2')
def items(c): return ' + '.join(f'{n}×{q:g}' for _, n, q, _ in c['items'])
same_all = all(items(a) == items(b) for f in ('黑五', '万圣') for p in ('P1', 'P2', 'P3', 'P4')
               for a, b in zip(cfgrows(f, p), bf) if True) if False else None
def norm(s):  # 纪念卡名去掉，用于判断「除卡外一致」
    import re; return re.sub(r'[^+]*（纪念卡）×\d+', '纪念卡', s)
diff_note = []
for f, ps in (('黑五', ('P1', 'P2', 'P3', 'P4')), ('万圣', ('P1', 'P2', 'P3', 'P4')), ('周年', ('W1', 'W2', 'W3', 'W4'))):
    for p in ps:
        rows = cfgrows(f, p)
        same = all(norm(items(a)) == norm(items(b)) and a['usd'] == b['usd'] and a['laps'] == b['laps'] for a, b in zip(rows, bf))
        diff_note.append((f, p, same))
cfg_tr = ''.join(
    f'<tr><td>档{b["tier"]}</td><td>{b["laps"]} 圈</td><td>${b["usd"]}</td><td class="l">{html.escape(items(b))}</td><td>{int(b["value"]):,}</td><td><b>{b["roi"]}</b></td>'
    f'<td>{h["roi"]}</td><td>{w2[i]["roi"]}</td><td class="l">{html.escape(items(w1[i]))}</td><td>{w1[i]["roi"]}</td></tr>'
    for i, (b, h) in enumerate(zip(bf, hw)))
same_list = '、'.join(f'{f}{p}' for f, p, s in diff_note if s and not (f == '黑五' and p == 'P1'))
diff_list = '、'.join(f'{f}{p}' for f, p, s in diff_note if not s)

# 2) 购买表
def cell(p, k):
    t = T[(p, k)]; return f'<td><b>{t["all"]}</b><br><small>超{t["chaoR"]} 大{t["daR"]} 中{t["zhongR"]} 小{t["xiaoR"]}</small></td>'
buy_tr = ''
rev_total = {}
for p, _ in PER:
    rev = sum(T[(p, k)]['all'] * price[k] for k in range(1, 7)); rev_total[p] = rev
    f = F[p]; buyers = sum(f['buy_' + l] for l in ('chaoR', 'daR', 'zhongR', 'xiaoR', 'none')); f6 = sum(f[l] for l in ('chaoR', 'daR', 'zhongR', 'xiaoR', 'none'))
    buy_tr += f'<tr><td class="l">{NAME[p]}</td>' + ''.join(cell(p, k) for k in range(1, 7)) + f'<td>{buyers}</td><td>{f6}（{f6 / buyers * 100:.1f}%）</td><td>${rev:,.0f}</td></tr>'
# 3) 渗透：各节日四期平均，每档买的人 ÷ 参与者（按 R）
def pen(fest, ps):
    rows = ''
    for lv, nm in LV:
        den = PART[fest][lv]
        if not den: continue
        vals = [sum(T[(p, k)][lv] for p in ps) / len(ps) / den * 100 for k in range(1, 7)]
        rows += f'<tr><td class="l">{fest} · {nm}（参与 {den:,} 人）</td>' + ''.join(f'<td>{v:.1f}%</td>' for v in vals) + '</tr>'
    return rows
pen_tr = pen('周年', ['W1', 'W2', 'W3', 'W4']) + pen('万圣', ['P1', 'P2', 'P3'])

# ===== 圈数（估算）：q_laps.sql 的结果 =====
laps = ld('q_laps.json')
CFG2P = {'102806': 'W1', '102805': 'W2', '102807': 'W3', '102809': 'W4', '102811': 'P1', '102812': 'P2', '102813': 'P3', '102814': 'P4'}
TH = [3, 5, 10, 20, 30, 50]
LA = collections.defaultdict(collections.Counter)   # (per, lv) -> players / c3.. / h..
for r in laps:
    p = CFG2P[r['cfg']]
    for lvk in (r['lv'], 'all'):
        LA[(p, lvk)]['players'] += r['players']
        for t in TH: LA[(p, lvk)][t] += r[f'c{t}']
        for t in (20, 30, 50): LA[(p, lvk)][f'h{t}'] += r[f'h{t}']
LVA = LV + [('none', '未付费/未分级'), ('all', '合计')]
def pct(a, b): return f'{a / b * 100:.1f}%' if b else '—'
# A. 各档购买率：两种分母（全 R 合计，按期）
rateA = ''
for p, _ in PER:
    tot = LA[(p, 'all')]; cells = ''
    for k in range(1, 7):
        b = T[(p, k)]['all']; un = tot[TH[k - 1]]; pl = tot['players']
        cells += f'<td><b>{pct(b, un)}</b><br><small>{b}/{un:,}</small><br><small>参与 {pct(b, pl)}</small></td>'
    rateA += f'<tr><td class="l">{NAME[p]}<br><small>参与 {tot["players"]:,} 人</small></td>{cells}</tr>'
# B. 各档购买率按 R 级（周年 4 期合计、万圣已结束 3 期合计）
def rate_r(fest, ps):
    rows = ''
    for lv, nm in LVA:
        cells = ''
        for k in range(1, 7):
            b = sum(T[(p, k)][lv] if lv != 'all' else T[(p, k)]['all'] for p in ps)
            un = sum(LA[(p, lv)][TH[k - 1]] for p in ps); pl = sum(LA[(p, lv)]['players'] for p in ps)
            cells += f'<td><b>{pct(b, un)}</b><br><small>{b}/{un:,}</small><br><small>参与 {pct(b, pl)}</small></td>'
        rows += f'<tr><td class="l">{fest} · {nm}</td>{cells}</tr>'
    return rows
rateB = rate_r('周年 W1~W4', ['W1', 'W2', 'W3', 'W4']) + rate_r('万圣 P1~P3', ['P1', 'P2', 'P3'])
# C. 圈数分布（累计到达人数，按期 × R）
lapC = ''
for p, _ in PER:
    for lv, nm in LVA:
        a = LA[(p, lv)]
        if not a['players']: continue
        lapC += (f'<tr><td class="l">{NAME[p] if lv == "chaoR" else ""}</td><td class="l">{nm}</td><td>{a["players"]:,}</td>'
                 + ''.join(f'<td>{a[t]:,}<br><small>{pct(a[t], a["players"])}</small></td>' for t in TH) + '</tr>')
# D. 第 5~6 档：没解锁 / 解锁未买 / 买了（按 R，周年 4 期、万圣 3 期分别合计）
def split56(fest, ps):
    rows = ''
    for lv, nm in LVA:
        cells = ''
        for k, t in ((5, 30), (6, 50)):
            pl = sum(LA[(p, lv)]['players'] for p in ps); un = sum(LA[(p, lv)][t] for p in ps)
            b = sum((T[(p, k)][lv] if lv != 'all' else T[(p, k)]['all']) for p in ps)
            cells += f'<td>{pct(pl - un, pl)}</td><td>{pct(un - b, pl)}</td><td>{pct(b, pl)}</td>'
        rows += f'<tr><td class="l">{fest} · {nm}</td>{cells}</tr>'
    return rows
split = split56('周年 W1~W4', ['W1', 'W2', 'W3', 'W4']) + split56('万圣 P1~P3', ['P1', 'P2', 'P3'])
# E. 降门槛估算：新解锁的人 × 现有「解锁后购买率」（乐观上限：新解锁的人投入更低，实际转化会更低）
def gain(ps, k, t_old, t_new, usd):
    extra_un = sum(LA[(p, 'all')][t_new] - LA[(p, 'all')][t_old] for p in ps) / len(ps)
    conv = sum(T[(p, k)]['all'] for p in ps) / max(1, sum(LA[(p, 'all')][t_old] for p in ps))
    return extra_un, conv, extra_un * conv, extra_un * conv * usd
G = []
for fest, ps in (('周年', ['W1', 'W2', 'W3', 'W4']), ('万圣', ['P1', 'P2', 'P3'])):
    for k, to, tn, usd in ((5, 30, 20, 49.99), (6, 50, 30, 99.99)):
        e, c, b, rv = gain(ps, k, to, tn, usd); G.append((fest, k, to, tn, e, c, b, rv))
gainE = ''.join(f'<tr><td class="l">{f}（每期平均）</td><td>档{k}：{to} → {tn} 圈</td><td>{e:,.0f}</td><td>{c * 100:.1f}%</td><td>{b:.1f}</td><td>${rv:,.0f}</td></tr>' for f, k, to, tn, e, c, b, rv in G)
conv5 = {f: c for f, k, to, tn, e, c, b, rv in G if k == 5}; conv6 = {f: c for f, k, to, tn, e, c, b, rv in G if k == 6}
gmax = max(rv for *_, rv in G)

CSS = '''
:root{--bg:#faf8f4;--fg:#222;--mut:#666;--card:#fff;--line:#e4ddd2;--acc:#a8741a;--bad:#b3261e;--ok:#2e7d32}
@media (prefers-color-scheme:dark){:root{--bg:#1b1a18;--fg:#eee;--mut:#aaa;--card:#26241f;--line:#3a362e;--acc:#e0b05a;--bad:#ef8a80;--ok:#8fd19e}}
body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.65 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif}
main{max-width:1240px;margin:0 auto;padding:24px 16px 60px}h1{font-size:22px;margin:0 0 6px}h2{font-size:17px;margin:28px 0 10px}
.sum{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--acc);padding:12px 16px;margin:14px 0 20px}.sum li{margin:4px 0}
.note{color:var(--mut);font-size:12.5px}.tw{overflow-x:auto}
table{border-collapse:collapse;width:100%;background:var(--card);font-size:13px;min-width:820px}
td,th{border:1px solid var(--line);padding:6px 8px;text-align:right;vertical-align:top}th{background:rgba(168,116,26,.08)}td.l,th.l{text-align:left}small{color:var(--mut)}
'''
page = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>大富翁成就礼包投放</title><style>{CSS}</style></head><body><main>
<h1>大富翁成就礼包投放：黑五 vs 万圣 vs 周年</h1>
<div class="note">2026-11-05 · 用户问「大富翁目前成就礼包投放量怎么样」· 只读，不改配置 · 配置 origin/dev_festival@673cd00b3de；数仓截至 11-05</div>
<div class="sum"><b>结论：投放量不偏高，黑五与万圣、周年 W2~W4 完全相同；高档卖不动是人少，不是给多了。暂不建议调整数量。</b><ul>
<li><b>配置</b>：黑五四期的成就礼包和万圣四期、周年 W2~W4 逐档一样：6 档，解锁圈数 3/5/10/20/30/50，价格 $1.99~$99.99，ROI 5.0 / 4.8 / 5.2 / 4.25 / 4.26 / 4.25。只有纪念卡名字不同。周年 W1 偏低（ROI 3.5~3.75，前 3 档没有异国美酒，罗盘也少）。用当时的配置快照核过（周年用 9-20，万圣用 10-20），和现在一致。</li>
<li><b>价值水平</b>：第 4~6 档 ROI 4.25，和罗盘直购锚点、限时抢购（4.25）是同一档次；前 3 档 4.8~5.2，是低价甜档引流。不存在「给多了」。</li>
<li><b>购买</b>：每期第 1~2 档 80~240 人，以中R、小R为主；第 3~4 档 26~117 人；第 5 档（$49.99）13~39 人、第 6 档（$99.99）8~23 人，基本只有超R、大R买。6 档全买的每期只有 1~9 人（占买家 1~3%）。</li>
<li><b>收入</b>：周年每期约 ${min(rev_total[p] for p in ('W1','W2','W3','W4')):,.0f}~{max(rev_total[p] for p in ('W1','W2','W3','W4')):,.0f}，万圣 P1~P3 每期约 ${min(rev_total[p] for p in ('P1','P2','P3')):,.0f}~{max(rev_total[p] for p in ('P1','P2','P3')):,.0f}（按标价 × 人数，未扣渠道）。万圣第 1~4 档买家比周年少约 30%，和大富翁参与人数下降（约 -24%）同步；第 5~6 档两边基本持平，说明高档买家（超R、大R）是固定的一小群人（周年参与 {sum(PART['周年'].values()):,} 人，万圣 {sum(PART['万圣'].values()):,} 人）。</li>
<li><b>第 5~6 档卖不动不是门槛太高，是到了也不买</b>：已结束各期合计，跑到 30 圈的人里只有约 {conv5['周年']*100:.1f}%（周年）/ {conv5['万圣']*100:.1f}%（万圣）买了第 5 档；跑到 50 圈的人里只有 {conv6['周年']*100:.1f}% / {conv6['万圣']*100:.1f}% 买了第 6 档。已结束各期里超R 有五到九成、大R 有四到六成跑到了 50 圈，但每期第 6 档只有 2~9 个超R、0~10 个大R 买（见第四、五节）。</li>
<li><b>建议</b>：黑五维持原配置，<b>不降门槛</b>。按「新增解锁人数 × 现有解锁后购买率」的乐观算法，把第 5 档从 30 圈降到 20 圈、第 6 档从 50 圈降到 30 圈，每期最多只多 ${gmax:,.0f} 左右的收入（第七节），而且新解锁的人投入更低，实际只会更少。想提高高档销量，要动的是价格和内容吸引力（$49.99 / $99.99 只给罗盘、钻石和纪念卡），不是门槛或数量；本期来不及做就不动。纪念卡这条线照之前的结论处理，成就礼包本身只贡献每张卡 6 张。</li>
</ul></div>

<h2>一、每档内容和 ROI（以黑五 P1 为代表）</h2>
<div class="tw"><table>
<tr><th>档</th><th>解锁</th><th>价格</th><th class="l">内容（黑五 P1）</th><th>估值（钻）</th><th>ROI 黑五</th><th>ROI 万圣</th><th>ROI 周年 W2~W4</th><th class="l">周年 W1 内容</th><th>ROI 周年 W1</th></tr>
{cfg_tr}</table></div>
<div class="note"><p>除纪念卡名字外与黑五 P1 完全相同的：{same_list}。有差异的：{diff_list or '无'}（周年 W1 的内容见上表右侧）。</p>
<p>估值口径：KB 工具 <code>x3_pack_rate_compare.py</code> 内置锚，1 USD = 500 钻；罗盘 500、异国美酒 1000、VIP 点数（每 100 点）200、钻石 1。纪念卡没有锚，计 0，所以第 4~6 档的 ROI 是下限。</p>
<p>所有档都是 IsOn=1、BuyCount=1，每人每档限买 1 次。脚本：同目录 <code>ach_config.py</code>。</p></div>

<h2>二、往期每档购买人数（按 R 级）</h2>
<div class="tw"><table>
<tr><th class="l">期</th><th>档1 $1.99<br>3 圈</th><th>档2 $4.99<br>5 圈</th><th>档3 $9.99<br>10 圈</th><th>档4 $19.99<br>20 圈</th><th>档5 $49.99<br>30 圈</th><th>档6 $99.99<br>50 圈</th><th>买过任一档</th><th>6 档全买</th><th>收入（标价）</th></tr>
{buy_tr}</table></div>
<div class="note">口径：v1090.ods_user_asset，reason_id=buy_gift，reason_sub_id = 礼包 ID，按 user_id 去重。R 级取活动开始前一天的快照（周年 09-06，万圣 10-15）；快照里没有的计「未分级」，没单列在格子里。万圣 P4 活动还在进行，数字会继续涨。</div>

<h2>三、各档购买率：两种分母（按期，全 R 合计）</h2>
<div class="tw"><table>
<tr><th class="l">期</th><th>档1（3 圈）</th><th>档2（5 圈）</th><th>档3（10 圈）</th><th>档4（20 圈）</th><th>档5（30 圈）</th><th>档6（50 圈）</th></tr>
{rateA}</table></div>
<div class="note">每格三行：<b>① 解锁后购买率</b> = 买的人 ÷ 跑到该档圈数的人（真正能买的人）；第二行是「买的人 / 解锁的人」；第三行是 ② 参与者购买率 = 买的人 ÷ 本期消耗过罗盘的人。万圣 P4 进行中。</div>

<h2>四、各档购买率按 R 级（周年 4 期合计、万圣已结束 3 期合计）</h2>
<div class="tw"><table>
<tr><th class="l">节日 · R 级</th><th>档1</th><th>档2</th><th>档3</th><th>档4</th><th>档5</th><th>档6</th></tr>
{rateB}</table></div>

<h2>五、第 5~6 档：「根本没解锁」「解锁了不买」「买了」各占参与者的多少</h2>
<div class="tw"><table>
<tr><th class="l" rowspan="2">节日 · R 级</th><th colspan="3">档5 $49.99（30 圈）</th><th colspan="3">档6 $99.99（50 圈）</th></tr>
<tr><th>没解锁</th><th>解锁不买</th><th>买了</th><th>没解锁</th><th>解锁不买</th><th>买了</th></tr>
{split}</table></div>
<div class="note">三格加起来 = 100%（本期消耗过罗盘的人）。</div>

<h2>六、圈数分布：各期累计到达 3 / 5 / 10 / 20 / 30 / 50 圈的人数（估算）</h2>
<div class="tw"><table>
<tr><th class="l">期</th><th class="l">R 级</th><th>参与</th><th>≥3 圈</th><th>≥5 圈</th><th>≥10 圈</th><th>≥20 圈</th><th>≥30 圈</th><th>≥50 圈</th></tr>
{lapC}</table></div>

<h2>七、降门槛能多多少（估算，乐观上限）</h2>
<div class="tw"><table>
<tr><th class="l">节日</th><th>改法</th><th>每期新增解锁人数</th><th>现有解锁后购买率</th><th>每期新增买家</th><th>每期新增收入（标价）</th></tr>
{gainE}</table></div>
<div class="note">新增买家 = 新增解锁人数 × 现在「解锁后购买率」。这是上限：新解锁的这批人投入更低，实际转化只会更低；而且挪门槛不会让已经解锁的人多买。</div>

<h2>八、口径</h2>
<ul class="note">
<li><b>圈数是估算</b>：数仓里没有圈数日志（ods_user_activity 只有 activity_start，ods_user_event 里也没有对应事件），按罗盘消耗折算。依据 <code>ActivityMeta.Voyage.cs</code>：每消耗 1 个航海罗盘 1057 随机走 1~6 步（ACTIVITY_VOYAGE_MAX_STEP = 6，均值 3.5）；海神罗盘 1058 自选 1~6 步；过起点圈数加 1，并检查成就礼包解锁。棋盘每期 24 格（ActvVoyageIsland 每组 24 行）。估算圈数 = ⌊(3.5 × 1057 数 + 3.5 × 1058 数) ÷ 24⌋；1058 按最多选 6 步算的上界和中值几乎一样（例如万圣 P1 跑到 50 圈的人数：中值 297、上界 297，完全相同），所以结论不受这个假设影响。格子事件导致的后退或跳格没有计入。</li>
<li>每人每期的窗口取他自己那期活动的起止时间（ods_user_activity 的 activity_start，北京时间；每期有主批次和后开新服两批）。罗盘消耗 = ods_user_asset 中 reason_id = activity_voyage、change_type = '2'。参与者 = 本期窗口内消耗过罗盘的人。</li>
<li>买家 = buy_gift 按礼包 ID 去重。R 级取节日开始前一天的快照（周年 09-06，万圣 10-15），快照里没有的计「未付费/未分级」。</li>
<li>SQL：同目录 <code>q_laps.sql</code>（圈数）；购买数据见 <code>q_tier_rlevel.json</code>、<code>q_full.json</code>。</li>
<li>万圣 P4 进行中，数字会继续变；结论只用已结束的期次。</li>
</ul>
</main></body></html>'''
open(os.path.join(D, '大富翁成就礼包投放_20261105.html'), 'w', encoding='utf-8').write(page)
print('ok', {p: round(v) for p, v in rev_total.items()}, diff_note)
