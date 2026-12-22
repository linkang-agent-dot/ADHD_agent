# -*- coding: utf-8 -*-
r"""X3 活动代币供给结构：某道具在某窗口内按 reason_id（buy_gift 再按 reason_sub_id=礼包号）拆获得/消耗，算付费占比。

用法:
  python -X utf8 x3_token_supply.py --fest halloween --item Item_1057 --start 2026-10-19 --end 2026-10-24 [--paid-free 207101,207105]
口径:
  - 服段复用 skills\x3-festival-monitor\x3_<fest>_daily.py 的 SERVER_FILTER（deepsea/circus/anniversary/halloween）。
  - ods_user_asset，change_type '1'=获得 '2'=消耗，partition_date 北京日期。
  - buy_gift 按礼包号拆；--paid-free 列出「buy_gift 里其实是免费节点」的礼包号（如免费连锁 207101），从付费里剔除。
☠ activity_reward / activity_battle_pass_score_reward 的 reason_sub_id 为空，拆不开具体活动与免费/付费轨。
2026-10-28 首用：万圣大富翁 P1 骰子 Item_1057，付费占消耗约 6%（深海探宝搬运案 01_源现状摸底 §二）。
"""
import argparse, importlib, sys

sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
FEST = {"deepsea": "x3_deepsea_daily", "circus": "x3_circus_daily",
        "anniversary": "x3_anniversary_daily", "halloween": "x3_halloween_daily"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fest", required=True, choices=list(FEST))
    ap.add_argument("--item", required=True, help="带前缀的 asset_id，如 Item_1057")
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--paid-free", default="207101", help="buy_gift 中属于免费节点的礼包号，逗号分隔")
    a = ap.parse_args()
    m = importlib.import_module(FEST[a.fest])
    base = (f"o.partition_date BETWEEN '{a.start}' AND '{a.end}' AND o.asset_id='{a.item}' {m.SERVER_FILTER}")
    rows = m.query(f"""SELECT o.change_type ct, o.reason_id rid,
        CASE WHEN o.reason_id='buy_gift' THEN o.reason_sub_id ELSE '' END sid,
        sum(o.change_count) n, count(distinct o.user_id) u
        FROM v1090.ods_user_asset o WHERE {base} GROUP BY 1,2,3""", limit=2000)
    free_ids = set(x for x in a.paid_free.split(",") if x)
    cons = sum(float(r["n"]) for r in rows if r["ct"] == "2" and r["rid"] != "item_op_activity_close_item_recycle")
    agg = {}
    for r in rows:
        if r["ct"] != "1":
            continue
        k = r["rid"]
        if k == "buy_gift":
            k = "buy_gift(免费节点)" if r["sid"] in free_ids else "buy_gift(付费)"
        n, u = agg.get(k, (0, 0))
        agg[k] = (n + float(r["n"]), max(u, int(r["u"])))
    print(f"{a.item} {a.start}~{a.end} 消耗(不含活动结束回收) {cons:,.0f}")
    print("来源 | 获得 | 占消耗 | 人数(最大单项)")
    for k, (n, u) in sorted(agg.items(), key=lambda x: -x[1][0]):
        print(f"{k} | {n:,.0f} | {n/cons*100:.1f}% | {u}")
    paid = agg.get("buy_gift(付费)", (0, 0))[0]
    print(f"\n付费占消耗 = {paid/cons*100:.1f}%")


if __name__ == "__main__":
    main()
