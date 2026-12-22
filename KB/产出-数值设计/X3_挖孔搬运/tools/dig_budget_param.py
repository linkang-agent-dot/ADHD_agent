# -*- coding: utf-8 -*-
"""挖孔（异星探索/海底探秘）—— 「N 美元能买多少铲子」预算分配器

口径：本表 1 USD = 1000 钻（★与官方充值 500 钻/USD 不同，勿混用；见 reference_x3_roi_valuation.md §一·五）
渠道：BP 2263(至尊/高级) + 成就礼包 121(通关门槛解锁) + 连锁 859(每日刷新) + 累充 8503(AO 101040)
成就礼包与关卡进度互为反馈（要解锁得先通关、通关得先花铲），故用逐步模拟而非线性求解。
用法：python dig_budget_1000.py [预算USD ...]     默认 1000
"""
import io
import csv
import sys
import json
import collections
import os
SNAP=os.environ['DIG_SNAP']; RC=os.environ['DIG_RECH']; RAO=os.environ['DIG_RECH_AO']; DAYS=int(os.environ['DIG_DAYS']); DAILY=float(os.environ.get('DIG_DAILY','5')); NOBP=os.environ.get('DIG_NOBP')=='1'

sys.stdout.reconfigure(encoding='utf-8')

GPU = 1000.0                      # ★唯一换算常量
SHOVEL_USD = 0.20                 # 直售锚：$9.99/$19.99/$49.99 纯铲档一致 5.00 铲/$
GEM = {'52003': 5000, '19003': 1000, '55101': 600, '55100': 300, '11004': 800,
       '1142': 0.03, '1008': 0.03, '1002': 1, '8501003': 6400, '8501002': 0.4}
GEM['8501001'] = SHOVEL_USD * GPU

# ★★ 口径开关：礼包附带钻是否计入产出 ★★
# 挖孔全部礼包(208501-208525/208561-208562)除铲子外只含两样：钻石(1002) 和 100VIP点数(2022)。
# VIP 点数在 GEM 里本来就没定价(=0)，所以「VIP 不计入」对数字零影响，只是把这件事说清。
# COUNT_PACK_GEM=False ⇒ 只认「关卡奖励 + 进度任务箱」这两条真正的产出，礼包里搭售的钻全部归零。
# 命令行：加 --no-pack-gem 切到「不计礼包附带钻」口径
COUNT_PACK_GEM = '--no-pack-gem' not in sys.argv
COUNT_TASK_GEM = True


def load(p):
    return list(csv.reader(io.open(SNAP + '/' + p, encoding='utf-8'), delimiter='\t'))


def hdr(rows, key):
    for i, r in enumerate(rows[:12]):
        if key in r:
            return {n: j for j, n in enumerate(r) if n}, i + 1
    raise KeyError(key)


# ── 关卡逐关铲子需求 ──────────────────────────────────────────────────────
tr = load('ActvDigKeys__ActvDigKeysTreasure.tsv')
ht, st = hdr(tr, 'Shape')
SIZE = {r[0].strip(): len(r[ht['Shape']].split(';')) for r in tr[st:] if r and r[0].strip()}

rw = load('Reward__Reward.tsv')
hr, sr = hdr(rw, 'RewardID')
BY = collections.defaultdict(list)
for r in rw[sr:]:
    if len(r) > hr['RewardID'] and r[hr['RewardID']].strip().isdigit():
        BY[r[hr['RewardID']].strip()].append((r[hr['ItemID']].strip(), float(r[hr['MinNum']] or 0)))


def rgem(rid):
    """奖励钻值。铲子出现在奖励里时不计价（消耗品，价值已由关卡奖励体现）。"""
    return sum(GEM.get(i, 0) * n for i, n in BY.get(str(rid).strip(), []) if i != '8501001')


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
                   exp=round((K * (dig + 1) / (K + 1) if K else 0) * cost),
                   gem=rgem(g('RewardID'))))

MAIN = sorted([x for x in LV if 0 < x['lv'] < 9000], key=lambda x: x['lv'])
NEED = {x['lv']: x['exp'] for x in MAIN}       # 逐关铲子需求
LGEM = {x['lv']: x['gem'] for x in MAIN}       # 逐关奖励钻值

# ── 渠道 ──────────────────────────────────────────────────────────────────
pk = load('Pack__Pack.tsv')
hp, sp = hdr(pk, 'ID')
pp = load('Pack__PackPrice.tsv')
hpp, spp = hdr(pp, 'Dollar')
PRICE = {r[0].strip(): float(r[hpp['Dollar']]) / 100.0 for r in pp[spp:] if r and r[0].strip()}
PACK = {}
for r in pk[sp:]:
    if not r or not r[0].strip().isdigit():
        continue
    items = BY.get(r[hp['Content']].strip(), [])
    shv = sum(v for i, v in items if i == '8501001')
    if not shv:
        continue
    PACK[r[0].strip()] = dict(usd=PRICE.get(r[hp['Price']].strip()) or 0.0, sh=shv,
                              gem=(sum(GEM.get(i, 0) * v for i, v in items if i != '8501001')
                                   if COUNT_PACK_GEM else 0.0),
                              bc=int(r[hp['BuyCount']].strip() or 1))

ACH = [(1, '208516'), (5, '208511'), (10, '208512'), (15, '208513'), (20, '208514'),
       (25, '208515'), (30, '208517'), (35, '208518'), (40, '208519'), (45, '208520'),
       (50, '208521'), (60, '208522'), (70, '208523'), (80, '208524'), (85, '208525')]
CHAIN_PAID = ['208501', '208502', '208503', '208504', '208505', '208506', '208507']

# BP 2263（RewardGroup 9203，20 档）：铲子数**从表现算**，不写死
#   至尊位买了 => 免费轨翻倍(CheckNeedDouble)，故至尊位得 = 至尊轨 + 免费轨×2
#   ★2026-09-18 dev_festival f6a944b0 把至尊轨 14 个非钻档 37→22（总 650→440），
#     至尊位由 692 → 482 铲。旧脚本写死 664 已过时，改为读表。
def _bp_tracks(group='9203'):
    br = load('ActvBattlePassScore__BattlePassScoreReward.tsv')
    h, s0 = hdr(br, 'FreeReward')
    f = a = u = 0.0
    for r in br[s0:]:
        if not r or len(r) <= h['Group'] or r[h['Group']].strip() != group:
            continue
        g = lambda k: sum(n for i, n in BY.get(r[h[k]].strip(), []) if i == '8501001')
        f += g('FreeReward'); a += g('AdvanceReward'); u += g('SuperReward')
    return f, a, u


_BPF, _BPA, _BPU = _bp_tracks()
BP_SUPER = dict(usd=19.99, sh=_BPU + _BPF * 2, gem=31500 if COUNT_PACK_GEM else 0.0,
                tag='BP至尊 208562(免费轨翻倍)')
BP_ADV = dict(usd=9.99, sh=_BPA + _BPF, gem=6350 if COUNT_PACK_GEM else 0.0, tag='BP高级 208561')

# 累充 8503(AO 101040)：ActvTask.Count = USD×10 ⇒ 门槛美元 = Count/10
_at0 = load('ActvTask__ActvTask.tsv'); _h0, _s0 = hdr(_at0, 'ContentID')
RECH = sorted((float(r[_h0['Count']]) / 10.0, sum(n for i, n in BY.get(r[_h0['Reward']].strip(), []) if i == '8501001'))
              for r in _at0[_s0:] if len(r) > _h0['ContentID'] and r[_h0['ContentID']].strip() == RC) if RC != 'none' else []
# ★★ 累充点数只认白名单礼包 ★★
# TaskType 902 = ActvRechargePointCount，按 contentId 计数；TriggerMeta.cs:899 只对
# ActvOnline.RechargePointPackWhitelist 收录的 Pack 累加点数。101040 的白名单 31 个全是
# 周年/航海礼包（航海罗盘、周年每日、周年寻宝、扭蛋券、130057周年通行证…），
# 挖孔自己的 208501-208525 / 208561-208562 一个都不在里面
# ⇒ 花在挖孔上的钱不涨累充点数，这条 750 铲的返还买挖孔礼包永远拿不到。
# ★ 2026-09-21 改为**读表现算**（原来三个常量全写死，已过期两次）：
#   ① 白名单实查：101040 的 RechargePointPackWhitelist 已扩到 161 个，24 个挖孔礼包全部在内
#      ⇒ RECH_COVERS_DIG 不再写死 False，按表判。
#   ② 图鉴收集里程碑（ActvTask ContentID=8501，TaskType=1430，阈值 5/15/25/35/40 件）的奖励
#      从表里取：铲子进 FREE_SHOVEL，非铲进 FREE_GEM。原来写死「600+50+80+150」「6400+64000」，
#      09-21 把 25/35/40 三档的铲换成万能信物后这两个常量同时作废。
_at = load('ActvTask__ActvTask.tsv')
_hat, _sat = hdr(_at, 'ContentID')
ATLAS_TASKS = [r for r in _at[_sat:]
               if len(r) > _hat['ContentID'] and r[_hat['ContentID']].strip() == '8501']
_atlas_sh = sum(n for r in ATLAS_TASKS for i, n in BY.get(r[_hat['Reward']].strip(), []) if i == '8501001')
_atlas_gem = sum(GEM.get(i, 0) * n for r in ATLAS_TASKS
                 for i, n in BY.get(r[_hat['Reward']].strip(), []) if i != '8501001')

_ao = load('ActvOnline__ActvOnline.tsv')
_hao, _sao = hdr(_ao, 'RechargePointPackWhitelist')
_wl = set()
for r in _ao[_sao:]:
    if r and r[0].strip() == RAO and len(r) > _hao['RechargePointPackWhitelist']:
        _wl = set(x.strip() for x in r[_hao['RechargePointPackWhitelist']].split('|') if x.strip())
_DIGPACKS = set(CHAIN_PAID) | {p for _, p in ACH} | {'13701', '2108501', '208561', '208562'}
RECH_COVERS_DIG = bool(_wl & _DIGPACKS)   # 实查：2026-09-21 起为 True（白名单 161 个，挖孔 24 个全在）

FREE_SHOVEL = 600 + _atlas_sh          # 首关20 + 奖励关580 = 600；+ 图鉴里程碑的铲（读表）
# 2026-11-18 补：挂机打捞币→兑换铲、拼图 101845 等「免费/转化」铲，用 DIG_EXTRA_FREE 传入（默认 0，口径见挖孔W2报告第 9 节）
EXTRA_FREE = float(os.environ.get('DIG_EXTRA_FREE', '0'))
FREE_SHOVEL += EXTRA_FREE
FREE_GEM = _atlas_gem if COUNT_TASK_GEM else 0.0   # 图鉴里程碑的非铲奖励钻值（读表）


def run(budget, verbose=True):
    spent = 0.0
    sh = FREE_SHOVEL
    gem = FREE_GEM
    log = []
    bought = set()
    chain_bought = collections.Counter()
    day = 1
    lvl = 0                                    # 已通关关数

    def advance():
        """把手上的铲子尽量烧成关卡进度，回填奖励钻。"""
        nonlocal sh, gem, lvl
        while lvl < 100 and sh >= NEED.get(lvl + 1, 0):
            lvl += 1
            sh -= NEED[lvl]
            gem += LGEM[lvl]

    def buy(tag, usd, s, g):
        nonlocal spent, sh, gem
        if spent + usd > budget + 1e-9:
            return False
        spent += usd
        sh += s
        gem += g
        log.append((tag, usd, s, g, spent))
        advance()
        return True

    advance()
    if not NOBP:
        buy(BP_SUPER['tag'], BP_SUPER['usd'], BP_SUPER['sh'], BP_SUPER['gem'])   # 33.22 铲/$，全场最甜

    guard = 0
    while spent < budget - 0.98 and guard < 4000:
        guard += 1
        cands = []
        for gate, pid in ACH:
            if pid in bought or lvl < gate:
                continue
            p = PACK[pid]
            cands.append((p['sh'] / p['usd'], 'ACH', pid, p['usd'], p['sh'], p['gem'],
                          '成就>=%d关 %s' % (gate, pid)))
        # 连锁 859：★顺序门禁 —— 服务端 GiftMeta.cs:1610 对非船只链校验「前档 purchaseNum==0 即
        # ErrCodeUnlockedGiftNeedBuyPreGift」，所以只有「当前可买的那一档」进候选，不能跳档挑便宜的。
        # 每日刷新(ActvOnline.PackDailyRefresh=1 → ResetDayChainGift 把 purchaseNums 全清零)。
        for idx, pid in enumerate(CHAIN_PAID):
            p = PACK[pid]
            if chain_bought[pid] >= p['bc'] * day:
                continue
            if idx > 0 and chain_bought[CHAIN_PAID[idx - 1]] < day:   # 前档本日未买 ⇒ 本档锁着
                break
            cands.append((p['sh'] / p['usd'], 'CH', pid, p['usd'], p['sh'], p['gem'],
                          '连锁 %s (第%d天)' % (pid, day)))
            break                                    # 链上同一时刻只有一档可买
        cands = [c for c in cands if c[3] <= budget - spent + 1e-9]
        if not cands:
            if day < DAYS and any(PACK[p]['usd'] <= budget - spent for p in CHAIN_PAID):
                day += 1
                continue
            break
        cands.sort(key=lambda c: -c[0])
        _, kind, pid, usd, s, g, tag = cands[0]
        if not buy(tag, usd, s, g):
            break
        if kind == 'ACH':
            bought.add(pid)
        else:
            chain_bought[pid] += 1

    if not NOBP and spent + BP_ADV['usd'] <= budget and BP_ADV['tag'] not in [l[0] for l in log]:
        buy(BP_ADV['tag'], BP_ADV['usd'], BP_ADV['sh'], BP_ADV['gem'])   # 4.90 铲/$，最差档，兜底

    # 累充：只有 RECH_COVERS_DIG=True（把挖孔礼包补进白名单）时挖孔消费才折算成点数
    rech_sh = sum(s for th, s in RECH if spent >= th) if RECH_COVERS_DIG else 0
    daily_sh = DAILY * DAYS if spent >= 4.99 * DAYS else 0
    rech_sh += daily_sh
    sh += rech_sh
    advance()
    total_sh = FREE_SHOVEL + sum(l[2] for l in log) + rech_sh
    paid_sh = sum(l[2] for l in log) + rech_sh

    if verbose:
        print()
        print('=' * 88)
        print('预算 $%s —— 逐笔（按铲/$贪心，成就档随通关数解锁）' % '{:,.2f}'.format(budget))
        print('=' * 88)
        print('%-32s %-8s %-7s %-10s %s' % ('购买', '$', '铲', '附带钻', '累计$'))
        for tag, usd, s, g, cum in log:
            print('%-32s %-8.2f %-7g %-10s %.2f' % (tag, usd, s, '{:,}'.format(int(g)), cum))
        print('-' * 88)
        if RECH_COVERS_DIG:
            print('累充 8503 被动返还（$%.2f 达标 %d 档）→ 铲 %s'
                  % (spent, sum(1 for th, _ in RECH if spent >= th), '{:,}'.format(int(rech_sh))))
        else:
            print('累充 8503 → 铲 0 ★挖孔礼包不在 101040 白名单，这笔消费不涨累充点数'
                  '（若补进白名单则 $%.2f 可拿 %s 铲）'
                  % (spent, '{:,}'.format(int(sum(s for th, s in RECH if spent >= th)))))
        print('免费侧（首关+奖励关+进度任务）→ 铲 %d、钻 %s' % (FREE_SHOVEL, '{:,}'.format(int(FREE_GEM))))
        print('-' * 88)
        print('实付                 $%s' % '{:,.2f}'.format(spent))
        print('铲子总量             %s（付费 %s + 免费 %d）'
              % ('{:,}'.format(int(total_sh)), '{:,}'.format(int(paid_sh)), FREE_SHOVEL))
        print('付费铲效率           %.2f 铲/$（锚 5.00 铲/$，即便宜 %.0f%%）'
              % (paid_sh / spent, (1 - (spent / paid_sh) / SHOVEL_USD) * 100))
        print('单铲有效价           $%.4f' % (spent / paid_sh))
        print('推进到               第 %d 关%s'
              % (lvl, '（满 100 关，余铲 %d）' % sh if lvl >= 100 else '（余铲 %d，下关需 %d）'
                 % (sh, NEED.get(lvl + 1, 0))))
        print('产出钻               %s（关卡奖励 %s + 礼包/任务附带 %s）'
              % ('{:,}'.format(int(gem)),
                 '{:,}'.format(int(sum(LGEM[i] for i in range(1, lvl + 1)))),
                 '{:,}'.format(int(sum(l[3] for l in log) + FREE_GEM))))
        print('产出美元价值         $%s    ROI = %.2fx'
              % ('{:,.2f}'.format(gem / GPU), gem / GPU / spent))
    # log 每笔 = (tag, usd, 铲, 附带钻, 累计$)；bought = 已买过的 PackID 集合
    # （2026-09-21 补：纪念卡/成就档这类「买了哪些包」的问题要靠它，别再另写一套模拟）
    return dict(spent=spent, sh=total_sh, paid=paid_sh, lvl=lvl, gem=gem,
                log=list(log), bought=set(bought), rech_sh=rech_sh)


if __name__ == '__main__':
    budgets = [float(a) for a in sys.argv[1:] if not a.startswith('--')] or [1000.0]
    print('口径：礼包附带钻 %s；VIP点数始终不计价'
          % ('计入' if COUNT_PACK_GEM else '✘ 不计入'))
    res = [run(b) for b in budgets]
    if len(res) > 1:
        print()
        print('=== 汇总 ===')
        print('%-10s %-11s %-10s %-9s %-9s %s' % ('预算$', '实付$', '铲子', '到第N关', '铲/$', 'ROI'))
        for b, r in zip(budgets, res):
            print('%-10s %-11s %-10s %-9s %-9.2f %.2fx'
                  % ('{:,.0f}'.format(b), '{:,.2f}'.format(r['spent']), '{:,}'.format(int(r['sh'])),
                     r['lvl'], r['paid'] / r['spent'], r['gem'] / GPU / r['spent']))
