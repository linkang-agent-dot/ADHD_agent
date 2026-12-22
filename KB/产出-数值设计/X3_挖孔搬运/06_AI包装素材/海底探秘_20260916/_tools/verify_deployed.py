# -*- coding: utf-8 -*-
"""比对「交付目录定稿件」与「客户端仓实际文件」，检查美术有没有被冲掉。"""
import hashlib
import io
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

FIN = r"C:\ADHD_agent\KB\产出-数值设计\X3_挖孔搬运\06_AI包装素材\海底探秘_20260916\_FINAL_可落库_全量"
TRE = r"C:\x3-project\client\Assets\Res\UI\Spirits\ActvDigKeys\Treasures"
SPR = r"C:\x3-project\client\Assets\Res\UI\Spirits\ActvDigKeys"

# (编号, 宝物ID, 中文名, DK号)
ITEMS = [
    (1, "850201", "沉船宝箱", "151106579"), (2, "850202", "巨型砗磲", "151106580"),
    (3, "850203", "古航海图", "151106581"), (4, "850204", "鲨齿王冠", "151106582"),
    (5, "850205", "鲸骨鱼叉", "151106583"), (6, "850206", "红珊瑚枝", "151106584"),
    (7, "850207", "浸水缆绳", "151106585"), (8, "850208", "海妖权杖", "151106586"),
    (9, "850209", "发光水母", "151106587"), (10, "850210", "深海提灯", "151106588"),
    (11, "850211", "黄铜沙漏", "151106589"), (12, "850212", "黄铜潜水盔", "151106590"),
    (13, "850213", "朗姆酒瓶", "151106591"), (14, "850214", "人鱼之泪", "151106592"),
    (15, "850215", "金锭", "151106593"), (16, "850216", "木质浮标", "151106594"),
    (17, "850217", "藏宝图残页", "151106595"), (18, "850218", "航海日志", "151106596"),
    (19, "850219", "鱼饵盒", "151106597"), (20, "850220", "海星", "151106598"),
    (21, "850221", "青铜船钟", "151106599"), (22, "850222", "交叉船桨", "151106600"),
    (23, "850223", "航海六分仪", "151106601"), (24, "850224", "海妖之镜", "151106602"),
    (25, "850225", "海盗金币", "151106603"), (26, "850226", "鲨鱼牙", "151106604"),
    (27, "850227", "小海螺", "151106605"), (28, "850228", "黑珍珠", "151106606"),
    (29, "850229", "珍珠宝匣", "151106607"), (30, "850230", "船用火炮", "151106608"),
    (31, "850231", "白银珊瑚树", "151106609"), (32, "850232", "铁船锚", "151106610"),
    (33, "850233", "锈蚀铁链", "151106611"), (34, "850234", "鲛人骨笛", "151106612"),
    (35, "850235", "海神三叉戟", "151106613"), (36, "850236", "船桅残杆", "151106614"),
    (37, "850237", "燧发手铳", "151106615"), (38, "850238", "深海探灯", "151106616"),
    (39, "850239", "鲨齿短铳", "151106617"), (40, "850240", "登船战斧", "151106618"),
]


def md5(p):
    try:
        return hashlib.md5(io.open(p, "rb").read()).hexdigest()
    except Exception:
        return None


def size_of(p):
    try:
        return os.path.getsize(p)
    except Exception:
        return -1


bad, ok, miss = [], 0, []
for no, tid, cn, dk in ITEMS:
    src = os.path.join(FIN, "%02d_%s_%s.png" % (no, tid, cn))
    dst = os.path.join(TRE, dk + ".png")
    a, b = md5(src), md5(dst)
    if a is None:
        miss.append(("交付目录缺", "%02d_%s_%s.png" % (no, tid, cn)))
        continue
    if b is None:
        miss.append(("仓里缺", dk + ".png"))
        continue
    if a == b:
        ok += 1
    else:
        bad.append((tid, cn, dk, size_of(src), size_of(dst)))

print("宝物图：一致 %d / 不一致 %d / 缺失 %d\n" % (ok, len(bad), len(miss)))
if bad:
    print("✗ 以下被冲掉（仓里的 ≠ 我交付的）：")
    for tid, cn, dk, sa, sb in bad:
        print("   %s %-8s -> %s.png   交付%dB  仓里%dB" % (tid, cn, dk, sa, sb))
for k, v in miss:
    print("   ? %s: %s" % (k, v))

print()
from PIL import Image
for tgt, want in [("img_Activity_digkey_bg_normal.jpg", "海底地表"),
                  ("img_Activity_digkey_bg_special.jpg", "沉船海域")]:
    p = os.path.join(SPR, tgt)
    try:
        im = Image.open(p)
        print("背景 %-40s %s %s %dKB  (应为%s)" % (tgt, im.size, im.mode, size_of(p) // 1024, want))
    except Exception as e:
        print("背景 %s 读取失败 %s" % (tgt, e))
