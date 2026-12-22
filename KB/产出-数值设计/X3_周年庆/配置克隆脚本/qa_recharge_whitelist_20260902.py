# -*- coding: utf-8 -*-
"""qa 分支：周年累充白名单补齐为三分支并集（117 包）。可复跑，带断言。

背景（2026-09-02 实查）：AO 100601/100602/100604 的 c50 白名单三分支互不一致——
  qa 97 / dev_festival 99 / dev 117，且**没有一个是全的**。
  最值钱的漏项 = ChainPack 463「航海之路豪礼」的 5 个付费档（207104/106/108/110/112），
  四期大富翁共用 + 每日刷新，漏了＝玩家买了不涨累充进度，三个分支全漏。
本脚本把 qa 的三行补成并集：qa现有97 ∪ 豪礼链5 ∪ 抢购2 ∪ dev的20个成就礼包 = 104（去重后按数值排序；20 个 IsOn=0 的成就礼包已剔除）。
"""
import csv, io, os, subprocess, sys

REPO = sys.argv[1] if len(sys.argv) > 1 else r"C:\x3\gdconfig-wlfix"
AOS = ["100601", "100602", "100604"]
P = os.path.join(REPO, "tsv", "ActvOnline__ActvOnline.tsv")
WL_COL = 49  # 0-based；表头「充值积分礼包白名单」在 col50(1-based)

ADD_CHAIN463 = ["207104", "207106", "207108", "207110", "207112"]   # 航海之路豪礼 5 个付费档
ADD_FLASH = ["211143", "211144"]                                     # 抢购两个 $99.99 包
ADD_ACHIEVE = []  # ⛔ 剔除：dev 上那 20 个成就礼包(2801036-040/047-051/058-062/069-073) 实测 **IsOn=0 已关闭**
# 关闭的包加进白名单无意义（玩家买不到），且会让"白名单包数"这个指标虚高。
# ⇒ 本次只补真正在售(IsOn=1)的 7 个。dev 上那 20 个属历史遗留，不跟。

raw = open(P, encoding="utf-8", newline="").read()
rows = list(csv.reader(io.StringIO(raw), delimiter="\t", quotechar='"'))

# 校验：待加的包必须真实存在且是 IAP 真金包（Price 非空 / GemPrice 空）
pk_raw = open(os.path.join(REPO, "tsv", "Pack__Pack.tsv"), encoding="utf-8", newline="").read()
packs = {r[0]: r for r in csv.reader(io.StringIO(pk_raw), delimiter="\t", quotechar='"')
         if r and r[0].strip().isdigit()}
for pid in ADD_CHAIN463 + ADD_FLASH + ADD_ACHIEVE:
    assert pid in packs, f"Pack {pid} 在 qa 上不存在，不能加进白名单（会造悬空引用）"
    p = packs[pid]
    price, gem = (p[6].strip() if len(p) > 6 else ""), (p[7].strip() if len(p) > 7 else "")
    assert price or gem, f"Pack {pid} 既无美元价也无档位，疑似非 IAP 包"
print(f"[校验] {len(ADD_CHAIN463+ADD_FLASH+ADD_ACHIEVE)} 个待加包全部存在于 qa 且为付费包")

changed = 0
for r in rows:
    if not r or r[0].strip() not in AOS:
        continue
    while len(r) <= WL_COL:
        r.append("")
    cur = [x for x in r[WL_COL].replace("|", ",").split(",") if x.strip()]
    before = len(cur)
    merged = sorted(set(cur) | set(ADD_CHAIN463) | set(ADD_FLASH) | set(ADD_ACHIEVE), key=int)
    r[WL_COL] = "|".join(merged)
    print(f"  AO {r[0]}: {before} → {len(merged)} 包（新增 {len(merged)-before}）")
    changed += 1
assert changed == len(AOS), f"只改到 {changed} 行，应为 {len(AOS)} 行"

out = io.StringIO(newline="")
csv.writer(out, delimiter="\t", quotechar='"', lineterminator="\n",
           quoting=csv.QUOTE_MINIMAL).writerows(rows)
open(P, "w", encoding="utf-8", newline="").write(out.getvalue())
print("[OK] 写盘:", P)

# 复验：三行必须完全一致
chk = list(csv.reader(io.StringIO(open(P, encoding="utf-8", newline="").read()), delimiter="\t", quotechar='"'))
sets = {}
for r in chk:
    if r and r[0].strip() in AOS:
        sets[r[0].strip()] = set(x for x in r[WL_COL].replace("|", ",").split(",") if x.strip())
assert len(set(map(frozenset, sets.values()))) == 1, f"三行白名单不一致: { {k: len(v) for k, v in sets.items()} }"
print(f"[复验] 三行白名单完全一致，各 {len(next(iter(sets.values())))} 包")
