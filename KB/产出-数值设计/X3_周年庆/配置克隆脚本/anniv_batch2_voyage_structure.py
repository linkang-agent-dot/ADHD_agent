# -*- coding: utf-8 -*-
"""周年庆 块A 批次2：大富翁三期结构修正（不依赖未决拍板的那批）

做三件事：
  C1  三期 GroupId 114 → 147（周年巡航子 hub）
      —— must-check 明确坑：大富翁族塞主 hub 会导致子 hub 空掉、界面进不去拼图/通行证
         （马戏 07-28 实撞，commit a5014ccc 修）
  C7  三期 ItemRecycle(c44) 清空
      —— 任务书 §四-4：回收只配末期。1-3 期罗盘/代币跨期携带；
         W4（AO 102809，未建）建的时候再把 `1057,4200100|1058,4200101` 加回去
  C3  IslandGroup 5 的 24 格 IslandName/IslandStory i18n 补齐（48 个 key）
      —— 组1/2/3 都是 48/48，组5（周年）和组6（尼罗）是 0/48 → 棋盘每格名字和介绍都空白
      —— 组5 的中文与组1 **24 格逐格完全相同**（已校验），所以按 Text 表既有惯例
         把 5xx 的 key **追加进组1 对应的多键行**（`|` 分隔），不新建行、不重复翻译

⚠️ 不在本批（等拍板）：C6 三期奖池拆分 / C4 巡游集市形态 / C5 绑定行 / C8 W4 整套
"""
import io, os, sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
T = lambda n: os.path.join(REPO, "tsv", n)
PERIODS = ("102805", "102806", "102807")   # 赛米拉 W2 / 凌霜 W1 / 柳柳 W3


def read(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


def write(p, lines):
    with io.open(p, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))


report = []

# ---------- C1 + C7：AO 三期 ----------
p = T("ActvOnline__ActvOnline.tsv")
lines = read(p)
for i, ln in enumerate(lines):
    f = ln.split("\t")
    if not f or f[0] not in PERIODS:
        continue
    aid = f[0]
    changed = []
    if f[38] != "147":
        assert f[38] in ("114", "147"), "AO %s GroupId 非预期 %s" % (aid, f[38])
        f[38] = "147"
        changed.append("GroupId→147")
    if f[44]:
        assert f[44] == "1057,4200100|1058,4200101", "AO %s c44 非预期 %s" % (aid, f[44])
        f[44] = ""
        changed.append("ItemRecycle 清空(留给 W4)")
    if changed:
        lines[i] = "\t".join(f)
        report.append("AO %s : %s" % (aid, " / ".join(changed)))
    else:
        report.append("AO %s : 已是目标状态" % aid)
write(p, lines)

# ---------- C3：组5 岛屿 i18n（追加进组1 的多键行） ----------
# 先校验组1 与组5 的 24 格中文逐格相同，不同就中止（不能盲搬）
isl = {}
for ln in read(T("ActvVoyage__ActvVoyageIsland.tsv")):
    f = ln.split("\t")
    if f and f[0].strip().isdigit():
        isl[f[0]] = f
for i in range(1, 25):
    a, b = isl.get(str(100 + i)), isl.get(str(500 + i))
    assert a and b, "岛屿行缺失 %d" % i
    assert a[5] == b[5] and a[6] == b[6], \
        "组1/组5 第%d格文案不同（%s vs %s），不能直接共用 i18n 行" % (i, a[5], b[5])

p = T("i18n/Text__Text.tsv")
lines = read(p)
# key -> 行号
loc = {}
for i, ln in enumerate(lines):
    for k in ln.split("\t")[0].split("|"):
        if k.startswith("TXT_ActvVoyageIsland_"):
            loc[k] = i

added, already, missing_src = 0, 0, []
for i in range(1, 25):
    for kind in ("IslandName", "IslandStory"):
        src = "TXT_ActvVoyageIsland_%s_%d" % (kind, 100 + i)
        dst = "TXT_ActvVoyageIsland_%s_%d" % (kind, 500 + i)
        if dst in loc:
            already += 1
            continue
        if src not in loc:
            missing_src.append(src)
            continue
        li = loc[src]
        f = lines[li].split("\t")
        keys = f[0].split("|")
        assert dst not in keys
        keys.append(dst)
        f[0] = "|".join(keys)
        lines[li] = "\t".join(f)
        loc[dst] = li
        added += 1
assert not missing_src, "组1 源 key 缺失：%s" % missing_src[:5]
write(p, lines)
report.append("i18n : 组5 岛屿 key 追加 %d 个（已存在 %d）—— 挂进组1 同中文的多键行，未新建行" % (added, already))

print("== 周年庆 批次2（大富翁结构修正）完成 ==")
for x in report:
    print("  +", x)
print("""
⚠️ 留给后续批次（等拍板）：
  - C6 三期共享 IslandGroup=5 + OtherReward=101（101 还是马戏那组）→ 三周奖励一模一样
  - C4 巡游集市（1202 代币目前只进不出）
  - C5 ActvGroupSchedule 绑定行
  - C8 W4 海盗期整套（AO 102809 建时**必须**把 ItemRecycle 加回去，否则全节日不回收）
  - C10 Item 180085（赛米拉卡无道具，发不出去）
  - 组6（尼罗）岛屿 i18n 同样 0/48 —— 不是本案引入的，归尼罗那条线
""")
