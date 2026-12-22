# -*- coding: utf-8 -*-
"""按「实扣」重算下一轮扣回（用户 10-27：所有内容汇总一个 MR，按实扣审一遍再看要不要重算）。只读数仓，产出名单 CSV。
口径：
  应扣总额 = 回收勋章数 × 75（只算按 100 钻/个领了补钻的人）
  已实扣   = 数仓 Item_1002 reason cfg:apply:recycle / cfg:cap:recycle（10-26 18:00 起）
  入账状态（只看已上线批次 3、4）：
    已落地 = 实扣 ≥ 已出表；挂欠账（旧逻辑入账余额不够）本轮排除——欠账未清前会继续吞新到账钻石，再出表会叠加超扣
    未入账 = 其余（还没登录 / v4 还没入账）→ 本轮不出，避免和待入账批次重复
  本轮 = 已落地且 还欠(应扣−实扣) > 0 的人；Val = min(还欠, 当前余额)（保险：热更若配置先于代码生效也不挂欠账），并带 Arg2:[1]
用法：python build_round.py <版本号>  → 本轮名单_v<N>.csv
"""
import collections, csv, io, sys
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql

VER = sys.argv[1]
LIVE = tuple(sys.argv[sys.argv.index('--live') + 1].split(',')) if '--live' in sys.argv else ('3', '4', '5', '6')
FULL = '--full' in sys.argv   # 封顶代码已上线(10-27 11:45)：Val 写全额还欠，执行时服务端按持有量封顶
led = list(csv.DictReader(io.open('扣除台账.csv', encoding='utf-8-sig')))
billed = collections.Counter(); per = collections.defaultdict(collections.Counter)
for r in led:
    if r['VersionID'] in LIVE:
        billed[r['玩家UID']] += int(r['扣钻']); per[r['玩家UID']][r['VersionID']] += int(r['扣钻'])

rec = {r['user_id']: (int(r['m']), r['sid']) for r in execute_sql("""SELECT user_id, max(server_id) sid, sum(change_count) m FROM v1090.ods_user_asset
  WHERE asset_id='Item_1235' AND reason_id='item_op_activity_close_item_recycle' AND partition_date>='2026-10-26' GROUP BY 1""", 'TRINO_HF')}
claims = collections.defaultdict(list)
for r in execute_sql("""SELECT user_id, change_count c FROM v1090.ods_user_asset WHERE asset_id='Item_1002'
  AND reason_id='item_op_activity_close_item_recycle_replace' AND partition_date>='2026-10-26'""", 'TRINO_HF'):
    claims[r['user_id']].append(int(r['c']))
got = {r['user_id']: int(r['n']) for r in execute_sql("""SELECT user_id, sum(change_count) n FROM v1090.ods_user_asset WHERE partition_date>='2026-10-26'
  AND created_at>=timestamp '2026-10-26 18:00:00' AND asset_id='Item_1002' AND reason_id IN ('cfg:apply:recycle','cfg:cap:recycle') GROUP BY 1""", 'TRINO_HF')}
# 各批上线时刻（服务端热更生效）。☠10-28：原先只用固定 11:45 判「已落地」，v6 上线后 v6 的人会被当成已扣满再出一遍表 ⇒ 重复扣。
# 改为：玩家最后一次 cfg:cap 事件晚于「他所在最新批次」的上线时刻，才算各批都落地。新批合入后在这里补一行。
LIVE_AT = {'3': '2026-10-27 11:45:00', '4': '2026-10-27 11:45:00', '5': '2026-10-27 11:45:00', '6': '2026-10-28 10:30:00'}   # v6 MR 09:40 合，热更实际生效≈10:30（首条 v6 扣回 10:30:57）
lastcap = {r['user_id']: str(r['t'])[:19] for r in execute_sql("""SELECT user_id, max(created_at) t FROM v1090.ods_user_asset WHERE partition_date>='2026-10-27'
  AND created_at>=timestamp '2026-10-27 11:45:00' AND asset_id='Item_1002' AND reason_id='cfg:cap:recycle' GROUP BY 1""", 'TRINO_HF')}
capseen = {u for u, t in lastcap.items() if per[u] and t >= max(LIVE_AT[v] for v in per[u])}
# GM cleardebt 1002 清过欠账的人（数仓看不到清账，实扣 < 出表会一直像「挂欠账」）⇒ 视为已落地，还欠按实扣重算，下批封顶模式再扣
gmclear = {r['玩家UID'] for r in csv.DictReader(io.open('清欠账名单_v3v4.csv', encoding='utf-8-sig'))}
capseen |= gmclear
bal = {r['user_id']: int(r['balance']) for r in execute_sql("""WITH x AS (SELECT user_id, balance, row_number() OVER (PARTITION BY user_id ORDER BY created_at DESC) rn
  FROM v1090.ods_user_asset WHERE partition_date>='2026-10-20' AND asset_id='Item_1002' AND balance IS NOT NULL) SELECT user_id, balance FROM x WHERE rn=1""", 'TRINO_HF')}
last = execute_sql("SELECT max(created_at) t FROM v1090.ods_user_asset WHERE partition_date>='2026-10-26' AND asset_id='Item_1002'", 'TRINO_HF')[0]['t']

st = collections.Counter(); out = []; skipped = collections.Counter()
for u, (m, sid) in rec.items():
    if m <= 0 or m * 100 not in claims.get(u, []):
        continue                                  # 没按 100 钻领（未领 / 25 钻正常回收）
    owe_total = m * 75; g = got.get(u, 0); b = billed.get(u, 0)
    if g > owe_total:
        st['❌实扣超过勋章×75'] += 1
    if u in capseen:
        st['热更后登录过(各批已全部执行)'] += 1      # 11:45 后登录会一次性执行所有未执行批次
    elif b and g < b:
        # 封顶代码上线后才合入的批次（v6 起）不会挂欠账，没落地只能是还没登录
        partial_old = g > 0 and not (per[u]['4'] and g == per[u]['3']) and \
            not any(LIVE_AT[v] > '2026-10-27 11:45:00' for v in per[u])
        if not partial_old:
            st['未入账（等前批先入账）'] += 1; continue
        st['挂欠账（本轮排除，GM 清欠账后再算）'] += 1; continue   # 欠账没清前会继续吞新到账钻石，再出表=叠加超扣
    elif b:
        st['已扣满出表值'] += 1
    else:
        st['从未出过表'] += 1
    owe = owe_total - g
    if owe <= 0:
        st['已扣满应扣总额'] += 1; continue
    v = owe if FULL else min(owe, bal.get(u, 0))
    if v <= 0:
        skipped['余额为 0，本轮不扣'] += 1; continue
    out.append((u, sid, m, owe_total, g, owe, v))
out.sort(key=lambda r: -r[6])
fn = '本轮名单_v%s.csv' % VER
with io.open(fn, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['玩家UID', '服务器', '勋章数', '应扣总额', '已实扣', '还欠', '本轮扣(余额封顶)' if not FULL else '本轮扣(全额,执行时封顶)']); w.writerows(out)
print('数仓截至', last)
print('入账状态:', dict(st), '| 跳过:', dict(skipped))
print('本轮 %d 人，还欠合计 %d，本轮扣合计 %d → %s' % (len(out), sum(r[5] for r in out), sum(r[6] for r in out), fn))
