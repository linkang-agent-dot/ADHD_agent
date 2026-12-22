# -*- coding: utf-8 -*-
r"""把 _finalize.py 产出的图逐个注册进 client 仓（图落仓 + .meta + Display/Path 双写）。

## 为什么要按「升序、一次一个」跑
`x3_dk_register.py` 每次只读一遍文件，而本批里有**链式锚点**——
例如 `anniv_market_icon` 的正确前驱是 `anniv_hunt_icon`，而后者也是本批新增的。
一次性传多个会拿到「锚点还不存在」。⇒ 按 key 升序逐个调用，每次锚点都已落盘。

## ★ 锚点不是「全局排序位」，是「跟最近那批 DK 同区段」
`Path_Activity.asset` 的 1611 个 key **不是全局有序**：
WC 那批在 1571-1585，**周年那批在 1586-1610**（区段内部有序），都是追加上去的。
如果按全局排序算，本批 10 个 `anniv_*` 会落到**下标 53**（`AFD_bg_1` 之后）——
和它们的兄弟件（1586-1610）分家。而 1586-1610 那批是**实测能用的**。
⇒ 锚点一律取该区段内的邻居。这条来自 `x3_dk_register.py` 铁律5。

两个例外（兄弟件在有序区，就跟兄弟走）：
- `DK_icon_actv_anniv_star_rally` → 紧挨兄弟 `DK_icon_actv_star_rally`
- `DK_img_Activity_voyage_anniversary_bg_pirate` → 紧挨兄弟 `..._bg_liuliu` / `..._bg_samira`
"""
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")

TOOL = r"C:\ADHD_agent\KB\方法论\tools\x3_dk_register.py"
BASE = os.path.dirname(os.path.abspath(__file__))

# ⚠️ 落地目录必须显式传 --objdir：工具的默认值是 `Assets/Res/UI/Spirits/ItemIcons`，
# 不看 --ns。首轮我没传，13 张全落进了 ItemIcons，事后用 _relocate.py 搬回来的。
# 目录不是洁癖：`ActivityImg_Download` 带 _Download = 按需下载包，
# 把 540×960 / 1080×1920 的背景塞进 ItemIcons 会被算进基础包，白撑首包。
# 目标目录一律取「现役同类件住哪」。
SPR = "Assets/Res/UI/Spirits"

# (ns, DK, anchor, 落地子目录) —— 顺序即执行顺序，链式锚点靠它成立
PLAN = [
    ("Activity", "DK_img_Activity_anniv_checkin_icon", "DK_img_Activity_anniv_box_liuliu_open", "ActivityImg"),
    ("Activity", "DK_img_Activity_anniv_gacha_icon", "DK_img_Activity_anniv_fund_bg", "ActivityImg"),
    ("Activity", "DK_img_Activity_anniv_hunt_icon", "DK_img_Activity_anniv_hud_icon", "Activity"),
    ("Activity", "DK_img_Activity_anniv_market_icon", "DK_img_Activity_anniv_hunt_icon", "ActivityImg"),
    ("Activity", "DK_img_Activity_anniv_star_rally_bg", "DK_img_Activity_anniv_schedule_bg", "ActivityImg_Download"),
    ("Activity", "DK_img_Activity_anniv_visit_icon", "DK_img_Activity_anniv_title_liuliu_silver", "ActivityImg"),
    ("Activity", "DK_img_Activity_anniv_voyage_bp_icon", "DK_img_Activity_anniv_visit_icon", "ActvVoyage"),
    ("Activity", "DK_img_Activity_anniv_voyage_hud_icon", "DK_img_Activity_anniv_voyage_bp_icon", "ActivityImg_Download"),
    ("Activity", "DK_img_Activity_anniv_voyage_market_icon", "DK_img_Activity_anniv_voyage_hud_icon", "ActivityImg"),
    ("Activity", "DK_img_Activity_anniv_voyage_puzzle_icon", "DK_img_Activity_anniv_voyage_puzzle_frame", "ActvVoyage"),
    ("Activity", "DK_icon_actv_anniv_star_rally", "DK_fx_mecha_skill_awaken_halo", "Activity"),
    ("Activity", "DK_img_Activity_voyage_anniversary_bg_pirate", "DK_img_Activity_voyage_anniversary_bg_liuliu", "ActvVoyage"),
    ("Item", "DK_icon_global_anniv_interact_token", "DK_icon_global_ADFicon_3", "ItemIcons"),
]


def main():
    only = set(sys.argv[1:]) or None
    ok = fail = skip = 0
    for ns, dk, anchor, sub in PLAN:
        if only and dk not in only:
            continue
        png = os.path.join(BASE, dk[3:] + ".png")
        if not os.path.exists(png):
            print("  %-48s ⏭ 图还没出（%s）" % (dk, os.path.basename(png)))
            skip += 1
            continue
        r = subprocess.run([sys.executable, TOOL, "--ns", ns,
                            "--objdir", "%s/%s" % (SPR, sub),
                            "--add", "%s=%s" % (dk, png),
                            "--anchor", "%s=%s" % (dk, anchor)], capture_output=True)
        out = (r.stdout + r.stderr).decode("utf-8", "replace")
        if r.returncode == 0:
            ok += 1
            print("  %-48s ✅ ns=%-8s dir=%-20s anchor=%s" % (dk, ns, sub, anchor))
        else:
            fail += 1
            print("  %-48s 🔴 rc=%d" % (dk, r.returncode))
            print("      " + out.strip().replace("\n", "\n      ")[:900])
    print("\n注册成功 %d / 失败 %d / 待出图 %d" % (ok, fail, skip))
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
