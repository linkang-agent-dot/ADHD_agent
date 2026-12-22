# -*- coding: utf-8 -*-
"""x3_voyage_coin_sim.py —— 大富翁(航海之路/ActvType=28)「$X 路径能拿多少活动券」蒙特卡洛模拟器

用途：券/代币这类**只从玩法内产出、没有直购锚**的活动货币，`x3_pack_rate_compare` 会直接
报「没有付费包锚」。这时要定价（例如集市里一件皮肤卖多少券），只能模拟：
$ → 礼包骰子 → 走格子 → 券。

用法：
  python x3_voyage_coin_sim.py [蒙特卡洛次数] [--recharge] [--repo C:/x3-project]
  （2026-09-23 默认仓已切 x3-project，读磁盘 gdconfig/tsv/；禁用老仓会被拒）
    --recharge = 这一期挂了罗盘累充(如周年 cid603 只绑 W1-W2)，不带则按无累充期算
  改期数/棋盘：simulate(island_group=..., oth_group=...)；周年 W1=5/105 W2=7/106 W3=8/107 W4=9/108

🔴 头号教训（2026-09-08 被用户当场纠正）：
   **商品池禁止手工凑，必须先跑 `x3_currency_channel_map.py <骰子道具ID>` 扫全渠道再建模。**
   我第一版手工只放了「连锁礼包+存钱罐+成就礼包」，漏掉 BP通行证/罗盘累充/拼图阶段奖，
   $200 路径算出 7,813 券；补全后是 11,824(无累充期)~13,358(有累充期)，**低估 52~71%**。
   漏得最狠的是 BP：至尊通行证 $19.99 → 128 罗盘 = **6.4 骰/$**，
   比连锁礼包(2.0)和存钱罐(2.25)高 3 倍，是玩家最优路径的第一站，漏了整个模型就偏。

☠ 另外三个坑：
 1. **存钱罐要真投出 N 个 6 点**(PiggyBankNeedCount 10/20/30)才解锁。低预算下骰子不够，
    「存钱罐优先」策略反而更差（券/$ 更高但钱花不出去，实花只 $107/$200）。最优是走连锁全链。
 2. **珍珠贝进度奖超过最后一档后无限续发**（按最后两档间隔 108-98=10 递推），
    不是「132 罗盘上限」——按上限算会低估长线返还。
 3. **累充是白送**：花在任何渠道的钱都自动计入累充进度，建模时不能当成一笔额外开销。
    ActvTask.Count 单位=Points=USD×10（周年 cid603：$10/$40/$100/$200 → 8/25/46/70，累计 149）。

✅ 自校验方法：`券总数 ÷ (圈数 × 格数 ÷ 3.5)` 应该等于「逐岛权重手算的每步券期望」
   （周年四期棋盘都是 13.88 券/骰）。对不上就是走格子或事件抽奖那段建错了。

⏳ 待校准：2026-09-08 用户在自己号上实测「买礼包跑几轮 = 25,000 券」，对应本模型约 $450。
   拿到他的订单流水后要回来校准；若实花明显低于 $450，说明仍有渠道没进池。
"""
import csv, random, sys, os, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）
REPO = RR.DEFAULT_REPO
ARGS = None
if __name__ == '__main__':
    # 表在模块加载时就读，所以 CLI 要先于读表解析（被 import 时不解析，沿用默认仓）
    import argparse
    _ap = argparse.ArgumentParser(description='大富翁(航海之路)「$X 路径能拿多少活动券」蒙特卡洛')
    _ap.add_argument('runs', nargs='?', type=int, default=400, help='蒙特卡洛次数（默认 400）')
    _ap.add_argument('--recharge', action='store_true', help='计入累充返还')
    _ap.add_argument('--repo', default=RR.DEFAULT_REPO, help='x3-project 仓根/worktree（默认 %(default)s）')
    ARGS = _ap.parse_args()
    REPO = ARGS.repo
GD = RR.gdconfig_dir(REPO)   # 拒老仓；返回下面有 tsv/ 的 gdconfig 目录


def L(name):
    with open(os.path.join(GD, 'tsv', name + '.tsv'), encoding='utf-8') as f:
        return list(csv.reader(f, delimiter='\t'))


ISL, EV = L('ActvVoyage__ActvVoyageIsland'), L('ActvVoyage__ActvVoyageEvent')
PRG, OTH = L('ActvVoyage__ActvVoyageProgressReward'), L('ActvVoyage__ActvVoyageOtherReward')
RW = collections.defaultdict(list)
for _r in L('Reward__Reward')[6:]:
    _r = _r + [''] * 12
    if _r[1]:
        RW[_r[1]].append(_r)

COIN, DICE, PDICE = '1202', '1057', '1058'


def build_board(island_group):
    ev = collections.defaultdict(list)
    for r in EV[6:]:
        r = r + [''] * 10
        if r[1] and r[3] == '1' and r[6] and (r[2] or '') == '':   # 无级的"奖励道具"事件
            ev[r[1]].append((r[4], int(r[5] or 0), int(r[6])))
    board = []
    rows = [x for x in ISL[6:] if len(x) > 1 and x[1] == island_group]
    for r in sorted(rows, key=lambda x: int(x[2])):
        r = r + [''] * 12
        board.append((r[3], int(r[8] or 0), ev.get(r[7], [])))
    return board


def prg_tiers():
    t = []
    for r in PRG[6:]:
        r = r + [''] * 6
        if r[0].strip() and r[1] == '200':
            t.append((int(r[4]), r[2], int(r[3])))
    t.sort()
    return t


def lap_tiers(group):
    out = []
    for r in OTH[6:]:
        r = r + [''] * 6
        if len(r) > 2 and r[2] == group:
            d = sum(int(x[5] or 0) for x in RW.get(r[3], []) if x[3] == DICE)
            if d:
                out.append((int(r[4]), d))
    out.sort()
    return out


# ---- 商品池 ----
# ChainPack 463, PackDailyRefresh=1 每日刷新; (价格, 普通骰, 精准骰, 每日限购)
CHAIN = [(0.00, 1, 0, 1), (4.99, 8, 0, 1), (0.00, 2, 0, 1), (9.99, 16, 0, 1),
         (0.00, 4, 0, 1), (19.99, 32, 0, 1), (0.00, 8, 0, 1), (49.99, 80, 1, 1),
         (0.00, 20, 0, 1), (99.99, 160, 2, 5), (0.00, 40, 0, 1)]
PIGGY = [(19.99, 45, 10), (49.99, 113, 20), (99.99, 225, 30)]    # (价, 骰, 需要几个6)
ACHIEVE = [(1.99, 3, 3), (4.99, 9, 5), (9.99, 17, 10),
           (19.99, 35, 20), (49.99, 85, 30), (99.99, 170, 50)]   # (价, 骰, 解锁圈数)
DAILY_FREE_DICE = 1

# ---- 2026-09-08 补齐的旁挂渠道(用户指出漏了累充/BP/拼图) ----
# 巡游通行证 BP(2257 覆盖W1-W2 / 2258 覆盖W3-W4, 20级三轨) —— 效率全场最高
BP_FREE_DICE = 20                       # 免费轨, 白拿
BP_TIERS = [(9.99, 35), (19.99, 128)]   # 高级Pack130059→Adv轨 / 至尊Pack130060→Super轨
# 巡游拼图 阶段奖(4期合计120罗盘 -> 每期30), 白拿
PUZZLE_DICE = 30
# 罗盘累充 cid603(仅 W1-W2 期有; ActvTask.Count 单位=Points=USD×10)
RECHARGE_TIERS = [(10.0, 8), (40.0, 25), (100.0, 46), (200.0, 70)]


def pick(evs):
    tot = sum(w for _, _, w in evs)
    if tot <= 0:
        return None
    x = random.randrange(tot)
    for iid, cnt, w in evs:
        if x < w:
            return (iid, cnt)
        x -= w
    return None


def simulate(budget, days=7, island_group='9', oth_group='108', seed=None, precise_smart=True,
             has_recharge=False, buy_bp=True):
    if seed is not None:
        random.seed(seed)
    board = build_board(island_group)
    N = len(board)
    tiers, laps = prg_tiers(), lap_tiers(oth_group)
    legal = [i for i in range(N) if board[i][0] not in ('1', '3') and board[i][1] > 0]
    lw = [board[i][1] for i in legal]

    def place_shells(cur):
        while len(cur) < 4:
            c = random.choices(legal, weights=lw, k=1)[0]
            if c not in cur:
                cur.append(c)
        return cur

    shells = place_shells([])
    pos = coin = dice = pdice = lap = prg_cnt = prg_idx = prg_rep = six = 0
    spent = 0.0
    piggy_bought_today = False
    achieve_left = list(ACHIEVE)
    piggy_used_today = set()
    lap_done = set()
    log = collections.Counter()

    def buy(price, d, pd=0, tag=''):
        nonlocal spent, dice, pdice
        if spent + price > budget + 1e-9:
            return False
        spent += price
        dice += d
        pdice += pd
        log[tag] += 1
        return True

    # 旁挂渠道: BP 效率最高先买, 拼图与BP免费轨白拿
    dice += BP_FREE_DICE + PUZZLE_DICE
    log['bp_free+puzzle'] += 1
    if buy_bp:
        for pr, d in sorted(BP_TIERS, key=lambda x: -x[1] / x[0]):
            buy(pr, d, 0, 'bp_$%s' % pr)
    recharge_idx = 0

    for _day in range(days):
        if piggy_bought_today:
            six = 0                      # 买完才算: 跨天清零
        piggy_bought_today = False
        piggy_used_today = set()
        dice += DAILY_FREE_DICE
        # 连锁礼包: 免费档白拿, 付费档买得起就买(买了才解锁后面的免费档)
        ci = 0
        while ci < len(CHAIN):
            price, d, pd, lim = CHAIN[ci]
            if price == 0:
                dice += d
                log['chain_free'] += 1
                ci += 1
                continue
            ok = False
            for _ in range(lim):
                if buy(price, d, pd, 'chain_$%s' % price):
                    ok = True
                else:
                    break
            if not ok:
                break                    # 买不起 -> 链条卡住, 后面免费档也拿不到
            ci += 1
        # 走完当天所有骰子
        while dice > 0 or pdice > 0:
            if pdice > 0 and precise_smart:
                best, bs = 1, -1.0
                for s in range(1, 7):
                    t = (pos + s) % N
                    tw = sum(w for _, _, w in board[t][2]) or 1
                    e = sum(c * w for i, c, w in board[t][2] if i == COIN) / tw
                    sc = e + (500 if t in shells else 0) + (300 if s == 6 else 0)
                    if sc > bs:
                        bs, best = sc, s
                step = best
                pdice -= 1
            else:
                step = random.randint(1, 6)
                dice -= 1
            if step == 6:
                six += 1
            np_ = pos + step
            if np_ >= N:
                lap += 1
            pos = np_ % N
            got = pick(board[pos][2])
            if got:
                if got[0] == COIN:
                    coin += got[1]
                elif got[0] == PDICE:
                    pdice += got[1]
                elif got[0] == DICE:
                    dice += got[1]
            if pos in shells:            # 珍珠贝
                shells.remove(pos)
                prg_cnt += 1
                shells = place_shells(shells)
                while prg_idx < len(tiers) and prg_cnt >= tiers[prg_idx][0]:
                    _, iid, cnt = tiers[prg_idx]
                    if iid == DICE:
                        dice += cnt
                    elif iid == COIN:
                        coin += cnt
                    prg_idx += 1
                if prg_idx >= len(tiers) and len(tiers) >= 2:
                    gap = tiers[-1][0] - tiers[-2][0]
                    _, iid, cnt = tiers[-1]
                    while prg_cnt >= tiers[-1][0] + gap * (prg_rep + 1):
                        prg_rep += 1
                        if iid == DICE:
                            dice += cnt
                        elif iid == COIN:
                            coin += cnt
            for need, d in laps:         # 圈数阶段奖
                if lap >= need and need not in lap_done:
                    lap_done.add(need)
                    dice += d
            for item in list(achieve_left):   # 成就礼包(按圈解锁, 一次性)
                price, d, need = item
                if lap >= need and buy(price, d, 0, 'achieve_$%s' % price):
                    achieve_left.remove(item)
            if has_recharge:                              # 罗盘累充: 花过的钱自动计入
                while recharge_idx < len(RECHARGE_TIERS) and spent >= RECHARGE_TIERS[recharge_idx][0] - 1e-9:
                    dice += RECHARGE_TIERS[recharge_idx][1]
                    log['recharge'] += 1
                    recharge_idx += 1
            for k, (price, d, need) in enumerate(PIGGY):   # 存钱罐(日刷, 需投出N个6)
                if k not in piggy_used_today and six >= need and buy(price, d, 0, 'piggy_$%s' % price):
                    piggy_used_today.add(k)
                    piggy_bought_today = True
    return dict(coin=coin, spent=round(spent, 2), lap=lap, shells=prg_cnt, six=six, log=log)


if __name__ == '__main__':
    runs = ARGS.runs
    budgets = [0, 20, 50, 100, 150, 200, 300, 500, 1000]
    HAS_RECHARGE = ARGS.recharge
    print('%6s %8s %9s %8s %7s %8s' % ('预算', '实花', '券', '券/$', '圈', '珍珠贝'))
    res = {}
    for b in budgets:
        acc = collections.defaultdict(float)
        for i in range(runs):
            r = simulate(b, seed=1000 + i, has_recharge=HAS_RECHARGE)
            for k in ('coin', 'spent', 'lap', 'shells'):
                acc[k] += r[k]
        for k in acc:
            acc[k] /= runs
        res[b] = acc
        print('$%5d %8.2f %9.0f %8.1f %7.0f %8.0f'
              % (b, acc['spent'], acc['coin'], acc['coin'] / max(acc['spent'], 1), acc['lap'], acc['shells']))
    a = res[200]
    print('\n== $200 路径 ==  券 %.0f   券/$ %.1f' % (a['coin'], a['coin'] / a['spent']))
    r = simulate(200, seed=7, has_recharge=HAS_RECHARGE)
    print('购买明细(单次样本):', dict(r['log']))
