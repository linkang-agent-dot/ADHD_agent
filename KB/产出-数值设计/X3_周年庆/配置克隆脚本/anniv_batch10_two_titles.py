# -*- coding: utf-8 -*-
"""周年庆 块A 批次10：头衔做**两个**（用户 2026-08-24 拍板「头衔2个不同的」）

## 为什么能做两个
福箱**池1=凌霜(W1-W2) / 池2=柳柳(W3-W4)** 本来就有各自独立的榜
（`RankCfg 2010/2011` vs `2012/2013`），所以可以各发一个头衔。
之前四榜的档位奖都指向同一个 `Item 82012 星辉之冠`。

## 落法
| 期 | 榜 | 头衔 | 道具 | 头衔框美术 |
|---|---|---|---|---|
| 池1 凌霜 W1-W2 | 2010(跨服) / 2011(本服) | `PlayerTitle 108`「星辉之冠」 | `Item 82012` | 凌霜版（黑曜鎏金，v3 系列） |
| 池2 柳柳 W3-W4 | 2012 / 2013 | **`PlayerTitle 109`「盛宴之冠」** | **`Item 82013`** | 柳柳版（深宝蓝+星冠，v1 玫瑰系列） |
| 周年寻宝 W4 | 2014 | **109 盛宴之冠** | 82013 | ——（W4 在池2 窗口内，跟池2 同期发） |

命名依据：柳柳的周年皮是「**盛宴**礼服·柳柳」、纪念卡是「周年私誓」⇒ 头衔取「盛宴之冠」，
与凌霜的「星辉之冠」成对且不撞词。

⚠️ **外圈内圈榜 2014 给 109 是我的判断**（它在 W3-W4 窗口内），但 W4 是海盗主题、
既不属凌霜也不属柳柳 —— 如果要给它第三个头衔，需另建 PlayerTitle 110 + Item 82014。**已标注待确认。**
"""
import io, os, sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
T = lambda n: os.path.join(REPO, "tsv", n)


def read(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


def write(p, lines):
    with io.open(p, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))


def find(lines, rid):
    for i, ln in enumerate(lines):
        if ln.startswith(rid + "\t"):
            return i
    return -1


report = []

# ---------- 1. PlayerTitle 109「盛宴之冠」 ----------
p = T("PlayerTitle__PlayerTitle.tsv")
lines = read(p)
assert find(lines, "109") == -1, "PlayerTitle 109 已存在"
i108 = find(lines, "108")
assert i108 > 0, "克隆源 PlayerTitle 108 缺失（先跑 batch1b）"
r = lines[i108].split("\t")
r[0], r[1] = "109", "盛宴之冠"
r[2] = "DK_liuliu_icon_title"                 # 柳柳款头衔框，待注册（美术已出候选）
r[5] = "周年福箱排行榜顶端获取"
r[6] = "DK_icon_global_anniversarytitle"      # 256 道具图标暂与凌霜款共用，柳柳款出图后换
if len(r) > 8:
    r[8] = "9"
lines[i108 + 1:i108 + 1] = ["\t".join(r)]
write(p, lines)
report.append("PlayerTitle OK: 109「盛宴之冠」（框 DK 写目标名待注册）")

# ---------- 2. Item 82013 ----------
p = T("Item__Item.tsv")
lines = read(p)
assert find(lines, "82013") == -1, "Item 82013 已存在"
i = find(lines, "82012")
assert i > 0, "克隆源 Item 82012 缺失"
r = lines[i].split("\t")
r[0], r[1] = "82013", "盛宴之冠（头衔）"
r[8] = "109|-1"                               # UseEffect=18 头衔：ID|时长
lines[i + 1:i + 1] = ["\t".join(r)]
write(p, lines)
report.append("Item OK: 82013 盛宴之冠（头衔）→ PlayerTitle 109")

# ---------- 3. 池2 跨服榜 + 外圈内圈榜的头衔换 82013 ----------
# 池2 跨服档位奖 = Reward 62311-62318（batch1b 建，Top20 给皮+头衔）
# 外圈内圈榜 2014 档位奖 = Reward 62801-62808（batch9 建，Top1-4 给头衔）
TARGET_GROUPS = [str(x) for x in range(62311, 62319)] + [str(x) for x in range(62801, 62809)]
p = T("Reward__Reward.tsv")
lines = read(p)
n = 0
for i, ln in enumerate(lines):
    f = ln.split("\t")
    if len(f) > 5 and f[1] in TARGET_GROUPS and f[3] == "82012":
        f[3], f[4] = "82013", "盛宴之冠（头衔）"
        lines[i] = "\t".join(f)
        n += 1
write(p, lines)
report.append("Reward OK: 池2 跨服榜(62311-62318) + 外圈内圈榜(62801-62808) 的头衔 82012→82013，共 %d 行" % n)

# ---------- 4. 复验：池1 仍是 82012、池2/外圈内圈 全是 82013 ----------
lines = read(p)
chk = {"池1跨服(62211-62218)": ([str(x) for x in range(62211, 62219)], "82012"),
       "池2跨服(62311-62318)": ([str(x) for x in range(62311, 62319)], "82013"),
       "外圈内圈(62801-62808)": ([str(x) for x in range(62801, 62809)], "82013")}
for label, (gs, want) in chk.items():
    got = {f[3] for f in (ln.split("\t") for ln in lines)
           if len(f) > 5 and f[1] in gs and f[3] in ("82012", "82013")}
    ok = got == {want}
    report.append("复验 %s → %s %s" % (label, sorted(got) or ["(无头衔行)"], "✅" if ok else "🔴"))

print("== 周年庆 批次10（两个头衔）完成 ==")
for x in report:
    print("  +", x)
print("""
待确认（我的判断，可能要改）：
  外圈内圈榜 2014 给了 109「盛宴之冠」，理由=W4 在池2(W3-W4) 窗口内。
  但 W4 是海盗主题、既不属凌霜也不属柳柳 —— 若要第三个头衔，另建 PlayerTitle 110 + Item 82014。

待出图/注册：
  PlayerTitle 109 的框 `DK_liuliu_icon_title`（柳柳款 752×192，候选已出：柳柳_两端方向\\v1 玫瑰簇）
  109 的 256 道具图标暂与凌霜款共用 `DK_icon_global_anniversarytitle`，柳柳款出图后换
""")
