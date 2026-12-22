# -*- coding: utf-8 -*-
r"""P2 活动兑换商店「实际换走了什么」（按数仓日志，不看配置）。

用法:
  python p2_actv_exchange_out.py <活动cfgID> <开始日> <结束日> [--currency <兑换道具asset_id>]
  例: python p2_actv_exchange_out.py 21127704 2026-11-19 2026-12-02 --currency 11112769
口径: v1041.ods_user_asset，reason_id='activity_exchange' AND reason_sub_id=<活动cfgID>，change_type 1=获得（换到的东西）。
      加了 --currency 时，再列出这个兑换道具的全部来源和去向（按 reason_id/reason_sub_id 分组）。
☠ 本机 P2 配置（E:\P2\client）可能比线上旧，商店商品以这里的日志为准（2026 黑五异族大富翁：本地配置里没有盖楼钩子、猜酒杯电荷，线上却是兑换人数前几名）。
首用: KB\产出-数据分析\P2_2026黑五_付费效果_开局14天_20261203.md 第六节
"""
import argparse, json, os, subprocess, sys

QT = r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py"


def q(sql):
    out = subprocess.run([sys.executable, QT, "--sql", sql, "--limit", "100000"], capture_output=True, text=True,
                         encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}).stdout
    j = json.loads(out[out.index("{"):])
    return j.get("rows") or j.get("data") or []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cfg"); ap.add_argument("start"); ap.add_argument("end")
    ap.add_argument("--currency", default="")
    a = ap.parse_args()
    rows = q(f"""SELECT a.asset_id, max(d.asset_name) n, sum(a.change_count) cnt, count(distinct a.user_id) u
      FROM v1041.ods_user_asset a LEFT JOIN v1041.dim_asset d ON cast(d.asset_id as varchar)=cast(a.asset_id as varchar)
      WHERE a.partition_date BETWEEN '{a.start}' AND '{a.end}' AND a.reason_id='activity_exchange'
        AND a.reason_sub_id='{a.cfg}' AND a.change_type='1' GROUP BY 1 ORDER BY u DESC""")
    print("兑换获得 | asset_id | 道具 | 人数 | 数量")
    for r in rows:
        print(f"| {r['asset_id']} | {r['n']} | {r['u']} | {r['cnt']}")
    if a.currency:
        rows = q(f"""SELECT reason_id, reason_sub_id, change_type, sum(change_count) cnt, count(distinct user_id) u
          FROM v1041.ods_user_asset WHERE partition_date BETWEEN '{a.start}' AND '{a.end}'
            AND cast(asset_id as varchar)='{a.currency}' GROUP BY 1,2,3 ORDER BY cnt DESC""")
        print("\n兑换道具来源/去向 | reason_id | reason_sub_id | 1获得/2消耗 | 数量 | 人数")
        for r in rows:
            print(f"| {r['reason_id']} | {r['reason_sub_id']} | {r['change_type']} | {r['cnt']} | {r['u']}")


if __name__ == "__main__":
    main()
