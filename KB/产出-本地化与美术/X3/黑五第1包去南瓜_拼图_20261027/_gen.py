# 黑五第1包缺图：大富翁背景去南瓜（局部重绘）+ 拼图大图 4 张。用法: python _gen.py <job>
import json, subprocess, sys, os, urllib.request
W = os.path.dirname(os.path.abspath(__file__))
G = r"C:\Users\linkang\.claude\skills\grfal-api\scripts\call_grfal.py"
NOPUMP = " Absolutely NO pumpkins, NO gourds, NO squash, NO jack-o-lanterns anywhere. NO text, NO letters, NO numbers."
BG = {
 "elina": "Inside the masked areas, replace the pumpkins with a small navy-blue gift box tied with a silver satin ribbon, a few crimson maple leaves and golden wheat ears, matching the cool moonlit silver-blue lighting, painterly game illustration, seamless blend with surrounding marble and foliage.",
 "crystal": "Inside the masked areas, replace the pumpkins with luxurious black and crimson gift boxes tied with gold ribbons, strands of pearls and a few red maple leaves, warm candle-lit opera-house lighting, painterly game illustration, seamless blend with surroundings.",
 "celeste": "Inside the masked areas, replace the pumpkins with a small deep-navy gift box tied with a gold ribbon, small golden star ornaments and a few red maple leaves resting on the dark blue velvet drape, warm candlelight, painterly game illustration, seamless blend with surroundings.",
}
HERO = {
 "elina": "Elina, the silver-haired moon goddess huntress in her deep-blue gown with silver leaf armour and silver antler-crescent tiara, holding her silver bow lowered (no arrow), a hanging lantern, moonlit silver birch forest with crescent moon",
 "crystal": "Crystal, the elegant black-haired lady with glasses in her black-swan feathered evening gown with long black gloves, seated in a red velvet opera box, grand theatre with golden balconies and warm lights",
 "elysia": "Elysia, the platinum-blonde autumn nymph in her flowing crimson-and-gold leaf dress, holding a wicker basket of red apples and pomegranates, sunlit autumn courtyard under grape vines and golden leaves",
 "celeste": "Celeste, the golden-haired sorceress with braided hair and golden star headpiece in her black silk robe with gold trim, at her bedroom vanity putting on a golden star earring, candles, a moonlit window with stars",
}
def run(tool, params, files, out):
    cmd = [sys.executable, G, "--tool", tool, "--params", json.dumps(params, ensure_ascii=False), "--sync", "--timeout", "1500"]
    for k, v in files: cmd += ["--file", f"{k}={v}"]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    print(p.stdout[-3000:], p.stderr[-1500:])
    txt = p.stdout
    i = txt.rfind('{"success"')
    r = json.loads(txt[i:]) if i >= 0 else {}
    urls = r.get("result") or []
    if isinstance(urls, str): urls = [urls]
    for k, u in enumerate(urls):
        dst = out if k == 0 else out.replace(".png", f"_alt{k}.png")
        urllib.request.urlretrieve(u, dst); print("saved", dst)
job = sys.argv[1]
kind, n = job.split(":")
if kind == "bg":
    R = os.path.join(W, "大富翁背景", "_raw")
    run("image_mask_edit", {"prompt": BG[n] + NOPUMP, "model": "gpt", "num_images": 2},
        [("image_path", os.path.join(R, f"{n}_in_1080.png")), ("mask_path", os.path.join(R, f"{n}_mask_1080.png"))],
        os.path.join(R, f"{n}_out_1080.png"))
elif kind == "pz":
    P = os.path.join(W, "拼图", "_raw"); ref = os.path.join(W, "_参考图")
    prompt = ("same art style as the reference images: 2D illustration, cartoon semi-painted rendering, rich detail, clean outlines, painterly shading. "
      f"A square illustration, {HERO[n]}. The character design, face, outfit, hair, colours and the scene must match the FIRST reference image exactly "
      "(same character, same outfit, same setting), but recomposed as a square picture: character shown from head to at least mid-thigh, posed gracefully and dressed exactly as in the first reference, "
      "filling the centre, rich scene detail around. Composition, lighting richness and finish quality like the SECOND reference image. "
      "Do NOT draw the golden card frame, NO border, NO frame of any kind, full-bleed picture. Do NOT add any new object, prop or accessory not present in the first reference." + NOPUMP)
    run("generate_image", {"prompt": prompt, "model": "gpt", "aspect_ratio": "1:1", "num_images": 2},
        [("reference_images", os.path.join(ref, f"card_{n}_face1.png")), ("reference_images", os.path.join(ref, "img_Activity_anniv_voyage_puzzle_bg_frost.png"))],
        os.path.join(P, f"puzzle_{n}_raw.png"))

# 盖板候选：python _gen.py tile:<a|b|c>
TILE = {
 "a": "a stylised standing turkey bird silhouette with fanned tail feathers",
 "b": "a cornucopia horn of plenty overflowing with wheat ears, grapes and apples (no pumpkin)",
 "c": "an elegant shopping bag with a hanging price tag and a small sparkle star (Black Friday)",
}
if kind == "tile":
    T = os.path.join(W, "盖板", "_raw"); ref = os.path.join(W, "_参考图")
    prompt = ("Same flat icon style as the reference tiles: a square tile, solid deep black background with a subtle fine texture and a thin gold inner border line, "
      f"centred flat single-colour pale-gold silhouette emblem of {TILE[n]}, no shading gradients on the emblem, bold simple shapes, readable at small size, "
      "exactly like the reference tiles' layout and proportions (emblem occupies about 65% of the tile)." + NOPUMP)
    run("generate_image", {"prompt": prompt, "model": "gpt", "aspect_ratio": "1:1", "num_images": 1},
        [("reference_images", os.path.join(ref, f)) for f in ["img_Activity_hw_voyage_puzzle_tile.png", "img_Activity_anniv_voyage_puzzle_tile.png", "img_Activity_circus_puzzle_tile.png"]],
        os.path.join(T, f"tile_{n}_raw.png"))
