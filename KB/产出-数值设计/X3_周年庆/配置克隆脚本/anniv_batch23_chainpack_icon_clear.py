# -*- coding: utf-8 -*-
r"""周年庆 块A 批次23：清掉 ChainPack 711/712/713 的入口按钮图 DK

## 为什么是「清空」而不是「补图」
我克隆链式礼包时，给 c3(链式礼包入口按钮图) 填了 `DK_img_Activity_anniv_chainpack_icon`。
但回查**克隆源** ChainPack 703(活动豪礼) / 705(寻宝豪礼) / 707(高级扭蛋券礼包)——
**它们这一列本来就是空的**，客户端走内置默认按钮图。

⇒ 我等于凭空发明了一个谁都没有的 DK。而它没图没注册 ⇒
`ToDisplayKeyAssetPath` 返回 "" ⇒ 按钮沿用上一次加载的贴图（**串成别的活动的图，不是白图**）。
**填一个不存在的 DK 比留空更糟**：留空至少走默认图。

⇒ 与现役对齐 = 清空。少出一张图，且行为与 703/705/707 完全一致。

## 不动 709
`ChainPack 709`(周年寻宝门票特惠) 的 c3 填的是 `DK_img_Activity_anniv_hunt_icon`，
对应克隆源 708 也填了 `DK_img_Activity_icon_81`（**有图**）——即 708 这条线本来就配图标。
所以 709 保留，它缺的那张图在 `美术_周年入口图标` 批里出（hunt_icon）。
"""
import io
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
P = os.path.join(REPO, "tsv", "Pack__ChainPack.tsv")
TARGETS = {"711", "712", "713"}
DK = "DK_img_Activity_anniv_chainpack_icon"
SRC = {"703", "705", "707"}


def read():
    with io.open(P, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


lines = read()
COL = 3

# 前置：确认克隆源那三条确实是空的（这是「清空」这个决定的唯一依据，必须现场验）
srcs = {}
for l in lines:
    f = l.split("\t")
    if f and f[0] in SRC and len(f) > COL:
        srcs[f[0]] = f[COL]
assert set(srcs) == SRC, "没找齐克隆源 703/705/707，实为 %s" % sorted(srcs)
bad = {k: v for k, v in srcs.items() if v.strip()}
assert not bad, "克隆源并非全空，「清空」这个前提不成立：%s" % bad

hit = []
for i, l in enumerate(lines):
    f = l.split("\t")
    if f and f[0] in TARGETS and len(f) > COL:
        assert f[COL] == DK, "行%s 的 c%d 不是预期的 %s，实为 %r" % (f[0], COL, DK, f[COL])
        f[COL] = ""
        lines[i] = "\t".join(f)
        hit.append(f[0])
assert set(hit) == TARGETS, "只改到 %s" % sorted(hit)

tmp = P + ".tmp"
with io.open(tmp, "w", encoding="utf-8", newline="") as f:
    f.write("\n".join(lines))
os.replace(tmp, P)                                   # 原子写

# 反查：重读磁盘
after = {}
for l in read():
    f = l.split("\t")
    if f and f[0] in (TARGETS | SRC) and len(f) > COL:
        after[f[0]] = f[COL]
assert all(not after[k].strip() for k in TARGETS), "清空没生效：%s" % after
still = [l.split("\t")[0] for l in read() if DK in l]
assert not still, "%s 仍残留在行 %s" % (DK, still)

print("== 批次23（链式礼包按钮图对齐现役）完成 ==")
print("  + 清空 c3：" + " / ".join(sorted(TARGETS)) + "  （与克隆源 703/705/707 一致，走客户端默认按钮图）")
print("  + 全表已无 %s 残留" % DK)
print()
print("  反查(读盘) c3 值：")
for k in sorted(after, key=int):
    print("     %s = %r%s" % (k, after[k], "   ← 克隆源" if k in SRC else ""))
print("""
⏸ 未动 709(周年寻宝门票特惠)：它 c3 填 DK_img_Activity_anniv_hunt_icon，
   对应克隆源 708 本来就配了图标(DK_img_Activity_icon_81，有图) ⇒ 这条线该有图，
   缺的那张在「美术_周年入口图标」批里出(hunt_icon)。""")
