# -*- coding: utf-8 -*-
"""复现 07-30 基线：生成器 x3_9to12_core_gen.py 的 series()/segments() 原样照抄（付费率=节日买家/当日总付费人数，≥10% 连续段容 1 天间断、≥4 天）。"""
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
D = json.load(open("daily.json", encoding="utf-8"))
def series(k, d0, d1):
    o = []
    for x in D:
        if not (d0 <= x["d"] <= d1): continue
        fe, b, t, p = float(x["fest_"+k]), x["fb_"+k] or 0, float(x["total"]), x["payers"]
        if not p: continue
        o.append({"d": x["d"], "payrate": b/p*100, "arppu": fe/b if b else 0, "arpu": t/p, "fest": fe, "total": t})
    return o
def segments(rows, thr=10, tol=1, mn=4):
    out, cur, miss = [], [], 0
    for r in rows:
        if r["payrate"] >= thr: cur.append(r); miss = 0
        elif cur:
            miss += 1
            if miss > tol: out.append(cur); cur, miss = [], 0
            else: cur.append(r)
    if cur: out.append(cur)
    return [s for s in out if len(s) >= mn]
med = lambda a: sorted(a)[len(a)//2]
if __name__ == "__main__":
    for k in ("a", "b"):
        for d0 in ("2026-04-01", "2026-05-01"):
            rows = series(k, d0, "2026-07-29")
            segs = segments(rows)
            days = [r for s in segs for r in s]
            print(f"[{k}] {d0}~07-29 段:", [(s[0]['d'], s[-1]['d'], len(s), round(med([x['payrate'] for x in s]),1), round(med([x['arppu'] for x in s]),1)) for s in segs])
            print(f"    合并活跃日 n={len(days)} 付费率中位 {med([x['payrate'] for x in days]):.1f}%  ARPPU中位 ${med([x['arppu'] for x in days]):.1f}  大盘ARPU中位 ${med([x['arpu'] for x in days]):.1f}  空窗率 {(1-len(days)/len(rows))*100:.1f}%  整段占比 {sum(x['fest'] for x in rows)/sum(x['total'] for x in rows)*100:.1f}%")
