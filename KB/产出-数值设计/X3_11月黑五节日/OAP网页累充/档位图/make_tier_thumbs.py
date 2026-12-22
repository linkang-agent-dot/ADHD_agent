"""OAP 网页累充档位图：用网页商城现成的金砖堆缩略图，统一比例缩放进 256x256 透明方图，底部留 62px 给网页的数量条。
用法：python make_tier_thumbs.py <源图目录> <输出目录>
源图＝pay2 商品缩略图（392x272 透明 PNG），下载地址：
  https://pf-chat-cn2cn-a.tap4fun.com/x3-beta/oap_web_group-com.gamename.oap.<价格>/goods/thumbnail  → 存成 src_<价格>.img
平台要求：PNG、<=300KB、推荐 1:1。"""
import sys
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
TIERS = [(31, '0.99'), (32, '4.99'), (33, '9.99'), (34, '19.99'), (35, '49.99'), (36, '99.99'), (37, '199.99'), (38, '199.99')]
S, TOP, SIDE, BOTTOM = 256, 14, 16, 62
crops = {}
for code, p in TIERS:
    im = Image.open(f'{src}/src_{p}.img').convert('RGBA')
    crops[code] = im.crop(im.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox())
k = min((S - 2 * SIDE) / max(c.width for c in crops.values()), (S - TOP - BOTTOM) / max(c.height for c in crops.values()))
for code, _ in TIERS:
    c = crops[code].resize((round(crops[code].width * k), round(crops[code].height * k)), Image.LANCZOS)
    cv = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    cv.paste(c, ((S - c.width) // 2, S - BOTTOM - c.height), c)
    cv.save(f'{out}/oap_topup_{code}.png')
