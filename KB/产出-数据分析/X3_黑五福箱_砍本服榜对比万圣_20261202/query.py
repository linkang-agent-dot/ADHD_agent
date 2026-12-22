# 取数：python -X utf8 query.py  （需环境变量 DATAIN_API_KEY；只读）
# 服清单/窗口/SKU 完全复用 X3_黑五第一轮福箱_互动触达与榜收入_20261123 的 bf_/hw_ SQL
import sys, json, re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8')
R = Path(__file__).parent
sys.path.insert(0, r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
SRC = Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_黑五第一轮福箱_互动触达与榜收入_20261123')

def servers(label):
    s = (SRC / f'{label}_payments.sql').read_text(encoding='utf-8')
    return re.search(r'IN \(([\d,]+)\) GROUP BY', s).group(1)

P = {
 'bf': dict(a='2026-11-13 08:00:00', b='2026-11-23 08:00:00', key='Item_1242',
            sku=[212140,212142,212144,212146,212148,212150,130109,130110,130111,130112,130113,130114,130115]),
 'hw': dict(a='2026-10-16 15:46:00', b='2026-10-26 08:00:00', key='Item_1234',
            sku=[212002,212004,212006,212008,212010,212012,130086,130087,130088,130089,130090,130084,130085]),
}

def jobs():
    j = {}
    for lb, p in P.items():
        sv = servers(lb); a, b = p['a'], p['b']
        win = f"partition_date BETWEEN '{a[:10]}' AND '{b[:10]}' AND created_at>=TIMESTAMP '{a}' AND created_at<TIMESTAMP '{b}' AND try_cast(server_id AS integer) IN ({sv})"
        ids = ','.join(f"'{i}'" for i in p['sku'])
        j[f'{lb}_payments'] = f"SELECT user_id,max(server_id) sid,sum(pay_price) game_rev,sum(CASE WHEN iap_id IN ({ids}) THEN pay_price ELSE 0 END) box_rev,count_if(iap_id IN ({ids})) box_orders FROM iceberg.v1090.ods_user_order WHERE pay_status=1 AND {win} GROUP BY 1"
        j[f'{lb}_opens'] = f"SELECT user_id,max(server_id) sid,sum(change_count) opens FROM iceberg.v1090.ods_user_asset WHERE {win} AND asset_id='{p['key']}' AND change_type='2' AND reason_id='activity_crafting' GROUP BY 1"
        # R级固定档：活动开始前全历史累计 pay_price（must_check 11-24：分R一律用固定档=段前累计）
        j[f'{lb}_prior'] = f"SELECT user_id,sum(pay_price) prior_rev FROM iceberg.v1090.ods_user_order WHERE pay_status=1 AND partition_date<='{a[:10]}' AND created_at<TIMESTAMP '{a}' AND user_id IN (SELECT DISTINCT user_id FROM iceberg.v1090.ods_user_order WHERE pay_status=1 AND {win}) GROUP BY 1"
        # 开箱人的段前累计（含窗口内零付费开箱者，用于头部/门槛人群）
        j[f'{lb}_opener_prior'] = f"SELECT user_id,sum(pay_price) prior_rev FROM iceberg.v1090.ods_user_order WHERE pay_status=1 AND partition_date<='{a[:10]}' AND created_at<TIMESTAMP '{a}' AND user_id IN (SELECT DISTINCT user_id FROM iceberg.v1090.ods_user_asset WHERE {win} AND asset_id='{p['key']}' AND change_type='2' AND reason_id='activity_crafting' AND change_count>0) GROUP BY 1"
    return j

def run(name, sql):
    (R/'sql'/(name+'.sql')).write_text(sql, encoding='utf-8')
    rows = execute_sql(sql, 'TRINO_HF') or []
    (R/'data'/(name+'.json')).write_text(json.dumps(rows, ensure_ascii=False, default=str), encoding='utf-8')
    print(name, 'rows=', len(rows), flush=True)

if __name__ == '__main__':
    only = sys.argv[1:]
    with ThreadPoolExecutor(3) as ex:
        fs = [ex.submit(run, n, s) for n, s in jobs().items() if not only or n in only]
        for f in fs:
            try: f.result()
            except Exception as e: print('ERROR', e)
