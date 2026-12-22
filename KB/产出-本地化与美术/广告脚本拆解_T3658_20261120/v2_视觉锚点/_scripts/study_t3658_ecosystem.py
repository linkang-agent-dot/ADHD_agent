import glob, json, os, subprocess
from PIL import Image, ImageDraw

BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120"
OUT = os.path.join(BASE, "v2_视觉锚点", "_t3658_study")
os.makedirs(OUT, exist_ok=True)

# 1. Extract 16-beat visual sheet + audio from T3658.mp4
src = os.path.join(BASE, "T3658.mp4")
aud = os.path.join(OUT, "T3658_audio.mp3")
if not os.path.exists(aud):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vn", "-acodec", "libmp3lame", "-q:a", "3", aud], check=False)

times = [0.6, 2.8, 5.2, 7.8, 10.4, 13.0, 15.6, 18.2, 20.8, 23.4, 26.0, 28.5, 31.0, 33.4, 35.4, 37.5]
W, H = 180, 320
sh = Image.new("RGB", (W * 8 + 20, 2 * (H + 24) + 20), (14, 16, 20))
dr = ImageDraw.Draw(sh)
for i, t in enumerate(times):
    oj = os.path.join(OUT, f"t_{i}.jpg")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1", "-q:v", "3", oj], check=False)
    im = Image.open(oj).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    r, c = divmod(i, 8)
    x0, y0 = 10 + c * W, 10 + r * (H + 24)
    dr.text((x0 + 4, y0), f"{t:.1f}s", fill=(245, 215, 130))
    sh.paste(im, (x0, y0 + 18))
sheet = os.path.join(OUT, "T3658_16beats.jpg")
sh.save(sheet, quality=90)
print("SAVED_16BEATS:", sheet)

# 2. Compute within-batch IPM (= CTR * IR / 100) median and scan all X3 / 超哥测试 / 泥甲 / 身份反转 / b101-b103
def ipm_of(it):
    ctr = float(it.get("ctr") or 0)
    ir = float(it.get("ir") or 0)
    return ctr * ir / 10.0  # installs per 1000 impressions (= 10 * CTR% * IR% / 100)

print("\n=== ALL 超哥测试 / X3XMZ / 泥甲 / 走眼 / 身份反转 CREATIVES ACROSS b95..b103 ===")
for bn in ("b95", "b96", "b97", "b98", "b99", "b100", "b101", "b102", "b103"):
    fp = os.path.join(BASE, f"{bn}.json")
    if not os.path.exists(fp):
        continue
    d = json.load(open(fp, encoding="utf-8"))
    items = d.get("items", [])
    ipms = sorted([ipm_of(x) for x in items if (x.get("spend") or 0) >= 15 and ipm_of(x) > 0])
    med_ipm = ipms[len(ipms) // 2] if ipms else 1.0
    hits = []
    for it in items:
        blob = (str(it.get("name", "")) + " " + str(it.get("project", "")) + " " + ",".join(it.get("gtags") or [])).lower()
        if any(k in blob for k in ("x3", "泥甲", "当铺", "女骑士", "超哥测试", "走眼", "微服", "灰烬", "腥衣", "身份", "鉴宝", "擦")):
            hits.append(it)
    if hits:
        hits.sort(key=lambda x: -ipm_of(x))
        print(f"\n--- {bn} ({d.get('date')}) batch_median_IPM={med_ipm:.1f} hits={len(hits)} ---")
        for it in hits[:25]:
            ipm = ipm_of(it)
            idx_x = ipm / med_ipm if med_ipm > 0 else 0
            cpi = it.get("cpi")
            cpi_s = f"${float(cpi):4.2f}" if cpi else "  N/A"
            tags = ",".join(it.get("gtags") or [])[:32]
            print(
                f"{it['id']:6s}|x{idx_x:4.2f}|sp=${float(it.get('spend') or 0):5.1f}|CPI={cpi_s}|"
                f"CTR={float(it.get('ctr') or 0):5.2f}%|IR={float(it.get('ir') or 0):4.1f}%|"
                f"R3={float(it.get('r3') or 0):4.1f}%|R15={float(it.get('r15') or 0):4.1f}%|"
                f"M={float(it.get('sh_male') or 0):3.0f}%|M35={float(it.get('sh_m35') or 0):3.0f}%|"
                f"{float(it.get('dur') or 0):3.0f}s|{str(it.get('name',''))[:44]} [{tags}]"
            )
