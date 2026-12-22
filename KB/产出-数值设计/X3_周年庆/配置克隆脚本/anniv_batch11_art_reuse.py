# -*- coding: utf-8 -*-
"""周年庆 块B 批次11：美术复用 —— 把能对上的 DK 指向**去年周年庆的真件**

用户 2026-08-24 拍板「复用为主，缺口才新出」。

## 为什么这些能复用（而马戏的图不能）
D1 定的规矩是「不沿用**马戏**的图」——那是**源节日残留**，会把上一个节日的语义带进来。
本批复用的是 `ActvGroup 114「周年盛宴」`那套，是**去年周年庆自己的资源**，同一个节日、同一套调性，
不是残留。Display / Path 双注册**都已就绪**，所以这 5 个 DK **零出图、零注册**。

## 复用映射（每一张都实际目检过，不是按名字猜）
| 我的 DK | 换成 | 那张图长什么样 | 语义为什么贴 |
|---|---|---|---|
| anniv_fund_icon      | anniversary_icon_7 | 金币 + 绿色双向兑换箭头 | 累充 = 充值换奖励 |
| anniv_schedule_icon  | anniversary_icon_3 | 金色缎带礼盒          | 每日礼包 = 礼盒 |
| anniv_tavern_icon    | anniversary_icon_8 | 金色高脚杯/奖杯（带船锚） | 酒馆积分赛 |
| anniv_wishpool_icon  | anniversary_icon_6 | 金框烛灯徽章           | 许愿池 = 许愿/烛光 |
| anniv_tavern_bg      | anniversary_bg_6   | 540×500 周年酒馆背景    | 现役 100701/100702 酒馆也在用它 |

## 明确**没有**复用的（留档说明，免得下次有人问"这几张为什么不用"）
- `icon_4`（宝箱）/ `icon_9`（蛋糕）/ `icon_10`（气球拱门）：**画面上印着数字「1」**，今年是二周年，直接用会穿帮。
- `icon_2`（卷轴+蛋糕）/ `icon_5`（拼图+蜡烛）：**生日蜡烛/蛋糕是去年"一周年"的母题**，今年主题是海盗高帆，气质不符。
- `icon_13`（热气球装饰球）：语义中性、可用，但没有明确对得上的模块 —— **留作备选**，若后面想再省一张（如拜访 icon）可以启用。
- 去年那批**道具图标**（蜡烛/金币印蜡烛/菱形蜡烛徽章/餐盖/宝箱装蜡烛）：形制对不上我要的
  钥匙/勋章/寻宝券/邀请函，且同样是"生日蜡烛"母题 ⇒ 4 个道具图标**全部新出**。
- 其余 anniversary bg：规格对不上（1080×140 / 1080×112 是边框，960×923 是弹窗底，828×832 是拼图面），
  **只有 bg_6 是 540×500 活动背景规格**。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anniv_common import read, write, find_idx

REUSE = {
    "DK_img_Activity_anniv_fund_icon":     "DK_img_Activity_anniversary_icon_7",
    "DK_img_Activity_anniv_schedule_icon": "DK_img_Activity_anniversary_icon_3",
    "DK_img_Activity_anniv_tavern_icon":   "DK_img_Activity_anniversary_icon_8",
    "DK_img_Activity_anniv_wishpool_icon": "DK_img_Activity_anniversary_icon_6",
    "DK_img_Activity_anniv_tavern_bg":     "DK_img_Activity_anniversary_bg_6",
}

TARGETS = ["ActvOnline__ActvOnline.tsv", "ItemObtain__ItemObtain.tsv",
           "ActvOnline__ActvGroup.tsv", "ActvWishingPool__ActvWishingPool.tsv",
           "ActvVisitPack__ActvVisitPack.tsv", "Item__Item.tsv"]

total = 0
for f in TARGETS:
    lines = read(f)
    n = 0
    for i, ln in enumerate(lines):
        if not any(k in ln for k in REUSE):
            continue
        new = ln
        for old, rep in REUSE.items():
            # 只整格替换，避免 anniv_fund_icon 误伤 anniv_fund_bg 这类前缀包含
            cells = new.split("\t")
            cells = [rep if c == old else c for c in cells]
            new = "\t".join(cells)
        if new != ln:
            lines[i] = new
            n += 1
    if n:
        write(f, lines)
        total += n
    print("  %-44s %d 行" % (f, n))
print("共改 %d 行" % total)

# ---- 收工断言 ----
import glob, csv
still = {}
for p in glob.glob(os.path.join(os.path.dirname(read.__globals__["P"]("")), "**", "*.tsv"), recursive=True):
    pass
leftover = []
for f in TARGETS:
    for ln in read(f):
        for k in REUSE:
            if k in ln.split("\t"):
                leftover.append((f, ln.split("\t")[0], k))
assert not leftover, "仍有未替换: %s" % leftover[:5]
print("断言 · 5 个待出 DK 已全部指向去年周年庆真件，零残留 ✓")
print("⇒ 出图量 20 → **15**（4 道具图标 + 4 活动图标 + 6 活动背景 + 1 门头包图）")
