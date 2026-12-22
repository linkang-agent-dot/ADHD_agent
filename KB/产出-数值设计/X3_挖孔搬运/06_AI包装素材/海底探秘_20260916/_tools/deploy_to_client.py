# -*- coding: utf-8 -*-
"""把『海底探秘』成品落库到客户端仓。

落库规则（见 15_ 清单）：
- 40 张宝物图 → `Treasures/<原件DK>.png`，**DK 号不变直接覆盖** ⇒ 配置表 DK 列不用改
- 2 张背景   → `img_Activity_digkey_bg_normal.jpg` / `bg_special.jpg`
  ☠ 客户端是 **.jpg**（路径硬编码在 `UIDigKeys.Terrain.cs`），成品是 png ⇒ **必须转 jpg 保持同名**，
    否则要改代码常量。背景是实底图，转 jpg 无损失（本来也没有 alpha）。

安全措施：
- 覆盖前把原文件备份成 `<name>.before_ocean_<时间戳>`（与仓库既有 `.before_*` 备份惯例一致）
- 只动 ActvDigKeys 目录，不碰仓库里别人的在途改动
- --dry 先看会动哪些

用法：
    python deploy_to_client.py --dry
    python deploy_to_client.py
"""
import argparse
import datetime
import io
import os
import shutil
import sys

for _s in ("stdout", "stderr"):
    try:
        getattr(sys, _s).reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

FIN = r"C:\ADHD_agent\KB\产出-数值设计\X3_挖孔搬运\06_AI包装素材\海底探秘_20260916\_FINAL_可落库_全量"
SPRITES = r"C:\x3-project\client\Assets\Res\UI\Spirits\ActvDigKeys"
TRE = os.path.join(SPRITES, "Treasures")

# (编号, 宝物ID, 中文名, 目标DK号)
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

BGS = [
    ("BG_bg_normal_海底探秘.png", "img_Activity_digkey_bg_normal.jpg"),
    ("BG_bg_special_海底探秘.png", "img_Activity_digkey_bg_special.jpg"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M")
    from PIL import Image

    plan, warn = [], []
    for no, tid, cn, dk in ITEMS:
        src = os.path.join(FIN, "%02d_%s_%s.png" % (no, tid, cn))
        dst = os.path.join(TRE, dk + ".png")
        if not os.path.exists(src):
            warn.append("成品缺失: " + os.path.basename(src))
            continue
        if not os.path.exists(dst):
            warn.append("目标不存在(DK号可能不对): " + dk + ".png")
            continue
        plan.append(("png", src, dst, cn))
    for fn, target in BGS:
        src = os.path.join(FIN, fn)
        dst = os.path.join(SPRITES, target)
        if not os.path.exists(src):
            warn.append("背景缺失: " + fn)
            continue
        plan.append(("jpg", src, dst, target))

    print("计划落库 %d 项（宝物 %d + 背景 %d）"
          % (len(plan), sum(1 for p in plan if p[0] == "png"), sum(1 for p in plan if p[0] == "jpg")))
    for w in warn:
        print("  !!", w)
    if a.dry:
        for kind, src, dst, tag in plan[:5]:
            print("   %s %s -> %s" % (kind, os.path.basename(src), os.path.basename(dst)))
        print("   ...(--dry 未执行)")
        return 1 if warn else 0

    done = 0
    for kind, src, dst, tag in plan:
        bak = dst + ".before_ocean_" + ts
        if os.path.exists(dst) and not os.path.exists(bak):
            shutil.copy2(dst, bak)
        if kind == "png":
            shutil.copy2(src, dst)
        else:
            # 背景：png -> jpg（实底图无 alpha，转换无损失）
            im = Image.open(src).convert("RGB")
            im.save(dst, "JPEG", quality=92, optimize=True)
        done += 1
    print("已落库 %d 项，原文件备份为 *.before_ocean_%s" % (done, ts))
    return 1 if warn else 0


if __name__ == "__main__":
    sys.exit(main())
