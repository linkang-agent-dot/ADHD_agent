"""领券页：严格在现役 UIActvTaskTemplate 实机截图上原样替换（用户 11-09：不要自创，只换文字和奖励图标；任务行不显示进度）。
底图 = eb 截的 09（酒馆活动组·食材囤积，通用木纹组框，未完成=蓝色「前往」）；
「领取」绿按钮、「已领取」绿勾取自 11（万圣巡航·航海累充，三态同屏）。两张都是本地服 3080、1080×1920、bridge 确认类名 UIActvTaskTemplate。
只做像素级替换：标题栏文字/资源、横幅标题与说明、行标题、奖励格、按钮三态、底部两个页签；行底板、横幅画、进度区底色、页签框全部是原图。"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
REF = ROOT.parent / 'refs' / '现役入口_20261109'
BASE = REF / '09_任务页UIActvTaskTemplate_食材囤积_未完成前往样式.png'
TRI = REF / '11_任务页UIActvTaskTemplate_航海累充_三态同屏_可领取_未完成_已领取.png'
OUT = ROOT / 'entry_marks' / 'T2_领券页_UIActvTaskTemplate现役替换.png'
FB = r'C:\Windows\Fonts\msyhbd.ttc'
im = Image.open(BASE).convert('RGB'); tri = Image.open(TRI).convert('RGB')
A = np.array(im)
cp = Image.open(ROOT / '_assets/coupon_x2.png').convert('RGBA')
gift = Image.open(ROOT / '_assets/common_icon_pack.png').convert('RGBA')  # 客户端现役通用礼包图标 NewSprite/Common/Icon/common_icon_pack.png
d = ImageDraw.Draw(im)

def hfill(box, src_x):
    """用同一行 src_x 处的像素横向铺满 box（抹字，保留竖向渐变）。"""
    x0, y0, x1, y1 = box
    a = np.array(im)
    a[y0:y1, x0:x1] = a[y0:y1, src_x:src_x + 1]
    im.paste(Image.fromarray(a), (0, 0))

def hlerp(box):
    """box 左右两端像素之间线性插值（抹掉渐变条上的字）。"""
    x0, y0, x1, y1 = box
    a = np.array(im).astype(float)
    L = a[y0:y1, x0 - 2:x0 - 1]; R = a[y0:y1, x1 + 1:x1 + 2]
    t = np.linspace(0, 1, x1 - x0)[None, :, None]
    a[y0:y1, x0:x1] = L * (1 - t) + R * t
    im.paste(Image.fromarray(a.clip(0, 255).astype('uint8')), (0, 0))

def text(xy, s, size, fill, stroke=0, sfill=None, anchor='la'):
    f = ImageFont.truetype(FB, size)
    ImageDraw.Draw(im).text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill, anchor=anchor)

# 1) 顶部活动组标题栏：「酒馆活动」→「双倍礼包」；右上资源 钻石 45,400 → 券 3（同一资源位）
hlerp((22, 18, 245, 80))
text((30, 18), '双倍礼包', 56, (246, 226, 190), 3, (70, 40, 18))
hfill((818, 26, 990, 76), 812)
c = cp.resize((92, round(cp.height * 92 / cp.width)), Image.LANCZOS)
im.paste(c, (826, 51 - c.height // 2), c)
text((985, 51), '3', 36, (255, 255, 255), 3, (40, 26, 14), anchor='rm')

# 2) 横幅 Top 区：标题 / 说明换字（倒计时框保留原样只换数），去掉左侧 buff 按钮（UIBtnProperty，本活动不挂词条）
hlerp((22, 135, 250, 200)); text((24, 134), '领取双倍券', 56, (246, 226, 190), 3, (70, 40, 18))
hlerp((96, 216, 300, 254)); text((98, 235), '5D 21:40:12', 32, (255, 255, 255), 2, (20, 20, 20), anchor='lm')
hlerp((22, 262, 720, 345)); text((24, 266), '完成任务领取双倍券，在礼包专区购买翻倍礼包', 34, (255, 255, 255), 2, (20, 20, 20))
from PIL import ImageFilter
buff = im.crop((185, 520, 185 + 190, 520 + 190))
m = Image.new('L', buff.size, 0); ImageDraw.Draw(m).ellipse((6, 6, 184, 184), fill=255); m = m.filter(ImageFilter.GaussianBlur(14))
im.paste(buff, (-8, 525), m); d = ImageDraw.Draw(im)

# 3) 任务行：抹标题和进度数字 → 写新标题；奖励区抹成空 → 1 个券格；按钮三态
ROW0, STEP = 710, 230
tile_src = im.crop((200, 790, 321, 911))          # 原图金框格子（钻石那格）当券格底
ta = np.array(tile_src)
ta[12:108, 12:108] = np.repeat(ta[12:108, 9:10], 96, 1)  # 每行取左内侧一列金底横铺，盖掉格子里的钻石
tile = Image.fromarray(ta)
blue = im.crop((800, 808, 1012, 892)); green = tri.crop((800, 808, 1012, 892)); check = tri.crop((860, 1265, 950, 1355))
rows = [('累计登录2天', 'claim'), ('活动期间累计充值$20', 'claim'), ('累计登录3天', 'go'), ('活动期间累计充值$100', 'go'), ('累计登录1天', 'done')]
for i, (title, st) in enumerate(rows):
    y = ROW0 + i * STEP
    if y + 60 > 1700:
        break
    hlerp((52, y + 22, 740, y + 70))                       # 行标题
    text((56, y + 23), title, 34, (95, 62, 30))
    hfill((880, y + 22, 1030, y + 72), 870)               # 进度数字（用户定：领券页不显示进度）
    if y + 210 > 1700:
        continue
    hfill((60, y + 78, 470, y + 205), 520)                 # 清空奖励格区
    t = tile.copy(); im.paste(t, (65, y + 80))
    ci = cp.resize((100, round(cp.height * 100 / cp.width)), Image.LANCZOS)
    im.paste(ci, (65 + 60 - 50, y + 80 + 52 - ci.height // 2), ci)
    text((65 + 112, y + 80 + 116), 'x1', 40, (255, 255, 255), 3, (40, 26, 14), anchor='rd')
    hfill((795, y + 95, 1020, y + 190), 780)              # 清按钮位
    if st == 'go':
        im.paste(blue, (800, y + 98))
    elif st == 'claim':
        im.paste(green, (800, y + 98))
    else:
        im.paste(check, (860, y + 95))

# 4) 底部子活动页签：本活动只有两个页签「领券」（选中）/「礼包专区」，框体取原图选中 / 未选中页签
TB = (1726, 1920)
sel = im.crop((806, TB[0], 982, TB[1])); uns = im.crop((626, TB[0], 802, TB[1]))
gap = np.array(im)[TB[0]:TB[1], 441:445]
a = np.array(im); a[TB[0]:TB[1], 170:1080] = np.repeat(gap.mean(1, keepdims=True), 910, 1).astype('uint8'); im.paste(Image.fromarray(a), (0, 0))

def tab(frame, icon, label, selected):
    f = np.array(frame).copy()
    # 只清框内：y≥40 每行取左内侧 x=16 的底色横铺 x16..160；拱顶下沿 y20..40 用 y=40 那行的颜色铺 x34..142。拱顶边框、缺口、侧边都不动
    # 每行取左右内侧(x=24 / x=152)的平均色横铺，避开左边框上的暗线
    # 实测：框内底色从 x≈4 到 x≈160，x=8 那列在所有行都是干净底色（x=22 会碰到原页签文字）；拱顶下 y20..40 内侧从 x≈14 起
    f[40:186, 6:160] = np.repeat(f[40:186, 8:9], 154, 1)
    f[20:40, 16:150] = np.repeat(f[20:40, 16:17], 134, 1)
    fr = Image.fromarray(f)
    ic = icon.resize((round(icon.width * 118 / icon.height), 118), Image.LANCZOS) if icon.height else icon
    if ic.width > 150:
        ic = icon.resize((150, round(icon.height * 150 / icon.width)), Image.LANCZOS)
    fr.paste(ic, ((176 - ic.width) // 2, 92 - ic.height // 2 - 10), ic)
    dd = ImageDraw.Draw(fr); ff = ImageFont.truetype(FB, 32)
    dd.text((88, 154), label, font=ff, fill=(70, 40, 18) if selected else (246, 232, 206),
            stroke_width=0 if selected else 2, stroke_fill=(40, 24, 10), anchor='mm')
    return fr

im.paste(tab(sel, cp, '领券', True), (205, TB[0]))
im.paste(tab(uns, gift, '礼包专区', False), (385, TB[0]))

OUT.parent.mkdir(exist_ok=True)
im.save(OUT)
print('ok', OUT)
