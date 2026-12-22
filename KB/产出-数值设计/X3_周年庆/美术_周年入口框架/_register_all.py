# -*- coding: utf-8 -*-
r"""注册入口框架五件 + 两张活动背景（图落仓 + .meta + Display/Path 双写）。

## 落地目录都取「现役同类件住哪」
入口框架五件的克隆源 `Egypt_bg_2/bg_1/btn_3/btn_2/btn_1` 与两张背景的克隆源
`circus_exchange_bg` / `circus_checkin_bg` **全部住在 `ActivityImg_Download`**
（带 `_Download` = 按需下载包；这些都是节日期件，不该进基础包）⇒ 七个全落这里。

## ⚠️ 必须显式传 --objdir
`x3_dk_register.py` 的默认落地目录写死 `Assets/Res/UI/Spirits/ItemIcons`，**不看 --ns**。
上一批 13 张就是没传，全落进 ItemIcons、事后搬回来的。

## 锚点：跟最近那批周年 DK 的区段，按 key 升序逐个跑
`Path_Activity.asset` 不是全局有序（各批次追加成段）。链式锚点（后一个的锚是前一个新增件）
要求**升序逐个调用**，工具每次只读一遍文件。
"""
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")

TOOL = r"C:\ADHD_agent\KB\方法论\tools\x3_dk_register.py"
FRAME = os.path.dirname(os.path.abspath(__file__))
BG = os.path.join(os.path.dirname(FRAME), "美术_周年活动背景")
SPR = "Assets/Res/UI/Spirits"
SUB = "ActivityImg_Download"

# (DK, anchor, 图所在目录) —— 顺序即执行顺序
PLAN = [
    ("DK_img_Activity_anniv_checkin_bg", "DK_img_Activity_anniv_box_liuliu_open", BG),
    ("DK_img_Activity_anniv_entry_bar_bottom", "DK_img_Activity_anniv_crafting_table_liuliu", FRAME),
    ("DK_img_Activity_anniv_entry_bar_top", "DK_img_Activity_anniv_entry_bar_bottom", FRAME),
    ("DK_img_Activity_anniv_entry_btn_exit", "DK_img_Activity_anniv_entry_bar_top", FRAME),
    ("DK_img_Activity_anniv_entry_tab_dark", "DK_img_Activity_anniv_entry_btn_exit", FRAME),
    ("DK_img_Activity_anniv_entry_tab_light", "DK_img_Activity_anniv_entry_tab_dark", FRAME),
    ("DK_img_Activity_anniv_exchange_bg", "DK_img_Activity_anniv_entry_tab_light", BG),
]


def main():
    only = set(sys.argv[1:]) or None
    ok = fail = skip = 0
    for dk, anchor, src in PLAN:
        if only and dk not in only:
            continue
        png = os.path.join(src, dk[3:] + ".png")
        if not os.path.exists(png):
            print("  %-48s ⏭ 图不存在 %s" % (dk, png))
            skip += 1
            continue
        r = subprocess.run([sys.executable, TOOL, "--ns", "Activity",
                            "--objdir", "%s/%s" % (SPR, SUB),
                            "--add", "%s=%s" % (dk, png),
                            "--anchor", "%s=%s" % (dk, anchor)], capture_output=True)
        out = (r.stdout + r.stderr).decode("utf-8", "replace")
        if r.returncode == 0:
            ok += 1
            print("  %-48s ✅ dir=%-20s anchor=%s" % (dk, SUB, anchor))
        else:
            fail += 1
            print("  %-48s 🔴 rc=%d" % (dk, r.returncode))
            print("      " + out.strip().replace("\n", "\n      ")[:800])
    print("\n注册成功 %d / 失败 %d / 跳过 %d" % (ok, fail, skip))
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
