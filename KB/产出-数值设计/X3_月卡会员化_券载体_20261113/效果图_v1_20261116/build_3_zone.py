"""图3 v2 折扣专区（只在发券窗口期出现）：3a 持卡·有券 / 3b 没卡。
底图=黑五多倍券专区定稿 _FINAL_03（用户 11-09 定稿版式），按用户 11-16 定：去掉分类页签和底部「领券」页签，只留礼包列表；
×2 换成折扣：购买按钮按现役 UIBtnPurchase 的 Allowance 节点排（按钮内上=划线原价、下=折后价；按钮上方一行用券提示，
文案照 Text_Pack_Allowance_UI_Tips「拥有{券},可{X}折购买{礼包}」）；券角标位置照现役 GiftCouponMark（按钮右下）。"""
from mk import *

BASE = REF / 'base_zone_FINAL03.png'
CARD = (0, 686, 1152, 976)        # 第 1 张卡（含外框）
PACKS = [  # 已定礼包池 v0.2 里的真实礼包；示例批次按方案 v0.7 ⑥「大富翁期→罗盘连锁+存钱罐」；数量现查 Reward 表
    dict(name='航海罗盘礼包', sub='连锁 · 当前档 207104', price=4.99, tiers=None,
         items=[(AS / 'icon_Monopoly_compass_1.png', 'x8'), (AS / 'icon_global_gem.png', 'x2,500'), ('vip', 'x25')]),
    dict(name='航海珍宝罐', sub='存钱罐 · 280002', price=19.99, tiers=(0, 2),
         items=[(AS / 'icon_Monopoly_compass_1.png', 'x45'), (AS / 'icon_global_gem.png', 'x10,000'), ('vip', 'x50')]),
]
ZHE = {20: '8', 25: '7.5', 30: '7', 35: '6.5'}


def clean_card(base):
    c = base.crop(CARD).copy()
    inpaint(c, (60, 18, 530, 88), 'light', thr=165, dil=5)      # 标题牌去字（保留牌子）
    inpaint(c, (45, 100, 640, 280), 'all')                        # 道具区
    inpaint(c, (705, 70, 1110, 282), 'all')                       # 购买区（箭头/按钮/积分/圆点）
    return c


def pill(base):
    """现役积分条（PackPrice.Points）：左半段原样 + 镜像补右端（原右端被 ×2 券压住），图标后去数字。"""
    p = base.crop((795, 886, 1020, 940)).copy()
    w = p.width
    left = p.crop((0, 0, 16, p.height))
    mid = p.crop((16, 0, 26, p.height))
    out = Image.new('RGBA', p.size)
    out.alpha_composite(p.crop((0, 0, 112, p.height)), (0, 0))
    x = 112
    while x < w - 16:
        out.alpha_composite(mid, (x, 0)); x += mid.width
    out.alpha_composite(left.transpose(Image.FLIP_LEFT_RIGHT), (w - 16, 0))
    return out


def vip_tile(img, xy, n, size=130):
    """VIP 点数格：现役 DK_Icon_vip_exp（icon_global_vip）+ 金框 + 左上「100」（同现役 100 VIP 点数道具显示）。"""
    item_tile(img, AS / 'icon_global_vip.png', xy, n, size)
    text(img, (xy[0] + size // 2, xy[1] + 20), '100', int(size * 0.22), WHITE, 3, (20, 20, 60), 'mm')


def card(img, tpl, pl, y, pk, has_card):
    img.alpha_composite(tpl, (0, y))
    text(img, (75, y + 53), pk['name'], 44, WHITE, 3, (70, 40, 15), 'lm')
    # 用户 11-16：标题后的小字描述删掉，只留礼包名
    x = 55
    for ic, n in pk['items']:
        if ic == 'vip':
            vip_tile(img, (x, y + 112), n)
        else:
            item_tile(img, ic, (x, y + 112), n)
        x += 142
    text(img, (60, y + 262), '不计入每日充值', 24, RED, 0, anchor='lm')
    p = pk['price']
    np_, off = TIER[p]
    cx, by = 908, y + 168
    # 「xx% OFF」= 现役 ROI 角标底板换字（用户 11-16 反馈），压卡片右上
    img.alpha_composite(roi_seal(seal_lines(off, not has_card), 92), (1042, y - 4))
    coupon_check(img, (cx, y + 98), True, 1, 24)     # 用户 11-16：买东西时加打折复选框（默认勾选）
    paste_coupon = True
    gold_btn(img, (cx, by), 250, 96, f'${np_}', sub=f'${p}')
    if paste_coupon:
        paste(img, COUPON, (cx + 92, by + 8), (78, 78))
    if pk.get('tiers'):   # 存钱罐现役可切档：箭头沿用 ItemObtain 现役箭头（多倍券定稿同款）
        i, n = pk['tiers']
        ar = load(AS / 'img_ledger_anniu_jiantou2.png').resize((34, 62))
        l, r = ar, ar.transpose(Image.FLIP_LEFT_RIGHT)
        if i == 0: l = l.copy(); l.putalpha(l.getchannel('A').point(lambda v: v // 3))
        if i == n - 1: r = r.copy(); r.putalpha(r.getchannel('A').point(lambda v: v // 3))
        img.alpha_composite(l, (cx - 125 - 46, by - 31)); img.alpha_composite(r, (cx + 125 + 12, by - 31))
    pts = round(np_ * 10)
    img.alpha_composite(pl, (cx - pl.width // 2, by + 58))
    text(img, (cx + 10, by + 85), f'{pts}', 30, (90, 60, 30), 0, anchor='lm', bold=False)


def build(has_card):
    base = load(BASE)
    tpl = clean_card(base)
    pl = pill(base)
    img = base.copy()
    # 顶栏标题
    tile_cols(img, (300, 330), (25, 5, 270, 92))
    text(img, (38, 50), '限时折扣', 50, (250, 220, 150), 3, (70, 40, 10), 'lm')
    # 顶栏券数：券图换成现役折扣券图（黑五省省券图，圣诞版待美术）
    inpaint(img, (925, 25, 1022, 84), 'all')
    inpaint(img, (1028, 25, 1102, 84), 'light', thr=160)
    paste(img, COUPON, (972, 53), (84, 84), center=True)
    text(img, (1065, 53), '×1' if has_card else '×0', 40, WHITE, 2, (20, 20, 40), 'mm')
    # 横幅：去标题/描述/倒计时文字，去掉 ×2 券，放折扣券
    inpaint(img, (40, 132, 368, 232), 'light', thr=150, dil=7)
    inpaint(img, (40, 300, 440, 352), 'light', thr=170, dil=5)
    inpaint(img, (104, 240, 332, 286), 'light', thr=150, dil=5)
    inpaint(img, (650, 150, 1062, 468), 'all', radius=15)
    text(img, (50, 182), '折扣专区', 74, (250, 215, 130), 4, (60, 35, 10), 'lm')
    text(img, (110, 264), '1D 23:59:59', 38, WHITE, 0, anchor='lm')
    text(img, (48, 328), '勾选使用折扣券，指定礼包限时折扣！', 28, WHITE, 3, (20, 20, 40), 'lm')
    paste(img, COUPON, (860, 300), (400, 400), center=True)
    # 去分类页签 + 礼包列表重排：列表区先用卡间深色条平铺铺底
    tile_rows(img, (978, 986), (0, 575, 1152, 1752))
    y = 588
    for pk in PACKS:
        card(img, tpl, pl, y, pk, has_card)
        y += 298
    pending(img, (430, 590), '示例=大富翁期这批；每批对应池里哪块待定', 20)
    # 列表空白区去条纹
    reg = img.crop((0, y, 1152, 1752)).filter(ImageFilter.GaussianBlur(18))
    img.paste(reg, (0, y))
    # 底栏：恢复「领券 / 礼包专区」两个页签（11-16 砍月卡后领券回到本活动里），领券页签的 ×2 券换成折扣券
    inpaint(img, (270, 1782, 445, 1900), 'all', radius=9)
    paste(img, COUPON, (358, 1838), (118, 118), center=True)
    return img


if __name__ == '__main__':
    print(save(build(True), '3_折扣专区'))
