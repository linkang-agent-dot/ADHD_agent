# -*- coding: utf-8 -*-
r"""把 x3_dk_register.py 落错目录的 13 张图搬到约定目录，并同步改 Path_*.asset 的 objPath。

## 为什么要搬（不是洁癖）
`x3_dk_register.py` 的落地目录是**写死的 ItemIcons**，不看 `--ns`，也不接受目标目录参数。
于是 12 个 Activity 类 DK + 1 个 Item 类 DK 全落进了 `Spirits/ItemIcons/`。

objPath 是自洽的（指向文件真实位置），**能解析、不会白图**。但目录本身有含义：
- `ActivityImg_Download` 带 `_Download` 后缀 = **按需下载包**
- `ItemIcons` = 道具图标，随基础包走

把 540×960 的大富翁背景、1080×1920 的星光集结背景塞进 `ItemIcons`
⇒ 这两张大图会被算进**基础包**，白白撑大首包。现役同类件（`anniv_schedule_bg` 等）都在
`ActivityImg_Download`，跟着走才对。

## 搬法：文件 + .meta 一起搬 ⇒ guid 不变 ⇒ Display 里的 guid 引用不用动
只需要改 `Path_*.asset` 里的 objPath 字符串。搬完逐条反查「文件在 & objPath 指得对」。
"""
import io
import os
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8")

CLIENT = r"C:\x3-project\client"
SPR = os.path.join(CLIENT, "Assets", "Res", "UI", "Spirits")
PATHS = {"Activity": os.path.join(CLIENT, "Assets", "Res", "Config", "DisplayKey", "Path_Activity.asset"),
         "Item": os.path.join(CLIENT, "Assets", "Res", "Config", "DisplayKey", "Path_Item.asset")}

# DK名(去前缀) -> (ns, 目标子目录)   —— 目标目录取自「现役同类件住哪」
PLAN = {
    "img_Activity_anniv_market_icon":            ("Activity", "ActivityImg"),
    "img_Activity_anniv_voyage_market_icon":     ("Activity", "ActivityImg"),
    "img_Activity_anniv_voyage_puzzle_icon":     ("Activity", "ActvVoyage"),
    "img_Activity_anniv_voyage_bp_icon":         ("Activity", "ActvVoyage"),
    "icon_actv_anniv_star_rally":                ("Activity", "Activity"),
    "img_Activity_anniv_gacha_icon":             ("Activity", "ActivityImg"),
    "img_Activity_anniv_checkin_icon":           ("Activity", "ActivityImg"),
    "img_Activity_anniv_hunt_icon":              ("Activity", "Activity"),
    "img_Activity_anniv_visit_icon":             ("Activity", "ActivityImg"),
    "img_Activity_anniv_voyage_hud_icon":        ("Activity", "ActivityImg_Download"),
    "img_Activity_voyage_anniversary_bg_pirate": ("Activity", "ActvVoyage"),
    "img_Activity_anniv_star_rally_bg":          ("Activity", "ActivityImg_Download"),
    "icon_global_anniv_interact_token":          ("Item", "ItemIcons"),
}
SRC_SUB = "ItemIcons"


def main():
    moved, kept = [], []
    for name, (ns, sub) in PLAN.items():
        src = os.path.join(SPR, SRC_SUB, name + ".png")
        dst = os.path.join(SPR, sub, name + ".png")
        if sub == SRC_SUB:
            kept.append(name)
            continue
        if not os.path.exists(src):
            print("  %-46s ⏭ 源不在 %s（可能已搬）" % (name, SRC_SUB))
            continue
        assert os.path.isdir(os.path.dirname(dst)), "目标目录不存在: " + os.path.dirname(dst)
        assert not os.path.exists(dst), "目标已存在，先人工看: " + dst
        shutil.move(src, dst)
        for ext in (".meta",):                       # .meta 跟着搬 ⇒ guid 不变
            if os.path.exists(src + ext):
                shutil.move(src + ext, dst + ext)
        moved.append((name, ns, sub))
        print("  %-46s %s → %s" % (name, SRC_SUB, sub))

    # 改 objPath
    for ns, p in PATHS.items():
        with io.open(p, "r", encoding="utf-8", newline="") as f:
            txt = f.read()
        n = 0
        for name, ns2, sub in moved:
            if ns2 != ns:
                continue
            old = "Assets/Res/UI/Spirits/%s/%s.png" % (SRC_SUB, name)
            new = "Assets/Res/UI/Spirits/%s/%s.png" % (sub, name)
            assert txt.count(old) == 1, "%s 在 %s 里出现 %d 次" % (old, os.path.basename(p), txt.count(old))
            txt = txt.replace(old, new)
            n += 1
        if n:
            tmp = p + ".tmp"
            with io.open(tmp, "w", encoding="utf-8", newline="") as f:
                f.write(txt)
            os.replace(tmp, p)
            print("  %s 改了 %d 条 objPath" % (os.path.basename(p), n))

    # 反查：读盘，逐条确认「objPath 指的文件真的在」
    print("\n=== 反查 ===")
    bad = 0
    for ns, p in PATHS.items():
        txt = io.open(p, encoding="utf-8", newline="").read().split("\n")
        cur = None
        for line in txt:
            s = line.strip()
            if s.startswith("- key: DK_"):
                cur = s[len("- key: "):]
            elif cur and s.startswith("objPath: "):
                nm = cur[3:]
                if nm in PLAN:
                    op = s[len("objPath: "):].strip()
                    full = os.path.join(CLIENT, op.replace("/", os.sep))
                    want = PLAN[nm][1]
                    ok = os.path.exists(full) and ("/%s/" % want) in op
                    if not ok:
                        bad += 1
                    print("   %-46s %-8s %s  %s" % (nm, ns, op.replace("Assets/Res/UI/Spirits/", ""),
                                                    "✅" if ok else "🔴"))
                cur = None
    print("\n搬 %d 张 / 原地 %d 张 / 反查异常 %d" % (len(moved), len(kept), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
