r"""某道具（默认万能传奇信物 52003）在某 reason 下的来源反查：同用户同时间戳一起到账的道具组成「签名」，按阶段（节前/P1~P4）汇总，
再拿签名去 Reward 表匹配奖励组、git grep 出引用表。用于 reason_sub_id 为空的 activity_reward 等笼统 reason。
跑法：在 C:\ADHD_agent\skills\x3-festival-monitor 下 `python <本文件> [Item_52003] [activity_reward]`，输出到 stdout。"""
import sys
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m, collections
ITEM = sys.argv[1] if len(sys.argv) > 1 else "Item_52003"; REASON = sys.argv[2] if len(sys.argv) > 2 else "activity_reward"
SF = m.SERVER_FILTER.replace("o.", "a.")
q = f"""WITH t AS (SELECT a.user_id, a.created_at, a.change_count c FROM v1090.ods_user_asset a WHERE a.partition_date BETWEEN '2026-08-20' AND '2026-10-05'
  AND a.created_at >= TIMESTAMP '2026-08-21 08:00:00' AND a.created_at < TIMESTAMP '2026-10-05 08:00:00' AND a.asset_id='{ITEM}' AND a.change_type='1' AND a.reason_id='{REASON}' {SF}),
 s AS (SELECT t.user_id, t.created_at, t.c, array_join(array_sort(array_agg(b.asset_id || 'x' || cast(b.change_count AS varchar))), ',') sig
  FROM t JOIN v1090.ods_user_asset b ON b.user_id=t.user_id AND b.created_at=t.created_at AND b.reason_id='{REASON}' AND b.change_type='1'
  AND b.partition_date BETWEEN '2026-08-20' AND '2026-10-05' GROUP BY 1,2,3)
SELECT sig, CASE WHEN created_at < TIMESTAMP '2026-09-04 08:00:00' THEN 'P0' WHEN created_at < TIMESTAMP '2026-09-14 08:00:00' THEN 'P1'
 WHEN created_at < TIMESTAMP '2026-09-21 08:00:00' THEN 'P2' WHEN created_at < TIMESTAMP '2026-09-28 08:00:00' THEN 'P3' ELSE 'P4' END ph, sum(c) n FROM s GROUP BY 1,2"""
d = collections.defaultdict(dict)
for r in m.query(q, 5000): d[r["sig"]][r["ph"]] = r["n"]
for sig, v in sorted(d.items(), key=lambda kv: -sum(kv[1].values()))[:30]:
    print(" ".join(f"{p}:{v.get(p,0)}" for p in ["P0", "P1", "P2", "P3", "P4"]), "|", sig[:120])
print("P0=节前 14 天（08-21~09-04），P1 10 天，其余 7 天。节前为 0 的签名 = 节日新增来源。窗口/分期改顶部 SQL。")
