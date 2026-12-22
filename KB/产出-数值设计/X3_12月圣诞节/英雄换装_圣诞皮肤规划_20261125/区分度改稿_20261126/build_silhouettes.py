"""圣诞至尊区分度改稿 · 第1步：传说/至尊同源黑影 + 单文件 HTML。

黑影只从彩色原画的前景 Alpha 提取（不独立 AI 生成）：
- 绿幕原画：与画布外缘连通、且 G-max(R,B)>阈值 的像素判背景（确定性抠法，参考 chroma_cut.py 思路）
- 已透明的 PNG（grfal remove_background 结果）：直接用其 alpha
同一对两张按原画布等高缩放、底边对齐，保证大小可比。

用法：python build_silhouettes.py <raw目录> <输出目录>
"""
import base64, io, sys, os
import numpy as np
from PIL import Image
from scipy import ndimage

RAW, OUT = sys.argv[1], sys.argv[2]
FL = "C:/x3-project/client/Assets/Res/UI/Spirits/Role/FullLength/"
H = 900  # 黑影展示高度


def alpha_of(path):
    im = Image.open(path).convert("RGBA")
    a = np.array(im)
    if a[..., 3].min() < 250:  # 已透明
        return a[..., 3] > 40
    r, g, b = [a[..., i].astype(int) for i in range(3)]
    green = (g - np.maximum(r, b)) > 45
    lab, _ = ndimage.label(green)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    fg = ~bg
    fg = ndimage.binary_opening(fg, iterations=1)
    # 去掉小碎块
    lab2, n = ndimage.label(fg)
    if n:
        sizes = ndimage.sum(fg, lab2, range(1, n + 1))
        keep = [i + 1 for i, s in enumerate(sizes) if s > 0.002 * fg.size]
        fg = np.isin(lab2, keep)
    return fg


def silhouette(mask, canvas_h):
    """mask(原画布) -> 黑影图：按原画布高度等比缩到 H，裁左右空白，白底黑影。"""
    img = Image.fromarray((~mask * 255).astype(np.uint8))  # 黑=前景
    s = H / canvas_h
    img = img.resize((int(img.width * s), H), Image.LANCZOS)
    arr = np.array(img)
    cols = np.where((arr < 128).any(axis=0))[0]
    x0, x1 = max(cols.min() - 20, 0), min(cols.max() + 20, arr.shape[1])
    return img.crop((x0, 0, x1, H)), float((arr < 128).sum()) / 1000


def color_thumb(path, mask, canvas_h):
    im = Image.open(path).convert("RGBA")
    a = np.array(im)
    a[..., 3] = np.where(mask, 255, 0)
    im = Image.fromarray(a)
    s = H / canvas_h
    im = im.resize((int(im.width * s), H), Image.LANCZOS)
    bg = Image.new("RGBA", im.size, (236, 238, 242, 255))
    bg.alpha_composite(im)
    return bg.convert("RGB")


def b64(img, fmt="PNG"):
    buf = io.BytesIO()
    img.save(buf, fmt, optimize=True) if fmt == "PNG" else img.save(buf, fmt, quality=82)
    return "data:image/%s;base64," % fmt.lower() + base64.b64encode(buf.getvalue()).decode()


def pair(lp, sp, save_prefix):
    out = []
    for tag, p in (("legend", lp), ("supreme", sp)):
        m = alpha_of(p)
        h = m.shape[0]
        sil, area = silhouette(m, h)
        sil.save(os.path.join(OUT, f"{save_prefix}_{tag}_黑影.png"))
        out.append((sil, area, m, h, p))
    return out


os.makedirs(OUT, exist_ok=True)
K = pair(os.path.join(RAW, "knight_legend_cut.png"), os.path.join(RAW, "knight_supreme_K1v2_A.png"), "骑士")
Q = pair(os.path.join(RAW, "queen_legend_green.png"), os.path.join(RAW, "queen_supreme_Q1_green_alt1.png"), "女王")
B = pair(FL + "Role_F_47_Skin02.png", FL + "Role_F_47_Skin03.png", "标杆艾琳娜") + \
    pair(FL + "Role_F_44_Skin03.png", FL + "Role_F_44_Skin04.png", "标杆星璃")

rows = [
    ("圣夜骑士 · 赛米拉", K,
     ["传说 · 圣夜骑士（沿用已有霜银稿）：人间骑士，长枪、肩甲、开衩短裙，身后什么都没有。",
      "至尊 · 圣夜狂猎女王（K1）：率领冬夜狂猎的女王，身侧多了一头侧身站立、鹿角高过头顶的白鹿坐骑（她牵着缰绳），这是唯一的主角元素；衣服改成曳地猎装长袍，配色还是传说的夜蓝、冰银、绯红。"]),
    ("冰雪女王 · 爱莉希雅", Q,
     ["传说 · 冬日公主（新出，降一级）：冬宫的年轻公主，及膝白裙、红丝绒胸衣、短毛披肩、小冠，手里是原有的短刃。",
      "至尊 · 永冬女神（Q1）：冰雪女王的神话形态，裙摆从胯部往下结成冰川铺在地上，这是唯一的主角元素；配色延续传说的象牙白、绯红和金。"]),
]
bench = [("现役标杆 · 艾琳娜（黑五）", B[:2], ["传说 月下猎手", "至尊 月神阿尔忒弥斯"]),
         ("现役标杆 · 星璃（黑五）", B[2:], ["传说 星夜女巫", "至尊 魔法女神赫卡忒"])]


def ratio(p):
    return p[1][1] / p[0][1]


html = ["""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>圣诞至尊区分度黑影</title><style>
:root{--bg:#f4f5f7;--card:#fff;--ink:#1d2129;--sub:#5c6370;--line:#e3e5e9;--acc:#9e1b24}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#15171c;--card:#1f2229;--ink:#e8eaed;--sub:#a3a9b3;--line:#2d313a;--acc:#e0606a}}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 -apple-system,"Microsoft YaHei",sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:20px 16px 48px}
h1{font-size:22px;margin:0 0 4px}.lead{color:var(--sub);margin:0 0 18px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;margin:0 0 18px}
.card h2{font-size:18px;margin:0 0 10px}
.duo{display:flex;gap:16px;align-items:flex-end;justify-content:center;flex-wrap:wrap}
.cell{text-align:center;min-width:0;max-width:100%}.cell img{display:block;margin:0 auto;height:auto;max-height:min(60vh,520px);width:auto;max-width:100%;background:#fff;border-radius:8px;border:1px solid var(--line)}
.tag{font-weight:600;margin:6px 0 0}.tag.s{color:var(--acc)}
ol{margin:12px 0 0;padding-left:20px}li{margin:4px 0}
.metric{color:var(--sub);font-size:13px;margin-top:6px}
.bench .cell img{max-height:min(34vh,300px)}.benchrow{display:flex;gap:28px;flex-wrap:wrap;justify-content:center}
details{margin-top:10px}summary{cursor:pointer;color:var(--sub)}
.color .cell img{max-height:min(40vh,360px)}
html,body{overflow-x:hidden}.wrap{box-sizing:border-box}
</style></head><body><div class="wrap">
<h1>圣诞至尊「传说 → 至尊」同源黑影 · 第 1 步</h1>
<p class="lead">只看黑影，判断两档能不能一眼分开。黑影从彩色原画的前景轮廓直接提取，不是另外画的；每对两张按同一画布高度缩放、底边对齐。方向按 11-26 用户拍板：骑士 K1、女王 Q1、女王传说降一级。</p>"""]
for title, p, desc in rows:
    html.append(f'<div class="card"><h2>{title}</h2><div class="duo">')
    html.append(f'<div class="cell"><img src="{b64(p[0][0])}" alt="传说黑影"><div class="tag">传说</div></div>')
    html.append(f'<div class="cell"><img src="{b64(p[1][0])}" alt="至尊黑影"><div class="tag s">至尊</div></div></div>')
    html.append("<ol>" + "".join(f"<li>{d}</li>" for d in desc) + "</ol>")
    html.append(f'<div class="metric">黑影面积：至尊是传说的 {ratio(p):.2f} 倍（现役标杆：艾琳娜 {ratio(B[:2]):.2f} 倍、星璃 {ratio(B[2:]):.2f} 倍）</div>')
    html.append('<details><summary>看彩色原画（仅供核对黑影来源，配色和细节第 2 步再定）</summary><div class="duo color">')
    for tag, it in (("传说", p[0]), ("至尊", p[1])):
        html.append(f'<div class="cell"><img src="{b64(color_thumb(it[4], it[2], it[3]), "JPEG")}" alt="{tag}彩图"><div class="tag">{tag}</div></div>')
    html.append("</div></details></div>")
html.append('<div class="card bench"><h2>对照：现役黑五两对的黑影</h2><div class="benchrow">')
for title, p, labs in bench:
    html.append(f'<div><div class="tag">{title}</div><div class="duo">')
    for (sil, *_), lab in zip(p, labs):
        html.append(f'<div class="cell"><img src="{b64(sil)}" alt="{lab}"><div class="tag">{lab}</div></div>')
    html.append("</div></div>")
html.append("</div></div></div></body></html>")
path = os.path.join(OUT, "圣诞至尊区分度_同源黑影_第1步.html")
open(path, "w", encoding="utf-8").write("".join(html))
print(path, os.path.getsize(path))
for n, p in (("骑士", K), ("女王", Q), ("艾琳娜", B[:2]), ("星璃", B[2:])):
    print(n, "面积比", round(ratio(p), 2))
