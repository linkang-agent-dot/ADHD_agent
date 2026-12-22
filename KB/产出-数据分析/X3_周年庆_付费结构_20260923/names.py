import csv, json
csv.field_size_limit(10**9)
r=list(csv.reader(open('Pack.tsv',encoding='utf-8'),delimiter='\t'))
P={x[0]:{"name":x[2],"n3":x[3],"usd":x[6],"ptype":x[9],"content":x[13]} for x in r[6:] if x and x[0]}
json.dump(P,open("pack_names.json","w",encoding="utf-8"),ensure_ascii=False)
d=json.load(open("q1_iap.json",encoding="utf-8")); ann=set(json.load(open("ann_ids.json")))
out=[]
for x in d["rows"]:
    i=str(x["iap_id"]); p=P.get(i,{})
    out.append(f'{"A" if i in ann else "-"}\t{i}\t{p.get("name","?")}\t{p.get("n3","")}\tPT{p.get("ptype","")}\t{x["price"]}\t{x["rev"]}\t{x["buyers"]}')
open("iap_all.txt","w",encoding="utf-8").write("\n".join(out))
