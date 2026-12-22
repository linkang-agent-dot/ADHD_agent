# -*- coding: utf-8 -*-
"""家具 2D 化试做：把透明家具件 + Q 版小人帧摆进房间壳，出合成大厅图 + 与效果图并排 + 原图标|重绘对照。

用法: python compose_hall.py            (路径全部相对本脚本所在目录的上一级 = 案子目录)
换皮/换家具: 只改下面 LAYOUT 表（每件 = 目标宽度 px + 包围盒左上角），人物改 CHARS。
统一像素比例约定: 画布 2048x1152，人物站高 ≈ 240px，家具宽度按"相对人物的真实大小"定（见 LAYOUT 注释）。
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HALL = os.path.join(os.path.dirname(K), 'X3_Q版家园小样_20261020')
CUT = os.path.join(K, '02_重绘_透明件')
OUT = os.path.join(K, '04_合成')
os.makedirs(OUT, exist_ok=True)

# key: (目标宽 px, 包围盒左, 包围盒上)  ——宽度 = 人物站高 240px 的倍数凭真实尺寸估
LAYOUT = {
    'bed':            (520, 620, 350),   # 双人床 ≈ 2.2 人高
    'sofa_valentine': (370, 1210, 330),  # 双人沙发 ≈ 1.5 人高
    'piano':          (400, 1600, 470),  # 立式钢琴+琴凳
    'chair_steam':    (250, 1180, 690),  # 单人椅
    'bonfire':        (320, 360, 760),   # 篝火
}
# 人物: (帧文件, 锚点x, 锚点y, 画布落点x, 画布落点y)
CHARS = [
    ('sit_frames/sit_05.png', 75.0, 173.1, None, None),   # 坐沙发，落点由沙发座面算
    ('idle_frames/idle_00.png', 73.5, 246.7, 330, 1010),  # 站在篝火旁
]
SOFA_SEAT = (0.42, 0.60)  # 沙发包围盒内座面中心（比例），目测标一次


def load_cut(key, w):
    im = Image.open(os.path.join(CUT, key + '.png')).convert('RGBA')
    im = im.crop(im.getbbox())
    h = round(im.height * w / im.width)
    return im.resize((w, h), Image.LANCZOS)


def shadow(size, alpha=90):
    w, h = size
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([0, 0, w - 1, h - 1], fill=(40, 20, 5, alpha))
    return sh.filter(ImageFilter.GaussianBlur(max(2, h // 6)))


def place_all(room):
    """在任意 2048x1152 房间底图上摆家具+人物，返回 RGB 图。"""
    canvas = room.convert('RGBA').copy()
    items = []
    for key, (w, x, y) in LAYOUT.items():
        im = load_cut(key, w)
        items.append((y + im.height, key, im, x, y))
    seat = None
    sofa = [i for i in items if i[1] == 'sofa_valentine'][0]
    seat = (sofa[3] + SOFA_SEAT[0] * sofa[2].width, sofa[4] + SOFA_SEAT[1] * sofa[2].height)
    sprites = []
    for f, ax, ay, px, py in CHARS:
        im = Image.open(os.path.join(HALL, '04_序列帧', f)).convert('RGBA')
        if px is None:
            px, py = seat
            sort_y = sofa[0] + 1  # 坐在沙发上 = 画在沙发之后
        else:
            sort_y = py
        sprites.append((sort_y, f, im, round(px - ax), round(py - ay)))
    # 地面阴影先画
    for bottom, key, im, x, y in items:
        sw, sh_ = int(im.width * 0.9), int(im.width * 0.28)
        canvas.alpha_composite(shadow((sw, sh_)), (x + (im.width - sw) // 2, bottom - sh_ + sh_ // 4))
    for sy, f, im, x, y in sprites:
        if 'idle' in f:
            canvas.alpha_composite(shadow((90, 26), 110), (x + 30, y + 233))
    for _, _, im, x, y in sorted(items + sprites, key=lambda t: t[0]):
        canvas.alpha_composite(im, (x, y))
    return canvas.convert('RGB')


def main():
    room = Image.open(os.path.join(K, '03_房间壳', 'room_shell_alt1.png'))
    canvas = place_all(room)
    canvas.save(os.path.join(OUT, 'FINAL_家具2D化_合成大厅.png'))

    # 与效果图并排
    eff = Image.open(os.path.join(HALL, '01_效果图', 'FINAL_家园大厅效果图.png')).convert('RGB').resize((2048, 1152))
    font = _font(44)
    sbs = Image.new('RGB', (2048 * 2 + 40, 1152 + 90), (24, 24, 24))
    sbs.paste(eff, (0, 90)); sbs.paste(canvas, (2048 + 40, 90))
    d = ImageDraw.Draw(sbs)
    d.text((20, 20), '左：10-20 效果图（纯 AI 想象）', fill=(255, 230, 160), font=font)
    d.text((2048 + 60, 20), '右：本次合成（现有家具/房间皮 AI 重绘后摆进去）', fill=(255, 230, 160), font=font)
    sbs.save(os.path.join(OUT, 'FINAL_合成vs效果图_并排.png'))
    print('ok')


def _font(sz):
    for p in [r'C:\Windows\Fonts\msyh.ttc', r'C:\Windows\Fonts\simhei.ttf']:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def compare_sheet():
    """原图标 | 重绘 对照（家具 5 件 + 房间皮 3 件）。"""
    rows = [('piano', '钢琴'), ('bed', '实木床'), ('sofa_valentine', '绯梦沙发'), ('chair_steam', '齿轮转椅'), ('bonfire', '篝火')]
    C = 420; font = _font(30)
    sheet = Image.new('RGB', (C * len(rows), C * 2 + 60), (36, 36, 36))
    d = ImageDraw.Draw(sheet)
    for i, (k, name) in enumerate(rows):
        for r, (path, crop) in enumerate([(os.path.join(K, '00_原图标', k + '.png'), False), (os.path.join(CUT, k + '.png'), True)]):
            im = Image.open(path).convert('RGBA')
            if crop:
                im = im.crop(im.getbbox())
            im.thumbnail((C - 40, C - 40), Image.LANCZOS)
            cell = Image.new('RGBA', (C, C), (58, 52, 46, 255) if r == 0 else (74, 60, 46, 255))
            cell.alpha_composite(im, ((C - im.width) // 2, (C - im.height) // 2))
            sheet.paste(cell.convert('RGB'), (i * C, 60 + r * C))
        d.text((i * C + 14, 12), name, fill=(255, 230, 160), font=font)
    d.text((6, 64), '原图标', fill=(200, 200, 200), font=_font(22))
    d.text((6, 64 + C), 'AI 重绘', fill=(200, 200, 200), font=_font(22))
    sheet.save(os.path.join(OUT, 'FINAL_对照_家具5件_原图标vs重绘.png'))

    # 房间皮
    icons = [('wall_wood4', '实木墙纸 3001004'), ('floor_wood5', '实木地板 2001006'), ('beam_castle', '古堡横梁 1001004')]
    room = Image.open(os.path.join(K, '03_房间壳', 'room_shell_alt1.png')).convert('RGB')
    rw = 1200; rh = round(room.height * rw / room.width)
    sheet2 = Image.new('RGB', (300 + 20 + rw, max(rh, 3 * 300) + 60), (36, 36, 36))
    d2 = ImageDraw.Draw(sheet2)
    for j, (k, name) in enumerate(icons):
        im = Image.open(os.path.join(K, '00_原图标', k + '.png')).convert('RGBA'); im.thumbnail((230, 230))
        cell = Image.new('RGBA', (300, 300), (58, 52, 46, 255)); cell.alpha_composite(im, ((300 - im.width) // 2, 10))
        sheet2.paste(cell.convert('RGB'), (0, 60 + j * 300))
        d2.text((10, 60 + j * 300 + 250), name, fill=(255, 230, 160), font=_font(22))
    sheet2.paste(room.resize((rw, rh), Image.LANCZOS), (320, 60))
    d2.text((10, 14), '原图标（3D 渲染）', fill=(200, 200, 200), font=_font(28))
    d2.text((330, 14), 'AI 重绘的空房间壳（墙 + 地板 + 门柱横梁）', fill=(200, 200, 200), font=_font(28))
    sheet2.save(os.path.join(OUT, 'FINAL_对照_房间皮_原图标vs重绘.png'))


if __name__ == '__main__':
    main()
    compare_sheet()
