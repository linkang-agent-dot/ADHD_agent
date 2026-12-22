# 由订单算 100657（ContentID 653，TaskType 902）应补积分。积分 = PackPrice.Points（Pack.Price → PackPrice.Id）× pay_count；按 order_id 去重。
# 用法：python calc_gm.py <tag> <订单文件> <北京起> <北京止> [--exclude 已发订单台账.csv ...]
#   tag=full（全量，只发一次）/ inc1、inc2…（增量：自动排除 --exclude 台账里已发过的 order_id）
# 产出：<tag>_01_补分明细.csv / <tag>_02_GM补分_未执行.txt / <tag>_orders_ledger.csv（本份含的订单号，给后续增量去重）/ <tag>_summary.json
import json, csv, io, subprocess, collections, sys
sys.stdout.reconfigure(encoding='utf-8')
CID = '653'
tag, src, T0, T1 = sys.argv[1:5]
excl = set()
if '--exclude' in sys.argv:
    for f in sys.argv[sys.argv.index('--exclude') + 1:]:
        excl |= {r['order_id'] for r in csv.DictReader(open(f, encoding='utf-8-sig'))}
def rd(f): return list(csv.reader(io.StringIO(subprocess.check_output(['git','-C','C:/x3-project','show','origin/master:gdconfig/tsv/'+f]).decode('utf-8','replace')),delimiter='\t'))
pack = {r[0]: r for r in rd('Pack__Pack.tsv') if r and r[0].isdigit()}
price = {r[0]: r for r in rd('Pack__PackPrice.tsv') if r and r[0].isdigit()}
def pts(p):
    pr = pack.get(p, ['']*9)[7].strip()
    return int(price[pr][5]) if pr in price and price[pr][5].strip() else None
data = json.loads(open(src,'rb').read().decode('utf-8','replace').split('\n--stderr--\n')[0])['data']
seen, dupe, skipped = set(), 0, 0
S = collections.Counter(); N = collections.Counter(); srv = {}; unk = collections.Counter(); led = []
for o in data:
    oid = o['order_id']
    if oid in seen: dupe += 1; continue
    seen.add(oid)
    if oid in excl: skipped += 1; continue
    v = pts(o['iap_id'])
    if v is None: unk[o['iap_id']] += 1; continue
    v *= int(o.get('pay_count') or 1)
    k = o['user_id']; S[k] += v; N[k] += 1
    assert srv.setdefault(k, o['server_id']) == o['server_id'], ('同一玩家多服', k)
    led.append([oid, o['server_id'], k, o['iap_id'], o.get('pay_count'), v, o['created_at']])
rows = sorted(S, key=lambda k: (int(srv[k]), -S[k]))
tmax = max((o['created_at'] for o in data), default='-')
with open(f'{tag}_orders_ledger.csv','w',newline='',encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['order_id','server_id','user_id','iap_id','pay_count','points','created_at_bj']); w.writerows(led)
with open(f'{tag}_01_补分明细.csv','w',newline='',encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['server_id','user_id','orders','points_to_add'])
    for k in rows: w.writerow([srv[k], k, N[k], S[k]])
with open(f'{tag}_02_GM补分_未执行.txt','w',encoding='utf-8') as f:
    f.write(f'# [{tag}] 100657 节日总累充·私密皮（ContentID {CID}）补分 | 只生成未执行；按 04 防重发放单逐人 get→判→add，别整份直贴\n')
    f.write(f'# 订单窗口 北京 {T0} ~ {T1}，数仓最新一笔 {tmax}；排除已发台账订单 {skipped} 笔；数仓重复行 {dupe}\n')
    f.write(f'# {len(rows)} 人，共 {sum(S.values())} 分\n')
    for k in rows: f.write(json.dumps({"serverIds": srv[k], "cmd": "addoneparamtaskscore", "playerIds": k, "args": ["902", CID, str(S[k])]}) + '\n')
top = sorted(S.items(), key=lambda kv: -kv[1])[:5]
summ = {'tag': tag, 'window_bj': [T0, T1], 'orders_in_file': len(data), 'dupe_rows': dupe, 'excluded_already_issued': skipped,
        'orders_counted': len(led), 'latest_order_in_dw': tmax, 'players': len(rows), 'servers': len(set(srv.values())),
        'total_points': sum(S.values()), 'top5': top, 'unknown_points_packs': dict(unk)}
json.dump(summ, open(f'{tag}_summary.json','w',encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(summ, ensure_ascii=False))
