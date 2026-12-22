# -*- coding: utf-8 -*-
"""被扣钻玩家的朗姆酒券补偿名单（用户 10-26 定）。
- 勋章数 = ceil(实际扣钻 / 75)（余额封顶的人按实扣）
- 张数 = ceil(勋章数 / 300)，不足按 1 张
- 超过 80 张的人：按原始张数线性映射到 80~100（最多者 100），既封顶又拉开差距，且扣得多的不会比扣得少的拿得少
扣钻来源：--actual 用数仓实扣（reason cfg:apply:recycle，热更后才有）；缺省用台账出表值。
用法：python build_comp_mail.py [--version 3] [--actual]   → 补偿邮件/朗姆酒券补偿_v<N>.csv（X3 导入格式 GBK 无表头）
"""
import collections, csv, io, math, os, sys

CAP_LO, CAP_HI = 80, 100
ver = sys.argv[sys.argv.index('--version') + 1] if '--version' in sys.argv else '3'
ALL = '--all-actual' in sys.argv   # 按人汇总全部批次的实扣，一人一行（10-27 起用这个，避免同一人跨批次重复补）
led = [r for r in csv.DictReader(io.open('扣除台账.csv', encoding='utf-8-sig')) if (ALL or r['VersionID'] == ver) and int(r['扣钻']) > 0]
amt = {}
for r in led: amt[r['玩家UID']] = amt.get(r['玩家UID'], 0) + int(r['扣钻'])
sid = {r['玩家UID']: r['服务器'] for r in led}
if '--actual' in sys.argv or ALL:
    sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
    from _datain_api import execute_sql
    inl = ','.join("'%s'" % u for u in amt)
    got = {g['user_id']: int(g['n']) for g in execute_sql(f"""SELECT user_id, sum(change_count) n FROM v1090.ods_user_asset
      WHERE partition_date>='2026-10-26' AND created_at>=timestamp '2026-10-26 18:00:00' AND asset_id='Item_1002'
      AND reason_id IN ('cfg:apply:recycle','cfg:cap:recycle') AND user_id IN ({inl}) GROUP BY 1""", 'TRINO_HF')}
    print('数仓已入账', len(got), '/', len(amt))
    amt = {u: (got[u] if ALL else min(got[u], amt[u])) for u in got}

raw = {u: math.ceil(math.ceil(a / 75) / 300) for u, a in amt.items()}
over = [r for r in raw.values() if r > CAP_LO]
lo, hi = (min(over), max(over)) if over else (0, 0)


def tickets(r):
    if r <= CAP_LO:
        return r
    return CAP_HI if hi == lo else CAP_LO + round((r - lo) * (CAP_HI - CAP_LO) / (hi - lo))


out = os.path.join('补偿邮件', '朗姆酒券补偿_全部实扣.csv' if ALL else '朗姆酒券补偿_v%s%s.csv' % (ver, '_实扣' if '--actual' in sys.argv else ''))
dist = collections.Counter()
tot = 0
with io.open(out, 'w', encoding='gbk', newline='') as f:
    for u, a in sorted(amt.items(), key=lambda x: -x[1]):
        n = tickets(raw[u])
        tot += n
        dist[min(n, 50)] += 1
        f.write('%s,%s,"[9201001*%d]",,,\r\n' % (sid[u], u, n))
print('%d 人，朗姆酒券合计 %d 张 → %s' % (len(amt), tot, out))
print('张数分布(50+合并):', sorted(dist.items()))
