# -*- coding: utf-8 -*-
"""刷新 GSheet 页签「X3-挖孔(异星探索)」第八节「主线关卡明细（1-100 关）」= 行 201~302。

口径与 23_逐关成本与价值明细 完全一致（复用 dig_budget_1000 的 NEED/LGEM）：
  1 USD = 1000 钻；铲子需求 = 期望值 K(N+1)/(K+1) x CostNum；奖励里的打捞铲不计价；
  成本双锚 = 直售 $0.20/铲 + 有效价（$1000 最优买法实测）。
  无锚项（缚饰自选匣-紫 4800020 / 外显 54001 / 54002）不并入钻值，只在「通关奖励」列标 ★无锚。

用法：
  python dig_sheet_level_block.py            # 只打印，不写表
  python dig_sheet_level_block.py --write     # 备份页签后写入 B201 + A202:Q302
数据源 = 同目录 snap/（重拉：见 dig_roi_recheck.py 头部注释）
"""
import io, os, sys, json, csv, subprocess

sys.stdout.reconfigure(encoding='utf-8')
_ARGV = list(sys.argv)
WRITE = '--write' in sys.argv
sys.argv = [sys.argv[0]]
import dig_budget_1000 as D

SID = '15XQwoAnqPYONy13prs-aRRm09wtOcnhrIomsGMW-l7U'
TAB = 'X3-挖孔(异星探索)'
# ☠ 行号不写死：页签被别人删过 39 行（见 dig_sheet_anchor.py 头注释），按表头文字现定位。
# 修复/重建场景可用 --at / --bonus-at 显式指定表头行（锚点被清空时用）。
from dig_sheet_anchor import find_block, expect


def _at(flag, anchor, default, what):
    if flag in _ARGV:
        return int(_ARGV[_ARGV.index(flag) + 1])
    return expect(find_block(SID, TAB, anchor), default, what)


HEAD_ROW = _at('--at', '关卡', 202, '第八节逐关表')
FIRST, LAST = HEAD_ROW + 1, HEAD_ROW + 100
BONUS_FIRST = _at('--bonus-at', '-1', 323, '第九节奖励关首行')
BONUS_LAST = BONUS_FIRST + 19            # 奖励关 -1~-15 + 特殊/循环 9995-9999 = 20 行

ANCHOR = D.SHOVEL_USD
r1000 = D.run(1000.0, verbose=False)
EFF = r1000['spent'] / r1000['paid']
# ★无锚项不再写死 ID：凡 dig_budget_1000.GEM 里没有价格锚的道具一律判为无锚
#   （54001/54002 已被 dev_festival 换成 180058 纪念卡 / 5301702 返场皮肤，写死会漏判）
def is_noanchor(i):
    return i != '8501001' and i not in D.GEM

# ── 分支指纹：必须来自「拉快照那一刻」，不能在写表时现取 ──────────────────
# ☠ 2026-09-21 实摔两次：
#   ① 原来这里跑 `git rev-parse origin/dev_festival` 现取，而数据读的是 snap/ 快照。
#      别的会话中间 fetch 一下 ref 就前移，表里写 @483494d9、数据却是 @27e9d7e7，事后看不出来。
#   ② 第一次"修好"没真落到文件上，而我拿「_REF.txt 里写的值恰好等于 git 当前值」去验证，
#      这个测试根本区分不了两条路径 ⇒ 验证必须用**能区分**的值（见文件尾部自检）。
# ⇒ 指纹跟着快照走，只认 snap/_REF.txt，由 --refresh-snap 写；缺文件就报错，不偷偷回退到 git。
REF_FILE = os.path.join('snap', '_REF.txt')
try:
    REF = io.open(REF_FILE, encoding='utf-8').read().strip()
    assert REF, 'snap/_REF.txt 是空的'
except Exception as e:
    raise SystemExit('[停] 读不到快照指纹 %s（%s）。先跑一次 --refresh-snap，或手写当前快照对应的 commit。'
                     % (REF_FILE, e))

NAME = {}
it = D.load('Item__Item.tsv'); hi, si = D.hdr(it, 'ID')
for r in it[si:]:
    if r and r[0].strip():
        NAME[r[0].strip()] = (r[hi['Name']].strip() or '(名称为空)')

lv = D.load('ActvDigKeys__ActvDigKeysLevel.tsv'); hl, sl = D.hdr(lv, 'Level')
ROWS = {}
for r in lv[sl:]:
    if not r or not r[0].strip():
        continue
    g = lambda k: r[hl[k]] if k in hl and len(r) > hl[k] else ''
    L = int(g('Level') or 0)
    if not (1 <= L <= 100):
        continue
    rr, cc = int(g('BoardRows') or 0), int(g('BoardCols') or 0)
    blk = g('BlockedCells').strip()
    nblk = len(json.loads(blk)) if blk else 0
    dig = rr * cc - nblk
    pool = json.loads(g('TreasurePool')) if g('TreasurePool').strip() else []
    weighted = any(len(e) > 4 and int(e[4] or 0) > 0 for e in pool)
    if weighted:
        ws = [int(e[4]) for e in pool]; tw = sum(ws) or 1
        K = sum(D.SIZE.get(str(e[0]), 0) * w for e, w in zip(pool, ws)) / tw
        pcs = '%d选1(加权)' % len(pool)
    else:
        ids = []
        for e in pool:
            ids += [str(e[0])] * int(e[1] or 1)
        K = sum(D.SIZE.get(t, 0) for t in ids)
        pcs = '%d件' % len(ids)
    cost = int(g('CostNum') or 0)
    items = D.BY.get(g('RewardID').strip(), [])
    seg, noa = [], False
    for i, n in items:
        nm = NAME.get(i, i)
        if i == '8501001':
            seg.append('%s×%g（不计价）' % (nm, n))
        elif is_noanchor(i):
            seg.append('%s×%g ★无锚' % (nm, n)); noa = True
        else:
            seg.append('%s×%g' % (nm, n))
    ROWS[L] = dict(lv=L, cost=cost, board='%d×%d' % (rr, cc), blk=nblk, dig=dig,
                   pcs=pcs, K=K, rid=g('RewardID').strip(), rew='、'.join(seg) or '—', noa=noa)


# ── 第九节：奖励关 -1~-15 + 特殊/循环关 9995-9999（列结构沿用原表 A-J）────────────
TYPE = {2: '奖励关', 3: '特殊地形', 4: '循环关'}


def _items(rid):
    out = []
    for i, n in D.BY.get(str(rid).strip(), []):
        out.append('%s×%g' % (NAME.get(i, i), n))
    return '、'.join(out) or '—'


BONUS = []
for r in lv[sl:]:
    if not r or not r[0].strip():
        continue
    g = lambda k: r[hl[k]] if k in hl and len(r) > hl[k] else ''
    L = int(g('Level') or 0)
    if not (L < 0 or L > 9000):
        continue
    rr, cc = int(g('BoardRows') or 0), int(g('BoardCols') or 0)
    blk = g('BlockedCells').strip()
    dig = rr * cc - (len(json.loads(blk)) if blk else 0)
    pool = json.loads(g('TreasurePool')) if g('TreasurePool').strip() else []
    if any(len(e) > 4 and int(e[4] or 0) > 0 for e in pool):
        ws = [int(e[4]) for e in pool]; tw = sum(ws) or 1
        K = sum(D.SIZE.get(str(e[0]), 0) * w for e, w in zip(pool, ws)) / tw
    else:
        ids = []
        for e in pool:
            ids += [str(e[0])] * int(e[1] or 1)
        K = sum(D.SIZE.get(t, 0) for t in ids)
    cost = int(g('CostNum') or 0)
    BONUS.append([L, TYPE.get(int(g('LevelType') or 0), '?'), cost, '%d×%d' % (rr, cc), dig,
                  '%g' % round(K, 1), round(K * cost), dig * cost,
                  _items(g('FreeRewardID')), '%s（%s）' % (_items(g('RewardID')), g('RewardID').strip())])
BONUS.sort(key=lambda x: (x[0] > 0, -x[0] if x[0] < 0 else x[0]))

HEAD = ['关卡', '单格消耗', '棋盘', '不可挖格', '可挖格', '宝物', '宝物占格',
        '最少铲', '★期望铲', '挖满铲', '★消费$@直售0.20', '★消费$@有效%.4f' % EFF,
        '★奖励钻值', '★奖励$', 'ROI@直售', 'ROI@有效', '通关奖励（Reward ID）']
out = [HEAD]
tot = dict(need=0, ca=0.0, ce=0.0, val=0.0)
for L in range(1, 101):
    x = ROWS[L]
    need = D.NEED.get(L, 0)
    gem = D.LGEM.get(L, 0.0)
    val = gem / D.GPU
    ca, ce = need * ANCHOR, need * EFF
    kmin = round(x['K'] * x['cost'])
    tot['need'] += need; tot['ca'] += ca; tot['ce'] += ce; tot['val'] += val
    out.append([L, x['cost'], x['board'], x['blk'], x['dig'], x['pcs'],
                ('%g' % round(x['K'], 1)), kmin, need, x['dig'] * x['cost'],
                '$%.2f' % ca, '$%.2f' % ce, '{:,.0f}'.format(gem), '$%.2f' % val,
                (('%.2fx' % (val / ca)) + ('*' if x['noa'] else '')) if ca else '—',
                (('%.2fx' % (val / ce)) + ('*' if x['noa'] else '')) if ce else '—',
                '%s（%s）' % (x['rew'], x['rid'])])

NOTE = ('数据源 gdconfig %s · %s 重算（含 MR !806 打捞币→养成材料替换 + 71-80 段抬档、'
        'MR !827 宝物 Shape 纠占地）｜口径 1 USD=1000 钻｜期望铲 = K(N+1)/(K+1)×单格消耗（K=宝物占格，N=可挖格）｜'
        '成本双锚：直售 $0.20/铲、有效 $%.4f/铲（$1000 最优买法实测）｜奖励中的打捞铲不计价，'
        '无锚项（缚饰自选匣-紫 / 纪念卡 180058 / 返场皮肤 5301702）无价格锚、不并入钻值，ROI 带 * 的关即含无锚项（真实 ROI 更高）｜'
        '合计 100 关：%s 铲 · $%.0f(@直售)/$%.0f(@有效) · 价值 $%.0f · ROI %.2fx@直售 / %.2fx@有效'
        % (REF, '2026-09-21', EFF, '{:,}'.format(tot['need']), tot['ca'], tot['ce'], tot['val'],
           tot['val'] / tot['ca'], tot['val'] / tot['ce']))

for r in out[:4] + out[-3:]:
    print(' | '.join(str(c) for c in r))
print()
print('NOTE:', NOTE)
print('rows', len(out), 'cols', len(out[0]))
print()
print('【第九节 奖励关/特殊关】%d 行' % len(BONUS))
for b in BONUS:
    print(' | '.join(str(c) for c in b))

if WRITE:
    sys.path.insert(0, r'C:\ADHD_agent\scripts')
    import gsheet_utils as gs
    assert len(out) == LAST - HEAD_ROW + 1, 'row count mismatch'
    print('backup ->', gs.backup_tab(SID, TAB))
    assert gs.update_range(SID, TAB, 'B%d:Q%d' % (HEAD_ROW - 1, HEAD_ROW - 1),
                           [[NOTE] + [''] * 15]), 'note write failed'
    body = [[str(c) for c in r] for r in out]
    assert gs.update_range(SID, TAB, 'A%d:Q%d' % (HEAD_ROW, LAST), body), 'block write failed'
    print('WROTE A%d:Q%d' % (HEAD_ROW, LAST))
    assert len(BONUS) == BONUS_LAST - BONUS_FIRST + 1, '第九节行数对不上：%d' % len(BONUS)
    assert gs.update_range(SID, TAB, 'A%d:J%d' % (BONUS_FIRST, BONUS_LAST),
                           [[str(c) for c in b] for b in BONUS]), 'bonus write failed'
    print('WROTE A%d:J%d' % (BONUS_FIRST, BONUS_LAST))
