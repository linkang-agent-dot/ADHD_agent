r"""开箱复开衰减 · 相邻两条开箱线的头部回流（只读）。复用 history_box.json 的 iap 清单与首末成交窗口。
头部 = 前一条线花费 Top20 / ≥$300 两种口径；回流 = 后一条线有付费。收入 sum(pay_price) pay_status=1 actual_charge>0，不限服。
运行：cd C:\ADHD_agent\skills\x3-festival-monitor && python <本文件> → 同目录 pairs.json"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
H = json.load(open(os.path.join(HERE, "history_box.json"), encoding="utf-8"))
inl = lambda a: ",".join(f"'{x}'" for x in a)
PAIRS = [("情人节", "春节", "不同英雄·不同主题·无间隔"), ("世界杯", "马戏", "不同英雄·不同主题"),
         ("马戏", "周年池1", "不同英雄·不同主题"), ("周年池1", "周年池2", "不同英雄·同主题(周年夜宴/盛宴礼服)·间隔7天")]
def spend(k):
    h = H[k]; a, b = str(h["first_at"])[:19], str(h["last_at"])[:19]
    rows = m.query(f"""SELECT CAST(o.user_id AS varchar) uid, sum(o.pay_price) p FROM v1090.ods_user_order o
      WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '{a[:10]}' AND '{b[:10]}'
      AND o.created_at >= TIMESTAMP '{a}' AND o.created_at <= TIMESTAMP '{b}' AND o.iap_id IN ({inl(h['iaps'])}) GROUP BY 1""", 100000)
    return {r["uid"]: float(r["p"]) for r in rows}
cache = {}; out = []
for a, b, note in PAIRS:
    for k in (a, b):
        if k not in cache: cache[k] = spend(k)
    A, B = cache[a], cache[b]
    top20 = sorted(A, key=lambda u: -A[u])[:20]
    for lab, us in (("Top20", top20), ("≥$300", [u for u in A if A[u] >= 300]), ("$50-299", [u for u in A if 50 <= A[u] < 300]), ("<$50", [u for u in A if A[u] < 50])):
        back = [u for u in us if B.get(u, 0) > 0]
        pa = sum(A[u] for u in us); pb = sum(B.get(u, 0) for u in us)
        out.append(dict(pair=f"{a}→{b}", note=note, seg=lab, n=len(us), back=len(back), back_rate=round(len(back) / len(us), 3) if us else None,
                        spend_prev=round(pa), spend_next=round(pb), next_over_prev=round(pb / pa, 3) if pa else None,
                        next_ge_prev=sum(1 for u in us if B.get(u, 0) >= A[u])))
    out.append(dict(pair=f"{a}→{b}", seg="后一条线新买家", n=sum(1 for u in B if u not in A), spend_next=round(sum(v for u, v in B.items() if u not in A))))
json.dump(out, open(os.path.join(HERE, "pairs.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for r in out: print(r)
