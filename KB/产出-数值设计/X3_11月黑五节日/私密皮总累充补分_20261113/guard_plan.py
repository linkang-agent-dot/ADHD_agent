# 防重发放单：每个玩家先 get 当前 100657 分 → 判 → 再 add。只生成，不执行。
# 跳过阈值 = 应补分 + 开启后该玩家自己计入的分（数仓按白名单订单算，[实际计分起点, 数仓最新)）。
#   get 读数 >= 阈值 ⇒ 已补过（或重复）⇒ 跳过并记日志；get 读数 < 阈值 ⇒ 发 add；发完再 get，应 = 补前读数 + 应补分。
# 用法：python guard_plan.py <tag> <开启后订单文件> [--exclude <tag>_orders_ledger.csv]
#   开启后订单文件 = pull_orders.py "<实际计分起点>" "<现在>" after_open.txt 拉出来的（数仓滞后，最近几小时会少算 ⇒ 阈值偏低，偏向「跳过」更安全；跳过的人日志里人工复核）
import json, csv, sys, collections, subprocess, io
sys.stdout.reconfigure(encoding='utf-8')
tag, after = sys.argv[1], sys.argv[2]
add = {r['user_id']: (r['server_id'], int(r['points_to_add'])) for r in csv.DictReader(open(f'{tag}_01_补分明细.csv', encoding='utf-8-sig'))}
def rd(f): return list(csv.reader(io.StringIO(subprocess.check_output(['git','-C','C:/x3-project','show','origin/master:gdconfig/tsv/'+f]).decode('utf-8','replace')),delimiter='\t'))
pack = {r[0]: r for r in rd('Pack__Pack.tsv') if r and r[0].isdigit()}
price = {r[0]: r for r in rd('Pack__PackPrice.tsv') if r and r[0].isdigit()}
def pts(p):
    pr = pack.get(p, ['']*9)[7].strip()
    return int(price[pr][5]) if pr in price and price[pr][5].strip() else 0
own = collections.Counter(); seen = set()
data = json.loads(open(after,'rb').read().decode('utf-8','replace').split('\n--stderr--\n')[0])['data']
for o in data:
    if o['order_id'] in seen: continue
    seen.add(o['order_id']); own[o['user_id']] += pts(o['iap_id']) * int(o.get('pay_count') or 1)
tmax = max((o['created_at'] for o in data), default='-')
g = lambda s, u: json.dumps({"serverIds": s, "cmd": "getoneparamtaskscore", "playerIds": u, "args": ["902", "653"]})
a = lambda s, u, v: json.dumps({"serverIds": s, "cmd": "addoneparamtaskscore", "playerIds": u, "args": ["902", "653", str(v)]})
with open(f'{tag}_04_防重发放单_未执行.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['server_id', 'user_id', '应补分', '开启后自计分(数仓截至%s)' % tmax, '跳过阈值', '①get命令', '判定', '②add命令', '③补后get应=补前读数+应补分'])
    for u, (s, v) in sorted(add.items(), key=lambda kv: (int(kv[1][0]), kv[0])):
        th = v + own[u]
        w.writerow([s, u, v, own[u], th, g(s, u), f'get读数>={th} ⇒ 跳过记日志；否则执行②', a(s, u, v), g(s, u)])
print(tag, 'players', len(add), 'own-after-open players', sum(1 for u in add if own[u]), 'dw latest', tmax)
