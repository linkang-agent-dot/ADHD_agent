import json, os, ssl, urllib.request
from PIL import Image, ImageDraw

BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120"
OUT = os.path.join(BASE, "v2_视觉锚点", "_ua_scan_20261123")
os.makedirs(OUT, exist_ok=True)

# 1. Print all CPI <= 0.75 from brand-new b101, b102, b103, review_hold_20261124
for b in ("b103", "b102", "b101", "review_hold_20261124"):
    p = os.path.join(BASE, f"{b}.json")
    if not os.path.exists(p):
        continue
    d = json.load(open(p, encoding="utf-8"))
    items = d.get("items", [])
    good = [it for it in items if (it.get("spend") or 0) >= 25 and it.get("cpi") and float(it["cpi"]) <= 0.75]
    good.sort(key=lambda x: float(x["cpi"]))
    print(f"\n=== {b} ({d.get('date')}) total={len(items)} CPI<=0.75 count={len(good)} ===")
    for it in good[:20]:
        tags = ",".join(it.get("gtags") or [])[:26]
        print(
            f"{it['id']:6s}|{str(it.get('project') or '?'):5s}|sp=${float(it.get('spend') or 0):5.1f}|"
            f"CPI=${float(it['cpi']):4.2f}|CTR={float(it.get('ctr') or 0):5.2f}%|IR={float(it.get('ir') or 0):5.1f}%|"
            f"R3={float(it.get('r3') or 0):4.1f}%|R15={float(it.get('r15') or 0):4.1f}%|"
            f"M={float(it.get('sh_male') or 0):3.0f}%|M35={float(it.get('sh_m35') or 0):3.0f}%|"
            f"{float(it.get('dur') or 0):3.0f}s|{str(it.get('name',''))[:44]} [{tags}]"
        )

# 2. Load full warehouse lookup & download cover JPGs of top replicable candidates
all_items = {}
for fn in sorted(os.listdir(BASE)):
    if fn.startswith("b") and fn.endswith(".json"):
        try:
            d = json.load(open(os.path.join(BASE, fn), encoding="utf-8"))
        except Exception:
            continue
        for it in d.get("items", []):
            cid = it.get("id")
            if cid:
                sp = float(it.get("spend") or 0)
                if cid not in all_items or sp > float(all_items[cid].get("spend") or 0):
                    it2 = dict(it)
                    it2["_batch"] = fn.replace(".json", "")
                    all_items[cid] = it2

# Also scan for X3-tagged or 当铺/酒馆/微恐/审查/救援/反转 gems with CPI <= 0.65 & spend >= 35
print("\n=== ALL-WAREHOUSE TOP STORY/INTERACTIVE/TAVERN/HORROR GEMS (CPI<=0.65, sp>=35) ===")
picks = [
    "T2946", "T3535", "T3978", "T3853", "T2852", "T2797", "T3820",
    "T4317", "T4479", "T2184", "T3328", "T3716", "T3870", "T1881", "T2662", "T3576",
]
# Add any b101-b103 CPI<=0.55 not already in picks
for b in ("b103", "b102", "b101"):
    p = os.path.join(BASE, f"{b}.json")
    if not os.path.exists(p):
        continue
    for it in json.load(open(p, encoding="utf-8")).get("items", []):
        if (it.get("spend") or 0) >= 35 and it.get("cpi") and float(it["cpi"]) <= 0.58:
            if it["id"] not in picks:
                picks.append(it["id"])

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

cards = []
for cid in picks:
    it = all_items.get(cid)
    if not it:
        continue
    jpg_rel = it.get("jpg")
    local_jpg = os.path.join(OUT, f"{cid}.jpg")
    if jpg_rel and not os.path.exists(local_jpg):
        try:
            url = f"https://demo.tap4fun.com/showcase_e0dcba6e/{jpg_rel}"
            raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), context=ctx, timeout=15).read()
            with open(local_jpg, "wb") as f:
                f.write(raw)
        except Exception as e:
            print(f"JPG ERR {cid}: {e}")
    if os.path.exists(local_jpg):
        cards.append((cid, it, local_jpg))
    print(f"PICK {cid:6s} | {it['_batch']:5s} | CPI=${float(it.get('cpi') or 99):.2f} | CTR={float(it.get('ctr') or 0):5.2f}% | IR={float(it.get('ir') or 0):4.1f}% | R15={float(it.get('r15') or 0):4.1f}% | M35={float(it.get('sh_m35') or 0):3.0f}% | {it.get('dur',0):3.0f}s | {it.get('name','')[:42]} | mp4={it.get('mp4','')}")

if cards:
    W, H = 225, 400
    cols = 6
    rows = (len(cards) + cols - 1) // cols
    sh = Image.new("RGB", (W * cols + 20, rows * (H + 42) + 20), (14, 16, 20))
    dr = ImageDraw.Draw(sh)
    for i, (cid, it, jp) in enumerate(cards):
        r, c = divmod(i, cols)
        x0, y0 = 10 + c * W, 10 + r * (H + 42)
        try:
            im = Image.open(jp).convert("RGB")
            im.thumbnail((W - 6, H), Image.Resampling.LANCZOS)
            sh.paste(im, (x0 + (W - im.width) // 2, y0 + 36))
        except Exception:
            pass
        dr.text((x0 + 4, y0), f"{cid} CPI${float(it.get('cpi') or 0):.2f} M35:{int(it.get('sh_m35') or 0)}%", fill=(245, 215, 130))
        dr.text((x0 + 4, y0 + 16), f"R15:{int(it.get('r15') or 0)}% IR:{int(it.get('ir') or 0)}% {int(it.get('dur') or 0)}s", fill=(180, 225, 255))
    sheet_path = os.path.join(OUT, "ua_candidates_covers.jpg")
    sh.save(sheet_path, quality=88)
    print("\nSAVED COVER SHEET:", sheet_path, len(cards), "cards")
