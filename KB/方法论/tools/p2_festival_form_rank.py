# -*- coding: utf-8 -*-
r"""P2 节日形式 T 级排行取数（按形式聚合 · 自然月 · pay_price）。

用法:
  python p2_festival_form_rank.py --start 2025-10-01 --end 2026-10-12 [--out 目录]
输出:
  每个形式一行：窗口数(月收入≥$10k) / 合计 / 峰值月及日期区间 / 峰值占当月节日盘 / 中位占比 /
  去重买家与 ARPU 区间 / $99+ 档收入占比 / 每月序列。
  另把原始 JSON 存进 --out（默认当前目录）方便复核。

口径（与 KB\方法论\P2_Gacha形式T级排行_20260813.md 一致）:
  - v1041.ods_user_order × dim_iap，iap_type='混合-节日活动'，pay_status=1，收入=sum(pay_price)
  - 分母=当月所有『混合-节日活动』模块（单模块月收入≥$3k）之和 ⇒ 占比略偏高几个点
  - 按自然月，不是节日窗口；跨月节日会被切成两段
  - 形式归类靠 iap_id_name 关键词（FORMS 表），新形式出现时往 FORMS 加一行
☠ query_trino.py 的 --limit 默认 100 会静默截断，这里显式传大值。
"""
import argparse, collections, json, os, subprocess, sys

QT = r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py"

# (形式名, [LIKE 关键词...])，按顺序匹配，先中先得
FORMS = [
    ("挖孔", ["挖孔"]), ("弹珠GACHA", ["弹珠"]), ("猜酒杯", ["猜酒杯"]), ("异族大富翁", ["异族大富翁"]),
    ("老虎机", ["老虎机"]), ("掉落合成", ["掉落合成"]), ("贬值转盘", ["贬值转盘"]), ("探宝(深海/云上)", ["深海探宝", "云上探宝"]),
    ("钓鱼", ["钓鱼活动礼包"]), ("机甲GACHA", ["机甲GACHA"]), ("推币机", ["推币机"]),
    ("普通大富翁", ["节日大富翁", "复活节大富翁"]), ("海战棋", ["海战棋"]), ("节日宴会", ["节日宴会"]),
    ("省省卡", ["省省卡"]), ("S300赛车", ["S300赛车"]), ("斗士抽奖", ["斗士抽奖"]), ("MJ8", ["MJ8"]),
    ("一番赏", ["一番赏"]), ("幸运多重礼", ["幸运多重礼"]), ("感恩节GACHA", ["感恩节%GACHA"]),
    ("黑五礼包族", ["黑五", "感恩节终极连锁"]), ("团购", ["团购"]), ("世界杯竞猜", ["世界杯竞猜"]),
    ("漫游竞速", ["漫游竞速"]), ("RPG随机宝箱", ["RPG随机宝箱"]), ("限时抢购", ["限时抢购"]), ("预购连锁", ["预购连锁"]),
]


def run(sql):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, QT, "--limit", "5000", "--sql", sql],
                       capture_output=True, text=True, encoding="utf-8", env=env)
    txt = p.stdout[p.stdout.find("{"):]
    return json.loads(txt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--out", default=".")
    a = ap.parse_args()

    case = "CASE " + " ".join(
        "WHEN " + " OR ".join(f"d.iap_id_name LIKE '%{k}%'" for k in ks) + f" THEN '{f}'"
        for f, ks in FORMS) + " ELSE NULL END"
    base = (f"FROM v1041.ods_user_order o JOIN v1041.dim_iap d ON d.iap_id=o.iap_id "
            f"WHERE o.pay_status=1 AND o.partition_date BETWEEN '{a.start}' AND '{a.end}' "
            f"AND d.iap_type='混合-节日活动'")
    tot_sql = (f"SELECT ym, sum(rev) rev FROM (SELECT substr(o.partition_date,1,7) ym, d.iap_id_name, "
               f"sum(o.pay_price) rev {base} GROUP BY 1,2 HAVING sum(o.pay_price)>=3000) GROUP BY 1")
    form_sql = (f"SELECT f, substr(o.partition_date,1,7) ym, min(o.partition_date) d1, max(o.partition_date) d2, "
                f"round(sum(o.pay_price),0) rev, count(distinct o.user_id) buyers, count(*) orders, "
                f"round(sum(CASE WHEN d.iap_price>=99 THEN o.pay_price ELSE 0 END),0) rev_top "
                f"FROM v1041.ods_user_order o JOIN v1041.dim_iap d ON d.iap_id=o.iap_id "
                f"CROSS JOIN UNNEST(ARRAY[{case}]) t(f) "
                f"WHERE o.pay_status=1 AND o.partition_date BETWEEN '{a.start}' AND '{a.end}' "
                f"AND d.iap_type='混合-节日活动' AND f IS NOT NULL "
                f"GROUP BY 1,2 HAVING sum(o.pay_price)>=10000 ORDER BY 1,2")
    tot = {r["ym"]: r["rev"] for r in run(tot_sql)["data"]}
    data = run(form_sql)["data"]
    json.dump({"tot": tot, "forms": data}, open(os.path.join(a.out, "p2_form_rank_raw.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    by = collections.defaultdict(list)
    for r in data:
        by[r["f"]].append(r)
    rows = []
    for f, rs in by.items():
        s = sum(r["rev"] for r in rs)
        pk = max(rs, key=lambda r: r["rev"])
        shares = sorted(r["rev"] / tot[r["ym"]] for r in rs)
        arpu = sorted(r["rev"] / r["buyers"] for r in rs)
        top = sum(r["rev_top"] for r in rs) / s
        series = ", ".join(f"{r['ym'][2:]}:{r['rev'] / 1e3:.0f}k/{r['buyers']}人" for r in rs)
        rows.append((s, f"{f:<8} 窗口{len(rs)} 合计${s / 1e3:.0f}k | 峰 {pk['ym']}({pk['d1'][5:]}~{pk['d2'][5:]}) "
                        f"${pk['rev'] / 1e3:.0f}k 占月{pk['rev'] / tot[pk['ym']] * 100:.1f}% "
                        f"中位占{shares[len(shares) // 2] * 100:.1f}% | ARPU ${arpu[0]:.0f}-{arpu[-1]:.0f} | "
                        f"$99+占{top * 100:.0f}% | {series}"))
    for _, line in sorted(rows, reverse=True):
        print(line)


if __name__ == "__main__":
    main()
