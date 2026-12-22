# -*- coding: utf-8 -*-
"""11 月黑五福箱包装 7 件 DK 注册（改自 P1 bf_dk_register.py；读工作区 .meta 而非 HEAD）。原：11 月黑五皮肤（艾琳娜 / 星璃）DK 注册：资源 + .meta 已在 feature/festival-202611 commit f9a604bcd88，
这里只做 Display_<ns>.asset（key 无 DK_）+ Path_<ns>.asset（keys/values 同锚同下标）双写。
guid 取自分支上已提交的 .meta；锚点 = 夜玫瑰同族现役 DK（keys/values 两段用同一锚，链式插入保序）。
用法: python bf_dk_register.py [--dry]
"""
import io, os, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
WT = r"C:\x3-wt-bf202611"
CL = os.path.join(WT, "client", "Assets")
DRY = "--dry" in sys.argv

R = "Assets/Res/UI/Spirits/"
A = R + "ActivityImg_Download/"
SPEC = [("Activity", "img_Activity_bf_box_elina_close", A + "img_Activity_bf_box_elina_close.png", "img_Activity_hw_box_nightrose_close"),
        ("Activity", "img_Activity_bf_box_elina_open", A + "img_Activity_bf_box_elina_open.png", "img_Activity_hw_box_nightrose_open"),
        ("Activity", "img_Activity_bf_box_elina_icon", A + "img_Activity_bf_box_elina_icon.png", "img_Activity_hw_box_nightrose_icon"),
        ("Activity", "img_Activity_bf_crafting_table_elina", A + "img_Activity_bf_crafting_table_elina.png", "img_Activity_hw_crafting_table_nightrose"),
        ("Activity", "img_Activity_bf_crafting_bg_elina", A + "img_Activity_bf_crafting_bg_elina.png", "img_Activity_hw_crafting_bg_nightrose"),
        ("Item", "icon_global_bf_key", R + "ItemIcons/icon_global_bf_key.png", "icon_global_hw_key_nightrose"),
        ("Item", "icon_global_bf_medal", R + "ItemIcons/icon_global_bf_medal.png", "icon_global_hw_medal_nightrose")]


def git_show(path):
    return io.open(os.path.join(WT, "client", path), encoding="utf-8").read()


def rd(p):
    return io.open(p, encoding="utf-8", newline="").read()


def wr(p, s):
    io.open(p, "w", encoding="utf-8", newline="").write(s)


by_ns = {}
for ns, dk, obj, anc in SPEC:
    by_ns.setdefault(ns, []).append((dk, obj, anc))
print("共 %d 个 DK：%s" % (len(SPEC), {k: len(v) for k, v in by_ns.items()}))

all_guids = set()
for f in os.listdir(os.path.join(CL, "Editor", "Config", "DisplayKey")):
    if f.startswith("Display_") and f.endswith(".asset"):
        all_guids |= set(re.findall(r"guid: ([0-9a-f]{32})", rd(os.path.join(CL, "Editor", "Config", "DisplayKey", f))))

for ns, items in by_ns.items():
    dp = os.path.join(CL, "Editor", "Config", "DisplayKey", "Display_%s.asset" % ns)
    pp = os.path.join(CL, "Res", "Config", "DisplayKey", "Path_%s.asset" % ns)
    D, Pth = rd(dp), rd(pp)
    assert "\r" not in D and "\r" not in Pth
    last = {}
    for dk, obj, anc in items:
        assert re.search(r"^  - key: %s$" % re.escape(dk), D, re.M) is None, "Display 已有 %s" % dk
        assert "\n    - DK_%s\n" % dk not in Pth, "Path 已有 DK_%s" % dk
        meta = git_show(obj.replace("Assets/", "Assets/", 1) + ".meta")
        guid = re.search(r"^guid: ([0-9a-f]{32})", meta, re.M).group(1)
        assert guid not in all_guids, "guid 撞了 %s" % dk
        all_guids.add(guid)
        assert os.path.exists(os.path.join(WT, "client", obj)), obj
        a = last.get(anc, anc)
        # Display：插在锚条目块之后
        m = re.search(r"^  - key: %s\n(?:    .*\n)+" % re.escape(a), D, re.M)
        assert m, "Display 锚缺失 %s" % a
        blk = "  - key: %s\n    type: %s\n    desc: BF Nov 2026 %s\n    guid: %s\n    exportCode: 0\n" % (dk, ns, dk, guid)
        D = D[:m.end()] + blk + D[m.end():]
        # Path keys 段
        k = "\n    - DK_%s\n" % a
        i = Pth.find(k)
        assert i >= 0 and Pth.count(k) == 1, "Path keys 锚 %s" % a
        Pth = Pth[:i + len(k)] + "    - DK_%s\n" % dk + Pth[i + len(k):]
        # Path values 段
        m = re.search(r"^    - key: DK_%s\n      objPath: .*\n" % re.escape(a), Pth, re.M)
        assert m, "Path values 锚 %s" % a
        Pth = Pth[:m.end()] + "    - key: DK_%s\n      objPath: %s\n" % (dk, obj) + Pth[m.end():]
        last[anc] = dk
    # 下标对齐自检
    keys = re.findall(r"^    - (DK_\S+)$", Pth.split("    values:")[0], re.M)
    vals = re.findall(r"^    - key: (DK_\S+)$", Pth, re.M)
    assert keys == vals, "Path_%s keys/values 下标不对齐" % ns
    if not DRY:
        wr(dp, D); wr(pp, Pth)
    print("ns=%s +%d  keys=%d" % (ns, len(items), len(keys)))
print("DRY" if DRY else "已写入")
