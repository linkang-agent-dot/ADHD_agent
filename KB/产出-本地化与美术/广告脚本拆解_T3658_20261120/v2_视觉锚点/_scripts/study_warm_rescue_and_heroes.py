import glob, json, os, re, ssl, subprocess, urllib.request
from collections import defaultdict
from PIL import Image, ImageDraw

BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120"
OUT = os.path.join(BASE, "v2_视觉锚点", "_warm_rescue_study")
os.makedirs(OUT, exist_ok=True)

# 1. Search local X3 character/heroine image folders
print("=== LOCAL X3 HERO / ART ASSET FOLDERS ===")
for root_dir in [
    r"C:\ADHD_agent\KB\产出-本地化与美术\X3",
    r"C:\ADHD_agent\KB\产出-本地化与美术\game-assets",
    r"C:\ADHD_agent\KB\产出-本地化与美术\ref-images",
]:
    if os.path.exists(root_dir):
        entries = os.listdir(root_dir)
        print(f"{root_dir}: {len(entries)} entries -> {entries[:25]}")

# Check if X3 hero Fxx portraits exist in UA warehouse (T4258 F40, T4368 F17, T4255 F53, T4366 F26, T4367 F50, T4386 F15)
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
idx = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://demo.tap4fun.com/showcase_e0dcba6e/data/index.json", headers={"User-Agent": "Mozilla/5.0"}),
    context=ctx, timeout=15
).read().decode("utf-8"))
mbase = idx.get("media_base", "")

# 2. Analyze X3 Heroine performance across b93..b103!
def ipm_of(it):
    return float(it.get("ctr") or 0) * float(it.get("ir") or 0) / 10.0

arch_stats = defaultdict(list)
hero_f_items = []
rescue_items = []

for bn in ("b93", "b94", "b95", "b96", "b97", "b98", "b99", "b100", "b101", "b102", "b103"):
    fp = os.path.join(BASE, f"{bn}.json")
    if not os.path.exists(fp):
        continue
    d = json.load(open(fp, encoding="utf-8"))
    items = d.get("items", [])
    ipms = sorted([ipm_of(x) for x in items if (x.get("spend") or 0) >= 15 and ipm_of(x) > 0])
    med = ipms[len(ipms) // 2] if ipms else 1.0

    for it in items:
        if (it.get("spend") or 0) < 15:
            continue
        name = str(it.get("name") or "")
        tags = ",".join(it.get("gtags") or [])
        blob = name + " " + tags
        idx_x = ipm_of(it) / med if med > 0 else 0
        rec = {
            "id": it["id"], "bn": bn, "name": name, "tags": tags, "mp4": it.get("mp4"),
            "cpi": float(it.get("cpi") or 99), "ctr": float(it.get("ctr") or 0),
            "ir": float(it.get("ir") or 0), "r3": float(it.get("r3") or 0),
            "r15": float(it.get("r15") or 0), "m35": float(it.get("sh_m35") or 0),
            "male": float(it.get("sh_male") or 0), "idx_x": idx_x, "dur": float(it.get("dur") or 0),
        }
        # Track X3 Hero Fxx items
        if re.search(r"X3英雄F\d+", name):
            hero_f_items.append(rec)
        # Track rainy-night / rescue / shelter items
        if any(k in blob for k in ("雨夜", "搭车", "mirror_ride", "马车救助", "雪路救助", "屋檐避雨", "闭店雪夜", "求职", "照料")):
            rescue_items.append(rec)
        # Group by character archetype
        for arch, kws in [
            ("女骑士", ["女骑士"]),
            ("兽耳娘/猫女", ["兽耳娘", "猫女"]),
            ("贵族女郎", ["贵族女郎"]),
            ("龙娘", ["龙娘"]),
            ("蛇女", ["蛇女"]),
            ("半人马", ["半人马"]),
            ("人鱼/海妖", ["人鱼", "海妖", "siren"]),
            ("落魄女孩", ["落魄女孩"]),
            ("X3实机女英雄(Fxx)", ["X3英雄F"]),
        ]:
            if any(k in blob for k in kws):
                arch_stats[arch].append(rec)

print("\n=== X3 CHARACTER ARCHETYPE META PERFORMANCE (b93..b103) ===")
for arch, lst in sorted(arch_stats.items(), key=lambda kv: -sum(x["idx_x"] for x in kv[1]) / max(1, len(kv[1]))):
    n = len(lst)
    avg_x = sum(x["idx_x"] for x in lst) / n
    avg_m35 = sum(x["m35"] for x in lst) / n
    avg_ctr = sum(x["ctr"] for x in lst) / n
    avg_r15 = sum(x["r15"] for x in lst) / n
    best = max(lst, key=lambda x: x["idx_x"])
    print(f"{arch:16s} | n={n:2d} | avg_IPM=x{avg_x:.2f} | avg_M35={avg_m35:4.1f}% | avg_CTR={avg_ctr:4.2f}% | avg_R15={avg_r15:4.1f}% | best={best['id']}(x{best['idx_x']:.2f}, M35={best['m35']:.0f}%, CPI=${best['cpi']:.2f})")

print("\n=== ALL X3 HERO (Fxx) UA TESTS ===")
for x in sorted(hero_f_items, key=lambda r: -r["idx_x"]):
    print(f"{x['id']:6s}|{x['bn']:4s}|x{x['idx_x']:4.2f}|CPI=${x['cpi']:4.2f}|CTR={x['ctr']:5.2f}%|IR={x['ir']:4.1f}%|M35={x['m35']:3.0f}%|{x['name'][:52]}")

print("\n=== ALL RAINY-NIGHT RESCUE / SHELTER UA TESTS ===")
for x in sorted(rescue_items, key=lambda r: -r["idx_x"])[:20]:
    print(f"{x['id']:6s}|{x['bn']:4s}|x{x['idx_x']:4.2f}|CPI=${x['cpi']:4.2f}|CTR={x['ctr']:5.2f}%|IR={x['ir']:4.1f}%|R15={x['r15']:4.1f}%|M35={x['m35']:3.0f}%|{x['dur']:3.0f}s|{x['name'][:46]}")

# 3. Extract 6-beat visual breakdown of T3978 & T3853 + sample frames of X3 Hero F40/F17/F53/F26/F15/F50!
def grab_mp4(cid, rel_mp4):
    p = os.path.join(OUT, f"{cid}.mp4")
    if not os.path.exists(p) and rel_mp4:
        url = mbase.rstrip("/") + "/" + rel_mp4.lstrip("/")
        open(p, "wb").write(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), context=ctx, timeout=45).read())
    return p if os.path.exists(p) else None

# Build 6-beat storyboard for T3978 + T3853 + extract their audio
for cid, bn in [("T3978", "b100"), ("T3853", "b99")]:
    existing = os.path.join(BASE, "v2_视觉锚点", "_ua_scan_20261123", f"{cid}.mp4")
    if os.path.exists(existing):
        aud = os.path.join(OUT, f"{cid}_audio.mp3")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", existing, "-vn", "-acodec", "libmp3lame", "-q:a", "3", aud], check=False)

# Grab 1 close-up frame of every X3 Hero Fxx in hero_f_items + top archetypes (T3761猫耳, T3658女骑士, T3889贵族女郎, T4067半人马, T3757冰封龙娘)
hero_gallery = []
for x in sorted(hero_f_items, key=lambda r: -r["idx_x"]):
    p = grab_mp4(x["id"], x["mp4"])
    if p:
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", p], text=True).strip())
        jf = os.path.join(OUT, f"hero_{x['id']}.jpg")
        # take frame around 55% where hero face is front and clear
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{dur*0.55:.2f}", "-i", p, "-frames:v", "1", "-q:v", "2", jf], check=False)
        hero_gallery.append((f"{x['id']} {re.search(r'F\d+', x['name']).group(0)} (x{x['idx_x']:.2f}, M35:{int(x['m35'])}%)", jf))

if hero_gallery:
    W, H = 225, 400
    cols = min(6, len(hero_gallery))
    rows = (len(hero_gallery) + cols - 1) // cols
    sh = Image.new("RGB", (W * cols + 20, rows * (H + 28) + 20), (14, 16, 20))
    dr = ImageDraw.Draw(sh)
    for i, (lbl, jf) in enumerate(hero_gallery):
        r, c = divmod(i, cols)
        x0, y0 = 10 + c * W, 10 + r * (H + 28)
        im = Image.open(jf).convert("RGB")
        im.thumbnail((W - 6, H), Image.Resampling.LANCZOS)
        sh.paste(im, (x0 + (W - im.width) // 2, y0 + 20))
        dr.text((x0 + 4, y0), lbl[:32], fill=(245, 215, 130))
    out_g = os.path.join(OUT, "x3_heroes_fxx_gallery.jpg")
    sh.save(out_g, quality=90)
    print("\nSAVED X3 HEROES GALLERY:", out_g)
