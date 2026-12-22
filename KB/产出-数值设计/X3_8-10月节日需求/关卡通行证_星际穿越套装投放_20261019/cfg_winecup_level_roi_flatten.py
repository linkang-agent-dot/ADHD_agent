# -*- coding: utf-8 -*-
"""猜酒杯关卡奖励 ROI 重排（10-21 用户：「L1-L20 拉到 0.7，L30 开始到 L100 拉平」「中间大关略微高点」「小额加速关的 ROI 都有问题」）。
口径同 winecup_level_roi.py（1 USD=1000 钻，券 $2/张，期望用券按 N 杯不用放大镜）。
规则：每关保留原品类按目标钻值重算数量；5 分钟 / 30 分钟加速 → 1 小时加速 11004；纯纪念卡关补一行（L≤20 补 1 小时加速，L≥21 补万能信物）；
L1 的 10 券不动。目标 ROI：L2-20 段均 0.7；L21-29 从 0.7 线性过渡到 F；L30-100 段均 = F（= 该段现奖励总额 / 现消耗总额，总投放不变）；
大关权重 逢 10 ×1.3、逢 5 ×1.15，段内归一化（段均不变）。纪念卡 / 皮肤 数量不动、不计价。
usage: python cfg_winecup_level_roi_flatten.py <worktree> [--apply]
"""
import io, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
WT = sys.argv[1].rstrip('/'); APPLY = '--apply' in sys.argv
ROOT = WT + '/gdconfig/tsv/'
GPU, TICKET = 1000.0, 2.40
T = {3: 5.52, 4: 8.73, 5: 12.49, 6: 17.07, 7: 22.12}
GEM = {'9201001': TICKET * GPU, '52003': 5000, '55101': 600, '19003': 1000, '11002': 800 / 12, '11003': 400, '11004': 800,
       '1142': 0.03, '1008': 0.03, '9201004': 6400}
SPEED = {'11002', '11003'}
NO_ANCHOR = {'180110', '5301705'}
FREE_BLOCK = 16166145  # 我的连续空号段（037-144 已用）

def load(n):
    raw = io.open(ROOT + n, 'rb').read(); nl = '\r\n' if b'\r\n' in raw else '\n'
    return raw.decode('utf-8').split(nl), nl
def save(n, L, nl): io.open(ROOT + n, 'wb').write(nl.join(L).encode('utf-8'))

LV, _ = load('ActvWineCup__ActvWineCupLevel.tsv')
levels = [(int(c[1]), int(c[2]), c[4]) for c in (l.split('\t') for l in LV) if len(c) > 4 and c[0].isdigit()]
RW, nl = load('Reward__Reward.tsv')
rows_of = collections.defaultdict(list)
for i, l in enumerate(RW):
    c = l.split('\t')
    if len(c) > 5 and c[1].isdigit(): rows_of[c[1]].append(i)
def cost(L, n): return T[n] * TICKET * GPU
def anchored(rg): return sum(GEM.get(RW[i].split('\t')[3], 0) * float(RW[i].split('\t')[5] or 0) for i in rows_of[rg])
def w(L): return 1.3 if L % 10 == 0 else 1.15 if L % 5 == 0 else 1.0
seg2 = [(L, n) for L, n, _ in levels if 30 <= L <= 100]
F = sum(anchored(rg) for L, n, rg in levels if 30 <= L <= 100) / sum(cost(L, n) for L, n in seg2)
def norm(lo, hi, avg):
    s = [(L, n) for L, n, _ in levels if lo <= L <= hi]
    k = avg * sum(cost(L, n) for L, n in s) / sum(w(L) * cost(L, n) for L, n in s)
    return {L: k * w(L) for L, n in s}
tgt = {}
# L1-20 段均 0.7，L1 固定 10 券
fixed1 = anchored([rg for L, n, rg in levels if L == 1][0])
s = [(L, n) for L, n, _ in levels if 2 <= L <= 20]
need = 0.7 * sum(cost(L, n) for L, n, _ in levels if L <= 20) - fixed1
k = need / sum(w(L) * cost(L, n) for L, n in s)
tgt.update({L: k * w(L) for L, n in s})
for L, n, _ in levels:
    if 21 <= L <= 29: tgt[L] = (0.7 + (F - 0.7) * (L - 20) / 10) * w(L)
tgt.update(norm(30, 100, F))

def remap(L, iid):
    # 方案 B（10-21 用户「走方案B，加速可以放小关」）：加速只放 L2-29 小关；L30+ 经验关换养成（驯养经验→神秘金属，冒险阅历→酒窖自选箱），30 分钟加速→自选箱
    if iid in SPEED: return '11004' if L <= 29 else '9201004'
    if L >= 30 and iid == '1142': return '55101'
    if L >= 21 and iid == '1008': return '9201004'
    return iid

def qty(iid, gem):
    q = gem / GEM[iid]
    if iid in ('1142', '1008'): return max(1000, int(round(q / 1000.0)) * 1000)
    return max(1, int(round(q)))

plan, moves = [], []
for L, n, rg in levels:
    if L == 1: continue
    want = tgt[L] * cost(L, n)
    idx = rows_of[rg]
    anc = [i for i in idx if RW[i].split('\t')[3] in GEM]
    old_txt = ' + '.join('%s×%s' % (RW[i].split('\t')[3], RW[i].split('\t')[5]) for i in idx)
    new = []  # (row index or None, item, qty)
    for i in idx:
        c = RW[i].split('\t')
        if c[3] not in GEM: new.append((i, c[3], c[5])); continue
    if anc:
        old_gem = sum(GEM[RW[i].split('\t')[3]] * float(RW[i].split('\t')[5]) for i in anc)
        for i in anc:
            c = RW[i].split('\t'); iid = remap(L, c[3])
            share = GEM[c[3]] * float(c[5]) / old_gem
            new.append((i, iid, str(qty(iid, want * share))))
    else:
        iid = '11004' if L <= 20 else '52003'
        new.append((None, iid, str(qty(iid, want))))
    new.sort(key=lambda x: idx.index(x[0]) if x[0] is not None else 99)
    got = sum(GEM.get(it, 0) * float(q) for _, it, q in new)
    plan.append((L, n, rg, old_txt, new, got / cost(L, n), tgt[L]))

# 落盘
if APPLY:
    blk = FREE_BLOCK
    out_moves = []
    for L, n, rg, old_txt, new, roi, t in plan:
        idx = rows_of[rg]
        need_move = any(i is None for i, _, _ in new)
        for (i, it, q) in new:
            if i is None: continue
            c = RW[i].split('\t'); old = '%s×%s' % (c[3], c[5])
            if (c[3], c[5]) != (it, q):
                c[3], c[5] = it, q
                c[11] = '猜酒杯 Level %d 通关奖励：%s→%s×%s（10-21 用户：L1-20 段 ROI 0.7、L30-100 拉平、大关略高、小额加速换 1 小时加速；目标 ROI %.2fx）' % (L, old, it, q, t)
            RW[i] = '\t'.join(c)
        if need_move:
            # 组内行号须连续：整组搬到空号段，原行删掉
            tmpl = RW[idx[0]].split('\t')
            grp = []
            for (i, it, q) in new:
                c = list(RW[i].split('\t')) if i is not None else list(tmpl)
                if i is None:
                    c[3], c[5] = it, q
                    c[11] = '猜酒杯 Level %d 通关奖励：纯纪念卡关补 %s×%s（10-21 大关略高；目标 ROI %.2fx）' % (L, it, q, t)
                c[0] = str(blk); c[14] = str(blk); blk += 1
                grp.append('\t'.join(c))
            out_moves.append((idx, grp))
    for idx, grp in out_moves:
        for i in idx: RW[i] = None
    RW = [l for l in RW if l is not None]
    # 追加到 16166144 那行后面
    at = max(i for i, l in enumerate(RW) if l.split('\t')[0].isdigit() and 16166037 <= int(l.split('\t')[0]) <= 16166144)
    ins = [g for _, grp in out_moves for g in grp]
    assert not any(l.split('\t')[0] == str(FREE_BLOCK + k) for l in RW for k in range(len(ins)))
    RW[at + 1:at + 1] = ins
    save('Reward__Reward.tsv', RW, nl)

print('F(L30-100 拉平值) = %.2fx' % F)
print('关 杯 目标 新ROI | 旧 → 新')
for L, n, rg, old_txt, new, roi, t in plan:
    print('%d %d %.2f %.2fx | %s → %s' % (L, n, t, roi, old_txt, ' + '.join('%s×%s' % (it, q) for _, it, q in new)))

# ---- 总量 / 对比挖孔（同挖孔数值文档口径：铲 $0.20 直售、券 $2.40=铲×坑深比 12；dig levelroi.json 是 09-18 抬档前快照，全程 0.99x，文档现值 1.03x）----
import json, os
cum_c = cum_o = cum_n = 0.0; cnt_o = collections.Counter(); cnt_n = collections.Counter()
first = [x for x in levels if x[0] == 1][0]
cum_c = cost(1, first[1]); cum_o = cum_n = fixed1
MS = {}
for L, n, rg, old_txt, new, roi, t in plan:
    cum_c += cost(L, n); cum_o += anchored(rg); cum_n += sum(GEM.get(it, 0) * float(q) for _, it, q in new)
    for i in rows_of[rg]:
        c = RW[i].split('\t') if not APPLY else None
    for _, it, q in new: cnt_n[it] += float(q)
    MS[L] = (cum_c, cum_o, cum_n)
for L, n, rg in levels:
    for i in rows_of[rg]:
        pass
dig = json.load(io.open(r'C:/ADHD_agent/KB/产出-数值设计/X3_挖孔搬运/tools/levelroi.json', encoding='utf-8'))
dc = dg = 0.0; DMS = {}
for r in dig:
    dc += r['cost_usd']; dg += r['gem']; DMS[r['lv']] = (dc, dg)
print('\n累计（$）  猜酒杯消耗 | 现版奖励 ROI | 新版奖励 ROI | 挖孔(同口径) 消耗 奖励 ROI')
for L in (10, 20, 30, 40, 50, 60, 70, 80, 90, 100):
    c, o, nn = MS[L]; a, b = DMS[L]
    print('L%-3d  $%-6.0f | $%-6.0f %.2fx | $%-6.0f %.2fx | $%-6.0f $%-6.0f %.2fx' % (L, c / GPU, o / GPU, o / c, nn / GPU, nn / c, a, b / GPU, b / GPU / a))
