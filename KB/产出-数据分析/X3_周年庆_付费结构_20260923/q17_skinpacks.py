import json, csv
csv.field_size_limit(10**9)
S=r"C:\Users\linkang\AppData\Local\Temp\claude\C--Users-linkang\eed42a68-d185-4b13-ac3a-730933a0e0a4\scratchpad"
q=json.load(open(S+r"\anniv\q1_iap.json",encoding="utf-8"))["rows"]
P={r[0]:r for r in csv.reader(open(S+r"\pack.tsv",encoding="utf-8"),delimiter="\t") if r}
IT={r[0]:r for r in csv.reader(open(r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_付费结构_20260923\Item__Item.tsv",encoding="utf-8"),delimiter="\t") if r}
rw={}
for r in csv.reader(open(S+r"\reward.tsv",encoding="utf-8"),delimiter="\t"):
    if len(r)>6: rw.setdefault(r[1],[]).append((r[3],r[4],r[5]))
def is_skin(iid):
    it=IT.get(iid); return bool(it) and it[4]=="21" and it[7]=="22"
L=[]
for x in q:
    i=str(x["iap_id"]); p=P.get(i)
    if not p: continue
    items=rw.get(p[13],[])
    if not any(is_skin(a) for a,_,_ in items): continue
    others=[f"{n}×{c}" for a,n,c in items if not is_skin(a)]
    kind="纯皮肤" if not others else "皮肤+"+"、".join(others[:3])
    skins="、".join(n for a,n,c in items if is_skin(a))
    L.append((float(x["rev"]), f"{i}\t${p[6]}\t{skins}\t{kind}\t收入${float(x['rev']):.0f}\t买家{x['buyers']}\t单数{x['orders']}"))
L.sort(reverse=True)
open(S+r"\skinpacks.txt","w",encoding="utf-8").write("\n".join(l for _,l in L))
print(len(L))
