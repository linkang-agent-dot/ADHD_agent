# 作差补「7233 设值覆盖掉的订单」：对 7233 名单里每人，取 [北京 17:58:58(fix_02 数仓截至), 该人设值执行时刻) 的白名单订单，
# 排除 --exclude 台账里已算过的 order_id，按人求和 → addsubactivityprogress [活动id, 65301, 差, "false"]。只生成不执行。
# 用法：python build_tail_fix.py <tag> [--exclude 台账.csv ...]    （tag=fix_03 / fix_04）
import json, csv, io, subprocess, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
tag = sys.argv[1]; excl = set()
if '--exclude' in sys.argv:
    for f in sys.argv[sys.argv.index('--exclude') + 1:]: excl |= {r['order_id'] for r in csv.DictReader(open(f, encoding='utf-8-sig'))}
Q = r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py'
S93 = open('servers_93.txt').read().split(','); wl = json.load(open('whitelist_100657.json')); inl = lambda xs: ','.join("'%s'" % x for x in xs)
T0 = '2026-11-13 17:58:58'
r = subprocess.run([sys.executable, Q, '--datasource', 'TRINO_HF', '--limit', '200000', '--sql',
    f"SELECT order_id, server_id, user_id, iap_id, pay_count, created_at FROM v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-14' AND pay_status=1 AND created_at > TIMESTAMP '{T0}' AND created_at < TIMESTAMP '2026-11-13 21:40:00' AND server_id IN ({inl(S93)}) AND iap_id IN ({inl(wl)})"], capture_output=True)
data = json.loads(r.stdout.decode('utf-8', 'replace'))['data']
mx = subprocess.run([sys.executable, Q, '--datasource', 'TRINO_HF', '--sql', "SELECT max(created_at) mx FROM v1090.ods_user_order WHERE partition_date IN ('2026-11-13','2026-11-14')"], capture_output=True)
cut = json.loads(mx.stdout.decode())['data'][0]['mx']
def rd(f): return list(csv.reader(io.StringIO(subprocess.check_output(['git', '-C', 'C:/x3-project', 'show', 'origin/master:gdconfig/tsv/' + f]).decode('utf-8', 'replace')), delimiter='\t'))
pack = {x[0]: x for x in rd('Pack__Pack.tsv') if x and x[0].isdigit()}; price = {x[0]: x for x in rd('Pack__PackPrice.tsv') if x and x[0].isdigit()}
def pts(p):
    pr = pack.get(p, [''] * 9)[7].strip(); return int(price[pr][5]) if pr in price and price[pr][5].strip() else 0
rows = json.load(open('gm_addsub_7233与超哥7234-7365.json', encoding='utf-8'))
bj = lambda hms: '2026-11-13 %02d:%s' % ((int(hms[:2]) + 8) % 24, hms[3:])
setv = {r['uid']: (r['server'], r['args'][0], bj(r['exec'])) for r in rows if r['op'] == 7233}
add = collections.Counter(); led = []; seen = set()
for o in data:
    u = o['user_id']
    if o['order_id'] in seen or o['order_id'] in excl or u not in setv: continue
    seen.add(o['order_id'])
    if o['created_at'][:19] >= setv[u][2]: continue          # 设值之后的订单活动自己计入，不补
    v = pts(o['iap_id']) * int(o.get('pay_count') or 1); add[u] += v
    led.append([o['order_id'], o['server_id'], u, o['iap_id'], o.get('pay_count'), v, o['created_at'][:19], setv[u][2]])
with open(f'{tag}_orders_ledger.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['order_id', 'server_id', 'user_id', 'iap_id', 'pay_count', 'points', 'created_at_bj', 'set_exec_bj']); w.writerows(led)
with open(f'{tag}_GM作差补_未执行.txt', 'w', encoding='utf-8') as f:
    f.write(f'# [{tag}] 补 7233 设值覆盖掉的订单：北京 ({T0}, 各人设值执行时刻)，数仓截至 {cut}；排除台账 {sorted(sys.argv[sys.argv.index("--exclude")+1:]) if "--exclude" in sys.argv else []}\n')
    f.write('# 只用「加」(isSet=false)，不要再用「设」：再设会把设值之后玩家新买的订单覆盖掉。只生成未执行，由用户发。\n')
    f.write(f'# {len(add)} 人，共 {sum(add.values())} 分\n')
    for u in sorted(add, key=lambda u: (int(setv[u][0]), u)):
        f.write(json.dumps({"serverIds": setv[u][0], "cmd": "addsubactivityprogress", "playerIds": u, "args": [setv[u][1], "65301", str(add[u]), "false"]}) + '\n')
print(tag, 'dw cut', cut, 'players', len(add), 'points', sum(add.values()), dict(add))
# ---- 自检（用户 11-13「就是不要走设定值」）：不得出现 "true"；差值 >0；差值 ≤ 该玩家台账订单积分 ----
txt = open(f'{tag}_GM作差补_未执行.txt', encoding='utf-8').read()
assert 'true' not in txt.lower(), '出现 true（设值）'
ledpts = collections.Counter()
for l in led: ledpts[l[2]] += l[5]
for ln in txt.splitlines():
    if not ln.startswith('{'): continue
    j = json.loads(ln); v = int(j['args'][2])
    assert j['cmd'] == 'addsubactivityprogress' and j['args'][3] == 'false' and j['args'][1] == '65301', ln
    assert 0 < v <= ledpts[j['playerIds']], ('差值越界', ln, ledpts[j['playerIds']])
print('自检通过：无 true；全部 isSet=false；差值>0 且 ≤ 台账订单积分')
