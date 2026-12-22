"""在 eb 实机截图（1080×1920）上把 Codex 的蓝金 ×2 券图标（只要图标，不要文字，用户 11-09 定）放到购买按钮上方。
券图标 = 多倍券效果图_20261106/candidates/05B_券图标（去黑底后 _assets/coupon_x2.png）。
坐标按截图里价格按钮的实际像素量出。A 酒馆特供卡片按钮上方原本有「钥匙 +1」「剩余购买次数」两行，没有完整空位，
v2.2 用户定：券图标压在购买按钮右下角；「钥匙 +1」「剩余购买次数」两行不动。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
SRC = ROOT.parent / 'refs' / '现役入口_20261109'
OUT = ROOT / 'entry_marks'; OUT.mkdir(exist_ok=True)
CP = Image.open(ROOT / '_assets/coupon_x2.png').convert('RGBA')
FS = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 24)

def coupon(h):
    return CP.resize((round(CP.width * h / CP.height), h), Image.LANCZOS)

def note(d, x, y, t):
    tw = d.textlength(t, font=FS)
    d.rounded_rectangle((x, y, x + tw + 20, y + 34), 8, fill=(90, 90, 90, 175))
    d.text((x + 10, y + 3), t, font=FS, fill=(255, 255, 255))

def make(src, out, icons, notes=()):
    im = Image.open(SRC / src).convert('RGBA')
    for (cx, bottom, h) in icons:          # cx = 图标中心 x，bottom = 图标底边 y
        c = coupon(h); im.alpha_composite(c, (round(cx - c.width / 2), bottom - c.height))
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for n in notes:
        note(d, *n)
    Image.alpha_composite(im, lay).convert('RGB').save(OUT / out)
    print('ok', out)

# 酒馆特供：价格按钮 x≈745-990，按钮顶 y≈898/1120/1342/1564；图标放在按钮左上方（中心 x≈735，底边压进按钮 18px）
A = lambda top: (985, top + 102, 56)  # v2.2 用户定：压在购买按钮右下角（按钮约 745-990 × top~top+78）
make('01_酒馆特供_每日.png', 'A1_每日_标识位.png', [A(1120), A(1342), A(1564)])
make('02_酒馆特供_每周.png', 'A2_每周_标识位.png', [A(898)],
     [(345, 1046, '不在19个SKU，无标识'), (310, 1268, '周档不在19个SKU，无标识'), (310, 1490, '周档不在19个SKU，无标识')])
make('03_酒馆特供_每月.png', 'A3_每月_标识位.png', [A(898)],
     [(345, 1046, '不在19个SKU，无标识'), (310, 1268, '月档不在19个SKU，无标识'), (310, 1490, '月档不在19个SKU，无标识')])
# 获取途径窗：价格按钮 x≈735-940，顶 y≈1335（异国美酒）/ 815（治疗药水）；上方是空的绿底，图标居中放在按钮正上方
make('04_获取途径_异国美酒7002.png', 'B1_异国美酒获取途径_标识位.png', [(838, 1330, 64)])
make('05_获取途径_速效治疗药水57005_第1页_19220.png', 'D1_治疗药水获取途径_标识位.png', [(838, 810, 64)])
