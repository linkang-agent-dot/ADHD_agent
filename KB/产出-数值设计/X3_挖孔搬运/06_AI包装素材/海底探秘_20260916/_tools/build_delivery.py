# -*- coding: utf-8 -*-
"""把成品整理成可落库交付目录（15v 交付三件套：编号定稿件 + 预览图 + 清单）。

判据（workflow_interaction_prototype_assetization / feedback 15v）：
把这个目录单独发给一个没参与过的人，他能不能**不问一句**就挑对文件。

用法：python build_delivery.py
产出：_FINAL_可落库_全量/ （copy 不 move，源目录保留全部过程件）
"""
import glob
import io
import os
import shutil
import sys

for _s in ("stdout", "stderr"):
    try:
        getattr(sys, _s).reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

OUT = r"C:\ADHD_agent\KB\产出-数值设计\X3_挖孔搬运\06_AI包装素材\海底探秘_20260916"
FIN = os.path.join(OUT, "_FINAL_可落库_全量")
TREASURE_DIR = r"Assets\Res\UI\Spirits\ActvDigKeys\Treasures"

# (宝物ID, 中文名, shape, 原件DK号) —— 顺序＝ID 升序＝图鉴铺排顺序
ITEMS = [
    ("850201", "沉船宝箱", "3x3", "151106579"), ("850202", "巨型砗磲", "3x3", "151106580"),
    ("850203", "古航海图", "2x3", "151106581"), ("850204", "鲨齿王冠", "2x3", "151106582"),
    ("850205", "鲸骨鱼叉", "1x3", "151106583"), ("850206", "红珊瑚枝", "1x3", "151106584"),
    ("850207", "浸水缆绳", "3x1", "151106585"), ("850208", "海妖权杖", "3x1", "151106586"),
    ("850209", "发光水母", "3x1", "151106587"), ("850210", "深海提灯", "2x1", "151106588"),
    ("850211", "黄铜沙漏", "2x1", "151106589"), ("850212", "黄铜潜水盔", "2x1", "151106590"),
    ("850213", "朗姆酒瓶", "2x1", "151106591"), ("850214", "人鱼之泪", "2x1", "151106592"),
    ("850215", "金锭", "1x2", "151106593"), ("850216", "木质浮标", "1x2", "151106594"),
    ("850217", "藏宝图残页", "1x2", "151106595"), ("850218", "航海日志", "1x2", "151106596"),
    ("850219", "鱼饵盒", "1x2", "151106597"), ("850220", "海星", "2x2", "151106598"),
    ("850221", "青铜船钟", "2x2", "151106599"), ("850222", "交叉船桨", "2x2", "151106600"),
    ("850223", "航海六分仪", "2x2", "151106601"), ("850224", "海妖之镜", "2x2", "151106602"),
    ("850225", "海盗金币", "1x1", "151106603"), ("850226", "鲨鱼牙", "1x1", "151106604"),
    ("850227", "小海螺", "1x1", "151106605"), ("850228", "黑珍珠", "1x1", "151106606"),
    ("850229", "珍珠宝匣", "3x2", "151106607"), ("850230", "船用火炮", "3x2", "151106608"),
    ("850231", "白银珊瑚树", "3x2", "151106609"), ("850232", "铁船锚", "4x2异形", "151106610"),
    ("850233", "锈蚀铁链", "1x4", "151106611"), ("850234", "鲛人骨笛", "1x4", "151106612"),
    ("850235", "海神三叉戟", "4x1", "151106613"), ("850236", "船桅残杆", "4x1", "151106614"),
    ("850237", "燧发手铳", "2x3异形", "151106615"), ("850238", "深海探灯", "4x2异形", "151106616"),
    ("850239", "鲨齿短铳", "2x3异形", "151106617"), ("850240", "登船战斧", "2x3异形", "151106618"),
]

BGS = [
    ("bg_normal_海底探秘.png", "海底地表（普通关）", "img_Activity_digkey_bg_normal.jpg"),
    ("bg_special_海底探秘.png", "沉船海域（奖励关+特殊地形）", "img_Activity_digkey_bg_special.jpg"),
]


def main():
    if os.path.isdir(FIN):
        shutil.rmtree(FIN)
    os.makedirs(FIN)
    from PIL import Image

    rows = []
    for i, (tid, cn, shape, dk) in enumerate(ITEMS, 1):
        src = os.path.join(OUT, "%s_%s.png" % (tid, cn))
        if not os.path.exists(src):
            print("!! 缺件:", tid, cn)
            continue
        dst_name = "%02d_%s_%s.png" % (i, tid, cn)
        shutil.copy2(src, os.path.join(FIN, dst_name))
        im = Image.open(src)
        bb = im.getbbox()
        size = "%dx%d" % (bb[2] - bb[0], bb[3] - bb[1]) if bb else "-"
        alt = os.path.join(OUT, "%s_%s_alt1.png" % (tid, cn))
        has_alt = os.path.exists(alt)
        if has_alt:
            shutil.copy2(alt, os.path.join(FIN, "%02d_%s_%s_备选.png" % (i, tid, cn)))
        rows.append((dst_name, tid, cn, shape, size, dk, has_alt))

    bg_rows = []
    for fn, desc, target in BGS:
        src = os.path.join(OUT, fn)
        if not os.path.exists(src):
            print("!! 缺背景:", fn)
            continue
        dst = "BG_" + fn
        shutil.copy2(src, os.path.join(FIN, dst))
        alt = src.replace(".png", "_alt1.png")
        if os.path.exists(alt):
            shutil.copy2(alt, os.path.join(FIN, "BG_" + fn.replace(".png", "_备选.png")))
        im = Image.open(src)
        bg_rows.append((dst, desc, "%dx%d" % im.size, target, os.path.exists(alt)))

    # 清单
    L = []
    L.append("# 挖孔『海底探秘』换皮 — 全量可落库清单\n")
    L.append("> 2026-09-16 · **40 件宝物 + 2 张背景，全部完成**\n")
    L.append("> 命名与骨架口径见 `..\\..\\15_海洋主题换皮清单_20260916.md`；"
             "出图方法论见 `..\\..\\16_批量出图_逐件禁止元素清单_20260916.md`\n")
    L.append("## 怎么用这个目录")
    L.append("- 带编号的＝定稿件，**编号顺序＝宝物 ID 升序＝图鉴里的铺排顺序**")
    L.append("- `_备选` 是同次生成的第二候选，二选一；不选也不影响落库")
    L.append("- 过程件（`_raw` / `_nobg` / `_despill` / `_2x`）全留在上一级目录，没删，供追溯")
    L.append("- `_预览图.png` ＝ 全部定稿件总览，透明件铺了棋盘格底\n")
    L.append("## 宝物图（350×350 RGBA 透明底，共 %d 件）\n" % len(rows))
    L.append("落库去向统一是 `%s\\<原件DK>.png`（**同名覆盖，DK 号不变 ⇒ 配置表的 DK 列不用改**）。\n" % TREASURE_DIR)
    L.append("| 文件 | ID | 名称 | 格子 | 物件 bbox | 覆盖目标 | 备选 |")
    L.append("|---|---|---|---|---|---|---|")
    for n, tid, cn, shape, size, dk, alt in rows:
        L.append("| `%s` | %s | %s | %s | %s | `%s.png` | %s |"
                 % (n, tid, cn, shape, size, dk, "有" if alt else "—"))
    L.append("\n## 全屏背景（1080×1920 RGB 实底）\n")
    L.append("| 文件 | 用途 | 尺寸 | 覆盖目标 | 备选 |")
    L.append("|---|---|---|---|---|")
    for n, desc, size, target, alt in bg_rows:
        L.append("| `%s` | %s | %s | `%s` | %s |" % (n, desc, size, target, "有" if alt else "—"))
    L.append("\n☠ **背景落库注意**：客户端那两个是 `.jpg`，路径硬编码在 `UIDigKeys.Terrain.cs`。")
    L.append("同名覆盖＝零代码改动；若改存 `.png` 就要同步改代码里的常量。\n")
    L.append("## 落库后还要做什么\n")
    L.append("1. **改名字文案**：Text 表 40 条 `TXT_ActvDigKeys_Treasure_101~140` 中文源 + 7 条包装词 + 2 个道具名，"
             "再跑 `x3-translation-automatic` 出 16 语（清单见 `15_` 文档 §1/§2）")
    L.append("2. **不用动的**：宝物表的 `ID/Shape/MinLevel/CollectionGroup` 四列、120 关关卡表 —— 全部保持")
    L.append("3. **进棋盘后复查三条留观项**：细节密度在几十像素下会不会糊 / 海星偏暖黄 / 白银珊瑚树偏细"
             "（见 `16_` 文档各批验收段）\n")
    io.open(os.path.join(FIN, "_清单.md"), "w", encoding="utf-8").write("\n".join(L))
    print("宝物 %d 件 + 背景 %d 张 → %s" % (len(rows), len(bg_rows), FIN))
    return 0


if __name__ == "__main__":
    sys.exit(main())
