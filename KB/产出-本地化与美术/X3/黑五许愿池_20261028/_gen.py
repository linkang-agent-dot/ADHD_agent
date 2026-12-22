# 黑五许愿池 3 张图（照万圣做法：保留周年原图构图，换黑五黑金金秋主题）。用法: python _gen.py <icon|bg|fountain>
import json, subprocess, sys, os, re, urllib.request
W = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(W, '_参考图')
G = r"C:\Users\linkang\.claude\skills\grfal-api\scripts\call_grfal.py"
NO = " Absolutely NO pumpkins, NO gourds, NO jack-o-lanterns, NO bats, NO purple. NO text, NO letters, NO numbers."
STYLE = " Theme: Black Friday x Thanksgiving harvest luxury — glossy black onyx/marble with rich gold filigree, warm amber candle glow, a few crimson-and-gold maple leaves and golden wheat ears as accents. Same painterly semi-realistic game UI rendering as the references."
JOBS = {
 'icon': dict(refs=['img_Activity_halloween_wish_icon.png','img_Activity_bf_icon_1.png'], ar='1:1', bg='transparent',
   p="A small game activity entry icon of an ornate wishing well, composition and size like the FIRST reference (a wishing well icon): a round stone well rim with a little roof frame, glowing warm amber magical water inside with gold coins, a golden bucket. Rendering and palette like the SECOND reference (a Black Friday icon)."),
 'bg': dict(refs=['img_Activity_anniv_wishpool_bg.png','img_Activity_bf_bg_14.png'], ar='1:1', bg='opaque',
   p="Recreate the FIRST reference image with exactly the same composition and layout: ornate decorative frame along the top and both sides, a large empty dark centre, and an elliptical reflective pool floor at the bottom. Restyle it to the new theme; keep the centre dark and empty for UI."),
 'fountain': dict(refs=['img_Activity_anniv_wishpool_fountain.png','img_Activity_bf_bg_14.png'], ar='2:3', bg='transparent',
   p="Recreate the FIRST reference object with exactly the same structure: a three-tier ornate fountain with round basins, water spilling over each tier, a round base and a decorative topper, same camera angle. Restyle: black onyx basins with gold rims and filigree, glowing warm amber/golden water, small maple-leaf and wheat ornaments on the rims, the topper becomes a golden maple-leaf finial. Transparent background, isolated object."),
}
job = sys.argv[1]; j = JOBS[job]
params = {"prompt": j['p'] + STYLE + NO, "model": "gpt", "aspect_ratio": j['ar'], "num_images": 2, "background": j['bg']}
cmd = [sys.executable, G, "--tool", "generate_image", "--params", json.dumps(params), "--sync", "--timeout", "1500"]
for f in j['refs']: cmd += ["--file", "reference_images=" + os.path.join(R, f)]
out = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, PYTHONIOENCODING='utf-8')).stdout
open(os.path.join(W, '_raw', f'log_{job}.txt'), 'w', encoding='utf-8').write(out)
for k, u in enumerate(re.findall(r'https://grfal[^"]+\.png', out)):
    urllib.request.urlretrieve(u, os.path.join(W, '_raw', f'{job}_{k}.png')); print('saved', job, k)
