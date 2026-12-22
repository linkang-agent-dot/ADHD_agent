# 等数仓追过 Tc（北京 14:54:24）后生成增量 inc1：[13:57:12, Tc)，排除 full 台账。只生成，不发 GM。
import subprocess, json, time, sys
Q = r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py'
TC = '2026-11-13 14:54:24'
for i in range(30):
    r = subprocess.run([sys.executable, Q, '--datasource', 'TRINO_HF', '--sql',
        "SELECT max(created_at) mx FROM v1090.ods_user_order WHERE partition_date='2026-11-13'"], capture_output=True)
    try: mx = json.loads(r.stdout.decode('utf-8','replace'))['data'][0]['mx']
    except Exception: mx = ''
    print(time.strftime('%H:%M:%S'), 'dw max', mx, flush=True)
    if mx and mx[:19] > '2026-11-13 15:10:00': break      # 多留 15 分钟余量，等晚到的订单落库
    time.sleep(600)
else:
    print('TIMEOUT'); sys.exit(1)
subprocess.run([sys.executable, 'pull_orders.py', '2026-11-13 13:57:12', TC, 'inc1_orders.txt'], capture_output=True)
subprocess.run([sys.executable, 'calc_gm.py', 'inc1', 'inc1_orders.txt', '2026-11-13 13:57:12', TC, '--exclude', 'full_orders_ledger.csv'])
