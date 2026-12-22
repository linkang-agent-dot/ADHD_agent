"""赛米拉传说新配色 SMW：照抄返场案 prep_refs.py + anchor_from_B.py。
1) 原皮 101706 现役 idle 首帧（RGB+alpha）→ 1080x1440 → references/SMW_orig_idle_rgba.png / _anchor.png（灰底 #555555）
2) 定稿配色主画 候选3_酒红玫瑰金.png（1536x2048 绿幕）本地 chroma_key + despill → references/SMW_effect_cutout.png
3) 锚点：定稿主画抠出后按原皮 idle 外框高缩放、脚底 Y 和水平中心对齐 → references/SMW_idle_anchor.png（不重绘，颜色=定稿原样）
路径一律正斜杠。"""
import subprocess, sys, cv2, json, numpy as np
from pathlib import Path
from PIL import Image
R = Path(__file__).parent; REF = R / 'references'
SK = Path('C:/Users/linkang/.claude/skills/x3-media/scripts')
EFF = R.parent / '候选' / '候选3_酒红玫瑰金.png'
c = cv2.VideoCapture((R / 'source_orig' / 'RoleF1017_101706_idle_sbs.mp4').as_posix()); ok, f = c.read(); c.release(); assert ok
f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB); rgba = np.dstack([f[:, :810], f[:, 810:, 0]]).astype(np.uint8)
o = Image.fromarray(cv2.resize(rgba, (1080, 1440), interpolation=cv2.INTER_LANCZOS4), 'RGBA'); o.save(REF / 'SMW_orig_idle_rgba.png')
bg = Image.new('RGBA', o.size, '#555555'); bg.alpha_composite(o); bg.convert('RGB').save(REF / 'SMW_orig_idle_anchor.png')
cut = REF / 'SMW_effect_cutout_raw.png'; clean = REF / 'SMW_effect_cutout.png'
subprocess.run([sys.executable, (SK / 'chroma_key.py').as_posix(), '--in', EFF.as_posix(), '--out', cut.as_posix()], check=True)
subprocess.run([sys.executable, (SK / 'despill_alpha.py').as_posix(), '--in', cut.as_posix(), '--out', clean.as_posix()], check=True)


def bbox(im):
    a = np.array(im)[:, :, 3]; n, lab, st, _ = cv2.connectedComponentsWithStats((a > 32).astype(np.uint8), 8)
    keep = [i for i in range(1, n) if st[i, 4] >= 25]; ys, xs = np.where(np.isin(lab, keep)); return (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)


b = Image.open(clean).convert('RGBA'); bb = bbox(b); cutim = b.crop(bb); ob = bbox(o)
s = (ob[3] - ob[1]) / cutim.height; cutim = cutim.resize((round(cutim.width * s), round(cutim.height * s)), Image.Resampling.LANCZOS)
cx = (ob[0] + ob[2]) / 2; xy = (round(cx - cutim.width / 2), ob[3] - cutim.height)
an = Image.new('RGBA', (1080, 1440), (0, 0, 0, 0)); an.alpha_composite(cutim, xy); an.save(REF / 'SMW_idle_anchor_rgba.png')
bg = Image.new('RGBA', an.size, '#555555'); bg.alpha_composite(an); bg.convert('RGB').save(REF / 'SMW_idle_anchor.png')
info = {'effect_src': EFF.as_posix(), 'orig_bbox': ob, 'effect_bbox': bb, 'scale': s, 'xy': xy, 'anchor_bbox': bbox(an)}
(R / 'refs_manifest.json').write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding='utf-8'); print(info)
# 对照图：原皮 idle 首帧｜新锚点｜50% 叠影
W, H = 540, 720; a1 = Image.open(REF / 'SMW_orig_idle_anchor.png'); a2 = Image.open(REF / 'SMW_idle_anchor.png')
sh = Image.new('RGB', (W * 3, H), 'white')
for i, im in enumerate([a1, a2, Image.blend(a1, a2, .5)]): sh.paste(im.resize((W, H)), (i * W, 0))
sh.save(R / 'qa' / 'anchor_cmp_SMW.jpg', quality=90)
