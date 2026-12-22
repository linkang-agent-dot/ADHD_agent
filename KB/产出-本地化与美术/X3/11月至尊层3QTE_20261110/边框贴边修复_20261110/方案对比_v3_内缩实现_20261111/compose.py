"""离线合成 Root/Cg 层：修前（填色版边框 + 铺满）vs 修后（原图边框 + 内缩），与代码同一套锚点/裁切。
Cg 容器按 750x1334 设计分辨率：Root/Cg 锚点铺满、SizeDelta.y=-207 → 750x1127。"""
from PIL import Image, ImageDraw, ImageFont
import sys
CW, CH = 750, 1127
INSET = {'elina_104703': (0.04, 0.0975, 0.04, 0.0675), 'celeste_104404': (0.026, 0.0563, 0.024, 0.0525)}
ART = 1000 / 1600

def cover(img, w, h):
    """等比放大盖满 w×h 居中裁（ScaleAndCrop / EnvelopeParent+RectMask2D）"""
    s = max(w / img.width, h / img.height)
    r = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x, y = (r.width - w) // 2, (r.height - h) // 2
    return r.crop((x, y, x + w, y + h))

def layer(frame, content, kind, inset):
    cg = Image.new('RGBA', (CW, CH), (0, 0, 0, 255))
    l, t, r, b = inset
    x0, y0, x1, y1 = round(l * CW), round(t * CH), round((1 - r) * CW), round((1 - b) * CH)
    w, h = x1 - x0, y1 - y0
    if kind == 'video':
        c = cover(content, w, h)
    elif inset == (0, 0, 0, 0):
        c = content.resize((w, h), Image.LANCZOS)          # 首帧原行为：拉伸铺满
    else:
        fw, fh = (w, round(w / ART)) if w / h < ART else (round(h * ART), h)   # EnvelopeParent
        fw, fh = max(fw, w), max(fh, h)
        c = cover(content.resize((fw, fh), Image.LANCZOS), w, h)
    cg.paste(c, (x0, y0))
    f = frame.resize((CW, CH), Image.LANCZOS)               # FrameOverlay：拉伸铺满
    cg.alpha_composite(f)
    return cg

font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 28)
for skin, vf in (('elina_104703', 'elina_f.png'), ('celeste_104404', 'celeste_f.png')):
    cur = Image.open(f'cur/img_heroclub_{skin}_interact_frame_bg.png').convert('RGBA')
    org = Image.open(f'orig/img_heroclub_{skin}_interact_frame_bg.png').convert('RGBA')
    video = Image.open(vf).convert('RGBA')
    ff = Image.open(f'img_heroclub_{skin}_interact_intimate_locked_firstframe.png').convert('RGBA')
    cells = [('已解锁视频帧 · 修前（填色边框+铺满）', layer(cur, video, 'video', (0, 0, 0, 0))),
             ('已解锁视频帧 · 修后（原图边框+内缩）', layer(org, video, 'video', INSET[skin])),
             ('未解锁首帧 · 修前', layer(cur, ff, 'ff', (0, 0, 0, 0))),
             ('未解锁首帧 · 修后', layer(org, ff, 'ff', INSET[skin]))]
    pad, top = 16, 52
    sheet = Image.new('RGB', (pad + len(cells) * (CW + pad), top + CH + pad), (60, 20, 90))  # 紫底：一眼看出露底
    d = ImageDraw.Draw(sheet)
    for i, (title, im) in enumerate(cells):
        x = pad + i * (CW + pad)
        d.text((x, 10), title, font=font, fill=(255, 230, 150))
        sheet.paste(im.convert('RGB'), (x, top))
    sheet.save(f'并排_{skin}.png')
    print(skin, sheet.size)
