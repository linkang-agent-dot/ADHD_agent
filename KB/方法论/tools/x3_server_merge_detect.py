# -*- coding: utf-8 -*-
r"""X3「今天到底有没有合服 / 合了哪几个服」—— 玩家跨天换服判据（唯一硬证据）。

## 为什么（2026-09-18 周年庆 W3 提单后当天踩出来）
判"某个服现在还活着吗"，看得见的三个源**全都判不出当天刚发生的合服**：
  1. `gdconfig/tsv/Server__Server.tsv` 的 `MergeTo` —— **滞后**（09-18 合掉的 1400/1570 当天仍为空，
     这已是第三次印证）。`x3_server_list_check.py` 依赖它，所以只筛得出往期死服。
  2. iGame `serverMgr/serverMerge/*` —— 404 / 只返回在途待审记录。
  3. 当日 `dl_server_login_info` 有没有登录 —— **合服当天源服照样有登录**（合服在上午执行，
     之前的流量已进当天分区：1400/1570 当天各 67/52 人）⇒ 会把刚死的服判成活着。

唯一钉得死的是**同一个 user_id 昨天在 A 服、今天在 B 服**，几十人量级的 A→B 就是 A 合进了 B
（零星换服只有 1-2 人，量级一眼分得开）。本脚本把这个 join 加三条旁证固定下来。

## 用法
    # 默认比"今天 vs 昨天"
    python x3_server_merge_detect.py

    # 指定两天（发现异常后往前多比几天）
    python x3_server_merge_detect.py --prev 2026-09-17 --curr 2026-09-18

    # 顺手体检一份提单服列表：报里面哪些是刚合掉的
    python x3_server_merge_detect.py --servers 1170,1270,...
    python x3_server_merge_detect.py --file srv.txt

输出：① A→B 迁移人数（判据）② 迁入玩家在目标服首登时刻（=合服执行时刻）
      ③ 相关服 DAU 前后对比 ④ 全服「最后登录时刻异常早」名单 ⑤ 服列表体检 + 干净名单。
退出码：检出合服 = 2（或服列表含刚合死服 = 2），没合服 = 0。

☠ 依赖 `trino_q.py`（同目录）；它已带"行数达 limit 就告警"的截断保护 —— 本脚本一律给足 limit。
"""
import argparse, datetime, io, json, os, subprocess, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
TRINO_Q = os.path.join(HERE, "trino_q.py")


def q(sql, limit=5000):
    """跑 SQL，返回 list[dict]。"""
    p = subprocess.run([sys.executable, TRINO_Q, "--sql", sql, "--limit", str(limit), "--json"],
                       capture_output=True)
    out = p.stdout.decode("utf-8", "replace")
    try:
        return json.loads(out[out.index("{"):]).get("data") or []
    except Exception:
        sys.exit("[FAIL] 查询失败：\n%s\n%s" % (out[:600], p.stderr.decode("utf-8", "replace")[:400]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prev", help="对比基准日 YYYY-MM-DD（默认昨天）")
    ap.add_argument("--curr", help="目标日 YYYY-MM-DD（默认今天）")
    ap.add_argument("--min-users", type=int, default=10,
                    help="判定为合服的最小迁移人数（默认 10；零星换服 1-2 人）")
    ap.add_argument("--servers", help="顺手体检的服列表，逗号分隔")
    ap.add_argument("--file", help="服列表文件")
    a = ap.parse_args()

    today = datetime.date.today()
    curr = a.curr or today.strftime("%Y-%m-%d")
    prev = a.prev or (datetime.date.fromisoformat(curr) - datetime.timedelta(days=1)).strftime("%Y-%m-%d")
    print("=== 合服检测 %s → %s ===" % (prev, curr))

    # ① 判据：玩家跨天换服
    rows = q("""
SELECT a.server_id AS old_sid, b.server_id AS new_sid, count(DISTINCT a.user_id) AS n
FROM (SELECT DISTINCT user_id, server_id FROM iceberg.v1090.ods_user_login WHERE partition_date='%s') a
JOIN (SELECT DISTINCT user_id, server_id FROM iceberg.v1090.ods_user_login WHERE partition_date='%s') b
  ON a.user_id=b.user_id
WHERE a.server_id <> b.server_id
GROUP BY 1,2 ORDER BY 3 DESC""" % (prev, curr))
    hits = [r for r in rows if int(r["n"]) >= a.min_users]
    print("\n① 跨天换服（阈值 >=%d 人算合服）" % a.min_users)
    for r in rows[:20]:
        flag = "  ← 合服" if int(r["n"]) >= a.min_users else ""
        print("     %-6s -> %-6s  %4s 人%s" % (r["old_sid"], r["new_sid"], r["n"], flag))
    if not hits:
        print("     没有达到阈值的迁移 ⇒ %s 没有合服" % curr)

    dead = sorted({r["old_sid"] for r in hits})
    targets = sorted({r["new_sid"] for r in hits})
    if hits:
        print("\n  ⇒ 判定：%s 合进 %s" % (",".join(dead), ",".join(targets)))

        # ② 迁入玩家在目标服的首登时刻 = 合服执行时刻
        print("\n② 合服执行时刻（迁入玩家在目标服的最早登录）")
        for t in targets:
            r = q("""
SELECT min(created_at) AS first_login
FROM iceberg.v1090.ods_user_login
WHERE partition_date='%s' AND server_id='%s' AND user_id IN (
  SELECT DISTINCT user_id FROM iceberg.v1090.ods_user_login
  WHERE partition_date='%s' AND server_id IN (%s))""" % (
                curr, t, prev, ",".join("'%s'" % d for d in dead)), limit=10)
            print("     %-6s  %s" % (t, r[0]["first_login"] if r else "-"))

        # ③ DAU 前后对比
        print("\n③ DAU 变化（源服应掉、目标服应跳）")
        sids = dead + targets
        for d in (prev, curr):
            r = q("""SELECT server_id, sum(login_times) AS logins
FROM iceberg.v1090.dl_server_login_info
WHERE partition_date='%s' AND server_id IN (%s) GROUP BY 1 ORDER BY 1""" % (
                d, ",".join("'%s'" % s for s in sids)), limit=200)
            print("     %s  %s" % (d, "  ".join("%s=%s" % (x["server_id"], x["logins"]) for x in r)))

    # ④ 旁证：最后登录时刻异常早的服（只会命中当天被合掉的 + 跨服 9998）
    print("\n④ 最后登录时刻 < 15:00 的服（当天被合掉的会在此现身）")
    r = q("""SELECT server_id, max(created_at) AS last_login
FROM iceberg.v1090.ods_user_login WHERE partition_date='%s'
GROUP BY 1 HAVING max(created_at) < TIMESTAMP '%s 15:00:00' ORDER BY 2""" % (curr, curr), limit=500)
    for x in r:
        print("     %-6s  %s" % (x["server_id"], x["last_login"]))
    if not r:
        print("     无")

    # ⑤ 服列表体检
    rc = 2 if hits else 0
    raw = None
    if a.file:
        raw = io.open(a.file, encoding="utf-8").read()
    elif a.servers:
        raw = a.servers
    if raw:
        lst = [x.strip() for x in raw.replace("\n", ",").split(",") if x.strip()]
        bad = [s for s in lst if s in set(dead)]
        print("\n⑤ 服列表体检（%d 个）" % len(lst))
        print("     刚合掉的死服：%s" % (",".join(bad) or "无"))
        miss = [t for t in targets if t not in lst]
        print("     合服目标不在名单里（⚠️玩家会进不去）：%s" % (",".join(miss) or "无"))
        keep = [s for s in lst if s not in set(dead)]
        print("     --- 干净名单（%d 个，可直接粘）---" % len(keep))
        print("     " + ",".join(keep))
        if bad or miss:
            rc = 2
    print("\n⚠️ 往期死服（不是今天合的）本脚本查不到，要另跑 x3_server_list_check.py 对 Server__Server.tsv。")
    return rc


if __name__ == "__main__":
    sys.exit(main())
