# -*- coding: utf-8 -*-
r"""周年庆 批次31：福箱通行证(102259) 至尊轨「无钻石档」各 +2 钥匙（用户 2026-08-27 指定）

用户原话：「福箱通行证里面的钥匙奖励，至尊档可以在没有钻石的档位里面 +2 个」

## 改前实况（先 dump 再动，照 §D19 的教训：别用"第 N 行"位置假设）
`BattlePassScoreReward` 组 165 的至尊轨 = Reward 组 63041-63060，**每组恰好 1 行钥匙**，结构与巡航BP 同源：
- **14 档只有钥匙**（Lv 1/2/3/5/6/8/9/11/12/14/15/17/18/20）＝ `周年庆典钥匙×5`
- 6 档钥匙+钻石（Lv 4/7/10/13/16/19）＝ `钥匙×5 + 钻石 1000/1500/2000/2500/3000/5000`
- 至尊轨合计：钥匙 **100** + 钻石 15000

## 本次改动
只改那 14 个无钻石档的钥匙数量 **5 → 7**（`Reward.MinNum` 列 c5 就地改）。
- 至尊钥匙 **100 → 128**（+28）；6 个带钻石的档、免费轨(7)、高级轨(35) 零改动。
- ⇒ 与 §D19 把巡航BP 至尊轨落到的 **128** 同一口径（那边是 170→128，这边 100→128）。

## 为什么就地改数量、不加行
这 20 个奖励组是本案新建、只被组 165 引用（独占），且每组只有 1 行钥匙
⇒ 改 c5 不动行 id / 不动 c14 DisplayOrder ⇒ 不触发「行 id 组内连续」约束（批次18/20 的教训）。
加一行会让界面从 1 格变 2 格（显示成 `钥匙×5` + `钥匙×2`），不是用户要的效果。
"""
import io, os, sys
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniv-boxbp-20260826")
T = lambda n: os.path.join(REPO, "tsv", n)

BPS_GROUP = "165"
KEY_ITEM = "1226"
DIAMOND = "1002"
ADD = 2
OLD, NEW = "5", "7"


def read(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


def write(p, lines):
    tmp = p + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    os.replace(tmp, p)


# ① 找出至尊轨的 20 个 Reward 组
bpr = read(T("ActvBattlePassScore__BattlePassScoreReward.tsv"))
supreme = {}          # level -> reward group
for ln in bpr:
    f = ln.split("\t")
    if len(f) > 6 and f[1] == BPS_GROUP:
        supreme[int(f[2])] = f[6]
assert len(supreme) == 20, "组 %s 级数异常 %d" % (BPS_GROUP, len(supreme))

# ② 分组读 Reward，判「有没有钻石」
p = T("Reward__Reward.tsv")
lines = read(p)
idx = defaultdict(list)               # reward组 -> [行号]
for i, ln in enumerate(lines):
    f = ln.split("\t")
    if len(f) > 5:
        idx[f[1]].append(i)

changed, skipped = [], []
for lv in sorted(supreme):
    grp = supreme[lv]
    rows = idx.get(grp)
    assert rows, "至尊轨奖励组缺失 " + grp
    items = [lines[i].split("\t") for i in rows]
    if any(x[3] == DIAMOND for x in items):
        skipped.append(lv)
        continue
    keyrows = [i for i in rows if lines[i].split("\t")[3] == KEY_ITEM]
    assert len(keyrows) == 1, "Lv%d 组%s 钥匙行数 %d≠1（结构变了，先 dump 再改）" % (lv, grp, len(keyrows))
    i = keyrows[0]
    f = lines[i].split("\t")
    assert f[5] == OLD, "Lv%d 组%s 钥匙数是 %r，不是预期的 %s（可能已改过）" % (lv, grp, f[5], OLD)
    f[5] = NEW
    lines[i] = "\t".join(f)
    changed.append(lv)

assert len(changed) == 14, "无钻石档数 %d≠14（结构变了）" % len(changed)
write(p, lines)

print("== 批次31 完成 ==")
print("  无钻石档 %d 个 钥匙 %s→%s : Lv %s" % (len(changed), OLD, NEW, ",".join(map(str, changed))))
print("  跳过(带钻石) %d 个 : Lv %s" % (len(skipped), ",".join(map(str, skipped))))
print("  至尊轨钥匙合计 %d → %d" % (20 * 5, len(changed) * int(NEW) + len(skipped) * int(OLD)))
print("\n下一步：ExportTable.py exit0 → commit/push → 喂 3080（x3_protogen_feed_check.py --feed）→ ReloadGameServer")
