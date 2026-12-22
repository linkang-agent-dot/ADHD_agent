# 重补方案（只生成不执行）：把每个受影响玩家 100657 的活动任务 65301 进度「设成」真值（幂等，不怕原补分落没落）。
# 真值 = 该玩家 [北京 11-13 08:00, 数仓最新) 全部白名单订单积分（含开启前 + 开启后，开启后那部分本来就会自然计入，设值会覆盖成同一个数）。
# GM：addsubactivityprogress [<该服15473雪花activityId>, "65301", "<真值>", "true"]（ActivityMeta.Gm.cs GMAddSubActivityProgress，isSet=true）
# ☠数仓滞后：截止点之后到执行前的新订单会被「设值」覆盖掉 ⇒ 执行后再按 [截止点, 执行时刻) 订单用 isSet=false 补一次增量（只补该窗口）。
import json, csv, io, subprocess, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
Q = r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py'
S93 = open('servers_93.txt').read().split(','); wl = json.load(open('whitelist_100657.json'))
inl = lambda xs: ','.join("'%s'" % x for x in xs)
r = subprocess.run([sys.executable, Q, '--datasource', 'TRINO_HF', '--limit', '100000', '--sql',
    f"SELECT order_id, server_id, user_id, iap_id, pay_count, created_at FROM v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-14' AND pay_status=1 AND created_at >= TIMESTAMP '2026-11-13 08:00:00' AND server_id IN ({inl(S93)}) AND iap_id IN ({inl(wl)})"], capture_output=True)
data = json.loads(r.stdout.decode('utf-8', 'replace'))['data']
def rd(f): return list(csv.reader(io.StringIO(subprocess.check_output(['git', '-C', 'C:/x3-project', 'show', 'origin/master:gdconfig/tsv/' + f]).decode('utf-8', 'replace')), delimiter='\t'))
pack = {x[0]: x for x in rd('Pack__Pack.tsv') if x and x[0].isdigit()}; price = {x[0]: x for x in rd('Pack__PackPrice.tsv') if x and x[0].isdigit()}
def pts(p):
    pr = pack.get(p, [''] * 9)[7].strip(); return int(price[pr][5]) if pr in price and price[pr][5].strip() else 0
TC = '2026-11-13 14:54:24'
seen = set(); tot = collections.Counter(); pre = collections.Counter(); srv = {}
for o in data:
    if o['order_id'] in seen: continue
    seen.add(o['order_id']); v = pts(o['iap_id']) * int(o.get('pay_count') or 1)
    tot[o['user_id']] += v; srv[o['user_id']] = o['server_id']
    if o['created_at'] < TC: pre[o['user_id']] += v
cut = max(o['created_at'] for o in data)
t = json.load(open('ticket15473.json', encoding='utf-8')); rs = t['responses']; rs = json.loads(rs) if isinstance(rs, str) else rs
snow = {y['serverId']: y['activityId'] for x in rs for y in json.loads(x['data'])}
users = sorted([u for u in pre if pre[u] > 0], key=lambda u: (int(srv[u]), u))
with open('fix_01_设值清单_未执行.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['server_id', 'user_id', '开启前应补(北京08:00~14:54:24)', '开启后自然计入(数仓)', '应有真值', 'activityId(15473)', 'GM'])
    for u in users:
        s = srv[u]; cmd = json.dumps({"serverIds": s, "cmd": "addsubactivityprogress", "playerIds": u, "args": [snow[s], "65301", str(tot[u]), "true"]})
        w.writerow([s, u, pre[u], tot[u] - pre[u], tot[u], snow[s], cmd])
with open('fix_02_GM设值_未执行.txt', 'w', encoding='utf-8') as f:
    f.write(f'# 100657 补分重做：设 65301 进度=真值（幂等）。只生成未执行。数仓截至 {cut}；执行后要再补 [截至点, 执行时刻) 的新订单（isSet=false）。\n# ☠先金丝雀 1 条（建议 2362928@2510 设 2350），让玩家/客服截图确认显示 2350，再批量。\n')
    for u in users:
        s = srv[u]; f.write(json.dumps({"serverIds": s, "cmd": "addsubactivityprogress", "playerIds": u, "args": [snow[s], "65301", str(tot[u]), "true"]}) + '\n')
print('dw cut', cut, '| players with pre-open points', len(users), '| total pre-open', sum(pre[u] for u in users), '| full-list players 197')
for u in ('2362928', '2439630'): print(u, srv.get(u), 'pre', pre[u], 'post', tot[u] - pre[u], 'truth', tot[u], 'snow', snow.get(srv.get(u)))
