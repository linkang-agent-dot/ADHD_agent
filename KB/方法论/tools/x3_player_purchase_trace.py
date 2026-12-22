# -*- coding: utf-8 -*-
"""玩家报「礼包买不了」一键取证：订单 + 礼包曝光(pack_view) + 金砖不足弹窗(gold_shortage) + 入口点击。

用法: python x3_player_purchase_trace.py <user_id> [--date 2026-11-24] [--from 12:00] [--to 13:00] [--pack 2801135]
判读: pack_view.seen state=buyable=按钮真渲染; gold_shortage.* 出现=金砖余额<价格(btn=cash/gobuy/close/none);
      同 iap 全服当天照常成交=个人问题非BUG。数仓 ETL 滞后 30~60min，结论写数据截止时间。
来源: 2026-11-24 玩家2670375 大富翁成就礼包案，见 memory reference_x3_datain_asset_query 末节。
"""
import argparse, json, sys
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql  # noqa: E402

NOISE = {'googleAid', 'adjustAid', 'idfa', 'ip_address', 'deviceId', 'quality', 'internetReachability',
         'res_version', 'open_udid', 'firebaseId', 'idfv', 'uniqueId', 'androidId', 'startup_exp', 'patchVersion'}


def q(sql):
    r = execute_sql(sql, 'TRINO_HF')
    if not isinstance(r, list):
        print('  [query error]', str(r)[:500])
        return []
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('user_id')
    ap.add_argument('--date', required=True, help='partition_date, e.g. 2026-11-24')
    ap.add_argument('--from', dest='t0', default='00:00')
    ap.add_argument('--to', dest='t1', default='23:59')
    ap.add_argument('--pack', help='iap/pack id to check all-server sales the same day')
    a = ap.parse_args()
    uid, d = a.user_id, a.date
    win = f"created_at BETWEEN TIMESTAMP '{d} {a.t0}:00' AND TIMESTAMP '{d} {a.t1}:59'"

    print(f'## orders {uid} {d}')
    for o in q(f"""SELECT o.created_at,o.iap_id,d.iap_id_name,o.pay_price,o.currency_type,o.token_balance
        FROM v1090.ods_user_order o LEFT JOIN v1090.dim_iap d ON o.iap_id=d.iap_id
        WHERE o.user_id='{uid}' AND o.pay_status=1 AND o.partition_date='{d}' ORDER BY o.created_at"""):
        print(' ', str(o['created_at'])[11:19], o['iap_id'], o['iap_id_name'], o['pay_price'], o['currency_type'], 'bal', o['token_balance'])

    print(f'## clicks {a.t0}-{a.t1} (pack_view / gold_shortage / Btn*Pack / web_charge-ish)')
    for c in q(f"""SELECT created_at,control_id,json_attrs FROM v1090.ods_pb_user_click
        WHERE user_id='{uid}' AND partition_date='{d}' AND {win}
          AND (control_id LIKE 'pack_view.%' OR control_id LIKE 'gold_shortage.%' OR control_id LIKE '%Pack%'
               OR lower(control_id) LIKE '%buy%' OR lower(control_id) LIKE '%pay%')
        ORDER BY created_at"""):
        try:
            j = {k: v for k, v in json.loads(c['json_attrs'] or '{}').items() if k not in NOISE}
        except Exception:
            j = {}
        keep = {k: j[k] for k in ('kind', 'packID', 'ui', 'state', 'cost', 'balance', 'btn') if k in j}
        print(' ', str(c['created_at'])[11:19], c['control_id'], keep)

    if a.pack:
        print(f'## all-server sales of {a.pack} on {d} by currency')
        for r in q(f"""SELECT currency_type,count(*) n,max(created_at) last FROM v1090.ods_user_order
            WHERE pay_status=1 AND iap_id='{a.pack}' AND partition_date='{d}' GROUP BY 1"""):
            print(' ', r)

    last = q(f"SELECT max(created_at) m FROM v1090.ods_pb_user_click WHERE partition_date='{d}'")
    print('## data cutoff (click table):', last[0]['m'] if last else '?')


if __name__ == '__main__':
    main()
