import csv, json, collections, sys
sys.stdout.reconfigure(encoding='utf-8')
def rd(f): return list(csv.reader(open(f, encoding='utf-8', errors='replace'), delimiter='\t'))
ao = rd('ao_master.tsv'); h = ao[5]; W = h.index('RechargePointPackWhitelist')
wl = set(next(r for r in ao[6:] if r[0]=='100648')[W].split('|')) - {''}
pack = {r[0]: r for r in rd('Pack__Pack.tsv') if r and r[0].isdigit()}
price = {r[0]: r for r in rd('Pack__PackPrice.tsv') if r and r[0].isdigit()}
def pts(p):
    pr = pack.get(p, [''] * 9)[7].strip()
    return (int(price[pr][5]) if pr in price and price[pr][5].strip() else None), pr
d = json.load(open('orders648.json', encoding='utf-8'))['data']
base = [x for x in csv.DictReader(open('buyers_820029.csv', encoding='utf-8-sig')) if x['target_AO']=='100648']
TIERS = [(100,'62711','60350',8),(400,'62712','60351',25),(1000,'62713','60352',46),(2000,'62714','60353',70)]
S = collections.Counter(); M = collections.Counter(); detail = collections.defaultdict(list); nonwl = collections.Counter(); unk = collections.Counter()
for o in d:
    u, p = o['user_id'], o['iap_id']
    if p == '820029': M[u] += 500; continue
    if p in wl:
        v, pr = pts(p)
        if v is None: unk[p] += 1; continue
        S[u] += v; detail[u].append('%s(price%s=%d)' % (p, pr, v))
    else:
        nonwl[p] += 1
out = []
for b in base:
    u = b['uid']; s, m = S[u], M[u]
    missed = [t for t in TIERS if s < t[0] <= s + m]
    items = collections.Counter()
    for t in missed: items['1057'] += t[3]
    out.append([u, b['server'], s, m, '|'.join('%s(%d)' % (t[1], t[0]) for t in missed), '|'.join('%s*%d' % kv for kv in items.items())])
    print(u, b['server'], 'S=', s, 'M=', m, 'missed', [t[0] for t in missed], ' ; '.join(detail[u]))
with open('mail_100648.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['uid','server','S','M','missed_tiers','items']); w.writerows(out)
print('orders', len(d), 'unk-points wl packs', dict(unk))
print('non-wl iap top', nonwl.most_common(40))
print('M check', sum(M.values()), 'zero-miss', [r[0] for r in out if not r[4]])
print('total 1057', sum(int(r[5].split('*')[1]) for r in out if r[5]))
