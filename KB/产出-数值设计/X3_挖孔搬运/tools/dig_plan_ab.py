# -*- coding: utf-8 -*-
"""方案 A（礼包补钻石+VIP点）+ 方案 B（关卡奖励调到 2.3x），并做曲线校验。"""
import csv, io, json, collections

USD = {'8501001': 0.20, '8501002': 0.0004, '19003': 1.00, '52003': 5.00,
       '55101': 0.60, '1142': 0.00003, '1008': 0.00003}
GPU = 1000.0          # 1 USD = 1000 钻（本表口径）
GEM = {k: v * GPU for k, v in USD.items()}
TARGET_29 = 179977    # 前29关(600铲覆盖)目标钻值，使 $99.99 档 +A 后达 2.30x

def load(n): return list(csv.reader(io.open('dig/' + n, encoding='utf-8'), delimiter='\t'))
def hdr(rows, key):
    for i, r in enumerate(rows[:12]):
        if key in r: return {n: j for j, n in enumerate(r) if n}, i + 1
    return None, None

rw = load('Reward.tsv'); hr, sr = hdr(rw, 'RewardID')
BY = collections.defaultdict(list)
for r in rw[sr:]:
    if len(r) > hr['RewardID'] and r[hr['RewardID']].strip().isdigit():
        BY[int(r[hr['RewardID']])].append([r[hr['ItemID']].strip(), float(r[hr['MinNum']] or 0)])
it = load('Item.tsv'); hi, si = hdr(it, 'ID')
NAME = {r[0].strip(): r[hi['Name']] for r in it[si:] if r and r[0].strip()}
D = json.load(io.open('built.json', encoding='utf-8'))
main = sorted([x for x in D['levels'] if 0 < x['lv'] < 9000], key=lambda x: x['lv'])

out = io.open('planAB.txt', 'w', encoding='utf-8')
P = lambda *a: out.write(' '.join(str(x) for x in a) + '\n')

# ---------------- A ----------------
P('=== 方案 A：所有付费档补「钻石1002 = USD x 500」+「VIP点2022 = USD x 5」===')
P('比例来自福箱 130063-067 与弹弹乐 13045-049（两家完全一致），挖孔照抄')
P('%-9s %-9s %-9s %-12s %-10s %s' % ('Pack', '售价', 'Reward', '现有内容', '补钻石', '补VIP点'))
PACKS = [('208501', .99, '85311', '铲x8'), ('208502', 2.99, '85312', '铲x20'), ('208503', 4.99, '85313', '铲x30'),
         ('208504', 9.99, '85314', '铲x50'), ('208505', 19.99, '85315', '铲x100'), ('208506', 49.99, '85316', '铲x250'),
         ('208507', 99.99, '85317', '铲x600'), ('13701', 4.99, '85306', '铲x30'), ('2108501', 4.99, '85011', '铲x20'),
         ('208511', 1.99, '85321', '铲x20'), ('208512', 4.99, '85322', '铲x40'), ('208513', 9.99, '85323', '铲x80'),
         ('208514', 19.99, '85324', '铲x160'), ('208515', 49.99, '85325', '铲x300'), ('208516', 99.99, '85326', '铲x700'),
         ('208517', 49.99, '85327', '铲x350'), ('208518', 99.99, '85328', '铲x750'), ('208519', 99.99, '85329', '铲x750'),
         ('208520', 99.99, '85330', '铲x700'), ('208521', 99.99, '85331', '铲x700'), ('208522', 99.99, '85332', '铲x700'),
         ('208523', 99.99, '85333', '铲x700'), ('208524', 99.99, '85334', '铲x700'), ('208525', 99.99, '85335', '铲x700')]
A = []
for pid, usd, rid, cur in PACKS:
    gem = int(round(usd * 500 / 100.0) * 100); vip = int(round(usd * 5))
    A.append([pid, usd, rid, cur, gem, vip])
    P('%-9s $%-8.2f %-9s %-12s %-10s %s' % (pid, usd, rid, cur, format(gem, ','), vip))

# ---------------- B ----------------
cur29 = sum(sum(GEM.get(i, 0) * n for i, n in BY.get(int(x['rid']), [])) for x in main if x['lv'] <= 29)
K = TARGET_29 / cur29
P('')
P('=== 方案 B：关卡奖励整体 x %.3f ===' % K)
P('推导：目标 2.30 x 99,990 = 229,977 钻；A 补 50,000 ⇒ 关卡需 %s 钻；现值 %s 钻'
  % (format(TARGET_29, ','), format(int(cur29), ',')))

def scale(iid, n):
    v = n * K
    if iid in ('1142', '1008'): return int(round(v / 1000.0) * 1000)
    if iid == '52003': return max(1, int(v))
    if v >= 100: return int(round(v))
    return max(1, int(round(v)))

B = []
for x in main:
    rid = int(x['rid']); old = []; ov = nv = 0.0; items = []
    for iid, n in BY.get(rid, []):
        nn = scale(iid, n)
        old.append('%s x%g' % (NAME.get(iid, iid), n))
        items.append([iid, nn])
        ov += GEM.get(iid, 0) * n; nv += GEM.get(iid, 0) * nn
    B.append(dict(lv=x['lv'], rid=rid, cost=x.get('exp', 0) * 0.20 * GPU,
                  old=' + '.join(old), items=items, ov=ov, nv=nv))

gap = TARGET_29 - sum(b['nv'] for b in B if b['lv'] <= 29)
books = int(round(gap / 1000.0))
P('取整后差 %s 钻 → 追加传奇技能书 %d 本，按「单关倍数最低优先」分配（顺带抬前段体验）'
  % (format(int(gap), ','), books))
cand = sorted([b for b in B if b['lv'] <= 29], key=lambda b: (b['nv'] / b['cost']) if b['cost'] else 9)
added = collections.Counter()
i = 0
while books > 0:
    b = cand[i % len(cand)]
    added[b['lv']] += 1; b['nv'] += 1000
    hit = False
    for it_ in b['items']:
        if it_[0] == '19003': it_[1] += 1; hit = True; break
    if not hit: b['items'].append(['19003', 1])
    books -= 1; i += 1
P('补差落在：' + '、'.join('L%d +%d本' % (lv, c) for lv, c in sorted(added.items())))

n29 = sum(b['nv'] for b in B if b['lv'] <= 29)
P('')
P('校验：前29关 %s → %s 钻；$99.99 档合计 = %s + 50,000(A) = %s ⇒ %.2fx'
  % (format(int(cur29), ','), format(int(n29), ','), format(int(n29), ','),
     format(int(n29) + 50000, ','), (n29 + 50000) / 99990))
tot_o = sum(b['ov'] for b in B); tot_n = sum(b['nv'] for b in B)
P('全程100关：%s → %s 钻（消费 3,079,200 钻 ⇒ %.2fx → %.2fx）'
  % (format(int(tot_o), ','), format(int(tot_n), ','), tot_o / 3079200, tot_n / 3079200))

# ---------------- 曲线校验 ----------------
P('')
P('=== 曲线校验 ===')
bad = [(B[i]['lv'], int(B[i-1]['nv']), int(B[i]['nv']))
       for i in range(1, len(B)) if B[i]['nv'] < B[i-1]['nv'] * 0.75]
P('① 单调性：奖励钻值比前一关跌超 25%% 的关 —— %d 处' % len(bad))
for lv, a_, b_ in bad[:20]:
    P('   L%-4d %s -> %s 钻' % (lv, format(a_, ','), format(b_, ',')))
P('② 单关倍数（奖励钻值 / 该关消费钻值）分段：')
seg_rows = []
for lo, hi in [(1, 10), (11, 20), (21, 29), (30, 50), (51, 70), (71, 85), (86, 100)]:
    seg = [b for b in B if lo <= b['lv'] <= hi and b['cost'] > 0]
    if seg:
        r = sum(b['nv'] for b in seg) / sum(b['cost'] for b in seg)
        ro = sum(b['ov'] for b in seg) / sum(b['cost'] for b in seg)
        seg_rows.append((lo, hi, ro, r))
        P('   L%-3d-%-3d  调整前 %.2fx -> 调整后 %.2fx' % (lo, hi, ro, r))
P('③ 已知孤点（属疑点#14，建议一并修）：L84 神秘金属 11 是孤点；L80/85/90/95 万能信物全卡 14')

P('')
P('%-4s %-7s %-10s %-42s %s' % ('关', 'Reward', '钻值', '现内容', '调整后内容'))
for b in B:
    new = ' + '.join('%s x%g' % (NAME.get(i, i), n) for i, n in b['items'])
    P('%-4s %-7s %-10s %-42s %s' % (b['lv'], b['rid'], format(int(b['nv']), ','), b['old'][:40], new[:64]))
out.close()
json.dump({'A': A, 'B': B, 'K': K, 'seg': seg_rows, 'n29': n29, 'tot_n': tot_n, 'tot_o': tot_o},
          io.open('planAB.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('ok')
