# X3 钓鱼礼包（4903063~4903085）逐档内容/价格/限购，读 origin/dev_festival
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
import x3_pack_rate_compare as T
REF = sys.argv[1] if len(sys.argv) > 1 else 'origin/dev_festival'
d = T.load(r'C:/x3-project', REF)
out = []
for pid in range(4903063, 4903086):
    pr = d['pack'].get(str(pid))
    if not pr: continue
    items = T.contents(d, pr); v, unk = T.value(d, items)
    usd = T.dollars(d, pr)
    row = dict(pack=pid, usd=usd, buycount=pr[20], ptype=pr[8], items=[(x[3], d['item'].get(x[3], x[3]), float(x[5] or 0)) for x in items], value=v, unpriced=sorted(unk))
    out.append(row)
    print(pid, f"${usd}", 'bc', pr[20], 'type', pr[8], ' + '.join(f"{n}({i})×{q:g}" for i, n, q in row['items']))
json.dump(out, open('x3_packs.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
