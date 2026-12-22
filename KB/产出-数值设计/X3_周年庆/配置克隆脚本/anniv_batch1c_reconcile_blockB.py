# -*- coding: utf-8 -*-
"""周年庆 块A 批次1c：与块B 对齐跨块 ID（v2·新基线 74da3fa8）

块B（另一会话，worktree C:\\x3\\gdconfig-anniv-blockB）实占的跨块件：
  Item 1226-1229（周年庆典券/纪念勋章/寻宝券/邀请函）+ ActvGroup **148**「周年狂欢」（主 hub）
块A 沿用，不另建。本脚本把这两处**逐字对齐成块B 版本**，让两条分支的同 ID 行内容一致
（id 级 3-way merge 才不会冲突）。

★ v2 相对 v1 的两处修正（都是当天踩出来的）：
  1. 主 hub 从 146 改 **148** —— 新基线上 146 = 尼罗航行，块B 原定的 146 作废。
  2. **`Item.ObtainID` 列必须清空**，不能跟着逐字搬。
     v1 把块B 的 `ObtainID=100535` 一起搬来 → 而 `ItemObtain 100535` 只存在于块B 的 worktree
     → 本地导表直接 `Exception: ItemObtain配置错误 100535, itemIDs: {1226}`。
     这是**跨 worktree 的悬空外键**：列值格式合法、静态 xref 扫不出、git 也不报，
     只有 ExportTable 的业务级双向对账能抓。
     ⇒ 归属规则（双向确认）：该列**归块B 独占，块A 永久留空**，合并时这四行以块B 版本为准；
       块A 要加获取途径 → 告诉块B 去加，让 Item 行和 ItemObtain 行同批次闭环。
     ⇒ 通用判据：跨 worktree 复制行前先问「这列的值指向的行，在我这个分支上存在吗」。
       同类列还有 Content / Reward / PackList / ChainPackID / TriggerParameter / PoolRewards。
"""
import io, os, sys

sys.stdout.reconfigure(encoding="utf-8")
MINE = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
BLOCKB = os.environ.get("ANNIV_BLOCKB", r"C:\x3\gdconfig-anniv-blockB")

OBTAIN_COL = 10          # Item.ObtainID（0 基）
BLOCKB_HUB = "148"       # 块B 主 hub「周年狂欢」


def read(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


def write(p, lines):
    with io.open(p, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))


def row_of(lines, rid):
    for i, ln in enumerate(lines):
        if ln.startswith(rid + "\t"):
            return i, ln
    return -1, None


report = []

# ---------- 1. Item 1226-1229 逐字对齐块B（ObtainID 列清空） ----------
mp = os.path.join(MINE, "tsv", "Item__Item.tsv")
bp = os.path.join(BLOCKB, "tsv", "Item__Item.tsv")
mine, blockb = read(mp), read(bp)
for rid in ("1226", "1227", "1228", "1229"):
    mi, mrow = row_of(mine, rid)
    bi, brow = row_of(blockb, rid)
    assert bi > 0, "块B 缺 Item " + rid
    assert mi > 0, "块A 缺 Item %s（本脚本只做对齐，新建在 batch1）" % rid
    f = brow.split("\t")
    dropped = f[OBTAIN_COL] if len(f) > OBTAIN_COL else ""
    if len(f) > OBTAIN_COL:
        f[OBTAIN_COL] = ""          # ★ 该列归块B 独占，块A 留空
    target = "\t".join(f)
    if mine[mi] == target:
        report.append("Item %s 已一致" % rid)
    else:
        mine[mi] = target
        report.append("Item %s ← 块B 版本%s" % (
            rid, "（已丢弃 ObtainID=%s，归块B 独占）" % dropped if dropped else ""))
write(mp, mine)

# ---------- 2. ActvGroup 148 逐字搬入（块A 的福箱 AO 挂它） ----------
mp = os.path.join(MINE, "tsv", "ActvOnline__ActvGroup.tsv")
bp = os.path.join(BLOCKB, "tsv", "ActvOnline__ActvGroup.tsv")
mine, blockb = read(mp), read(bp)
bi, brow = row_of(blockb, BLOCKB_HUB)
assert bi > 0, "块B 缺 ActvGroup " + BLOCKB_HUB
mi, mrow = row_of(mine, BLOCKB_HUB)
if mrow == brow:
    report.append("ActvGroup %s 已一致" % BLOCKB_HUB)
elif mi > 0:
    mine[mi] = brow
    report.append("ActvGroup %s ← 块B 版本（覆盖）" % BLOCKB_HUB)
else:
    i147, _ = row_of(mine, "147")
    assert i147 > 0, "ActvGroup 147 不存在，先跑 batch1"
    mine[i147 + 1:i147 + 1] = [brow]
    report.append("ActvGroup %s 已逐字搬入（块B 主 hub 周年狂欢，边框指 114 那套）" % BLOCKB_HUB)
write(mp, mine)

# ---------- 3. 复核福箱 AO 挂在块B 主 hub 上 ----------
mp = os.path.join(MINE, "tsv", "ActvOnline__ActvOnline.tsv")
mine = read(mp)
for rid in ("101031", "101032"):
    i, ln = row_of(mine, rid)
    assert i > 0, "缺 AO " + rid
    f = ln.split("\t")
    assert f[38] == BLOCKB_HUB, "AO %s GroupId=%s，应为 %s（batch1 里改）" % (rid, f[38], BLOCKB_HUB)
    report.append("AO %s GroupId=%s ✅" % (rid, BLOCKB_HUB))

print("== 块A 批次1c（v2）与块B 对齐完成 ==")
for x in report:
    print("  +", x)
print("""
归属规则备忘：
  - Item 1226-1229 的 ObtainID 列 = 块B 独占，块A 永久留空（现块B 用 100552/100553/100554）
  - ActvGroup 148 两边逐字一致；147「周年巡航」归块A
""")
