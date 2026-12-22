import concurrent.futures, json, os, ssl, subprocess, urllib.request
from PIL import Image, ImageDraw

BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120"
OUT = os.path.join(BASE, "v2_视觉锚点", "_ua_scan_20261123")
os.makedirs(OUT, exist_ok=True)

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

idx = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://demo.tap4fun.com/showcase_e0dcba6e/data/index.json", headers={"User-Agent": "Mozilla/5.0"}),
    context=ctx, timeout=15
).read().decode("utf-8"))
media_base = idx.get("media_base", "")
media_override = idx.get("media_override", {})
print("MEDIA_BASE:", media_base)

def resolve_url(rel):
    if not rel:
        return None
    if rel in media_override:
        return media_override[rel]
    if media_base.startswith("http"):
        return media_base.rstrip("/") + "/" + rel.lstrip("/")
    return "https://demo.tap4fun.com/showcase_e0dcba6e/" + (media_base.lstrip("/") + rel).lstrip("/")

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

# 10 top diverse high-ROI candidates (covering Interrogation, Rainy-Night Rescue, Guard/Anomaly, Tavern/Bar Horror, Pawn/Appraisal, Heist/Choice)
PICKS = [
    "T2946",  # CPI 0.30, CTR 12.4%, M35 81% - Interrogation mother threat (39s)
    "T3978",  # CPI 0.36, CTR 13.2%, IR 52.3%, M35 77% - Rainy night ride UI v5 (33s)
    "T3853",  # CPI 0.39, CTR 12.7%, IR 54.1%, M35 69% - Mirror ride [X3] (42s)
    "T2797",  # CPI 0.42, CTR 11.6%, IR 48.3%, M35 79% - LastCall UI [美女,门] (30s)
    "T2184",  # CPI 0.44, CTR 7.5%, IR 57.9%, R15 35.7%, M35 62% - 20块买到解药 [交易,鉴宝,微恐] (34s)
    "T4479",  # NEW b103! CPI 0.46, CTR 7.2%, IR 48.8%, M35 46% - 门口救女邻居 (38s)
    "T4317",  # NEW b102! CPI 0.51, CTR 8.8%, IR 44.4%, M35 51% - 怪异访客 (34s)
    "T3820",  # CPI 0.59, R15 46.4%!! CTR 8.1%, IR 50.3%, M35 76% - Night Shift Guard Watch (30s)
    "T4455",  # NEW b103! CPI 0.63, R15 35.9%, [规则怪谈,微恐,审查,X3] - MXBAR2_fast (34s)
    "T4327",  # NEW b102! CPI 0.64, CTR 9.7%, R3 69%, R15 38.5%, M35 82% - 美女冲洗 (32s)
]

def dl_and_strip(cid):
    it = all_items.get(cid)
    if not it:
        return cid, None
    mp4_url = resolve_url(it.get("mp4"))
    mp4_path = os.path.join(OUT, f"{cid}.mp4")
    if mp4_url and not os.path.exists(mp4_path):
        try:
            raw = urllib.request.urlopen(urllib.request.Request(mp4_url, headers={"User-Agent": "Mozilla/5.0"}), context=ctx, timeout=45).read()
            with open(mp4_path, "wb") as f:
                f.write(raw)
        except Exception as e:
            print(f"MP4 ERR {cid}: {e}", flush=True)
            return cid, None
    if not os.path.exists(mp4_path):
        return cid, None
    dur_s = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", mp4_path],
        text=True,
    ).strip()
    dur = float(dur_s) if dur_s else 30.0
    frames = []
    for k, frac in enumerate([0.08, 0.35, 0.65, 0.90]):
        t = max(0.2, min(dur - 0.3, dur * frac))
        jf = os.path.join(OUT, f"{cid}_{k}.jpg")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", mp4_path, "-frames:v", "1", "-q:v", "3", jf], check=False)
        if os.path.exists(jf):
            frames.append((t, jf))
    return cid, (it, dur, frames)

results = {}
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
    for cid, res in ex.map(dl_and_strip, PICKS):
        if res:
            results[cid] = res
            it, dur, frames = res
            print(f"OK {cid}: {dur:.1f}s ({len(frames)} frames) - {it.get('name','')[:45]}", flush=True)

# Build visual 4-beat overview sheet of all 10 candidates!
W, H = 180, 320
rows = len([c for c in PICKS if c in results])
sh = Image.new("RGB", (W * 4 + 20, rows * (H + 34) + 20), (14, 16, 20))
dr = ImageDraw.Draw(sh)
r = 0
for cid in PICKS:
    if cid not in results:
        continue
    it, dur, frames = results[cid]
    y0 = 10 + r * (H + 34)
    hdr = (
        f"{cid} ({it['_batch']}) | CPI ${float(it.get('cpi') or 0):.2f} | CTR {float(it.get('ctr') or 0):.1f}% | "
        f"IR {float(it.get('ir') or 0):.0f}% | R15 {float(it.get('r15') or 0):.0f}% | M35 {float(it.get('sh_m35') or 0):.0f}% | {dur:.0f}s"
    )
    dr.text((12, y0), hdr, fill=(245, 215, 130))
    for c, (t, jf) in enumerate(frames):
        im = Image.open(jf).convert("RGB")
        im.thumbnail((W - 4, H), Image.Resampling.LANCZOS)
        sh.paste(im, (10 + c * W + (W - im.width) // 2, y0 + 22))
        dr.text((14 + c * W, y0 + 24), f"{t:.0f}s", fill=(255, 255, 110))
    r += 1

out_sheet = os.path.join(OUT, "ua_top10_storyboards.jpg")
sh.save(out_sheet, quality=88)
print("SAVED SHEET:", out_sheet, os.path.getsize(out_sheet))
