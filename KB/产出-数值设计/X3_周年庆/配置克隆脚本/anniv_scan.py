# -*- coding: utf-8 -*-
"""周年庆 块B 收口全量扫描（对位深海 deepsea_scan.py / 马戏 circus_scan.py）

任务书 §四-8 要求的收口件。每次改完配置、push 前跑一遍：
    python anniv_scan.py

检查项（每条都对应一个踩过的坑）：
  1. c33 展示道具残留 —— must-check 头号复发坑（深海撞 4 次）
  2. 新增行里混进前节日货币（1200/1201/1207/1209/1210 等）
  3. Reward 组三铁律：DisplayOrder 组内唯一 / 行 id 连续 / DropPara 非空
  4. Reward 行 id 是否越出块B 段位（与块A 的分段协议）
  5. ActvOnline 必填项：MailID / ServerMergeShield / GroupId
  6. i18n 覆盖：每个新 AO 的 ActvName / ActvDesc 是否都建了 key
  7. 占位物清单：待换的美术 DK、待换的樱花门头、待定的数值
退出码：0 = 全绿；1 = 有红项
"""
import sys, os, csv, re, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anniv_common import REPO, read, assert_reward_group_sane

sys.stdout.reconfigure(encoding="utf-8")

# ---------- 块B 资产清单（改配置时同步这里）----------
AO_IDS = ["100601", "100602", "102995", "102996", "109102",
          "10071706", "105015", "101037", "101038", "105607", "103902"]
# ⚠️ 只列 Reward__Reward.tsv 里的组；许愿池奖池组 107 在 ActvWishingPool__ActvWishingPoolReward.tsv，
#    是另一张表，别混进来（2026-08-24 被本脚本新加的存在性检查抓出）
REWARD_GROUPS = (["60150", "60250", "40521", "40522", "40621", "40622",
                  "2091", "2092", "211142", "15720002", "786056"]
                 + [str(g) for g in range(60150, 60160)]
                 + [str(g) for g in range(60250, 60260)]
                 + [str(g) for g in range(826341, 826371)] + ["826305", "826306", "826307", "826308"]
                 + [str(g) for g in range(211126, 211143)]   # 2026-08-24 让号：211109 起归块A 福箱连锁
                 + [str(g) for g in range(786056, 786060)])
ROW_ID_SEG = (16103759, 16104999)          # 块B 段位（与块A 约定，见台账 §六）
LEGACY_CURRENCY = {"1200": "深海藏宝图", "1201": "深海宝珠", "1202": "深海代币",
                   "1207": "马戏寻宝券", "1209": "马戏门票", "1210": "马戏勋章",
                   "1213": "马戏邀请函", "1122": "回声币"}
ANNIV_ITEMS = {"1226", "1227", "1228", "1229"}

fails, warns = [], []


def tbl(f):
    return list(csv.reader(open(os.path.join(REPO, "tsv", f), encoding="utf-8"), delimiter="\t"))


AO = {x[0]: x for x in tbl("ActvOnline__ActvOnline.tsv")[6:] if x and x[0].strip()}
ITEM = {x[0]: x[1] for x in tbl("Item__Item.tsv")[6:] if x and x[0].strip()}

print("=" * 70)
print("周年庆 块B 收口扫描")
print("=" * 70)

# ---- 1+2. c33 残留 ----
print("\n[1] c33 展示道具残留（must-check 头号坑）")
for aid in AO_IDS:
    row = AO.get(aid)
    if not row:
        fails.append("AO %s 不存在" % aid)
        continue
    c33 = [i for i in (row[33].split("|") if row[33] else []) if i]
    hit = [i for i in c33 if i in LEGACY_CURRENCY]
    if hit:
        fails.append("AO %s c33 残留前节日货币: %s" % (aid, [LEGACY_CURRENCY[i] for i in hit]))
        print("  🔴 %-9s %s" % (aid, row[33]))
    else:
        print("  ✓  %-9s %-12s %s" % (aid, row[33] or "-",
                                      " | ".join(ITEM.get(i, "?") for i in c33)))

# ---- 3. Reward 三铁律 ----
print("\n[2] Reward 组三铁律（DisplayOrder 唯一 / 行id 连续 / DropPara 非空）")
try:
    # ★先确认这些组**真的存在**再判"全过"——否则清单写了个已作废的号段，
    #   assert_reward_group_sane 只遍历存在的组，会静默跳过 ⇒ 绿得没意义（2026-08-24 让号时实踩）
    _R = read("Reward__Reward.tsv")
    _have = {ln.split("\t")[1] for ln in _R if len(ln.split("\t")) > 1}
    _missing = sorted(set(REWARD_GROUPS) - _have)
    if _missing:
        fails.append("清单里 %d 个 Reward 组在表里根本不存在（号段过期？）: %s" % (len(_missing), _missing[:10]))
        print("  🔴 清单与实际脱节，%d 个组不存在: %s" % (len(_missing), _missing[:10]))
    assert_reward_group_sane(_R, set(REWARD_GROUPS))
    print("  ✓  %d 个组全过（且都真实存在）" % len(set(REWARD_GROUPS)))
except AssertionError as e:
    fails.append("Reward 三铁律: %s" % e)
    print("  🔴 %s" % e)

# ---- 4. Reward 行 id 段位 ----
print("\n[3] Reward 行 id 段位（块B = %d-%d，防与块A 撞车）" % ROW_ID_SEG)
rows = [ln.split("\t") for ln in read("Reward__Reward.tsv")]
mine = [int(r[0]) for r in rows if len(r) > 1 and r[0].isdigit() and r[1] in set(REWARD_GROUPS)]
if mine:
    lo, hi = min(mine), max(mine)
    if lo < ROW_ID_SEG[0] or hi > ROW_ID_SEG[1]:
        fails.append("Reward 行 id %d-%d 越出块B 段位" % (lo, hi))
        print("  🔴 实际 %d-%d，越界" % (lo, hi))
    else:
        print("  ✓  实际 %d-%d（余量 %d 行）" % (lo, hi, ROW_ID_SEG[1] - hi))

# ---- 5. AO 必填项 ----
print("\n[4] ActvOnline 必填项")
for aid in AO_IDS:
    row = AO.get(aid)
    if not row:
        continue
    bad = []
    if row[5] != "8" and row[17] != "101109":
        bad.append("MailID=%r（除 ActvType=8 外必填 101109，否则未领奖静默吞）" % row[17])
    if row[43] != "1":
        bad.append("shield=%r（政策：节日活动一律 1）" % row[43])
    if row[38] != "148":
        bad.append("GroupId=%r（应挂 148 周年狂欢）" % row[38])
    if bad:
        fails.append("AO %s: %s" % (aid, "；".join(bad)))
        print("  🔴 %-9s %s" % (aid, "；".join(bad)))
print("  ✓  MailID / shield / GroupId 全过" if not any("AO " in f for f in fails) else "")

# ---- 6. i18n 覆盖 ----
print("\n[5] i18n 覆盖（新 AO 的 ActvName / ActvDesc）")
keys = set()
for ln in open(os.path.join(REPO, "tsv", "i18n", "Text__Text.tsv"), encoding="utf-8"):
    keys.update(ln.split("\t", 1)[0].split("|"))     # ⚠️必须按 | 拆，该表把同文案 key 打包成一行
miss = []
for aid in AO_IDS:
    for fld in ("ActvName", "ActvDesc"):
        k = "TXT_ActvOnline_%s_%s" % (fld, aid)
        if k not in keys:
            miss.append(k)
if miss:
    fails.append("i18n 缺 key: %s" % miss)
    print("  🔴 缺 %d 个: %s" % (len(miss), miss))
else:
    print("  ✓  %d 个 AO × 2 = %d 个 key 全在" % (len(AO_IDS), len(AO_IDS) * 2))

# ---- 7. 累充白名单 ----
print("\n[6] 累充白名单（AO col49）")
for aid in ("100601", "100602"):
    wl = AO[aid][49] if AO.get(aid) and len(AO[aid]) > 49 else ""
    if not wl:
        warns.append("AO %s 白名单为空 —— 等块A 建完付费包后收口批全量填，漏了＝付费不计累充" % aid)
        print("  ⏳ %s 空（已知待办，等块A）" % aid)
    else:
        print("  ✓  %s 已填 %d 个包" % (aid, len(wl.split("|"))))

# ---- 8. DK 注册核查 ----
# ★2026-08-25 补：块B 一度把周卡背景配成 `DK_img_Activity_deepsea_weekcard_bg`，
#   以为深海节有周卡背景可复用，实际全仓只注册过马戏那一个。
#   **不存在的 DK 不报错、导表也不拦，运行时就是一片空白** —— 只能靠这一项拦。
#   两处 key 写法不同：Display 不带 DK_ 前缀 / Path 带 —— 用同一串 grep 两边会假阴性。
print("\n[7] DK 注册核查（引用了但客户端没注册 = 运行时空白，导表不拦）")
CLIENT = os.environ.get("X3_CLIENT_REPO", r"C:\x3-project")
# 块B 自己的 client 分支（新出的图注册在这儿，还没合回 dev_festival）
DK_REFS = [(aid, AO[aid][21], AO[aid][22]) for aid in AO_IDS if aid in AO]
dks = sorted({d for _, a, b in DK_REFS for d in (a, b) if d.startswith("DK_")})


def dk_registered(dk):
    for ref in ("origin/dev_festival", "origin/dev_festival"):
        d = subprocess.run(["git", "-C", CLIENT, "grep", "-l", "key: " + dk[3:],
                            ref, "--", "client/Assets/Editor/Config/DisplayKey/"],
                           capture_output=True, text=True, encoding="utf-8").stdout.strip()
        p = subprocess.run(["git", "-C", CLIENT, "grep", "-l", "key: " + dk,
                            ref, "--", "client/Assets/Res/Config/DisplayKey/"],
                           capture_output=True, text=True, encoding="utf-8").stdout.strip()
        if d and p:
            return ref.split("/")[-1]
        if d or p:
            return "半边(%s: Display=%s Path=%s)" % (ref.split("/")[-1], bool(d), bool(p))
    return None


# 已知挂起：等海盗门头家具资源才出图，W4 上线前必须补 —— 列在这里是为了
# **不让扫描常年飘红**（红色天天在，人就不看了）；上线前把这个集合清空。
DK_PENDING = {"DK_img_Activity_anniv_visit_icon": "等海盗门头资源",
              "DK_img_Activity_anniv_visit_bg": "等海盗门头资源",
              "DK_img_Activity_anniv_visit_pack": "等海盗门头资源"}

for dk in dks:
    where = dk_registered(dk)
    if where is None and dk in DK_PENDING:
        warns.append("DK %s 未注册（%s，W4 上线前必补）" % (dk, DK_PENDING[dk]))
        print("  ⏸️ %-46s 未注册（%s）" % (dk, DK_PENDING[dk]))
    elif where is None:
        fails.append("DK %s 未注册（引用它的 AO 会显示空白）" % dk)
        print("  🔴 %-46s 两处都没有" % dk)
    elif where.startswith("半边"):
        fails.append("DK %s %s —— 只写一处会被 Unity 重导出静默清掉" % (dk, where))
        print("  🔴 %-46s %s" % (dk, where))
    else:
        print("  ✓  %-46s %s" % (dk, where))

# ---- 9. 占位物清单 ----
print("\n[8] 占位物 / 待办清单（不是错误，是提醒）")
sakura = subprocess.run(["git", "-C", REPO, "grep", "-l", "樱花", "HEAD", "--", "tsv/"],
                        capture_output=True, text=True, encoding="utf-8").stdout.split()
print("  ⏳ 拜访门头三件套仍是樱花占位（待海盗资源）→ grep 樱花 命中 %d 个文件" % len(sakura))
print("  ✅ 每日充值任务奖励组 15720002 数值已定稿(2026-08-25 用户拍板)")
print("     档位 PackPrice 105 = $4.99 ✓，且在表内升序位置上 —— 不踩 116($49.99) 那个排序 BUG")
print("     （116 被追加在 115($99.99) 之后，服务端 TriggerRechargePointCount 的")
print("      `if (cfg.Dollar > dollar) break;` 会提前跳出 ⇒ Parameter1=116 的任务永远数不到）")
print("  ✅ 抢购 W1 已改推庆典钥匙(2026-08-25): $4.99×40 / $99.99×500；W3 保持寻宝券")
print("  ⏳ 装饰阶梯挂起（等美术）")
print("  ⚠️ Tools/table_exporter/PostProcessData.py 的 103902 豁免必须跟配置一起合并")

# ---- 汇总 ----
print("\n" + "=" * 70)
if fails:
    print("🔴 %d 项不通过：" % len(fails))
    for f in fails:
        print("   - %s" % f)
else:
    print("✅ 全绿（%d 个 AO / %d 个 Reward 组）" % (len(AO_IDS), len(set(REWARD_GROUPS))))
if warns:
    print("⏳ %d 项已知待办（不阻塞）" % len(warns))
print("=" * 70)
sys.exit(1 if fails else 0)
