"""X3 积分通行证（ActvBattlePassScore）逐轨 ROI 下限横比。

用法: python -I x3_bp_track_roi.py [BP_ID ...]     # 不给 ID 则列出全部 IsOn=1 的 BP
口径: 各轨全部等级奖励按 x3_pack_rate_compare.py 的 UNIT 锚折钻（1 USD = 500 钻），
      没有锚的道具按 0 计并列出名字 ⇒ 结果是 ROI 下限；各轨单算，不叠加。
12-10 实测基准见 S1纪念册_礼包方案v1 §8.4：主流节日模板 高级 5.8x / 至尊 7.9x。
"""
import collections, csv, os, re, sys

TSV = r"C:/x3-project/gdconfig/tsv"
UNIT_SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "x3_pack_rate_compare.py")
PRICE = {'101': .99, '102': 1.99, '103': 2.99, '105': 4.99, '107': 9.99, '111': 19.99,
         '112': 29.99, '113': 39.99, '114': 49.99, '116': 49.99, '115': 99.99}


def T(name):
    return list(csv.reader(open(os.path.join(TSV, name), encoding='utf-8'), delimiter='\t'))


def main(want):
    ns = {}
    exec(re.search(r'UNIT = \{.*?\n\}', open(UNIT_SRC, encoding='utf-8').read(), re.S).group(0), ns)
    U = ns['UNIT']
    for i in range(51001, 51100):
        U.setdefault(str(i), 1000)
    R = collections.defaultdict(list)
    for r in T('Reward__Reward.tsv')[6:]:
        if len(r) > 6 and r[1]:
            R[r[1]].append((r[3], int(r[5] or 0), int(r[6] or r[5] or 0)))
    names = {r[0]: r[1] for r in T('Item__Item.tsv') if r and r[0].isdigit()}
    packs = {r[0]: r for r in T('Pack__Pack.tsv') if r}
    bpr = T('ActvBattlePassScore__BattlePassScoreReward.tsv')[6:]
    for bp in T('ActvBattlePassScore__BattlePassScore.tsv')[6:]:
        if not bp or not bp[0].isdigit() or (want and bp[0] not in want) or (not want and bp[2] != '1'):
            continue
        rows = [x for x in bpr if len(x) > 7 and x[1] == bp[5]]
        pids = bp[4].split('|')
        prices = [PRICE.get(packs[p][7], 0) if p in packs else 0 for p in pids]
        print(f"\n{bp[0]} {bp[1][:30]} | {len(rows)}级 | 价 {prices} | 买级 {rows[0][7] if rows else ''}钻")
        for col, lab, price in ((4, '免费', 0), (5, '高级', prices[0] if prices else 0),
                                (6, '至尊', prices[-1] if prices else 0)):
            v, unv = 0, collections.Counter()
            for x in rows:
                for iid, a, b in R.get(x[col], []):
                    n = (a + b) / 2
                    if iid in U:
                        v += U[iid] * n
                    else:
                        unv[names.get(iid, iid)] += n
            roi = f"{v / 500 / price:.1f}x" if price else "-"
            print(f"   {lab}: {v:,.0f}钻 (${v / 500:.0f}) ROI≥{roi} | 未估值 {dict(unv.most_common(3))}")


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main(set(sys.argv[1:]))
