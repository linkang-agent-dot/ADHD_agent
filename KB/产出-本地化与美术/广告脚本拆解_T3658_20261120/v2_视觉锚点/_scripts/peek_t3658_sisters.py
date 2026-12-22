import json, os, ssl, subprocess, urllib.request
from PIL import Image, ImageDraw

BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120"
OUT = os.path.join(BASE, "v2_视觉锚点", "_t3658_study")
os.makedirs(OUT, exist_ok=True)
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

idx = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://demo.tap4fun.com/showcase_e0dcba6e/data/index.json", headers={"User-Agent": "Mozilla/5.0"}),
    context=ctx, timeout=15
).read().decode("utf-8"))
mbase = idx.get("media_base", "")

targets = [("b98", "T3761"), ("b99", "T3889"), ("b101", "T4234"), ("b101", "T4258")]
W, H = 180, 320
sh = Image.new("RGB", (W * 4 + 20, len(targets) * (H + 30) + 20), (14, 16, 20))
dr = ImageDraw.Draw(sh)
for r, (bn, cid) in enumerate(targets):
    d = json.load(open(os.path.join(BASE, f"{bn}.json"), encoding="utf-8"))
    it = next((x for x in d["items"] if x["id"] == cid), None)
    if not it:
        continue
    mp4 = os.path.join(OUT, f"{cid}.mp4")
    if not os.path.exists(mp4):
        url = mbase.rstrip("/") + "/" + it["mp4"].lstrip("/")
        open(mp4, "wb").write(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), context=ctx, timeout=40).read())
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", mp4], text=True).strip())
    y0 = 10 + r * (H + 30)
    hdr = f"{cid} ({bn}) CPI${it.get('cpi')} R15:{it.get('r15')}% M35:{it.get('sh_m35')}% {str(it.get('name',''))[:28]}"
    dr.text((12, y0), hdr, fill=(245, 215, 130))
    for c, frac in enumerate([0.08, 0.35, 0.65, 0.88]):
        t = max(0.2, min(dur - 0.2, dur * frac))
        jf = os.path.join(OUT, f"{cid}_{c}.jpg")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", mp4, "-frames:v", "1", "-q:v", "3", jf], check=False)
        im = Image.open(jf).convert("RGB")
        im.thumbnail((W - 4, H), Image.Resampling.LANCZOS)
        sh.paste(im, (10 + c * W + (W - im.width) // 2, y0 + 20))

out = os.path.join(OUT, "t3658_sisters_4.jpg")
sh.save(out, quality=88)
print("SAVED:", out)
