"""v3 图1 领券页（用户 11-16 砍掉月卡后：类似双倍券的独立活动，按时间 + 任务领券，券有时限、在领券页能看到）。
底图=黑五多倍券定稿 _FINAL_02（现役 UIActvTaskTemplate 实机截图替换版，用户 11-09 定稿）；
按钮=同图现役绿「领取」/蓝「前往」；已领取=现役勾 img_cm_icon_gou；未到时间=蓝按钮压灰。"""
from mk import *

BASE = REF / 'base_claim_FINAL02.png'
CARD = (20, 706, 1060, 928)            # 第 1 张任务卡（含外框）
PITCH = 230


def clean_card(base):
    c = base.crop(CARD).copy()
    inpaint(c, (30, 22, 700, 78), 'dark', thr=140, dil=5)         # 标题去字
    inpaint(c, (40, 82, 175, 210), 'all')                          # 道具格
    inpaint(c, (770, 95, 1000, 195), 'all', radius=9)              # 按钮
    return c


def grey(img):
    g = img.convert('LA').convert('RGBA')
    g.putalpha(img.getchannel('A'))
    return g


def build():
    base = load(BASE)
    img = base.copy()
    btn_green = base.crop((800, 808, 1010, 892))
    btn_blue = base.crop((800, 1268, 1010, 1352))
    btn_blank = btn_blue.copy()
    inpaint(btn_blank, (20, 12, 190, 72), 'light', thr=150, dil=7)     # 去掉原「前往」字，给置灰按钮写开放日期
    tpl = clean_card(base)
    # 顶栏
    tile_cols(img, (600, 630), (20, 5, 440, 92))      # 顶栏去标题和 Fps 调试字
    text(img, (30, 52), '限时折扣', 50, (250, 225, 170), 3, (70, 40, 10), 'lm')
    inpaint(img, (820, 18, 925, 84), 'all')
    inpaint(img, (950, 22, 1000, 82), 'light', thr=170)
    paste(img, COUPON, (872, 50), (78, 78), center=True)
    text(img, (974, 52), '1', 40, WHITE, 2, (20, 20, 20), 'mm')
    # 横幅文字
    inpaint(img, (20, 140, 320, 210), 'light', thr=150, dil=7)
    inpaint(img, (20, 265, 760, 315), 'light', thr=170, dil=5)
    text(img, (26, 176), '领取折扣券', 60, (250, 215, 130), 4, (60, 35, 10), 'lm')
    text(img, (26, 291), '每轮登录、充值各领 1 张，本轮内勾选使用', 32, WHITE, 3, (20, 20, 40), 'lm')
    # 持券与有效期条（用户定：券有时限，在领券界面可以看）
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle((24, 590, 1056, 690), 16, fill=(15, 10, 5, 170))
    img.alpha_composite(ov)
    paste(img, COUPON, (90, 640), (84, 84), center=True)
    rich(img, (150, 616), [('持有折扣券 ', WHITE), ('×1', YEL)], 34, stroke=2, sfill=(0, 0, 0))
    rich(img, (150, 656), [('本轮 ', (230, 230, 230)), ('1D 23:59:59', (255, 120, 90)), (' 后结束，券随之过期', (230, 230, 230))], 28, stroke=2, sfill=(0, 0, 0))
    pending(img, (760, 625), '累充门槛 $5 待定', 22)
    # 任务列表
    rows = [   # 用户 11-16 定：每个低谷窗口 2 张（登录 1 + 窗口内累充 1），有效期=当前窗口内
        ('12月8日登录领取', 'claimed', '已领取 · 剩余 1D 23:59:59'),
        ('12月8日~9日 累计充值$5', 'claim', '本轮有效：12月9日 23:59 前使用'),
        ('12月13日登录领取', 'locked13', '本轮有效：12月14日 23:59 前使用'),
        ('12月13日~14日 累计充值$5', 'locked13', '本轮有效：12月14日 23:59 前使用'),
        ('12月18日登录领取', 'locked18', ''),
    ]
    for k, (title, st, sub) in enumerate(rows):
        y = CARD[1] + k * PITCH
        img.alpha_composite(tpl, (CARD[0], y))
        text(img, (CARD[0] + 38, y + 52), title, 36, (95, 62, 32), 0, anchor='lm')
        item_tile(img, COUPON, (CARD[0] + 45, y + 84), 'x1', 120)
        if sub:
            col = RED if st == 'claimed' else (130, 100, 70)
            text(img, (CARD[0] + 190, y + 150), sub, 28, col, 0, anchor='lm')
        bx, by = 905, y + 145
        if st == 'claim':
            paste(img, btn_green, (bx - 105, by - 42))
            text(img, (bx, by), '领取', 40, WHITE, 3, (40, 90, 20), 'mm')
        elif st == 'go':
            paste(img, btn_blue, (bx - 105, by - 42))
            text(img, (bx, by), '前往', 40, WHITE, 3, (20, 50, 110), 'mm')
        elif st.startswith('locked'):
            paste(img, grey(btn_blank), (bx - 105, by - 42))
            text(img, (bx, by), '12-%s 开放' % st[-2:], 32, WHITE, 2, (60, 60, 60), 'mm')
        else:
            paste(img, AS / 'gou.png', (bx - 100, by - 26), (52, 52))
            text(img, (bx + 30, by), '已领取', 36, (90, 140, 40), 0, anchor='mm')
    pending(img, (560, 718), '日期=圣诞前两个窗口示例', 22)
    # 底部页签：×2 券图换成折扣券
    img.paste(base.crop((0, 1700, 1080, 1920)), (0, 1700))     # 底栏压回最上层（第 5 张卡在页签下面）
    inpaint(img, (215, 1745, 372, 1858), 'all', radius=9)
    paste(img, COUPON, (293, 1800), (104, 104), center=True)
    return img


if __name__ == '__main__':
    print(save(build(), '5_领券页'))
