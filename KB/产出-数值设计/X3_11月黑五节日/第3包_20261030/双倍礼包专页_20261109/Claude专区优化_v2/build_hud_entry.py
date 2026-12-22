"""主界面 HUD 入口效果图：在 eb 实机截图（07_主界面待机，1080×1920）上，把网格第 4 行第 5 列那个 GM 测试宝箱（02:24:31，eb 测 3735 开的，非现役）
换成双倍礼包入口：Codex 蓝金 ×2 券图标 + 「双倍礼包」标签 + 红底白字券数量角标。尺寸、标签字样、角标位置照同一网格的邻居量。
网格：列中心 x≈98/253/410/565/720，行间距 140；第 4 行图标中心 y≈845，标签中心 y≈887，角标中心 ≈(+33,-28)。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent
SRC = ROOT.parent / 'refs' / '现役入口_20261109' / '07_主界面待机_HUD图标列_含红点角标.png'
OUT = ROOT / 'entry_marks' / 'H1_主界面HUD入口.png'
im = Image.open(SRC).convert('RGBA')

# 1) 抹掉测试宝箱：用正下方同宽的空草地补（草地纹理连续）
box = (640, 806, 806, 918)
patch = im.crop((box[0], box[1] + 135, box[2], box[3] + 135))
mask = Image.new('L', patch.size, 0)
ImageDraw.Draw(mask).rounded_rectangle((10, 10, patch.width - 10, patch.height - 10), 18, fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(7))  # 羽化，避免方块接缝
im.paste(patch, box[:2], mask)

# 2) 券图标：宽 118（邻居图标宽约 105~120），中心 (720, 842)，带一点落地阴影
cp = Image.open(ROOT / '_assets/coupon_x2.png').convert('RGBA')
w = 118; cp = cp.resize((w, round(cp.height * w / cp.width)), Image.LANCZOS)
cx, cy = 720, 842
sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
# 邻居图标底下都有一块半透明深褐菱形底座，照着补一块
d.polygon([(cx, cy - 52), (cx + 66, cy + 6), (cx, cy + 62), (cx - 66, cy + 6)], fill=(58, 38, 18, 120), outline=(120, 90, 50, 150))
d.ellipse((cx - 48, cy + 22, cx + 48, cy + 44), fill=(0, 0, 0, 110)); sh = sh.filter(ImageFilter.GaussianBlur(5))
im = Image.alpha_composite(im, sh)
im.alpha_composite(cp, (cx - cp.width // 2, cy - cp.height // 2))

# 3) 标签：和「酒馆狂欢」同字号同描边（米白字 + 深褐描边）
d = ImageDraw.Draw(im)
f = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 27)
t = '双倍礼包'; tw = d.textlength(t, font=f)
d.text((cx - tw / 2, 870), t, font=f, fill=(255, 238, 196), stroke_width=3, stroke_fill=(70, 38, 14))

# 4) 券数量角标：照「储物箱 2」那种红圆底 + 白色粗数字 + 深色描边，位置照邻居红点（图标右上）
bx, by, r = cx + 34, cy - 40, 17
d.ellipse((bx - r - 2, by - r - 2, bx + r + 2, by + r + 2), fill=(90, 16, 14))
d.ellipse((bx - r, by - r, bx + r, by + r), fill=(206, 40, 34))
fn = ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', 38)
n = '3'; nw = d.textlength(n, font=fn)
d.text((bx - nw / 2 + 3, by - 25), n, font=fn, fill=(255, 255, 255), stroke_width=3, stroke_fill=(40, 20, 15))

OUT.parent.mkdir(exist_ok=True)
im.convert('RGB').save(OUT)
im.convert('RGB').crop((0, 340, 1080, 960)).save(ROOT / 'entry_marks' / '_hud_peek.png')
print('ok', OUT)
