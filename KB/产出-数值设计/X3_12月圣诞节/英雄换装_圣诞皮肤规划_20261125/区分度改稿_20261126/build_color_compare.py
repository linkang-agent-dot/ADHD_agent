"""圣诞至尊区分度 · 给用户看的彩图对比页（用户 11-26：不要黑影，直接看彩图，每对一行字）。

用法：python build_color_compare.py <本目录>
原画取本目录 选用原画/（绿幕图本地抠掉背景），标杆取客户端现役立绘。
"""
import base64, io, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

D = sys.argv[1]
SRC = os.path.join(D, "选用原画")
FL = "C:/x3-project/client/Assets/Res/UI/Spirits/Role/FullLength/"
H = 1000


def cut(path):
    im = Image.open(path).convert("RGBA")
    a = np.array(im)
    if a[..., 3].min() < 250:
        return im
    r, g, b = [a[..., i].astype(int) for i in range(3)]
    green = (g - np.maximum(r, b)) > 45
    lab, _ = ndimage.label(green)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    # 被人物围住的封闭绿幕（鹿腿之间、发丝缝）：强绿即判背景
    bg |= (g - np.maximum(r, b)) > 70
    bg = ndimage.binary_opening(bg, iterations=1) | ((g - np.maximum(r, b)) > 90)
    # 边缘去绿溢
    # 半透明处理：按绿溢量估算 alpha（绿幕 #00B140 的溢量≈113），再把绿幕底色从像素里减掉（反预乘）
    # 这几套配色本身没有绿色，薄纱/发丝/冰晶里透出的绿全按「透出的背景」处理
    scr = np.array([0, 177, 64], float)
    spill = np.clip(g - np.maximum(r, b), 0, None).astype(float)
    al = np.clip(1 - spill / 113.0, 0, 1)
    al[bg] = 0
    rgb = a[..., :3].astype(float)
    safe = np.maximum(al, 0.05)[..., None]
    rgb = (rgb - (1 - al)[..., None] * scr) / safe
    rgb = np.clip(rgb, 0, 255)
    a[..., :3] = rgb.astype(np.uint8)
    a[..., 3] = (al * 255).astype(np.uint8)
    return Image.fromarray(a)


def card(path):
    im = cut(path)
    # 按原画布高度等比缩放（不按人物外框裁上下），传说/至尊人物大小才可比；只裁左右空白
    im = im.resize((int(im.width * H / im.height), H), Image.LANCZOS)
    x0, _, x1, _ = im.getbbox()
    im = im.crop((max(x0 - 10, 0), 0, min(x1 + 10, im.width), H))
    bg = Image.new("RGBA", (im.width + 40, H + 40), (234, 236, 240, 255))
    bg.alpha_composite(im, (20, 20))
    buf = io.BytesIO()
    bg.convert("RGB").save(buf, "JPEG", quality=84)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode(), bg.width


rows = [
    ("圣夜骑士 · 赛米拉", "传说 · 圣夜骑士", "至尊 · 圣夜狂猎女王",
     os.path.join(SRC, "骑士_传说_霜银_抠图.png"), os.path.join(SRC, "骑士_至尊_圣夜狂猎女王_骑鹿_绿幕.png"),
     "至尊多了：骑上一头腾跃的白鹿，骑士升级成率领冬夜狂猎的女王；短裙换成曳地猎装长袍。", True),
    ("冰雪女王 · 爱莉希雅", "传说 · 冬日公主", "至尊 · 永冬女神",
     os.path.join(SRC, "女王_传说_冬日公主_v2_绿幕.png"), os.path.join(SRC, "女王_至尊_永冬女神_v2_绿幕.png"),
     "至尊多了：裙摆从胯部往下化成镶金冰晶的冰川，公主升级成冬之女神；小冠换成红宝石冰晶大冠，手持雪花权杖。", True),
    ("参照 · 艾琳娜（黑五）", "传说 · 月下猎手", "至尊 · 月神阿尔忒弥斯",
     FL + "Role_F_47_Skin02.png", FL + "Role_F_47_Skin03.png",
     "至尊多了：身后一轮巨大新月，猎手升级成月神；短装换成曳地长裙，姿势改成拉弓。", False),
    ("参照 · 星璃（黑五）", "传说 · 星夜女巫", "至尊 · 魔法女神赫卡忒",
     FL + "Role_F_44_Skin03.png", FL + "Role_F_44_Skin04.png",
     "至尊多了：一把等身高的金钥匙权杖和浮空魔典，女巫升级成魔法女神；尖帽换成金冠面纱。", False),
]

h = ["""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>圣诞至尊彩图对比</title><style>
:root{--bg:#f4f5f7;--card:#fff;--ink:#1d2129;--sub:#5c6370;--line:#e3e5e9;--acc:#9e1b24;--ref:#6b7280}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#15171c;--card:#1f2229;--ink:#e8eaed;--sub:#a3a9b3;--line:#2d313a;--acc:#e0606a;--ref:#9aa1ac}}
html,body{overflow-x:hidden}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 -apple-system,"Microsoft YaHei",sans-serif}
.wrap{max-width:1200px;margin:0 auto;padding:20px 16px 48px;box-sizing:border-box}
h1{font-size:22px;margin:0 0 16px}h2{font-size:17px;margin:28px 0 10px;color:var(--sub)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,540px),1fr));gap:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px;min-width:0}
.card h3{font-size:16px;margin:0 0 10px}.card.ref h3{color:var(--ref)}
.duo{display:flex;gap:10px;align-items:flex-end}
.cell{flex:1 1 0;min-width:0;text-align:center}.cell img{display:block;width:100%;height:auto;border-radius:8px}
.lab{margin-top:6px;font-weight:600;font-size:14px}.lab.s{color:var(--acc)}
.arrow{align-self:center;color:var(--sub);font-size:20px}
.diff{margin:12px 0 0;font-size:15px}
</style></head><body><div class="wrap"><h1>圣诞至尊：传说 → 至尊 彩图对比</h1>"""]
for i, (title, ll, sl, lp, sp, diff, new) in enumerate(rows):
    if i == 0:
        h.append('<h2>本次圣诞</h2><div class="grid">')
    if i == 2:
        h.append('</div><h2>参照：黑五现役两套</h2><div class="grid">')
    (li, lw), (si, sw) = card(lp), card(sp)
    # 按图宽分配格宽，两张显示高度一致，人物大小可比
    h.append(f'<div class="card{"" if new else " ref"}"><h3>{title}</h3><div class="duo">'
             f'<div class="cell" style="flex:{lw} 1 0"><img src="{li}" alt="{ll}"><div class="lab">{ll}</div></div>'
             f'<div class="arrow">→</div>'
             f'<div class="cell" style="flex:{sw} 1 0"><img src="{si}" alt="{sl}"><div class="lab s">{sl}</div></div></div>'
             f'<p class="diff">{diff}</p></div>')
h.append("</div></div></body></html>")
out = os.path.join(D, "圣诞至尊区分度_彩图对比.html")
open(out, "w", encoding="utf-8").write("".join(h))
print(out, os.path.getsize(out))
