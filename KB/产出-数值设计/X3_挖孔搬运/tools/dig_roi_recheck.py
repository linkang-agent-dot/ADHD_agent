# -*- coding: utf-8 -*-
"""挖孔(海底探秘) ROI 全账重算 —— 单一口径 1 USD = 1000 钻。

输出四节：①铲子获取成本各渠道 ②逐关奖励价值vs消耗+分段/累计ROI ③打通100关实际付费账 ④$99.99顶档横比
结果写到同目录 roi_recheck.txt，并打印。

【数据准备】把 origin/dev_festival 的 tsv 落到本目录 snap/（已随本工具归档一份 @e7bab065）：
    cd /c/x3/gdconfig
    for f in ActvDigKeys__ActvDigKeysLevel ActvDigKeys__ActvDigKeysTreasure Reward__Reward \
             Item__Item Pack__Pack Pack__PackPrice Pack__ChainPack Pack__AchievePack \
             ActvOnline__ActvOnline ActvTask__ActvTask ; do
      git show origin/dev_festival:tsv/$f.tsv > <本目录>/snap/$f.tsv ; done
  ☠ 一定要从 origin 拉，本机工作区常年滞后（曾缺 A 方案的钻石/VIP 和 208517-208525 整批礼包）。

【☠ 本脚本存在的原因 = 一个曾经真实发布出去的错误】
  旧的 dig_level_roi.py 把铲子写成 GEM['8501001']=100 —— 那是「1 USD = 500 钻」官方充值口径下的
  $0.20 铲价；而奖励侧折美元用的是本表的 1 USD = 1000 钻。分母比分子小一半 ⇒ 逐关/分段 ROI 一律 ×2 虚高
  （已发布进 18_ROI横比与AB方案：L86-100 报 2.27x，真值 1.14x）。
  合计 ROI 用的是 tg/(tc*GPU)，是 USD/USD，所以**合计对、逐关错**，肉眼审不出来。
  ⇒ 本脚本只留一个换算常量 GPU；铲子这种「只有美元锚、没有钻石标价」的道具一律写成 SHOVEL_USD*GPU，
    禁止填算好的裸数字。详见 memory reference_x3_roi_valuation.md 一·五。
"""
import csv, io, collections, json, sys, os

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'snap')

GPU = 1000.0                    # ★唯一换算常量：本表口径 1 USD = 1000 钻
SHOVEL_USD = 0.20               # 铲子基准锚：直售 $9.99/$19.99/$49.99 三档精确一致 5.00 铲/$
SHOVEL_GEM = SHOVEL_USD * GPU   # ⇒ 200 钻/铲（★旧脚本这里填 100 就是那个 bug）

# 纯钻值道具（钻石标价，与口径无关）
GEM = {'52003': 5000,      # 万能传奇信物
       '19003': 1000,      # 传奇技能书
       '55101': 600, '55100': 300,
       '11004': 800,       # 1小时加速
       '1142': 0.03, '1008': 0.03,   # 驯养经验 / 冒险阅历
       '1002': 1,          # 打捞币
       '8501003': 6400,    # 深海自选箱（Reward 85360 五选一取最优=1小时加速×8）
       '8501002': 0.2}     # 核心电量（补给站 500 电量→1 铲 ⇒ 200/500）
GEM['8501001'] = SHOVEL_GEM     # 打捞铲：从美元锚推，绝不写死
# 无钻石锚、不计价（ROI 因此偏保守）
NOANCHOR = {'4800020': '缚饰自选匣-紫', '54001': '海妖皮肤(永久)',
            '54002': '海妖皮肤(7天)', '2022': 'VIP点数'}


def load(p):
    return list(csv.reader(io.open(os.path.join(D, p), encoding='utf-8'), delimiter='\t'))


def hdr(rows, key):
    """X3 tsv 表头不在第一行（有中文名/类型/注释多行），按关键列名定位。"""
    for i, r in enumerate(rows[:12]):
        if key in r:
            return {n: j for j, n in enumerate(r) if n}, i + 1
    raise KeyError(key)


rw = load('Reward__Reward.tsv')
hr, sr = hdr(rw, 'RewardID')
BY = collections.defaultdict(list)
for r in rw[sr:]:
    if len(r) > hr['RewardID'] and r[hr['RewardID']].strip().isdigit():
        BY[r[hr['RewardID']].strip()].append((r[hr['ItemID']].strip(), float(r[hr['MinNum']] or 0)))

it = load('Item__Item.tsv')
hi, si = hdr(it, 'ID')
NAME = {r[0].strip(): r[hi['Name']] for r in it[si:] if r and r[0].strip()}

# ── 关卡：期望铲 = K(N+1)/(K+1) × 单格消耗 ────────────────────────────────
# K=宝物占格数, N=可挖格数。主线关 TreasurePool 权重全 0 ⇒ 宝物全部放置，占格相加；
# 奖励关(-1~-15) 权重>0 ⇒ 按权重随机 1 件，占格取期望。（早期按"全放"算会把奖励关高估 2~3 倍）
tr = load('ActvDigKeys__ActvDigKeysTreasure.tsv')
ht, st = hdr(tr, 'Shape')
SIZE = {r[0].strip(): len(r[ht['Shape']].split(';')) for r in tr[st:] if r and r[0].strip()}

lv = load('ActvDigKeys__ActvDigKeysLevel.tsv')
hl, sl = hdr(lv, 'Level')
LV = []
for r in lv[sl:]:
    if not r or not r[0].strip():
        continue
    g = lambda k: r[hl[k]] if k in hl and len(r) > hl[k] else ''
    rr, cc = int(g('BoardRows') or 0), int(g('BoardCols') or 0)
    blk = g('BlockedCells').strip()
    dig = rr * cc - (len(json.loads(blk)) if blk else 0)
    pool = json.loads(g('TreasurePool')) if g('TreasurePool').strip() else []
    if any(len(e) > 4 and int(e[4] or 0) > 0 for e in pool):
        ws = [int(e[4]) for e in pool]
        tw = sum(ws) or 1
        K = sum(SIZE.get(str(e[0]), 0) * w for e, w in zip(pool, ws)) / tw
    else:
        ids = []
        for e in pool:
            ids += [str(e[0])] * int(e[1] or 1)
        K = sum(SIZE.get(t, 0) for t in ids)
    cost = int(g('CostNum') or 0)
    LV.append(dict(lv=int(g('Level')), cost=cost, dig=dig,
                   exp=round((K * (dig + 1) / (K + 1) if K else 0) * cost), rid=g('RewardID')))
main = sorted([x for x in LV if 0 < x['lv'] < 9000], key=lambda x: x['lv'])


def rgem(rid):
    """返回 (钻值, 明细文本, 无锚道具名列表)。铲子出现在奖励里时不计价（消耗品，价值已由关卡奖励体现）。"""
    gem, parts, un = 0.0, [], []
    for i, n in BY.get(str(rid).strip(), []):
        nm = NAME.get(i, '') or i
        if i == '8501001':
            parts.append('%s×%g(消耗品不计价)' % (nm, n))
        elif i in GEM:
            gem += GEM[i] * n
            parts.append('%s×%g' % (nm, n))
        else:
            un.append(nm)
            parts.append('%s×%g(无锚)' % (nm, n))
    return gem, ' + '.join(parts), un


# ── 铲子渠道 ──────────────────────────────────────────────────────────────
pk = load('Pack__Pack.tsv')
hp, sp = hdr(pk, 'ID')
pp = load('Pack__PackPrice.tsv')
hpp, spp = hdr(pp, 'Dollar')
PRICE = {r[0].strip(): float(r[hpp['Dollar']]) / 100.0 for r in pp[spp:] if r and r[0].strip()}
PACK = {}
for r in pk[sp:]:
    if not r or not r[0].strip().isdigit():
        continue
    items = BY.get(r[hp['Content']].strip(), [])       # Pack.Content 直接指 RewardID（没有 Pack__Content 表）
    shv = sum(v for i, v in items if i == '8501001')
    if not shv:
        continue
    PACK[r[0].strip()] = dict(usd=PRICE.get(r[hp['Price']].strip()) or 0.0, sh=shv,
                              gem=sum(GEM.get(i, 0) * v for i, v in items if i != '8501001'),
                              bc=r[hp['BuyCount']].strip())

CHAIN = ['208551', '208501', '208552', '208502', '208553', '208503', '208554', '208504',
         '208555', '208505', '208556', '208506', '208557', '208507', '208558']
ACH = [(1, '208516'), (5, '208511'), (10, '208512'), (15, '208513'), (20, '208514'),
       (25, '208515'), (30, '208517'), (35, '208518'), (40, '208519'), (45, '208520'),
       (50, '208521'), (60, '208522'), (70, '208523'), (80, '208524'), (85, '208525')]
RECH = [(50, 10), (150, 15), (500, 50), (1000, 75), (2000, 150),
        (5000, 450), (10000, 750), (15000, 750), (20000, 750)]   # (ActvTask.Count, 铲) Count=USD×10
TASKS = [(25, 50), (35, 80), (40, 150)]   # 活动任务 850221/222/223：通关 25/35/40 关
FREE = 600    # 首关 20 + 奖励关(-1~-15) 580

O = []
def W(s=''):
    O.append(s)

W('口径：1 USD = 1000 钻（周年数值总表口径，非官方充值 500）；铲 $0.20 = 200 钻')
W('铲子是消耗品，其价值只通过关卡奖励体现，不重复计价')
W('数据源：gdconfig origin/dev_festival @e7bab065')
W()
W('════ 一、铲子获取成本 ════')
W('%-11s %-9s %-8s %-7s %-11s %-9s %s' % ('渠道', 'Pack', '$', '铲', '附带钻', '铲/$', '扣钻后纯铲$/个'))


def line(tag, pid):
    p = PACK[pid]
    net = p['usd'] - p['gem'] / GPU
    W('%-11s %-9s %-8s %-7g %-11s %-9s %s' % (
        tag, pid, '%.2f' % p['usd'] if p['usd'] else 'FREE', p['sh'],
        '{:,}'.format(int(p['gem'])),
        '%.2f' % (p['sh'] / p['usd']) if p['usd'] else '—',
        '%.4f' % (net / p['sh']) if p['usd'] else '0'))


W('-- 直售连锁链 859（15档 免费/付费交替，每日刷新）--')
for pid in CHAIN:
    line('连锁免费' if not PACK[pid]['usd'] else '连锁', pid)
cu = sum(PACK[p]['usd'] for p in CHAIN)
cs = sum(PACK[p]['sh'] for p in CHAIN)
cg = sum(PACK[p]['gem'] for p in CHAIN)
W('  ⇒ 单轮全买 $%.2f → %d 铲 + %s 钻 | %.2f 铲/$ | 扣钻后 $%.4f/铲'
  % (cu, cs, '{:,}'.format(int(cg)), cs / cu, (cu - cg / GPU) / cs))
W('-- 成就礼包 121（15档 通关门槛解锁，各限购1）--')
for g, pid in ACH:
    line('通关≥%d' % g, pid)
au = sum(PACK[p]['usd'] for _, p in ACH)
asx = sum(PACK[p]['sh'] for _, p in ACH)
ag = sum(PACK[p]['gem'] for _, p in ACH)
W('  ⇒ 全15档 $%.2f → %d 铲 + %s 钻 | %.2f 铲/$ | 扣钻后 $%.4f/铲'
  % (au, asx, '{:,}'.format(int(ag)), asx / au, (au - ag / GPU) / asx))
W('-- 专属累充 101040（9档，买礼包自然累积，返铲=纯送）--')
for th, n in RECH:
    W('  $%-7.0f累充 → %-5d 铲（返利 %.1f%%，按 $0.20/铲）' % (th / 10, n, n * SHOVEL_USD / (th / 10) * 100))
W('  ⇒ 九档全吃 $2,000 → 3,000 铲 = $600 ⇒ 综合返利 30%')
W('-- 免费/白送 --')
W('  首关 20 · 奖励关(-1~-15) 580 · 补给站上限 400 · 每日豪礼 5/天')
W('  活动任务 850221/222/223（通关25/35/40关）50+80+150 = 280 · 排行榜 50/30/20/10/5')
W()
W('════ 二、逐关：奖励价值 vs 铲子消耗 ════')
W('%-5s %-6s %-8s %-10s %-12s %-10s %-8s %s'
  % ('关', '单格', '期望铲', '消耗$', '奖励钻值', '奖励$', 'ROI', '奖励内容'))
rows = []
for x in main:
    c = x['exp'] * SHOVEL_USD
    gem, txt, un = rgem(x['rid'])
    rows.append(dict(lv=x['lv'], exp=x['exp'], cost=c, gem=gem,
                     roi=(gem / GPU / c) if c else None, un=un))
    W('%-5s %-6s %-8s $%-9.2f %-12s $%-9.2f %-8s %s'
      % (x['lv'], x['cost'], x['exp'], c, '{:,}'.format(int(gem)), gem / GPU,
         ('%.2fx' % (gem / GPU / c)) if c else '—', txt[:52]))
tc = sum(r['cost'] for r in rows)
tg = sum(r['gem'] for r in rows)
te = sum(r['exp'] for r in rows)
W()
W('全程 100 关：%s 铲 = $%.2f | 奖励 %s 钻 = $%.2f | ROI %.2fx'
  % ('{:,}'.format(int(te)), tc, '{:,}'.format(int(tg)), tg / GPU, tg / GPU / tc))
W('含无锚道具的关（未计价，ROI 偏保守）：%s' % [r['lv'] for r in rows if r['un']])
W()
W('分段 ROI：')
for lo, hi_ in [(1, 10), (11, 20), (21, 30), (31, 50), (51, 70), (71, 85), (86, 100)]:
    s = [r for r in rows if lo <= r['lv'] <= hi_ and r['cost'] > 0]
    sc = sum(y['cost'] for y in s)
    sg = sum(y['gem'] for y in s)
    W('  L%-3d-%-3d 消耗 $%-9.2f 奖励 $%-10.2f ROI %.2fx' % (lo, hi_, sc, sg / GPU, sg / GPU / sc))
W('累计里程碑：')
cc = cg2 = 0.0
for r in rows:
    cc += r['cost']
    cg2 += r['gem']
    if r['lv'] in (5, 10, 20, 30, 50, 70, 85, 100):
        W('  到第%-4d关 累计消耗 $%-10.2f 累计奖励 $%-10.2f 累计 ROI %.2fx'
          % (r['lv'], cc, cg2 / GPU, cg2 / GPU / cc))
W()
W('════ 三、打通 100 关的实际付费账（模拟最优路径）════')
LVN = {x['lv']: x['exp'] for x in main}
LVG = {x['lv']: rgem(x['rid'])[0] for x in main}
S = {'sp': 0.0, 'gm': 0.0, 'sh': FREE, 'lv': 1, 'day': 0, 'lg': 0.0}
ach, rech, tsk, ci = set(), set(), set(), 0


def settle():
    for t, n in RECH:
        if S['sp'] * 10 >= t and t not in rech:
            rech.add(t)
            S['sh'] += n


while S['lv'] <= 100 and S['day'] < 400:
    while S['lv'] <= 100 and S['sh'] >= LVN.get(S['lv'], 0):
        S['sh'] -= LVN[S['lv']]
        S['lg'] += LVG.get(S['lv'], 0)
        S['lv'] += 1
        for g, n in TASKS:
            if g <= S['lv'] - 1 and g not in tsk:
                tsk.add(g)
                S['sh'] += n
        for g, pid in ACH:
            if g <= S['lv'] - 1 and g not in ach:
                ach.add(g)
                p = PACK[pid]
                S['sp'] += p['usd']; S['gm'] += p['gem']; S['sh'] += p['sh']
                settle()
    if S['lv'] > 100:
        break
    if ci >= len(CHAIN):        # 链买空 ⇒ 等次日刷新
        S['day'] += 1; ci = 0
        continue
    p = PACK[CHAIN[ci]]; ci += 1
    S['sp'] += p['usd']; S['gm'] += p['gem']; S['sh'] += p['sh']
    if p['usd'] >= 4.99:
        S['sh'] += 5            # 每日豪礼
    if p['usd'] > 0:
        settle()
sp, lg, gm = S['sp'], S['lg'], S['gm']
W('付出：$%.2f（连锁链 %d 天 + 成就 %d/15 + 累充 %d/9，返铲 %d）'
  % (sp, S['day'] + 1, len(ach), len(rech), sum(n for t, n in RECH if t in rech)))
W('拿到：① 关卡奖励 %s 钻 = $%.2f  ② 礼包附带钻石 %s 钻 = $%.2f（占产出 %.0f%%）'
  % ('{:,}'.format(int(lg)), lg / GPU, '{:,}'.format(int(gm)), gm / GPU, gm / (lg + gm) * 100))
W('      合计 %s 钻 = $%.2f' % ('{:,}'.format(int(lg + gm)), (lg + gm) / GPU))
W('ROI：全程完整 %.2fx | 只算关卡奖励 %.2fx | 实际铲价 $%.4f/个（vs 锚 $0.20 便宜 %.0f%%）'
  % ((lg + gm) / GPU / sp, lg / GPU / sp, sp / te, (1 - sp / te / SHOVEL_USD) * 100))
W()
W('════ 四、$99.99 顶档（208507 铲600+钻50,000+VIP500）横比 ════')
for budget, tag in ((600, '只算包内 600 铲（与福箱/弹弹乐同口径）'), (1200, '600 铲 + 免费侧 600 铲')):
    got, l = 0, 0
    for x in main:
        if got + x['exp'] > budget:
            break
        got += x['exp']; l = x['lv']
    cum = sum(LVG[i] for i in range(1, l + 1))
    W('  %s：→ 第 %d 关，关卡 %s 钻 + 礼包钻 50,000 = %s 钻 ⇒ %.2fx'
      % (tag, l, '{:,}'.format(int(cum)), '{:,}'.format(int(cum + 50000)), (cum + 50000) / GPU / 99.99))
W('  对照：周年福箱 2.38x | 弹弹乐 1.22x（同口径）')

out = os.path.join(HERE, 'roi_recheck.txt')
io.open(out, 'w', encoding='utf-8').write('\n'.join(O) + '\n')
print('\n'.join(O))
print('\n[written] ' + out)
