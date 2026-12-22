"""周年大富翁 4 期对照（补三件套）：周年 96 服，各期大富翁线首末成交窗口内 买家 / 收入 / 同窗全游戏付费人数 → gt.json 的 anniv_mono。
大富翁线包 = 周年 gt.json mod_line=='大富翁线' 的包。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
A = json.load(open(os.path.join(OUT, "..", "X3_周年庆_整体回归_20261008", "gt.json"), encoding="utf-8"))
packs = [p for p, md in A["pack_module"].items() if A["mod_line"].get(md) == "大富翁线"]
win = {}
for r in A["mod_window"]:
    if A["mod_line"].get(r["md"]) == "大富翁线":
        x = win.setdefault(r["ph"], ["9", "0"]); x[0] = min(x[0], r["f"]); x[1] = max(x[1], r["l"])
inl = ",".join(f"'{p}'" for p in packs); SF = m.SERVER_FILTER_VAL
out = []
for ph in ("P1", "P2", "P3", "P4"):
    f, l = win[ph]
    r = m.query(f"""SELECT count(distinct o.user_id) payers, count(distinct CASE WHEN o.iap_id IN ({inl}) THEN o.user_id END) u,
      round(sum(CASE WHEN o.iap_id IN ({inl}) THEN o.pay_price ELSE 0 END),0) rev
      FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-09-03' AND '2026-10-06'
      AND o.created_at >= TIMESTAMP '{f}:00' AND o.created_at <= TIMESTAMP '{l}:59' {SF}""")[0]
    r.update({"ph": ph, "f": f, "l": l}); out.append(r); print(r)
gt["anniv_mono"] = out
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
