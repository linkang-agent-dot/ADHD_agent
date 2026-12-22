# -*- coding: utf-8 -*-
"""周年庆 块A 收口扫描（照块B `anniv_scan.py` 的模式做，改开头三个常量即可复用到下个节日）

跑法： python anniv_scan_blockA.py [--repo C:\\x3\\gdconfig-anniversary-20260824]

八项检查（每项都对应一条踩过的坑）：
 1. c33/c44 展示道具/回收    —— must-check 头号坑「源节日残留」
 2. 源节日残留裸扫            —— grep 马戏/circus 关键词是否漏在周年行里
 3. Reward 三铁律             —— 同组行 id 连续 / DropPara=10000 / DisplayOrder 组内唯一
 4. 行 id 段位守约            —— 块A 只许用 16102000-16103999，越界=撞块B
 5. AO 必填项                 —— MailID / GroupId / TC 合法性（含 ActvType 豁免判定）
 6. FK 完整性                 —— Pack.content→Reward 组 / ActvCrafting→Item / 集市→Item / 大富翁→组
 7. i18n 覆盖                 —— 新 AO 的 ActvName/ActvDesc（**按 `|` 拆多键行**，否则假缺）
 8. 占位物清单                —— 把所有【待换】/占位 ID 打出来，交付前必须清零或知情
"""
import argparse, io, os, re, sys
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")

# ============ 改这三块就能复用 ============
# 块A 全部新增 AO → (期望 c33, 期望 GroupId, 期望回收 c44 或 None=必须空)
AO_SPEC = {
    "101031": ("1226", "148", None),                 # 福箱池1
    "101032": ("1226", "148", "1226,2022"),          # 福箱池2（末期回收）
    "101346": ("1226|1227", "148", None),            # 珍宝集市期1
    "101347": ("1226|1227", "148", "1227,2022"),     # 珍宝集市期2（末期回收）
    "101348": ("1057|1202", "147", None),            # 巡游集市 W1
    "101349": ("1057|1202", "147", None),
    "101350": ("1057|1202", "147", None),
    "101351": ("1057|1202", "147", None),
    "101833": ("1057|1202", "147", None),            # 拼图1
    "101834": ("1057|1202", "147", None),
    "102257": ("1057|1202", "147", None),            # 巡游BP1
    "102258": ("1057|1202", "147", None),
    "102805": ("1057|1202", "147", None),            # 大富翁 W2
    "102806": ("1057|1202", "147", None),            # W1
    "102807": ("1057|1202", "147", None),            # W3
    "102809": ("1057|1202", "147", "1057,4200100|1058,4200101"),   # W4 末期回收
    "103103": ("1228|1208", "148", "1228,4200110|1208,4200111"),   # 外圈内圈 W4
    "103104": ("", "148", None),                     # 门票阶梯（无顶部资源）
    # batch12 新增
    "101033": ("1211|1212", "148", None),            # 扭蛋机 W2
    "101035": ("1211|1212", "148", "1211,2100|1212,2100"),  # 扭蛋机 W4（末期回收）
    "101034": ("1211|1212", "", None),               # 庆功宴 W2（不挂 hub·不出 UI）
    "101036": ("1211|1212", "", None),               # 庆功宴 W4
    "101408": ("1226", "148", None),                 # 签到期1 凌霜
    "101409": ("1226", "148", None),                 # 签到期2 柳柳
}
ROWID_BAND = (16102000, 16103999)          # 块A 的 Reward 行 id 段
LEGACY_WORDS = ("马戏", "circus", "深海", "deepsea", "夏日", "尼罗", "nile", "世界杯")
PLACEHOLDERS = {                            # 已知占位，交付前要么换掉要么知情
    "81111": "外圈内圈内圈大奖 = 周年庆典（永久）占位，应为新周年海妖主城皮",
    "180087": "福箱池2 奖池大奖占位（柳柳二周年皮未建）",
}
# =========================================

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=r"C:\x3\gdconfig-anniversary-20260824")
args = ap.parse_args()
BASE = os.path.join(os.path.abspath(args.repo), "tsv")

issues, notes = [], []


def rd(p):
    return io.open(os.path.join(BASE, p), encoding="utf-8", newline="").read().split("\n")


def rows(p, minlen=1):
    out = []
    for ln in rd(p):
        f = ln.split("\t")
        if len(f) >= minlen and f[0].strip().isdigit():
            out.append(f)
    return out


# ---------- 1. c33 / c44 / GroupId ----------
ao = {r[0]: r for r in rows("ActvOnline__ActvOnline.tsv", 45)}
for aid, (c33, grp, rec) in AO_SPEC.items():
    if aid not in ao:
        issues.append("[1] AO 缺失: %s" % aid)
        continue
    r = ao[aid]
    if r[33] != c33:
        issues.append("[1] AO %s c33=%r 预期 %r" % (aid, r[33], c33))
    if r[38] != grp:
        issues.append("[1] AO %s GroupId=%r 预期 %r" % (aid, r[38], grp))
    got = r[44] if len(r) > 44 else ""
    want = rec or ""
    if got != want:
        issues.append("[1] AO %s 回收c44=%r 预期 %r" % (aid, got, want))

# ---------- 2. 源节日残留裸扫（只扫块A 新增行） ----------
NEW_AO = set(AO_SPEC)
for aid in NEW_AO:
    if aid not in ao:
        continue
    joined = "\t".join(ao[aid])
    for w in LEGACY_WORDS:
        if w in joined:
            issues.append("[2] AO %s 行里含源节日词 %r" % (aid, w))

# ---------- 3. Reward 三铁律（只查块A 段内的行） ----------
rw = rows("Reward__Reward.tsv", 9)
mine = [r for r in rw if ROWID_BAND[0] <= int(r[0]) <= ROWID_BAND[1]]
bygroup = defaultdict(list)
for r in mine:
    bygroup[r[1]].append(r)
for g, rs in bygroup.items():
    ids = sorted(int(x[0]) for x in rs)
    if ids != list(range(ids[0], ids[0] + len(ids))):
        issues.append("[3] Reward 组 %s 行 id 不连续: %s" % (g, ids))
    seen = {}
    for x in rs:
        if x[8] != "10000":
            issues.append("[3] Reward 行 %s DropPara=%r 应为 10000" % (x[0], x[8]))
        do = x[14] if len(x) > 14 else ""
        if do in seen:
            issues.append("[3] Reward 组 %s DisplayOrder 重复 %r (%s 与 %s)" % (g, do, seen[do], x[0]))
        seen[do] = x[0]
notes.append("[3] 块A 段内 Reward 行 %d 条 / %d 组" % (len(mine), len(bygroup)))

# ---------- 4. 行 id 段位守约 ----------
allrows = [int(r[0]) for r in rw]
band_b = [v for v in allrows if 16101002 <= v <= 16101999]
mine_out = [r[0] for r in rw if r[1] in bygroup and not (ROWID_BAND[0] <= int(r[0]) <= ROWID_BAND[1])]
if mine_out:
    issues.append("[4] 块A 的组里有行 id 越出 %d-%d: %s" % (ROWID_BAND + (mine_out[:5],)))
notes.append("[4] 块B 段(16101002-16101999)占 %d 行，块A 段占 %d 行，无交叠" % (len(band_b), len(mine)))

# ---------- 5. AO 必填项（TC 豁免表直接从 PostProcessData.py 解析，不手抄） ----------
def load_tc_exempt_types():
    """从导表脚本解析 SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE 的真实取值集合。
    手抄一份会过期：我抄的那版漏了 MULTI_STAGE_RANK=7 / RESIGN=14，
    对庆功宴和签到报了 6 条假阳性（导表 exit 0 才是权威）。"""
    src = os.path.join(os.path.abspath(args.repo), "Tools", "table_exporter", "PostProcessData.py")
    if not os.path.isfile(src):
        return None
    txt = io.open(src, encoding="utf-8", errors="replace").read()
    name2val = {m.group(1): int(m.group(2))
                for m in re.finditer(r"(ACTV_TYPE_\w+)\s*=\s*(\d+)", txt)}
    m = re.search(r"SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE\s*=\s*set\(\{([^}]*)\}\)", txt, re.S)
    if not m:
        return None
    return {name2val[n] for n in re.findall(r"ACTV_TYPE_\w+", m.group(1)) if n in name2val}

SKIP_TC_TYPES = load_tc_exempt_types()
if SKIP_TC_TYPES is None:
    notes.append("[5] ⚠️ 解析不到 PostProcessData.py 的 TC 豁免表，本项跳过（别当成通过）")
else:
    notes.append("[5] TC 豁免类型 %d 个（从 PostProcessData.py 实读）" % len(SKIP_TC_TYPES))
# 「有 ActvGroupSchedule 绑定行」也是一条豁免路径
bound = {ln.split("	")[4] for ln in rd("ActvOnline__ActvGroupSchedule.tsv")
         if len(ln.split("	")) > 4 and ln.split("	")[0].strip().isdigit()}
for aid in NEW_AO:
    if aid not in ao:
        continue
    r = ao[aid]
    at = int(r[5]) if r[5].strip().isdigit() else -1
    if at != 8 and not r[17].strip():
        issues.append("[5] AO %s MailID 空（除 ActvType=8 外必填 101109）" % aid)
    tc = r[7].strip()
    if SKIP_TC_TYPES is not None and tc in ("", "0"):
        if at not in SKIP_TC_TYPES and aid not in bound:
            issues.append("[5] AO %s TC=%r：ActvType=%d 不在豁免表、也没有绑定行 → 需真 TC" % (aid, tc, at))

# ---------- 6. FK 完整性 ----------
rwgroups = {r[1] for r in rw}
items = {r[0] for r in rows("Item__Item.tsv")}
packs = {r[0]: r for r in rows("Pack__Pack.tsv", 14)}
for pid in ("130057", "130058", "130059", "130060", "81323", "81324", "81325"):
    if pid not in packs:
        issues.append("[6] Pack 缺失 %s" % pid)
        continue
    c = packs[pid][13]
    if c and c not in rwgroups:
        issues.append("[6] Pack %s content=%s 无对应 Reward 组" % (pid, c))
craft = {r[0]: r for r in rows("ActvCrafting__ActvCrafting.tsv", 7)}
for cid in ("1518", "1519"):
    if cid not in craft:
        issues.append("[6] ActvCrafting 缺失 %s" % cid)
        continue
    for col, what in ((1, "Consume"), (3, "Product")):
        if craft[cid][col] not in items:
            issues.append("[6] ActvCrafting %s %s=%s 不在 Item 表" % (cid, what, craft[cid][col]))
ex = rows("ActvExchange__ActvExchange.tsv", 8)
for r in ex:
    if r[1] in ("1346", "1347", "1348", "1349", "1350", "1351"):
        if r[3] not in items:
            issues.append("[6] 集市 %s SKU %s 的 ChangeItem=%s 不在 Item 表" % (r[1], r[0], r[3]))
        if r[6] not in items:
            issues.append("[6] 集市 %s SKU %s 的 NeedItem=%s 不在 Item 表" % (r[1], r[0], r[6]))
        if not r[9].strip() or r[9] == "0":
            issues.append("[6] 集市 %s SKU %s 的 Sort=%r（漏填会排到最末）" % (r[1], r[0], r[9]))

# ---------- 6b. 大富翁成就礼包链（块A 独有的坑：独立表 + 共用源节日礼包） ----------
# must-check 点名 AchievePack 是独立表、不在 ActvVoyage 主表里。
# 但比"漏搬"更阴的是"搬了却仍指向源节日的礼包"——礼包名进 dim.iap、礼包里装着源节日纪念卡。
ANNIV_ACHIEVE = {"107": "2805", "108": "2806", "109": "2807", "111": "2809"}
OTHER_FEST_ITEMS = {"180083": "马戏·幻紫魅影卡", "1209": "马戏门票", "1210": "马戏勋章",
                    "1207": "马戏寻宝券", "81152": "马戏岛屿皮", "82006": "马戏头衔",
                    "5300901": "马戏英雄皮"}
OTHER_FEST_WORDS = ("马戏", "深海", "夏日", "尼罗", "世界杯")
ach = {r[0]: r for r in rows("Pack__AchievePack.tsv", 12)}
voy_ids = {r[0] for r in rows("ActvVoyage__ActvVoyage.tsv")}
rwmap = defaultdict(list)
for r in rw:
    rwmap[r[1]].append(r)
for g, target in ANNIV_ACHIEVE.items():
    if g not in ach:
        issues.append("[6b] AchievePack 组 %s 缺失" % g)
        continue
    a = ach[g]
    if a[5] != target:
        issues.append("[6b] AchievePack %s Target=%r 预期 %r" % (g, a[5], target))
    if a[9] not in ao:
        issues.append("[6b] AchievePack %s TriggerParameter=%r 不是有效 AO cfgID（must-check：填活动cfgID）" % (g, a[9]))
    for pid in [x for x in a[4].split("|") if x.strip()]:
        if pid not in packs:
            issues.append("[6b] AchievePack %s 的档位礼包 %s 不在 Pack 表" % (g, pid))
            continue
        pr = packs[pid]
        nm = pr[35] if len(pr) > 35 else ""
        for w in OTHER_FEST_WORDS:
            if w in nm:
                issues.append("[6b] AchievePack %s 档位礼包 %s 的主数据名(c35)=%r 带源节日词 %r（进 dim.iap）"
                              % (g, pid, nm, w))
                break
        for rr2 in rwmap.get(pr[13], []):
            if rr2[3] in OTHER_FEST_ITEMS:
                issues.append("[6b] AchievePack %s 档位礼包 %s 的奖励里含 %s(%s)"
                              % (g, pid, rr2[3], OTHER_FEST_ITEMS[rr2[3]]))

# ---------- 7. i18n 覆盖（按 | 拆多键行！） ----------
keys = set()
for ln in rd("i18n/Text__Text.tsv"):
    f = ln.split("\t")
    if len(f) > 4:
        keys.update(f[0].split("|"))
for aid in NEW_AO:
    for kind in ("ActvName", "ActvDesc"):
        k = "TXT_ActvOnline_%s_%s" % (kind, aid)
        if k not in keys:
            issues.append("[7] i18n 缺 key: %s" % k)
for grp in ("147",):
    k = "TXT_ActvGroup_MainEntranceName_%s" % grp
    if k not in keys:
        issues.append("[7] i18n 缺 key: %s" % k)

# ---------- 8. 占位物清单 ----------
hits = defaultdict(list)
for fn in ("Reward__Reward.tsv", "ActvExchange__ActvExchange.tsv",
           "ActvPioneerCity__ActvPioneerCity.tsv", "ActvCrafting__ActvCraftingReward.tsv"):
    for ln in rd(fn):
        f = ln.split("\t")
        for pid, why in PLACEHOLDERS.items():
            if pid in f[:10]:
                hits[pid].append("%s:%s" % (fn.split("__")[1], f[0]))

# ---------- 输出 ----------
print("=" * 72)
print("周年庆 块A 收口扫描  repo=%s" % args.repo)
print("=" * 72)
for n in notes:
    print("  ·", n)
print()
if issues:
    print("🔴 %d 个问题：" % len(issues))
    for x in issues:
        print("  X", x)
else:
    print("✅ 八项检查全绿")
print()
print("占位物清单（交付前要么换掉、要么确认知情）：")
if hits:
    for pid, where in hits.items():
        print("  ⚠️ %s — %s" % (pid, PLACEHOLDERS[pid]))
        print("       出现在: %s%s" % (", ".join(where[:6]), " …" if len(where) > 6 else ""))
else:
    print("  （无）")
print()
print("⚠️ 脚本查不出的两类，必须人工：")
print("   ① 图片内容错但规格/路径正常（如 icon_card_image_84 画的还是马戏魔术师）→ 小图标平铺目视")
print("   ② 数值是否合理（本案全部沿用马戏基线，除 BP 满级分已过审）→ 出表给用户过")
sys.exit(1 if issues else 0)
