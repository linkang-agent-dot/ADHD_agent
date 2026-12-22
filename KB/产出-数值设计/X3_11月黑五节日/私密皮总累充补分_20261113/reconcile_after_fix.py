# 7233（设值,13:36 UTC）+ 超哥 7234~7365（+X,12:43~13:16 UTC）之后，推算每人 65301 当前进度 vs 真值。只读。
# 推算：在 7233 名单里 → 当前 = 设值 + 设值执行后(北京)的白名单订单；只在超哥名单 → 当前 = X + 任务启动后(≥北京14:54:24)订单；都不在 → 当前 = 开启后订单（开启前的丢了）。
import json, csv, io, subprocess, sys, collections, datetime
sys.stdout.reconfigure(encoding='utf-8')
Q = r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py'
S93 = open('servers_93.txt').read().split(','); wl = json.load(open('whitelist_100657.json'))
inl = lambda xs: ','.join("'%s'" % x for x in xs)
r = subprocess.run([sys.executable, Q, '--datasource', 'TRINO_HF', '--limit', '200000', '--sql',
    f"SELECT order_id, server_id, user_id, iap_id, pay_count, created_at FROM v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-14' AND pay_status=1 AND created_at >= TIMESTAMP '2026-11-13 08:00:00' AND server_id IN ({inl(S93)}) AND iap_id IN ({inl(wl)})"], capture_output=True)
data = json.loads(r.stdout.decode('utf-8', 'replace'))['data']; cut = max(o['created_at'] for o in data)
def rd(f): return list(csv.reader(io.StringIO(subprocess.check_output(['git', '-C', 'C:/x3-project', 'show', 'origin/master:gdconfig/tsv/' + f]).decode('utf-8', 'replace')), delimiter='\t'))
pack = {x[0]: x for x in rd('Pack__Pack.tsv') if x and x[0].isdigit()}; price = {x[0]: x for x in rd('Pack__PackPrice.tsv') if x and x[0].isdigit()}
def pts(p):
    pr = pack.get(p, [''] * 9)[7].strip(); return int(price[pr][5]) if pr in price and price[pr][5].strip() else 0
orders = collections.defaultdict(list); seen = set(); srv = {}
for o in data:
    if o['order_id'] in seen: continue
    seen.add(o['order_id']); orders[o['user_id']].append((o['created_at'][:19], pts(o['iap_id']) * int(o.get('pay_count') or 1))); srv[o['user_id']] = o['server_id']
rows = json.load(open('gm_addsub_7233与超哥7234-7365.json', encoding='utf-8'))
bj = lambda hms: '2026-11-13 %02d:%s' % ((int(hms[:2]) + 8) % 24, hms[3:])   # UTC 时分秒 → 北京
setv = {r['uid']: (int(r['args'][2]), bj(r['exec'])) for r in rows if r['op'] == 7233}
yao = {r['uid']: (int(r['args'][2]), bj(r['exec'])) for r in rows if r['op'] != 7233}
TC = '2026-11-13 14:54:24'
users = set(orders) | set(setv) | set(yao)
out = []; cnt = collections.Counter()
for u in users:
    od = orders.get(u, []); truth = sum(v for t, v in od)
    if u in setv:
        val, t = setv[u]; cur = val + sum(v for tt, v in od if tt >= t); how = '7233设值'
        # 超哥 add 在设值之前、被覆盖；那段时间峰值（可能领奖）：
        peak = (yao[u][0] + sum(v for tt, v in od if TC <= tt < yao[u][1])) if u in yao else None
    elif u in yao:
        val, t = yao[u]; cur = val + sum(v for tt, v in od if tt >= TC); how = '仅超哥+X'; peak = None
    else:
        cur = sum(v for tt, v in od if tt >= TC); how = '都没补'; peak = None
    d = cur - truth; c = '刚好' if d == 0 else ('多补' if d > 0 else '少补')
    if truth == 0 and cur == 0: continue
    cnt[(how, c)] += 1
    out.append([srv.get(u, (rows and '')), u, how, truth, cur, d, c, peak if peak is not None else '', 'Y' if max(cur, peak or 0) >= 8000 else ''])
out.sort(key=lambda x: (x[6] != '多补', x[6] != '少补', x[5]))
with open('reconcile_01_当前vs真值.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['server_id', 'user_id', '补法', f'真值(数仓截至{cut})', '推算当前进度', '差(当前-真值)', '类', '超哥add后设值前峰值', '是否到过8000档']); w.writerows(out)
print('dw cut', cut); print(dict(cnt))
for c in ('多补', '少补'):
    xs = [x for x in out if x[6] == c]; print(c, len(xs), 'sum', sum(x[5] for x in xs), 'top', [(x[1], x[2], x[5]) for x in sorted(xs, key=lambda x: abs(x[5]), reverse=True)[:6]])
print('ever>=8000', [x[:6] for x in out if x[8]])
print('超哥 only (not in 7233):', [(u, yao[u][0]) for u in yao if u not in setv])
print('7233 but not 超哥:', len([u for u in setv if u not in yao]))
