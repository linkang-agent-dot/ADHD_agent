"""OAP 网页累充档位图·黑五黑金版（10-26 FINAL）：黑大理石底(取自头图B) + 金双线框 + 中心光晕 + 金砖堆 + 右上「BONUS +x%」角标。
用法：python make_bf_tiles.py <金砖源图目录> <输出目录>
  源图＝pay2 商品缩略图 src_<价格>.img（下载地址见 ../档位图/make_tier_thumbs.py）。
改档位/返利率：改 TIERS（档 → 用哪堆金砖）和 RATES（本段返利%）。平台要求 PNG ≤300KB、1:1；底部 62px 留给网页数量条。"""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
src, out = sys.argv[1], sys.argv[2]
HEAD_B = r"C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/OAP网页累充/头图/B_黑五返金砖头图_1212.png"
# 12 档（10-26 加 4 档）：按门槛从小到大 39(100) 40(500) 31(1000) 32(3000) 33(5000) 34(10000) 41(15000) 35(20000) 36(40000) 37(60000) 42(80000) 38(100000)
TIERS = [(39, '0.99'), (40, '0.99'), (31, '4.99'), (32, '4.99'), (33, '9.99'), (34, '9.99'), (41, '19.99'), (35, '19.99'), (36, '49.99'), (37, '99.99'), (42, '99.99'), (38, '199.99')]
RATES = {39: 5, 40: 5, 31: 5, 32: 5, 33: 10, 34: 10, 41: 15, 35: 15, 36: 15, 37: 20, 42: 20, 38: 20}
S, TOP, SIDE, BOTTOM = 256, 22, 26, 62
GOLD, GOLD2 = (232, 184, 82, 255), (255, 222, 140, 255)

bg = Image.open(HEAD_B).convert('RGBA').crop((120, 10, 440, 330)).resize((S, S), Image.LANCZOS)
bg = Image.alpha_composite(bg, Image.new('RGBA', (S, S), (0, 0, 0, 110)))
glow = Image.new('RGBA', (S, S), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((40, 30, 216, 180), fill=(255, 190, 60, 120))
base = Image.alpha_composite(bg, glow.filter(ImageFilter.GaussianBlur(28)))
dr = ImageDraw.Draw(base)
dr.rectangle((10, 10, S - 11, S - 11), outline=GOLD2, width=1)
for x, y in [(10, 10), (S - 11, 10), (10, S - 11), (S - 11, S - 11)]:
    dr.polygon([(x, y - 6), (x + 6, y), (x, y + 6), (x - 6, y)], fill=GOLD2)

crops = {}
for code, p in TIERS:
    im = Image.open(f'{src}/src_{p}.img').convert('RGBA')
    crops[code] = im.crop(im.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox())
k = min((S - 2 * SIDE) / max(c.width for c in crops.values()), (S - TOP - BOTTOM) / max(c.height for c in crops.values()))
fbig = ImageFont.truetype(r"C:/Windows/Fonts/seguibl.ttf", 30)
fsm = ImageFont.truetype(r"C:/Windows/Fonts/seguibl.ttf", 13)
for code, _ in TIERS:
    c = crops[code].resize((round(crops[code].width * k), round(crops[code].height * k)), Image.LANCZOS)
    cv = base.copy(); cv.paste(c, ((S - c.width) // 2, S - BOTTOM - c.height), c)
    W, H = 104, 58
    badge = Image.new('RGBA', (W, H)); b = ImageDraw.Draw(badge)
    for y in range(H):
        t = y / H; b.line([(0, y), (W, y)], fill=(int(255 - 20 * t), int(140 - 60 * t), int(40 - 20 * t), 255))
    mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).rounded_rectangle((0, -30, W + 30, H), radius=22, fill=255)
    badge.putalpha(mask); b = ImageDraw.Draw(badge)
    b.text((W / 2 + 2, 16), "BONUS", font=fsm, fill=(255, 240, 200, 255), anchor='mm')
    b.text((W / 2 + 2, 38), f"+{RATES[code]}%", font=fbig, fill=(255, 255, 255, 255), anchor='mm', stroke_width=2, stroke_fill=(150, 40, 0, 255))
    cv.alpha_composite(badge, (S - W - 3, 3))
    ImageDraw.Draw(cv).rectangle((3, 3, S - 4, S - 4), outline=GOLD, width=3)
    cv.convert('RGB').save(f'{out}/oap_topup_{code}.png', optimize=True)
