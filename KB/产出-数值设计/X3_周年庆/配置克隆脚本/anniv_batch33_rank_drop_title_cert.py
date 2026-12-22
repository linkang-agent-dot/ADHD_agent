# -*- coding: utf-8 -*-
r"""周年庆 块A 批次33：福箱池排行榜下架「头衔凭证」

## 用户 2026-08-27
「排行榜现在应该不用投那个凭证道具了，可以删一下」

## 删什么
`Rank__RankRewardSlotCfg` 挂的 12 个 Reward 组里的**头衔凭证**行：
- 福箱池1 全服积分排名（RankCfg 2010）→ 组 62211-62216，道具 `5304313` 鎏金纪年·头衔凭证
- 福箱池2 全服积分排名（RankCfg 2012）→ 组 62311-62316，道具 `5301413` 盛宴礼服·头衔凭证
共 **12 行**（6 名次档 × 2 池）。

## 不删什么（用户说的是"那个凭证道具"，单数）
- **高级皮肤 `5304311` / `5301411` 保留** —— 那是这两个榜的头奖，且同样只在这 12 组投。
- **头像框凭证 `5304312` / `5301412` 不在排行榜**，只在珍宝集市（批次32 已处理），本批不碰。
- 组里的常规头衔道具 `82012-82017` 保留（那是现役周年头衔，不是至尊件）。

## ⚠️ 删完的后果（已报用户，等其判断，本批不自行补渠道）
`5304313` / `5301413` 的投放点**只有这 12 组**（全仓 grep 除 Item 表外无他）。
删完 ⇒ **至尊头衔 `PlayerTitle 114/115` 零获取渠道**。
若头衔是"皮肤升至尊后自动带"，那就对了；若不是，得另开渠道。
本批只执行删除，不偷偷往别处补。

## 删中间行 → 必须补连号
Reward 铁律：**同组行 ID 必须连号**，否则导表拦。
12 组里 **10 组的凭证行在组中间**（62216 / 62316 是末行）。
删完留空洞 ⇒ 本批删完立刻调 `x3_reward_group_fix.py --fix` 整组挪号。
`c0` / `c14` 都是行 ID 自引用（工具已实测全仓无外部引用），
`c1` RewardID 才是外部引用键，绝不动。
"""
import io
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
TOOL = r"C:\ADHD_agent\KB\方法论\tools\x3_reward_group_fix.py"


def T(n):
    return os.path.join(REPO, "tsv", n)


def read(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


def write(p, lines):
    tmp = p + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    os.replace(tmp, p)


GID_COL, ITEM_COL, NAME_COL = 1, 3, 4
GROUPS_1 = ["62211", "62212", "62213", "62214", "62215", "62216"]
GROUPS_2 = ["62311", "62312", "62313", "62314", "62315", "62316"]
CERT = {"5304313": "鎏金纪年·头衔凭证", "5301413": "盛宴礼服·头衔凭证"}
# 各池只允许删各自那件，防止串池删错
ALLOW = {g: "5304313" for g in GROUPS_1}
ALLOW.update({g: "5301413" for g in GROUPS_2})
KEEP_SKIN = {"5304311", "5301411"}

p = T("Reward__Reward.tsv")
lines = read(p)

# ---------- 前置校验：每组必须恰好有 1 行该凭证 ----------
before = {}
for l in lines:
    f = l.split("\t")
    if len(f) > NAME_COL and f[GID_COL] in ALLOW:
        before.setdefault(f[GID_COL], []).append((f[0], f[ITEM_COL]))
for g, want in ALLOW.items():
    assert g in before, "缺组 " + g
    hit = [rid for rid, it in before[g] if it == want]
    assert len(hit) == 1, "组%s 的凭证 %s 有 %d 行（预期恰好 1）" % (g, want, len(hit))
    other = [it for _r, it in before[g] if it in CERT and it != want]
    assert not other, "组%s 里混进了另一池的凭证 %s" % (g, other)
    skin = [it for _r, it in before[g] if it in KEEP_SKIN]
    assert len(skin) == 1, "组%s 的高级皮肤行不是 1 行（结构和预期不符，停手）" % g

# ---------- 删 ----------
dropped = []
out = []
for l in lines:
    f = l.split("\t")
    if (len(f) > NAME_COL and f[GID_COL] in ALLOW
            and f[ITEM_COL] == ALLOW[f[GID_COL]]):
        dropped.append((f[GID_COL], f[0], f[ITEM_COL], f[NAME_COL]))
        continue
    out.append(l)
assert len(dropped) == 12, "删了 %d 行，预期 12" % len(dropped)
write(p, out)

print("== 批次33（排行榜下架头衔凭证）==")
print("  删 %d 行：" % len(dropped))
for g, rid, it, nm in dropped:
    print("     组%-7s 行%-10s 道具%-9s %s" % (g, rid, it, nm))

# ---------- 补连号 ----------
print()
print("  跑 x3_reward_group_fix.py --fix 补组内连号 …")
r = subprocess.run([sys.executable, TOOL, "--repo", REPO, "--fix"],
                   capture_output=True)
o = (r.stdout + r.stderr).decode("utf-8", "replace")
for ln in o.split("\n"):
    if ln.strip():
        print("     " + ln.rstrip())
assert r.returncode == 0, "挪号工具失败（returncode=%d）" % r.returncode

# ---------- 反查（读盘） ----------
after = {}
for l in read(p):
    f = l.split("\t")
    if len(f) > NAME_COL and f[GID_COL] in ALLOW:
        after.setdefault(f[GID_COL], []).append((f[0], f[ITEM_COL]))
print()
print("  反查(读盘)：")
bad = []
for g in GROUPS_1 + GROUPS_2:
    rows = after[g]
    ids = [int(r) for r, _i in rows]
    items = [i for _r, i in rows]
    contiguous = ids == list(range(min(ids), min(ids) + len(ids)))
    no_cert = not (set(items) & set(CERT))
    has_skin = len(set(items) & KEEP_SKIN) == 1
    if not (contiguous and no_cert and has_skin):
        bad.append(g)
    print("     组%-7s %2d 行  连号=%-3s 无凭证=%-3s 皮肤在=%-3s  %s-%s"
          % (g, len(rows), "✅" if contiguous else "🔴",
             "✅" if no_cert else "🔴", "✅" if has_skin else "🔴",
             min(ids), max(ids)))
assert not bad, "这些组反查不过：%s" % bad

# 全表行 ID 唯一性（挪号后必查）
allids = [l.split("\t")[0] for l in read(p) if l.split("\t")[0].isdigit()]
dup = [x for x, c in __import__("collections").Counter(allids).items() if c > 1]
assert not dup, "挪号后行 ID 撞车：%s" % dup[:10]
print("     全表行 ID 唯一 ✅（%d 行）" % len(allids))

print("""
⚠️ 删完的后果 —— 至尊头衔凭证 5304313 / 5301413 的投放点**只有这 12 组**，
   删完 PlayerTitle 114/115 **零获取渠道**。
   本批未自行往别处补（不偷偷改投放）。若头衔不是"皮肤升至尊自动带"，需另开渠道。
   保留：高级皮肤 5304311/5301411（榜头奖）、常规头衔 82012-82017、
         头像框凭证 5304312/5301412（在珍宝集市，不在排行榜）。""")
