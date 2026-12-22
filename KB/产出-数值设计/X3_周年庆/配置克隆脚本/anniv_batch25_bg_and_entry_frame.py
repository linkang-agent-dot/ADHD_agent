# -*- coding: utf-8 -*-
r"""周年庆 块A 批次25：修 18 个活动的背景图占位 + 入口框架五件换成周年件

## 一、`ActvOnline.c22 背景图` 被一个**占位窄条**填满了 18 个活动
`DK_img_Activity_anniversary_bg_2` 实际是 **1080×112 的顶部装饰栏杆**（去年 1 周年的件），
却被填进了集市/通行证/扭蛋机/签到/寻宝/拼图/门票礼包的**背景图**列。
⇒ 底图整个不对。集市界面看着像马戏帐篷就是这么来的（解析出来的不是背景，控件退回上一张贴图）。

### ★ 只新出 2 张，其余 6 类照马戏复用
横比马戏同模块的 c22 才发现，**马戏自己也大量复用**而不是每模块新出：
| 模块 | 马戏 c22 | 周年对策 |
|---|---|---|
| 拼图 | `circus_crafting_bg`（**福箱**的背景） | 复用 `anniv_crafting_bg_frost/liuliu` |
| 扭蛋机 / 扭蛋积分 | `circus_monopoly_bg`（**大富翁**的背景） | 复用 `voyage_anniversary_bg_<期>` |
| 寻宝 / 门票阶梯礼包 | `labor_bg_01`（**全局通用件**） | 同用 |
| 巡游通行证 | `navigation_bg_1`（**全局通用件**） | 同用 |
| 珍宝集市 + 巡游集市 | 专属 `circus_exchange_bg` 540×500 | 🆕 `anniv_exchange_bg` |
| 签到 | 专属 `circus_checkin_bg` 1028×568 | 🆕 `anniv_checkin_bg` |
⇒ **先横比克隆源再决定出几张**，省掉 6 张的工作量。

### 扭蛋机按期分背景
W2 = 赛米拉期、W4 = 海盗期（与巡游集市 W2/W4 的期号一致），
所以扭蛋机 W2 → `bg_samira`、W4 → `bg_pirate`，不是两期共用一张。

## 二、ActvGroup 148 的入口框架五件是**去年 1 周年**的美术
顶/底边框是暖木横杆挂彩旗、亮页签是插蜡烛的奶油蛋糕、退出箭头是橙色 —— 与今年藏青金完全不搭。
⇒ 换成本次新出的 `anniv_entry_*` 五件。

### 为什么用新 DK 名而不是覆盖旧件
`anniversary_bg_1` / `bg_2` **还被别的活动引用**（`ActvOnline` / `ActvPuzzle`），
直接覆盖图会波及它们。`btn_1/2/3` 虽然只有 148 在用，但为了整套一致也一并走新名。
"""
import io
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")


def T(n):
    return os.path.join(REPO, "tsv", n)


PLACEHOLDER = "DK_img_Activity_anniversary_bg_2"
C22 = 22

# 活动ID -> (新DK, 说明)
BG = {
    "101833": ("DK_img_Activity_anniv_crafting_bg_frost", "拼图W1-W2凌霜 ← 复用福箱背景(照马戏)"),
    "101834": ("DK_img_Activity_anniv_crafting_bg_liuliu", "拼图W3-W4柳柳 ← 复用福箱背景(照马戏)"),
    "101346": ("DK_img_Activity_anniv_exchange_bg", "珍宝集市期1凌霜 ← 新出"),
    "101347": ("DK_img_Activity_anniv_exchange_bg", "珍宝集市期2柳柳 ← 新出"),
    "101348": ("DK_img_Activity_anniv_exchange_bg", "巡游集市W1凌霜 ← 新出"),
    "101349": ("DK_img_Activity_anniv_exchange_bg", "巡游集市W2赛米拉 ← 新出"),
    "101350": ("DK_img_Activity_anniv_exchange_bg", "巡游集市W3柳柳 ← 新出"),
    "101351": ("DK_img_Activity_anniv_exchange_bg", "巡游集市W4海盗 ← 新出"),
    "102257": ("DK_img_Activity_navigation_bg_1", "通行证W1-W2 ← 通用件(照马戏)"),
    "102258": ("DK_img_Activity_navigation_bg_1", "通行证W3-W4 ← 通用件(照马戏)"),
    "101033": ("DK_img_Activity_voyage_anniversary_bg_samira", "扭蛋机W2 ← 复用大富翁赛米拉期背景"),
    "101034": ("DK_img_Activity_voyage_anniversary_bg_samira", "扭蛋积分W2 ← 同上"),
    "101035": ("DK_img_Activity_voyage_anniversary_bg_pirate", "扭蛋机W4 ← 复用大富翁海盗期背景"),
    "101036": ("DK_img_Activity_voyage_anniversary_bg_pirate", "扭蛋积分W4 ← 同上"),
    "101408": ("DK_img_Activity_anniv_checkin_bg", "签到W1凌霜 ← 新出"),
    "101409": ("DK_img_Activity_anniv_checkin_bg", "签到W3柳柳 ← 新出"),
    "103103": ("DK_img_Activity_labor_bg_01", "周年寻宝 ← 通用件(照马戏103101/103102)"),
    "103104": ("DK_img_Activity_labor_bg_01", "门票阶梯礼包 ← 通用件(照马戏103102)"),
}

# ActvGroup 148：列 -> (新DK, 旧DK, 说明)
GROUP = {
    5: ("DK_img_Activity_anniv_entry_bar_top", "DK_img_Activity_anniversary_bg_2", "顶部边框"),
    6: ("DK_img_Activity_anniv_entry_bar_bottom", "DK_img_Activity_anniversary_bg_1", "底部边框"),
    7: ("DK_img_Activity_anniv_entry_btn_exit", "DK_img_Activity_anniversary_btn_3", "退出按钮"),
    8: ("DK_img_Activity_anniv_entry_tab_light", "DK_img_Activity_anniversary_btn_2", "亮页签"),
    9: ("DK_img_Activity_anniv_entry_tab_dark", "DK_img_Activity_anniversary_btn_1", "暗页签"),
}


def read(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


def write(p, lines):
    tmp = p + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    os.replace(tmp, p)                                    # 原子写


report = []

# ---------- 1. ActvOnline c22 ----------
p = T("ActvOnline__ActvOnline.tsv")
lines = read(p)
hit = []
for i, l in enumerate(lines):
    f = l.split("\t")
    if f and f[0] in BG and len(f) > C22:
        assert f[C22] == PLACEHOLDER, "行%s 的 c22 不是预期占位，实为 %r" % (f[0], f[C22])
        f[C22] = BG[f[0]][0]
        lines[i] = "\t".join(f)
        hit.append(f[0])
assert set(hit) == set(BG), "只改到 %d/%d 行，漏：%s" % (len(hit), len(BG), sorted(set(BG) - set(hit)))
# 全表确认再无该占位被当背景用
rest = [l.split("\t")[0] for l in lines[6:] if len(l.split("\t")) > C22 and l.split("\t")[C22] == PLACEHOLDER]
assert not rest, "仍有活动把窄条当背景：%s" % rest
write(p, lines)
report.append("ActvOnline c22 修 %d 行（占位窄条 → 各自正确背景）" % len(hit))

# ---------- 2. ActvGroup 148 ----------
p = T("ActvOnline__ActvGroup.tsv")
lines = read(p)
done = []
for i, l in enumerate(lines):
    f = l.split("\t")
    if f and f[0] == "148":
        for col, (new, old, tag) in GROUP.items():
            assert len(f) > col, "148 行列数不足 %d" % col
            assert f[col] == old, "148 c%d 不是预期旧值 %s，实为 %r" % (col, old, f[col])
            f[col] = new
            done.append(tag)
        lines[i] = "\t".join(f)
assert len(done) == len(GROUP), "148 行没找到或没改全"
write(p, lines)
report.append("ActvGroup 148 入口框架五件换新：" + " / ".join(done))

# ---------- 反查：读盘 ----------
ao = read(T("ActvOnline__ActvOnline.tsv"))
bad = []
for l in ao[6:]:
    f = l.split("\t")
    if f and f[0] in BG and len(f) > C22 and f[C22] != BG[f[0]][0]:
        bad.append(f[0])
assert not bad, "反查不一致：%s" % bad
ag = read(T("ActvOnline__ActvGroup.tsv"))
r148 = next(l.split("\t") for l in ag if l.split("\t")[0] == "148")
for col, (new, _o, _t) in GROUP.items():
    assert r148[col] == new, "148 c%d 反查失败" % col

print("== 批次25（背景占位 + 入口框架）完成 ==")
for x in report:
    print("  +", x)
print()
print("  ActvOnline c22 逐条（读盘）：")
for aid in sorted(BG, key=int):
    row = next(l.split("\t") for l in ao if l.split("\t")[0] == aid)
    print("     %-9s %-46s  %s" % (aid, row[C22][:46], BG[aid][1]))
print()
print("  ActvGroup 148（读盘）：")
for col, (new, old, tag) in GROUP.items():
    print("     c%-2d %-8s %-42s ← 原 %s" % (col, tag, new[:42], old))
print("""
⏳ 依赖两张待出图：DK_img_Activity_anniv_exchange_bg(540×500) / DK_img_Activity_anniv_checkin_bg(1028×568)
   —— 图没落仓前这两个 DK 解析不到，界面会沿用上一张贴图。配置先落，图跟上。""")
