# -*- coding: utf-8 -*-
r"""周年庆 块A 批次26：组 147「周年巡航」框架件跟 148 走同一套

## 问题
上一批只把组 148（周年狂欢）的入口框架换成了新出的 `anniv_entry_*` 五件，
**组 147（周年巡航）漏了**，它还挂着去年 1 周年的 `anniversary_bg_1/bg_2 + btn_1/2/3`
（暖木横杆挂彩旗 / 插蜡烛的奶油蛋糕页签 / 橙色箭头）。

周年这一期有**两个 HUD 组**（147 巡航 = 大富翁那条线，148 狂欢 = 其余模块），
玩家会在同一期里进两个界面 ⇒ 一个藏青金、一个暖木蛋糕，**同期撞风格**。

## 判据：同节日的多个组共用同一套框架件（横比现役）
| 组 | 名称 | 框架件 |
|---|---|---|
| 143 马戏巡游 / 144 马戏节 | 两组 | **共用**通用件 `cm_bg_1/2 + cm_anniu_return + gift_btn_1/2` |
| 146 尼罗航行 | 单组 | 自出一套 `Egypt_*` |
⇒ 马戏就是「同节日两组共用一套」的先例。周年照做：147 与 148 都用 `anniv_entry_*`。

## 复用同一套图，不新出
五张图上一批已出好、已注册、已进白名单 ⇒ 本批**纯配置改指向**，零出图。
"""
import io
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
P = os.path.join(REPO, "tsv", "ActvOnline__ActvGroup.tsv")

# 列 -> (新DK, 预期旧DK, 说明)
COLS = {
    5: ("DK_img_Activity_anniv_entry_bar_top", "DK_img_Activity_anniversary_bg_2", "顶部边框"),
    6: ("DK_img_Activity_anniv_entry_bar_bottom", "DK_img_Activity_anniversary_bg_1", "底部边框"),
    7: ("DK_img_Activity_anniv_entry_btn_exit", "DK_img_Activity_anniversary_btn_3", "退出按钮"),
    8: ("DK_img_Activity_anniv_entry_tab_light", "DK_img_Activity_anniversary_btn_2", "亮页签"),
    9: ("DK_img_Activity_anniv_entry_tab_dark", "DK_img_Activity_anniversary_btn_1", "暗页签"),
}
GID = "147"


def read():
    with io.open(P, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


lines = read()
done = []
for i, l in enumerate(lines):
    f = l.split("\t")
    if f and f[0] == GID:
        for c, (new, old, tag) in COLS.items():
            assert len(f) > c, "组%s 列数不足 %d" % (GID, c)
            assert f[c] == old, "组%s c%d 不是预期旧值 %s，实为 %r" % (GID, c, old, f[c])
            f[c] = new
            done.append(tag)
        lines[i] = "\t".join(f)
assert len(done) == len(COLS), "组%s 没找到或没改全（改了 %d 列）" % (GID, len(done))

tmp = P + ".tmp"
with io.open(tmp, "w", encoding="utf-8", newline="") as f:
    f.write("\n".join(lines))
os.replace(tmp, P)                                  # 原子写

# ---------- 反查：读盘，并确认 147/148 现在完全一致 ----------
after = read()
r147 = next(l.split("\t") for l in after if l.split("\t")[0] == GID)
r148 = next(l.split("\t") for l in after if l.split("\t")[0] == "148")
for c, (new, _o, _t) in COLS.items():
    assert r147[c] == new, "组147 c%d 反查失败：%r" % (c, r147[c])
diff = [c for c in COLS if r147[c] != r148[c]]
assert not diff, "147 与 148 的框架件仍不一致，列：%s" % diff
# 旧件不该再被这两个组引用
stale = [(g, c) for g, r in (("147", r147), ("148", r148)) for c in COLS
         if r[c].startswith("DK_img_Activity_anniversary_b")]
assert not stale, "仍残留去年件：%s" % stale

print("== 批次26（组147 框架件跟 148 统一）完成 ==")
print("  + 组147 五列换新：" + " / ".join(done))
print()
print("  反查(读盘) 147 vs 148：")
for c, (new, old, tag) in COLS.items():
    print("     c%-2d %-8s 147=%-42s 148=%s" % (c, tag, r147[c][:42], "同" if r147[c] == r148[c] else r148[c]))
print("""
  ⇒ 同节日两组共用一套框架件（照马戏 143/144 的先例）。
  ⇒ 纯配置改指向，五张图上一批已出+已注册+已进白名单，本批零出图。""")
