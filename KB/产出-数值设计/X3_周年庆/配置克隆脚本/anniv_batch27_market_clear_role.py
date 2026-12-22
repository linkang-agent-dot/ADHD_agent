# -*- coding: utf-8 -*-
r"""周年庆 块A 批次27：清掉巡游集市 4 个活动的角色立绘（用户 2026-08-26「不应该显示人物」）

## 问题
`巡航珍宝集市` 界面右侧压着一个吹海螺的金发少女立绘，挡住背景也挤掉了商品区。
来源 = `ActvOnline.c23 = DK_Role_Spine_34_Skin03`。

## 溯源：是从模板照抄带过来的残留，不是本期设计
| 活动 | c23 |
|---|---|
| 101332 航海之路-兑换-新（最初模板） | `DK_Role_Spine_34_Skin03` |
| 101344 马戏-巡游珍宝集市 | `DK_Role_Spine_34_Skin03`（照抄没清） |
| **101345 尼罗航行-珍宝集市** | **(空) ← 最近一期已经清掉了** |
| 101348-101351 周年-巡游集市 | `DK_Role_Spine_34_Skin03`（照抄没清） |

⇒ **尼罗是先例**：大富翁配套的集市不挂立绘。清空对齐它。

## 只清「巡游集市」4 个，不动别的
- `101346/101347` 周年珍宝集市（非大富翁那条线）**本来就是空的**，不用动。
- `101344` 马戏那条不动（已跑完的旧节日，不在本次范围）。
- `101301/101302/101305/101308` 金币回收类挂立绘是它们自己的设计，无关。
"""
import io
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
P = os.path.join(REPO, "tsv", "ActvOnline__ActvOnline.tsv")
C23 = 23
ROLE = "DK_Role_Spine_34_Skin03"
TARGETS = {"101348", "101349", "101350", "101351"}
PRECEDENT = "101345"          # 尼罗航行-珍宝集市，c23 已为空


def read():
    with io.open(P, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


lines = read()

# 前置：确认「尼罗已清空」这个先例成立 —— 这是本批唯一依据，必须现场验
prec = next((l.split("\t") for l in lines if l.split("\t")[0] == PRECEDENT), None)
assert prec is not None, "找不到先例活动 " + PRECEDENT
assert not prec[C23].strip(), "先例 %s 的 c23 并非空（实为 %r），「清空」的依据不成立" % (PRECEDENT, prec[C23])

hit = []
for i, l in enumerate(lines):
    f = l.split("\t")
    if f and f[0] in TARGETS and len(f) > C23:
        assert f[C23] == ROLE, "行%s c23 不是预期的 %s，实为 %r" % (f[0], ROLE, f[C23])
        f[C23] = ""
        lines[i] = "\t".join(f)
        hit.append(f[0])
assert set(hit) == TARGETS, "只改到 %s，漏 %s" % (sorted(hit), sorted(TARGETS - set(hit)))

tmp = P + ".tmp"
with io.open(tmp, "w", encoding="utf-8", newline="") as f:
    f.write("\n".join(lines))
os.replace(tmp, P)                                  # 原子写

# ---------- 反查：读盘 ----------
after = {f[0]: f for f in (l.split("\t") for l in read()) if f and f[0].isdigit()}
bad = [k for k in TARGETS if after[k][C23].strip()]
assert not bad, "清空没生效：%s" % bad
# 不该被误伤的
keep = {"101344": ROLE, "101332": ROLE, "101301": "DK_Role_Spine_17"}
hurt = [(k, v, after[k][C23]) for k, v in keep.items() if k in after and after[k][C23] != v]
assert not hurt, "误伤了不该动的行：%s" % hurt

print("== 批次27（巡游集市清立绘）完成 ==")
print("  + 清空 c23：" + " / ".join(sorted(TARGETS)) + "  （对齐尼罗 101345 的先例）")
print()
print("  反查(读盘)：")
for k in sorted(TARGETS):
    print("     %-9s %-34s c23=%r" % (k, after[k][1][:34], after[k][C23]))
print("  未误伤：" + " / ".join("%s=%s" % (k, after[k][C23][:26]) for k in sorted(keep) if k in after))
print("""
⏭ 未动：101346/101347 周年珍宝集市本来就是空的；101344 马戏那条属旧节日不在范围。""")
