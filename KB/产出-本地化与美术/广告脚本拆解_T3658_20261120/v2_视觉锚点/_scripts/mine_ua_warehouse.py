import glob, json, os, ssl, urllib.request

BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120"
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# 1. Sync any newer batches from live showcase
for rel in ("data/index.json", "index.json"):
    try:
        url = f"https://demo.tap4fun.com/showcase_e0dcba6e/{rel}"
        raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), context=ctx, timeout=15).read().decode("utf-8")
        idx = json.loads(raw)
        bs = idx.get("batches", idx) if isinstance(idx, dict) else idx
        if isinstance(bs, list):
            print(f"LIVE SHOWCASE: {len(bs)} batches (latest: {[b.get('key') for b in bs[-5:]]})")
            for b in bs:
                k = b.get("key")
                if k and not os.path.exists(os.path.join(BASE, f"{k}.json")):
                    try:
                        burl = f"https://demo.tap4fun.com/showcase_e0dcba6e/data/{k}.json"
                        braw = urllib.request.urlopen(urllib.request.Request(burl, headers={"User-Agent": "Mozilla/5.0"}), context=ctx, timeout=20).read()
                        with open(os.path.join(BASE, f"{k}.json"), "wb") as f:
                            f.write(braw)
                        print(f"  SYNCED NEW BATCH: {k} ({b.get('date')}, count={b.get('count')})")
                    except Exception as e:
                        print(f"  SYNC ERR {k}: {e}")
        break
    except Exception as e:
        print(f"INDEX TRY {rel}: {e}")

# 2. Load all b*.json (skip date/rerun sub-variants only if main exists? Actually keep highest-spend per ID!)
all_items = {}
batch_files = sorted(glob.glob(os.path.join(BASE, "b*.json")))
for fp in batch_files:
    bn = os.path.basename(fp).replace(".json", "")
    try:
        with open(fp, "r", encoding="utf-8") as f:
            d = json.load(f)
    except Exception:
        continue
    items = d.get("items", []) if isinstance(d, dict) else []
    for it in items:
        cid = it.get("id")
        if not cid:
            continue
        sp = float(it.get("spend") or 0)
        prev = all_items.get(cid)
        if not prev or sp > float(prev.get("spend") or 0):
            it2 = dict(it)
            it2["_batch"] = bn
            all_items[cid] = it2

print(f"TOTAL UNIQUE CREATIVES IN WAREHOUSE: {len(all_items)}")

def fmt(it):
    cid = it.get("id", "?")
    bn = it.get("_batch", "?")
    proj = str(it.get("project") or "?")
    sp = float(it.get("spend") or 0)
    cpi = float(it.get("cpi") or 99)
    ctr = float(it.get("ctr") or 0)
    ir = float(it.get("ir") or 0)
    r3 = float(it.get("r3") or 0)
    r15 = float(it.get("r15") or 0)
    male = float(it.get("sh_male") or 0)
    m35 = float(it.get("sh_m35") or 0)
    dur = float(it.get("dur") or 0)
    pub = str(it.get("publish_date") or "")
    name = str(it.get("name") or "")[:44]
    tags = ",".join(it.get("gtags") or [])[:24]
    return f"{cid:6s}|{bn:6s}|{proj:4s}|sp=${sp:6.1f}|CPI=${cpi:4.2f}|CTR={ctr:5.2f}%|IR={ir:5.1f}%|R3={r3:4.1f}%|R15={r15:4.1f}%|M={male:4.0f}%|M35={m35:4.0f}%|{dur:4.0f}s|{pub}|{name} [{tags}]"

# Category 1: Golden X3-fit gems (CPI <= 0.60, spend >= 35, M35 >= 45%, dur <= 55s, portrait)
golden_m35 = [
    it for it in all_items.values()
    if (it.get("spend") or 0) >= 35
    and it.get("cpi") and 0 < float(it["cpi"]) <= 0.60
    and (it.get("sh_m35") or 0) >= 45
    and (it.get("dur") or 0) <= 60
]
golden_m35.sort(key=lambda x: (float(x["cpi"]), -float(x.get("spend") or 0)))

print(f"\n=== [1] GOLDEN X3-FIT GEMS (spend>=$35, CPI<=$0.60, M35>=45%, <=60s) [total={len(golden_m35)}] ===")
for it in golden_m35[:30]:
    print(fmt(it))

# Category 2: Ultra-low CPI (<=0.55, spend >= 35) ANY gender (like T3712, can reskin to pull M35!)
any_low_cpi = [
    it for it in all_items.values()
    if (it.get("spend") or 0) >= 35
    and it.get("cpi") and 0 < float(it["cpi"]) <= 0.55
    and (it.get("sh_m35") or 0) < 45
    and (it.get("dur") or 0) <= 60
]
any_low_cpi.sort(key=lambda x: (float(x["cpi"]), -float(x.get("spend") or 0)))
print(f"\n=== [2] ULTRA-LOW CPI HOOKS (spend>=$35, CPI<=$0.55, M35<45% — like T3712 reskin plays) [total={len(any_low_cpi)}] ===")
for it in any_low_cpi[:20]:
    print(fmt(it))

# Category 3: Recent high-velocity winners (b90..b105+, publish >= 2026-10-01, spend >= 35, CPI <= 0.85)
recent = [
    it for it in all_items.values()
    if str(it.get("publish_date") or "") >= "2026-10-01"
    and (it.get("spend") or 0) >= 35
    and it.get("cpi") and 0 < float(it["cpi"]) <= 0.85
]
recent.sort(key=lambda x: (float(x["cpi"]), -float(x.get("spend") or 0)))
print(f"\n=== [3] RECENT RISING WINNERS (Oct-Nov 2026, spend>=$35, CPI<=$0.85) [total={len(recent)}] ===")
for it in recent[:25]:
    print(fmt(it))

# Category 4: High-spend proven scale winners (spend >= 200, CPI <= 1.10)
big_spend = [
    it for it in all_items.values()
    if (it.get("spend") or 0) >= 200
    and it.get("cpi") and 0 < float(it["cpi"]) <= 1.20
]
big_spend.sort(key=lambda x: -float(x.get("spend") or 0))
print(f"\n=== [4] BIG-SPEND SCALE WINNERS (spend>=$200, CPI<=$1.20) [total={len(big_spend)}] ===")
for it in big_spend[:25]:
    print(fmt(it))
