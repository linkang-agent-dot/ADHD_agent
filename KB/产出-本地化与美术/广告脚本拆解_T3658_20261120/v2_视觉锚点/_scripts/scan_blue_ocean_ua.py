import concurrent.futures, json, os, ssl, subprocess, urllib.request
from PIL import Image, ImageDraw

BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120"
OUT = os.path.join(BASE, "v2_视觉锚点", "_ua_blue_ocean")
os.makedirs(OUT, exist_ok=True)
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

idx = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://demo.tap4fun.com/showcase_e0dcba6e/data/index.json", headers={"User-Agent": "Mozilla/5.0"}),
    context=ctx, timeout=15
).read().decode("utf-8"))
mbase = idx.get("media_base", "")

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

# 8 intriguing non-Chao-ge, non-quarantine, non-pawn dark-horse winners (all CPI $0.37-$0.53!)
PICKS = [
    "T2662",  # CPI 0.37 | IR 54.5% | R15 42.0%!! | short_jqWlyWm6cE4 [微恐,规则怪谈,搞笑]
    "T2852",  # CPI 0.39 | CTR 14.0% | M35 70% | GF_tap [美女,农场,微恐,门]
    "T3575",  # CPI 0.40 | R15 31.9% | M35 67% | 偷牛贼_v4
    "T3939",  # CPI 0.42 | CTR 12.7% | M35 69% | call_lost_28s
    "T3104",  # CPI 0.44 | IR 65.3%!! | M35 75% | 入伙黑帮
    "T3716",  # CPI 0.45 | IR 58.6% | M35 52% | 汽车旅馆两扇门
    "T4470",  # NEW b103! CPI 0.52 | M35 78% | Hunt_Deer_Hounds_30s
    "T3328",  # CPI 0.53 | CTR 10.9% | M35 84% | 偷珠宝_样片_v3_加界面
]

def grab(cid):
    it = all_items.get(cid)
    if not it or not it.get("mp4"):
        return cid, None
    mp4 = os.path.join(OUT, f"{cid}.mp4")
    if not os.path.exists(mp4):
        url = mbase.rstrip("/") + "/" + it["mp4"].lstrip("/")
        open(mp4, "wb").write(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), context=ctx, timeout=45).read())
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", mp4], text=True).strip())
    frames = []
    for k, frac in enumerate([0.08, 0.35, 0.65, 0.90]):
        t = max(0.2, min(dur - 0.25, dur * frac))
        jf = os.path.join(OUT, f"{cid}_{k}.jpg")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", mp4, "-frames:v", "1", "-q:v", "3", jf], check=False)
        if os.path.exists(jf):
            frames.append((t, jf))
    return cid, (it, dur, frames)

res_map = {}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
    for cid, res in ex.map(grab, PICKS):
        if res:
            res_map[cid] = res
            it, dur, _ = res
            print(f"OK {cid} ({it['_batch']}) CPI=${float(it.get('cpi') or 0):.2f} CTR={float(it.get('ctr') or 0):.1f}% IR={float(it.get('ir') or 0):.0f}% R15={float(it.get('r15') or 0):.0f}% M35={float(it.get('sh_m35') or 0):.0f}% {dur:.0f}s | {it.get('name','')[:38]}", flush=True)

W, H = 180, 320
sh = Image.new("RGB", (W * 4 + 20, len(res_map) * (H + 34) + 20), (14, 16, 20))
dr = ImageDraw.Draw(sh)
r = 0
for cid in PICKS:
    if cid not in res_map:
        continue
    it, dur, frames = res_map[cid]
    y0 = 10 + r * (H + 34)
    hdr = f"{cid} ({it['_batch']}) | CPI ${float(it.get('cpi') or 0):.2f} | CTR {float(it.get('ctr') or 0):.1f}% | IR {float(it.get('ir') or 0):.0f}% | R15 {float(it.get('r15') or 0):.0f}% | M35 {float(it.get('sh_m35') or 0):.0f}% | {dur:.0f}s"
    dr.text((12, y0), hdr, fill=(245, 215, 130))
    for c, (t, jf) in enumerate(frames):
        im = Image.open(jf).convert("RGB")
        im.thumbnail((W - 4, H), Image.Resampling.LANCZOS)
        sh.paste(im, (10 + c * W + (W - im.width) // 2, y0 + 22))
        dr.text((14 + c * W, y0 + 24), f"{t:.0f}s", fill=(255, 255, 110))
    r += 1
out_sheet = os.path.join(OUT, "blue_ocean_8.jpg")
sh.save(out_sheet, quality=88)
print("SAVED:", out_sheet)
