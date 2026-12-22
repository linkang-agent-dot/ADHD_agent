# -*- coding: utf-8 -*-
"""万圣集市 101352 勋章 1235 回收多补（100 钻/个，应 25）—— 只扣「已领补钻邮件」的玩家，每个勋章扣 75 钻。
认定：回收补钻领取 reason=item_op_activity_close_item_recycle_replace 按道具拆行（钥匙/勋章各一行），
      某玩家有一行金额 == 勋章回收数×100 ⇒ 勋章那份已领。钥匙数==勋章数且只有一行的，无法区分 ⇒ 单列「待人工」不进扣除表。
用法：python build_debt_list.py   （重跑即刷新，热更前最后跑一次）
"""
import csv, io, os, sys, collections, datetime
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
HERE = os.path.dirname(os.path.abspath(__file__))
rec = execute_sql("""SELECT user_id, max(server_id) sid, sum(CASE WHEN asset_id='Item_1235' THEN change_count ELSE 0 END) m,
 sum(CASE WHEN asset_id='Item_1234' THEN change_count ELSE 0 END) k, min(created_at) t
 FROM v1090.ods_user_asset WHERE asset_id IN ('Item_1235','Item_1234') AND reason_id='item_op_activity_close_item_recycle'
 AND partition_date>='2026-10-26' GROUP BY 1""", 'TRINO_HF')
cl = execute_sql("""SELECT user_id, change_count c, created_at t FROM v1090.ods_user_asset WHERE asset_id='Item_1002'
 AND reason_id='item_op_activity_close_item_recycle_replace' AND partition_date>='2026-10-26'""", 'TRINO_HF')
claims = collections.defaultdict(list)
for r in cl: claims[r['user_id']].append(int(r['c']))
ok, amb, unclaimed = [], [], []
for r in rec:
    m, k = int(r['m']), int(r['k'])
    if m <= 0: continue
    cs = claims.get(r['user_id'], [])
    hit = cs.count(m * 100)
    row = {'玩家UID': r['user_id'], '服务器': r['sid'], '勋章回收数': m, '钥匙回收数': k,
           '已领补钻行': '|'.join(map(str, cs)), '扣回钻石(勋章×75)': m * 75, '回收时间': r['t']}
    if hit == 0: unclaimed.append(row)
    elif m == k and hit < 2: amb.append(row)
    else: ok.append(row)
def dump(name, rows):
    with io.open(os.path.join(HERE, name), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ['玩家UID']); w.writeheader(); w.writerows(rows)
ok.sort(key=lambda r: -r['勋章回收数'])
dump('扣除名单_已领.csv', ok); dump('待人工_钥匙勋章同数.csv', amb); dump('已回收未领.csv', unclaimed)
s = lambda rows, k: sum(r[k] for r in rows)
print(f"跑数时间 {datetime.datetime.now():%m-%d %H:%M}  回收流水最新 {max(r['t'] for r in rec)}")
print(f"已领→扣除: {len(ok)} 人 / 勋章 {s(ok,'勋章回收数'):,} 个 / 扣 {s(ok,'扣回钻石(勋章×75)'):,} 钻  最大单人 {ok[0]['扣回钻石(勋章×75)'] if ok else 0:,}")
print(f"待人工(钥匙=勋章数只领一行): {len(amb)} 人 / 勋章 {s(amb,'勋章回收数'):,}")
print(f"已回收未领: {len(unclaimed)} 人 / 勋章 {s(unclaimed,'勋章回收数'):,} 个（邮件仍会按 100 钻发）")
