# 追加取数（12-02 用户追问腰部/头部）：python -X utf8 query2.py   只读
# ①每人×iap 窗口付费（服段限定，同 query.py 窗口）→ 归模块看钱流向
# ②跨期在场：万圣付费玩家在黑五窗口的付费（不限服）/登录天数；黑五付费玩家在万圣窗口同理
import sys, json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8')
R = Path(__file__).parent
sys.path.insert(0, str(R))
from query import P, servers, run

def win(p, sv=None):
    a, b = p['a'], p['b']
    w = f"partition_date BETWEEN '{a[:10]}' AND '{b[:10]}' AND created_at>=TIMESTAMP '{a}' AND created_at<TIMESTAMP '{b}'"
    return w + (f" AND try_cast(server_id AS integer) IN ({sv})" if sv else '')

def jobs():
    j = {}
    for lb, p in P.items():
        j[f'{lb}_user_iap'] = f"SELECT user_id,iap_id,sum(pay_price) rev,count(*) orders FROM iceberg.v1090.ods_user_order WHERE pay_status=1 AND {win(p, servers(lb))} GROUP BY 1,2"
    for src, dst in (('hw', 'bf'), ('bf', 'hw')):
        ps, pd = P[src], P[dst]
        ids = ','.join(f"'{i}'" for i in pd['sku'])
        j[f'xp_{src}_in_{dst}'] = f"""WITH u AS (SELECT DISTINCT user_id FROM iceberg.v1090.ods_user_order WHERE pay_status=1 AND {win(ps, servers(src))}),
o AS (SELECT user_id,sum(pay_price) rev,sum(CASE WHEN iap_id IN ({ids}) THEN pay_price ELSE 0 END) box FROM iceberg.v1090.ods_user_order WHERE pay_status=1 AND {win(pd)} AND user_id IN (SELECT user_id FROM u) GROUP BY 1),
l AS (SELECT user_id,count(DISTINCT date(created_at)) days FROM iceberg.v1090.ods_user_login WHERE {win(pd)} AND user_id IN (SELECT user_id FROM u) GROUP BY 1)
SELECT u.user_id,coalesce(o.rev,0) rev,coalesce(o.box,0) box,coalesce(l.days,0) login_days FROM u LEFT JOIN o ON u.user_id=o.user_id LEFT JOIN l ON u.user_id=l.user_id"""
    return j

if __name__ == '__main__':
    only = sys.argv[1:]
    with ThreadPoolExecutor(3) as ex:
        fs = [ex.submit(run, n, s) for n, s in jobs().items() if not only or n in only]
        for f in fs:
            try: f.result()
            except Exception as e: print('ERROR', str(e)[:500])
