# -*- coding: utf-8 -*-
r"""P2 节日「某形式不上了，谁接了它的位置」分析。
用法:
  python -X utf8 p2_form_profile_overlap.py profile            # 各节日×形式：在售天数/收入/买家/ARPC/节日渗透/<$20占（>=1.5万）
  python -X utf8 p2_form_profile_overlap.py overlap [形式名]    # 前几节买过该形式的人（默认 普通大富翁），后几节钱花到哪些形式
  python -X utf8 p2_form_profile_overlap.py mix [节日...]        # 每个花费段内钱花在哪些形式（占比/渗透/人均）
  python -X utf8 p2_form_profile_overlap.py arpu [--fine]      # --fine：$500 内拆 7 档； 节日 ARPU 拆解：按玩家节日花费分层（人数/收入占比/层内人均）+ 各形式对 ARPU 的贡献（形式收入÷节日付费人数）
改 W（节日窗口）和 BEFORE/AFTER 即可换节日；形式归类复用 p2_festival_window_arpc.py 的关键词表。
☠ 别用 python -I（会丢 PYTHONIOENCODING，中文输出乱码）；☠ 不要拉用户级明细回本地（服务端截断 5 万行），一律服务端聚合。
2026-10-28 首用：普通大富翁 → 深海探宝（同为 22 天全程、ARPC $27-28、渗透 47-77% 的宽入口件）。
"""
import sys, json, subprocess, os
sys.path.insert(0, r"C:\ADHD_agent\KB\方法论\tools")
import p2_festival_window_arpc as w
QT = r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py"
def q(sql):
    out = subprocess.run([sys.executable, QT, "--limit", "40000", "--sql", sql], capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}).stdout
    j = json.loads(out[out.index("{"):]); return j["data"]
def esc(x): return x.replace("'", "''")
parts = ["WHEN d.iap_type2 LIKE '%挖矿%' OR lower(d.iap_id_name) LIKE '%挖矿%' THEN '节日挖矿'",
         "WHEN lower(d.iap_id_name) LIKE '%bp%' OR d.iap_id_name LIKE '%通行证%' OR d.iap_type2 LIKE '%BP%' THEN 'BP'"]
for f, inc, exc in w.ACTIVITY + w.PACK:
    c = "(" + " OR ".join(f"lower(d.iap_id_name) LIKE '%{esc(k)}%'" for k in inc) + ")"
    if exc: c += " AND NOT (" + " OR ".join(f"lower(d.iap_id_name) LIKE '%{esc(k)}%'" for k in exc) + ")"
    parts.append(f"WHEN {c} THEN '{f}'")
CASE = "CASE " + " ".join(parts) + " ELSE '其他' END"
W = "('拓荒','2026-05-12','2026-06-02'),('深海','2026-06-10','2026-07-01'),('7月','2026-07-14','2026-08-04'),('周年','2026-08-12','2026-09-16'),('音乐','2026-09-22','2026-10-13'),('万圣26','2026-10-21','2026-10-28')"
base = f"""WITH w(f,s,e) AS (VALUES {W}),
o AS (SELECT w.f, {CASE} k, o.user_id u, o.pay_price p, o.partition_date dt FROM v1041.ods_user_order o JOIN w ON o.partition_date BETWEEN w.s AND w.e
  JOIN v1041.dim_iap d ON d.iap_id=o.iap_id WHERE o.pay_status=1 AND d.iap_type='混合-节日活动' AND o.partition_date BETWEEN '2026-05-12' AND '2026-10-28')"""
mode = sys.argv[1]
FORM = sys.argv[2] if len(sys.argv) > 2 else '普通大富翁'
if mode == "mix":
    # 2026-11-02：每个花费段内，钱花在哪些形式（形式收入占该段收入% / 该段玩家买过该形式的渗透%）
    TI = [("<$50", 50), ("$50-99", 100), ("$100-199", 200), ("$200-299", 300), ("$300-499", 500), ("$500+", None)]
    TK = [f"{i+1}:{n}" for i, (n, _) in enumerate(TI)]
    tcase = "CASE " + " ".join(f"WHEN s<{hi} THEN '{TK[i]}'" for i, (_, hi) in enumerate(TI) if hi) + f" ELSE '{TK[-1]}' END"
    FS = [a for a in sys.argv[2:] if not a.startswith("-")] or ["拓荒", "深海", "7月", "周年", "音乐"]
    fl = ",".join(f"'{x}'" for x in FS)
    rows = q(base + f""", pu AS (SELECT f, u, sum(p) s FROM o WHERE f IN ({fl}) GROUP BY f, u),
    pt AS (SELECT f, u, {tcase} t FROM pu)
    SELECT pt.t, o.k, round(sum(o.p)) r, count(distinct o.f || '|' || cast(o.u AS varchar)) b
    FROM o JOIN pt ON pt.f=o.f AND pt.u=o.u GROUP BY 1,2""")
    ppl = q(base + f""", pu AS (SELECT f, u, sum(p) s FROM o WHERE f IN ({fl}) GROUP BY f, u)
    SELECT {tcase} t, count(*) n, round(sum(s)) r FROM pu GROUP BY 1""")
    import collections
    print("P2 合并节日:", "/".join(FS))
    for tk in TK:
        pr = next((x for x in ppl if x["t"] == tk), None)
        if not pr: continue
        rs = sorted([x for x in rows if x["t"] == tk], key=lambda x: -x["r"])
        print(f"\n## {tk.split(':')[1]}  人数 {pr['n']} | 层内人均 ${pr['r']/pr['n']:.0f}")
        print("形式 | 占该段收入 | 该段渗透 | 买家人均")
        for x in rs[:12]:
            print(f"{x['k']} | {x['r']/pr['r']*100:.0f}% | {x['b']/pr['n']*100:.0f}% | ${x['r']/x['b']:.0f}")
    sys.exit()
if mode == "arpu":
    TI = [("<$20", 20), ("$20-99", 100), ("$100-499", 500), ("$500-1999", 2000), ("$2000+", None)]
    if "--fine" in sys.argv:  # 2026-11-02：$500 内拆 7 档，与 x3_festival_arpu_decomp.py --fine 同档位
        TI = [("<$5", 5), ("$5-19", 20), ("$20-49", 50), ("$50-99", 100), ("$100-199", 200), ("$200-299", 300), ("$300-499", 500), ("$500+", None)]
    TK = [f"{i+1}:{n}" for i, (n, _) in enumerate(TI)]
    tcase = "CASE " + " ".join(f"WHEN s<{hi} THEN '{TK[i]}'" for i, (_, hi) in enumerate(TI) if hi) + f" ELSE '{TK[-1]}' END"
    tiers = q(base + f""", pu AS (SELECT f, u, sum(p) s FROM o GROUP BY f, u)
    SELECT f, {tcase} t,
      count(*) n, round(sum(s)) r FROM pu GROUP BY 1,2""")
    import collections
    tot = collections.defaultdict(lambda: [0, 0])
    for r in tiers: tot[r["f"]][0] += r["n"]; tot[r["f"]][1] += r["r"]
    fs = [x.split("'")[1] for x in W.split("),(")]
    print("节日 | 付费人数 | ARPU | " + " | ".join(n for n, _ in TI) + "   (人数占比/收入占比/层内人均)")
    for f in fs:
        n, rv = tot[f]
        if not n: continue
        cells = []
        for t in TK:
            x = next((r for r in tiers if r["f"] == f and r["t"] == t), None)
            cells.append(f"{x['n']/n*100:.0f}%/{x['r']/rv*100:.0f}%/${x['r']/x['n']:.0f}" if x else "-")
        print(f"{f} | {n} | ${rv/n:.0f} | " + " | ".join(cells))
    forms = q(base + """, fp AS (SELECT f, count(distinct u) n FROM o GROUP BY f)
    SELECT o.f, k, round(sum(p)/max(fp.n), 1) c FROM o JOIN fp ON fp.f=o.f GROUP BY o.f, k""")
    allk = collections.Counter()
    for r in forms: allk[r["k"]] += r["c"]
    top = [k for k, _ in allk.most_common(18)]
    print("\n形式对 ARPU 的贡献（$/节日付费人）\n形式 | " +" | ".join(fs))
    for k in top:
        print(k + " | " + " | ".join(next((f"{r['c']:.0f}" for r in forms if r["f"] == f and r["k"] == k), "-") for f in fs))
    sys.exit()
if mode == "profile":
    rows = q(base + """, fp AS (SELECT f, count(distinct u) n FROM o GROUP BY f)
    SELECT o.f, k, count(distinct dt) days, round(sum(p)) rev, count(distinct u) b, round(sum(p)/count(distinct u)) arpc,
      round(100.0*count(distinct u)/max(fp.n)) pen, round(100.0*sum(CASE WHEN p<20 THEN p END)/sum(p)) lo
    FROM o JOIN fp ON fp.f=o.f GROUP BY o.f, k HAVING sum(p)>=15000 ORDER BY o.f, rev DESC""")
    for r in rows: print(r["f"], "|", r["k"], "|", r["days"], "天 |", r["rev"], "|", r["b"], "人 | ARPC", r["arpc"], "| 渗透", r["pen"], "% | <$20占", r["lo"])
else:
    rows = q(base + f""", mono AS (SELECT DISTINCT u FROM o WHERE k='{FORM}' AND f IN ('拓荒','深海','7月','周年')),
    nm AS (SELECT DISTINCT u FROM o WHERE f IN ('拓荒','深海','7月','周年') AND u NOT IN (SELECT u FROM mono))
    SELECT o.f, CASE WHEN o.u IN (SELECT u FROM mono) THEN 'mono' ELSE 'other' END g, k, count(distinct o.u) b, round(sum(p)) rev
    FROM o WHERE f IN ('音乐','万圣26','周年') GROUP BY 1,2,3""")
    import collections
    tot = collections.Counter(); 
    for r in rows: tot[(r["f"], r["g"])] += r["rev"]
    for f in ["周年", "音乐", "万圣26"]:
        for g in ["mono", "other"]:
            rs = sorted([r for r in rows if r["f"] == f and r["g"] == g], key=lambda r: -r["rev"])[:8]
            print(f, g, f"总${tot[(f,g)]/1e4:.1f}万", " · ".join(f"{r['k']} {r['rev']/tot[(f,g)]*100:.0f}%({r['b']}人)" for r in rs))
