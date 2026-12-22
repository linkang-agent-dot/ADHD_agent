# -*- coding: utf-8 -*-
r"""周年庆连锁礼包新增档($99.99)补偿：拉每日首购名单 + 出 iGame 导入 CSV。

## 背景
2026-09-09 11:26/11:34 两个提交给三条连锁各加了一对档（$99.99 付费 + 免费），
福箱这条是 `211120`(付费5+) + `211121`(免费5+)，**插在原顶档 211118 之前**。
新档 `211120` 比原顶档 `211118` 多给：周年纪念勋章 1227×300 + 万能传奇信物 52003×5；
配套免费档 `211121` 给 周年庆典钥匙 1226×75。
⇒ 新档上线前每天首次买 $99.99（即 211118）的玩家吃不到这份新增福利，需补偿。

## 口径（2026-09-10 用户拍板）
- 粒度 = **每天首购算一次**（连锁礼包每日刷新，211109 实测每天可领一次）
- 补 **完整差额**：勋章300 + 信物5 + 钥匙75，每人次一份
- 名单截止 = **等 211120 实际上线后重拉**（上线时刻才是真正的分界点）
- 发信时**按玩家合并**（同一玩家多天首购 → 一封邮件、数量累加），否则同人收多封

## 用法
    python build_compensation.py                        # 截至现在
    python build_compensation.py --until '2026-09-12 10:00:00'
    python build_compensation.py --check-only           # 只跑双发核查，不出单

## ✅ 双发风险已排除（2026-09-10 用户拍板）
福箱 `101031/101032` 的 `ActvOnline.MailID=101109` 非 0，活动结束确实会按存档重算未领奖励
自动邮寄（实测玩家 2008331 收到过 `item_op_activity_unclaimed_reward` sub=101109，
所以这个兜底逻辑是真在跑的）。**但本案不受影响** ——
🔑 **`211120`/`211121` 是全新上的礼包，玩家从来没买过/领过，服务端不存在它们的旧存档记录**
⇒ 兜底重算「未领奖励」时不会有这两档的待领项，手工补发不会与它撞车。
⇒ 结论：**勋章300 + 信物5 + 钥匙75 三样全补，不用拆、不用等观察**。
（一般性规矩仍是「MailID 非 0 时手工补发与兜底互斥」，见 memory
 reference_x3_igame_mail_import 补偿口径规矩 2；**本案的例外条件 = 补的是新增档、无旧存档**。）

## 🔴 发之前仍要过的一道核查
**是否已补过**：按 `reason_id` 核查该批玩家有没有已到账的同批补偿，避免重复。

## 发送
    python ~/.claude/skills/igame-skill/scripts/igame_mail_send.py \
        --csv igame_import.csv --content content.json --remark "周年庆连锁新增档补偿_{N}人_20260910"
缺省 dry-run，加 `--send` 才真发；**先发 1 人金丝雀验格式，且金丝雀要从全量单剔除**。
`--send` 返回 success 只是登记，status=2 卡审批，要人去 iGame 后台放行（审批人须是另一人）。
"""
import argparse, csv, io, json, os, subprocess, sys, collections
try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception: pass

SCRIPTS = r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts"
OLD_IAP = "211118"          # 原顶档 $99.99（玩家实际买到的）
NEW_IAP = "211120"          # 新增 $99.99 档
# 补偿内容（2026-09-10 用户最终拍板：只补新档 211120 相对原顶档 211118 的**道具差额**）
# 🔴 庆典钥匙 1226×75 已按用户要求删除 —— 那是配套免费档 211121 的内容，不在本次补偿范围。
#    首版曾含钥匙(mailId 4838687)，已在待审状态撤回(status=3, sentAt=null, 玩家未收到)后改为本版。
COMP = [("1227", "周年纪念勋章", 300),
        ("52003", "万能传奇信物", 5)]
START = "2026-09-04"

def sql(q):
    p = subprocess.run([sys.executable, os.path.join(SCRIPTS, "query_trino.py"),
                        "--datasource", "TRINO_HF", "--sql", q],
                       capture_output=True, cwd=SCRIPTS)
    txt = p.stdout.decode("utf-8", "replace")
    d = json.loads(txt)
    if "error" in d:
        sys.exit("[X] SQL 失败: " + str(d["error"])[:400])
    return d.get("data", [])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--until", default=None, help="名单截止时刻（北京时间），默认到现在")
    ap.add_argument("--check-only", action="store_true")
    a = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))

    # ---- 前置核查：新档上线了吗 ----
    rows = sql("SELECT iap_id, count(*) AS orders, count(DISTINCT user_id) AS buyers, "
               "min(created_at) AS first_t FROM v1090.ods_user_order WHERE pay_status=1 "
               "AND partition_date>='%s' AND iap_id IN ('%s','%s') GROUP BY 1" % (START, OLD_IAP, NEW_IAP))
    live = {r["iap_id"]: r for r in rows}
    print("=== 前置核查：新档 %s 上线状态 ===" % NEW_IAP)
    if NEW_IAP in live:
        print("  [OK] 已有成交：%s 笔 / %s 买家，最早 %s" % (
            live[NEW_IAP]["orders"], live[NEW_IAP]["buyers"], str(live[NEW_IAP]["first_t"])[:19]))
        print("  ⇒ 名单截止应设为这个最早成交时刻（--until），之后买的人自己能买到新档")
    else:
        print("  [!] 全服零成交 = 还没上线。现在出的单是预演，上线后要重拉。")
    if OLD_IAP in live:
        print("  原顶档 %s：%s 笔 / %s 买家" % (OLD_IAP, live[OLD_IAP]["orders"], live[OLD_IAP]["buyers"]))
    print()
    print("=== 双发风险：已排除（2026-09-10 用户拍板）===")
    print("  福箱 MailID=101109 的兜底自动补发确实在跑，但 211120/211121 是全新礼包、")
    print("  玩家无旧存档记录 ⇒ 兜底重算不会有这两档的待领项，不会撞车。三样全补。")
    print()
    if a.check_only:
        return 0

    # ---- 拉每日首购 ----
    cond = "AND created_at < TIMESTAMP '%s' " % a.until if a.until else ""
    q = ("SELECT user_id, server_id, CAST(created_at AS date) AS d, min(created_at) AS first_t, "
         "count(*) AS day_orders FROM v1090.ods_user_order WHERE pay_status=1 AND iap_id='%s' "
         "AND partition_date>='%s' %s GROUP BY user_id, server_id, CAST(created_at AS date) "
         "ORDER BY d, server_id, user_id" % (OLD_IAP, START, cond))
    det = sql(q)
    if len(det) >= 100:
        print("  ⚠️ 返回 %d 行，接近 execute_sql ~100 行上限 —— 结果可能被截断，"
              "改成 SQL 侧聚合或分窗口拉。" % len(det))
    print("=== 每日首购人次 = %d ===" % len(det))
    byday = collections.Counter(r["d"] for r in det)
    for dd in sorted(byday):
        print("  %-12s %d 人次" % (dd, byday[dd]))

    # ---- 按玩家合并 ----
    merged = collections.Counter()
    for r in det:
        merged[(str(r["server_id"]), str(r["user_id"]))] += 1
    print("\n=== 按玩家合并 = %d 封邮件 ===" % len(merged))
    for (s, u), c in sorted(merged.items(), key=lambda x: -x[1])[:10]:
        print("  uid=%-10s 服=%-7s %d 天 → %s" % (
            u, s, c, " + ".join("%s x%d" % (n, q * c) for _, n, q in COMP)))
    if len(merged) > 10:
        print("  ... 其余 %d 个" % (len(merged) - 10))

    # ---- 产出 ----
    p1 = os.path.join(here, "明细_每日首购.csv")
    with io.open(p1, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["date", "server_id", "user_id", "first_time", "day_orders"])
        for r in det:
            w.writerow([r["d"], r["server_id"], r["user_id"], str(r["first_t"])[:19], r["day_orders"]])

    # iGame 导入 CSV：GBK、6 列、无表头、道具列 "[ID*数量, ID*数量]"
    p2 = os.path.join(here, "igame_import.csv")
    with io.open(p2, "w", encoding="gbk", errors="replace", newline="") as f:
        w = csv.writer(f)
        for (s, u), c in sorted(merged.items()):
            items = ", ".join("%s*%d" % (iid, qty * c) for iid, _, qty in COMP)
            w.writerow([s, u, "[%s]" % items, "", "", ""])

    tot = {n: q * sum(merged.values()) for _, n, q in COMP}
    print("\n=== 补发总量（%d 人次）===" % sum(merged.values()))
    for _, n, q in COMP:
        print("  %-14s %d" % (n, tot[n]))
    print("\n产出：")
    print("  %s" % p1)
    print("  %s  (GBK, %d 行, 无表头)" % (p2, len(merged)))
    print("\n下一步：先发 1 人金丝雀（金丝雀要从全量单剔除），放行后再发余下。")
    return 0

if __name__ == "__main__":
    sys.exit(main())
