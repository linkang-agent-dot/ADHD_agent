"""礼包元信息：价格(dim_iap.iap_price)+名字(Pack.tsv Name，dim 名字有乱码)+BuyCount，写 gt.json 的 pack_info。配置读 x3-project origin/master。"""
import sys, json, os, csv, io, subprocess
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
ids = list(gt["pack_module"].keys())
pr = {r["iap_id"]: r["iap_price"] for r in m.query("SELECT iap_id, iap_price FROM v1090.dim_iap WHERE iap_id IN (" + ",".join(f"'{x}'" for x in ids) + ")", 2000)}
raw = subprocess.run(["git", "-C", r"C:\x3-project", "show", "origin/master:gdconfig/tsv/Pack__Pack.tsv"], capture_output=True).stdout.decode("utf-8", "replace")
rows = list(csv.reader(io.StringIO(raw), delimiter="\t"))
hdr = next(r for r in rows[:40] if "PackType" in r and "Name" in r)
ci_n, ci_b = hdr.index("Name"), hdr.index("BuyCount")
info = {}
for r in rows:
    if r and r[0] in ids:
        info[r[0]] = {"name": r[ci_n], "buycount": r[ci_b], "price": pr.get(r[0])}
for p in ids:
    info.setdefault(p, {"name": "?", "buycount": "?", "price": pr.get(p)})
gt["pack_info"] = info
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print(len(info), sum(1 for v in info.values() if v["price"] is None), "no price")
