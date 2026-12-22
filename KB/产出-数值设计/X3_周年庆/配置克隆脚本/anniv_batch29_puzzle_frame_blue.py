# -*- coding: utf-8 -*-
r"""周年庆 块A 批次29：巡航拼图的框体改成「人鱼蓝线」（用户 2026-08-26 指定）

## 用户原话
「拼图的黄线的配置改了吗」→「这个是走的配置，改成美人鱼的蓝线就行，不用改拼图块」

## 现状与实机不一致的原因
`ActvPuzzle.c8 (DK_bg2)` 的历史：
1. 我最初填的是自出的 `DK_img_Activity_anniv_voyage_puzzle_frame`（**金黄描边**）
2. 提交 `fb87a62d`「拼图框体复用人鱼蓝框」已改成 `DK_img_Activity_mermaid_bg_9`
3. 但**客户端运行时 `ActvPuzzle.bytes` 还是 16:23 的旧版**（里面 puzzle_frame 出现 2 次）
   ⇒ 实机看到的黄线是**旧配置**，不是 tsv 现值。
   （判据：`grep` 客户端 ProtoGen 的 bytes，而不是看 tsv。）

## 本批改什么
`mermaid_bg_9`（112×92，**浅青**描边）不是用户要的那条蓝线。
实测三张候选都是不透明块，差别只在描边颜色：
| DK | 尺寸 | 描边 | 用在哪 |
|---|---|---|---|
| `anniv_voyage_puzzle_frame` | 84×104 | 金黄 | 我自出的（要弃用） |
| `mermaid_bg_9` | 112×92 | 浅青 | fb87a62d 改成的 |
| **`navigation_bg_7`** | **84×104** | **蓝** | **航海之路 1809 + 马戏 1830 都在用** |

⇒ 取 `navigation_bg_7`：**尺寸与我原件一致（84×104）**、且是航海/马戏同款，最稳。

## 不动拼图块
用户明确「不用改拼图块」⇒ `c7 DK_bg1`（`anniv_voyage_puzzle_tile`，金皇冠）保持不变。
`c3 PuzzleImg`（底图）、`c9`、`c10` 也不动。
"""
import io
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
P = os.path.join(REPO, "tsv", "ActvPuzzle__ActvPuzzle.tsv")

C8 = 8
OLD = "DK_img_Activity_mermaid_bg_9"
NEW = "DK_img_Activity_navigation_bg_7"
TARGETS = {"1833", "1834"}
PRECEDENT = {"1809": "航海之路", "1830": "马戏拼图"}     # 它们的 c8 就是 NEW


def read():
    with io.open(P, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


lines = read()
orig_lines = list(lines)          # 留一份改前快照，用于「非目标行未被波及」的反查

# 前置：确认「航海/马戏都用 navigation_bg_7」这个依据成立
for pid, tag in PRECEDENT.items():
    f = next((l.split("\t") for l in lines if l.split("\t")[0] == pid), None)
    assert f is not None, "找不到先例 %s" % pid
    assert f[C8] == NEW, "先例 %s(%s) 的 c8 不是 %s，实为 %r —— 依据不成立" % (pid, tag, NEW, f[C8])

hit = []
for i, l in enumerate(lines):
    f = l.split("\t")
    if f and f[0] in TARGETS and len(f) > C8:
        assert f[C8] == OLD, "行%s c8 不是预期的 %s，实为 %r" % (f[0], OLD, f[C8])
        before_c7 = f[7]
        f[C8] = NEW
        lines[i] = "\t".join(f)
        hit.append((f[0], before_c7))
assert len(hit) == len(TARGETS), "只改到 %s" % [h[0] for h in hit]

tmp = P + ".tmp"
with io.open(tmp, "w", encoding="utf-8", newline="") as f:
    f.write("\n".join(lines))
os.replace(tmp, P)                                   # 原子写

# ---------- 反查：读盘 ----------
after = {f[0]: f for f in (l.split("\t") for l in read()) if f and f[0].isdigit()}
for t in TARGETS:
    assert after[t][C8] == NEW, "行%s 改后仍是 %r" % (t, after[t][C8])
    # 拼图块（c7）必须没被动
    assert after[t][7] == "DK_img_Activity_anniv_voyage_puzzle_tile", \
        "行%s 的拼图块被误改成 %r" % (t, after[t][7])
# 别的拼图行不该被波及。
# 🪤 这条断言我第一版写反了：查"别的行还有没有 OLD"——但 `1816`（深海人鱼拼图）
#    本来就该用 mermaid 件，那不是误伤。正确写法 = 逐行比对非目标行「改前 == 改后」。
before = {f[0]: f for f in (l.split("\t") for l in orig_lines) if f and f[0].isdigit()}
untouched = [k for k in before
             if k not in TARGETS and len(before[k]) > C8 and before[k][C8] != after[k][C8]]
assert not untouched, "误伤了非目标行：%s" % untouched

print("== 批次29（拼图框体改人鱼蓝线）完成 ==")
print("  + c8 DK_bg2：%s → %s" % (OLD, NEW))
print("    （84×104，与我原件同尺寸；航海之路 1809 / 马戏 1830 同款）")
print()
print("  反查(读盘)：")
for t in sorted(TARGETS):
    f = after[t]
    print("     %-6s %-16s c8=%-38s c7拼图块=%s（未动）"
          % (t, f[4][:16], f[C8][:38], f[7].replace("DK_img_Activity_", "")))
print("""
⚠️ 改完必须喂客户端，否则实机还是旧的黄线：
   cp <gdconfig>/temp_dev/ProtoGen/ActvPuzzle.bytes <client>/Assets/Res/Config/ProtoGen/
   再退出 Play 重进。（本次实机黄线的真因就是客户端 bytes 停在 16:23。）

⏭ 弃用件 DK_img_Activity_anniv_voyage_puzzle_frame（金黄框）：
   图与注册都留着不删（删了要动 Display/Path，收益为零），只是不再被引用。""")
