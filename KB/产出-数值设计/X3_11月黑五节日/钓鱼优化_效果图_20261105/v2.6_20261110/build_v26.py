"""钓鱼 3749 · 界面效果图 v2.6（2026-11-10）。用户对 v2.5：「排行榜能不能按X3之前得格式来，奖励只用展示第一个就行，新增一个文本是每日排名」。

1. 两个排行榜入口照 X3 现役活动主界面排行榜入口格式：领奖台圆钮（2·1·3）+ 下方榜名 + 右侧半透明奖励条。
   参照（实机截图）：
   - 马戏福箱「世界排名 / 海域排名」：KB/产出-交互原型/X3_英雄系统/周年限定品质方案/至尊获取与晋升Demo/_assets/抽奖界面_马戏福箱.png（结构 + 奖励条裁片来源）
   - 万圣老虎机「世界排名」：KB/产出-数值设计/X3_11月黑五节日/第3包_20261030/接手_20261105/Unity实机_20261109/字号终验_04旧福箱回归.png（1080 宽高清领奖台圆钮裁片来源）
   - 万圣福箱 H5「世界排名 / 海域排名」：KB/产出-交互原型/X3_节日活动H5兜底_20261026/实测_网页点击_20261026/03_福箱_免费档领取.png（同格式佐证）
2. 奖励只展示第 1 名的一个奖励格：日榜 = 灰鲸潜航号 15191（金框，DK_icon_ship_suit_whale2025_skin1），
   总榜 = 钓鱼俱乐部岛屿皮肤 81196（彩框，DK_icon_city_fishing_club）；格子 = ItemUnitView（道具表底框 + 图标 + 右下数量）。
3. 日榜入口标题新文案「每日排名」；总榜入口沿用现有「世界排名」口径（X3 现役跨服总榜同名）。
4. 竖排收集目标、右下礼包列、底部操作条同 v2.5。
用法：python -X utf8 build_v26.py → out/v26_*.png
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
V1 = os.path.dirname(HERE)
for d in ('v2.5_20261110', 'v2.4_20261110', 'v2.3_20261110', 'v2.2_20261110', 'v2.1_20261110', 'v2_20261109'):
    sys.path.insert(0, os.path.join(V1, d))
import build_v2 as m  # noqa: E402
import build_v21 as v21  # noqa: E402
import build_v22 as v22  # noqa: E402
import build_v23 as v23  # noqa: E402
import build_v25 as v25  # noqa: E402

m.OUT = os.path.join(HERE, 'out')
CIRCUS = m.rgba(r'C:\ADHD_agent\KB\产出-交互原型\X3_英雄系统\周年限定品质方案\至尊获取与晋升Demo\_assets\抽奖界面_马戏福箱.png')
SLOT = m.rgba(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\接手_20261105\Unity实机_20261109\字号终验_04旧福箱回归.png')
RES = r'C:\x3-project\client\Assets\Res'
ICON_WHALE = m.rgba(RES + r'\UI\Spirits\ItemIcons\NewExtra\icon_ship_suit_whale2025_skin1.png')
ICON_CLUB = m.rgba(RES + r'\Unit\WorldMap\Homeland\Homeland_FishingSkin2025\Common\Texture\151104047.png')
FRAME_GOLD = m.rgba(RES + r'\UI\Spirits\CommonNew\img_cm_bg_iconkuang_gold.png')
FRAME_RAINBOW = m.rgba(RES + r'\UI\Spirits\CommonNew\img_cm_bg_iconkuang_rainbow.png')


def podium(size=66):
    """万圣老虎机实机 1080 宽：领奖台圆钮，圆形遮罩取本体；圆底被原榜名压住的那段裁掉（新榜名画在同位置盖住）。"""
    c = SLOT.crop((18, 413, 140, 535))
    mask = Image.new('L', c.size, 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((3, 3, 119, 119), fill=255)
    md.rectangle((0, 92, c.width, c.height), fill=0)
    c.putalpha(mask)
    return c.resize((size, round(size * c.height / c.width)), Image.LANCZOS)


def reward_strip():
    """马戏福箱实机：奖励条左段（含第 1 格位置）+ 右端收边，拼成只放 1 格的短条，×1.5 到 720 宽口径。"""
    a = CIRCUS.crop((84, 161, 137, 210))
    b = CIRCUS.crop((187, 161, 191, 210))
    s = Image.new('RGBA', (a.width + b.width, a.height))
    s.alpha_composite(a, (0, 0)); s.alpha_composite(b, (a.width, 0))
    return s.resize((round(s.width * 1.5), round(s.height * 1.5)), Image.LANCZOS)


def rank_entry(title, frame, icon):
    strip = reward_strip()
    pod = podium()
    W_ = pod.width + strip.width - 10
    H_ = max(pod.height + 4, strip.height)
    p = Image.new('RGBA', (W_, H_ + 4), (0, 0, 0, 0))
    p.alpha_composite(strip, (pod.width - 10, 6))
    cell = v21.item_cell(frame, icon, 1, size=56)
    p.alpha_composite(cell, (pod.width - 10 + 18, 6 + (strip.height - 56) // 2))
    p.alpha_composite(pod, (0, 0))
    m.otext(p, (pod.width // 2, round(pod.height * 0.84)), title, 17, fill=(255, 255, 255), stroke=(40, 26, 14), sw=2)
    return p



def tab_bar_no_rank(im):
    """定稿（11-10 用户「排行界面也可以删掉…保留一个图鉴」）：活动组页签去掉「排行」，剩 钓鱼大师 / 图鉴 / 鱼币兑换 / 钓鱼战令 / 每日补给。"""
    im.alpha_composite(m.C['tabbar'], (0, 1146))
    strip = m.C['tabbar'].crop((0, 120, 720, 134)).resize((720, 134))
    im.alpha_composite(strip, (0, 1146))
    im.alpha_composite(m.C['tab_back'], (0, 1180))
    icon = m.C['tab_fish'].crop((14, 8, 98, 86))
    base_unsel = m.blank_tab(m.C['tab_bp'])
    for x, key in zip([122, 230, 338, 446, 554], ['tab_fish', '图鉴', 'tab_ex', 'tab_bp', 'tab_supply']):
        if key.startswith('tab_'):
            m.put(im, m.C[key], (x, 1148), scale=0.9)
        else:
            t = base_unsel.copy()
            m.cover(t, (14, 6, 98, 84), src_box=(4, 2, 12, 10), src=base_unsel)
            t.alpha_composite(icon.resize((84, 78)), (14, 8))
            m.otext(t, (56, 100), key, 22, fill=(255, 245, 225), stroke=(40, 20, 6), sw=2)
            b = m.put(im, t, (x, 1148), scale=0.9)
            m.tag_mock(im, b, '拼装')

def chrome(im, hit=(True, False, False), coin=None, bait=None):
    m.title_bar(im, coin=coin, bait=bait)
    v22.page_title(im)
    m.put(im, m.C['timer'], (12, 116), r=10)
    m.put(im, m.C['info'], (664, 70), r=8)
    # 定稿（11-10 用户）：「世界排名放每日排名前面」——总榜在前、日榜在后
    b1 = m.put(im, rank_entry('世界排名', FRAME_RAINBOW, ICON_CLUB), (232, 66))
    b2 = m.put(im, rank_entry('每日排名', FRAME_GOLD, ICON_WHALE), (432, 66))
    m.tag_mock(im, (b1[0], b1[1], b2[2], b2[3]), '照抄：X3 活动排行榜入口格式')
    b3 = m.put(im, v25.target_column(hit), (606, 184))
    m.tag_mock(im, b3, '拼装：竖向收集目标')
    v23.side_btns(im)
    tab_bar_no_rank(im)


def idle():
    im = m.storyboard('01_进入待机.png')
    chrome(im)
    v22.tag_strip(im, v22.cast_strip(im, multi='X1', count=1))
    m.save(im, 'v26_01_主界面待机', [
        ('两个排行榜入口照 X3 现役活动格式（马戏福箱 / 万圣老虎机 / 万圣福箱的「世界排名」行）：领奖台圆钮 + 榜名 + 奖励条；奖励只放第 1 名的一个格子', (40, 260), 300),
        ('【定稿改动】世界排名（总榜）在前、每日排名在后；每日排名奖励格 = 第 1 名灰鲸潜航号，世界排名 = 钓鱼俱乐部岛屿皮肤', (40, 420), 300),
    ], post=lambda x: (m.arrow(x, (360, 260), (330, 160)),))


def auto_running():
    im = m.storyboard('03_等待.png')
    chrome(im, hit=(True, True, False), coin=126, bait=36)
    v22.tag_strip(im, v22.cast_strip(im, multi='X10', count=1, btn_text='停止自动', auto=True, multi_grey=True))
    m.save(im, 'v26_03_自动钓鱼进行中', [
        ('自动钓鱼中：排行榜入口不变；收集目标命中打勾（同 v2.5）', (40, 300), 300),
    ])


def references():
    """参照页：三处现役排行榜入口裁片并排。"""
    cir = CIRCUS.crop((25, 150, 200, 280)).resize((350, 260), Image.LANCZOS)
    slot = SLOT.crop((0, 390, 380, 560)).resize((350, 157), Image.LANCZOS)
    h5 = m.rgba(r'C:\ADHD_agent\KB\产出-交互原型\X3_节日活动H5兜底_20261026\实测_网页点击_20261026\03_福箱_免费档领取.png')
    h5c = h5.crop((0, 150, 250, 270)).resize((350, 168), Image.LANCZOS)
    W_ = 1110; H_ = 330
    out = Image.new('RGBA', (W_, H_), (246, 243, 238, 255))
    for k, (img, cap) in enumerate(((cir, '马戏福箱（结构 + 奖励条来源）'), (slot, '万圣老虎机（领奖台圆钮来源，1080 宽）'), (h5c, '万圣福箱 H5（同格式佐证）'))):
        x = 10 + k * 370
        out.alpha_composite(img, (x, 10))
        d = ImageDraw.Draw(out)
        d.text((x, 290), cap, font=m.nf(16, True), fill=(60, 40, 20))
    out.convert('RGB').save(os.path.join(m.OUT, 'v26_00_参照_现役排行榜入口.png'))
    print('saved refs')


if __name__ == '__main__':
    os.makedirs(m.OUT, exist_ok=True)
    references()
    idle()
    auto_running()
