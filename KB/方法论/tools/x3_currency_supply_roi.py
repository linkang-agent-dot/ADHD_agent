# -*- coding: utf-8 -*-
r"""X3 活动货币「供给拆付费/免费 + $每单位 + 产出ROI」—— 回答"这货币是买来的还是送的、玩家花的钱值不值"

## 为什么要有它
2026-08-27 马戏大富翁案想算「钻/罗盘付费$」，直接 `sum(钻石) ÷ sum(买罗盘的钱)`
一除得出 **ROI 18.5x**，看着像超发 18 倍——真相是**罗盘 97.4% 不是买的**
（累充 52% + 活动内回填 27% + BP 11%），分母小到没有意义。
同一份数据换成「单个付费罗盘的产出侧 ROI」= **0.47**，
再拆到 Top10 付费玩家 = **1.46**（他们 1/3 的抽是自己买的，全服只有 2.6%）。
⇒ **算任何"X/付费$"之前必须先拆供给渠道**。这段拆解逻辑固化成工具。

配置侧的「某道具在现役礼包卖多少钱」横比走 x3_pack_rate_compare.py，别混。
本工具只管**数仓实际发生量**。

## 三个坑（工具已内置处理，手写 SQL 时自己当心）
1. `reason_id='buy_gift'` **含免费礼包**——马戏案 207101 每日免费包一个就占 buy_gift
   罗盘的一半，不剔掉付费量直接虚高一倍。判据=该包在 Pack__Pack col7 Price 查不到价。
2. **包价单位是美分**：Pack__Pack col7 `Price` → Pack__PackPrice col1 `Dollar`，要 ÷100。
3. **多条同构活动线共用一个 reason_id 时只能靠"标记货币"拆线**
   （马戏 `activity_voyage_reward` 三条大富翁线共用，reason_sub_id / activity_id 全空）。
   用 `--marker` 指定该线独占的货币，按 (user,server,日) 打标；
   ⚠️不打标就跑，数字会混进别的线。

## USD 口径（照 reference_x3_roi_valuation，别另编）
1 USD = 500 钻。收入列 = `currency_type='usd' ? actual_charge : pay_price`
（**别写 IN ('usd','TOKEN')**，TOKEN 的 actual_charge 是 USD×100，见
workflow_data_analysis_must_check）。

用法:
    # 罗盘(1057) 供给拆解 + ROI，马戏线用代币 1202 打标，产出物是钻石 1002
    python x3_currency_supply_roi.py --currency 1057 --marker 1202 \
        --from 2026-08-14 --to 2026-08-27 --top 10
"""
import argparse, csv, io, os, sys, json

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
from _datain_api import execute_sql  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

USD_PER_DIA = 500.0


def q(sql):
    """execute_sql 直接返回 list[dict]（不是 {"data": [...]}，别照抄 query_trino.py 的外壳）。"""
    r = execute_sql(sql, "TRINO_HF")
    if isinstance(r, list):
        return r
    if isinstance(r, dict) and "data" in r:
        return r["data"]
    raise SystemExit("datain error: %s" % json.dumps(r, ensure_ascii=False)[:400])


def pack_prices(repo):
    """{packId: dollars}. 查不到价 = 免费包（不进返回值）。"""
    def tbl(f):
        p = os.path.join(RR.gdconfig_dir(repo), "tsv", f)   # 拒老仓
        return list(csv.reader(io.open(p, encoding="utf-8", newline=""), delimiter="\t"))
    cents = {r[0]: int(r[1]) for r in tbl("Pack__PackPrice.tsv")[6:] if r and r[0].isdigit()}
    out = {}
    for r in tbl("Pack__Pack.tsv")[6:]:
        if r and r[0].isdigit() and len(r) > 7 and r[7] in cents:
            out[r[0]] = cents[r[7]] / 100.0
    return out


def marker_days(a):
    """标记货币的 (user,server,日) 集合 —— 同构多线并行时拆线的唯一手段。"""
    if not a.marker:
        return None
    rows = q("SELECT user_id, server_id, partition_date FROM v1090.ods_user_asset "
             "WHERE change_type='1' AND reason_id='%s' AND asset_id='Item_%s' "
             "AND partition_date BETWEEN '%s' AND '%s' GROUP BY 1,2,3"
             % (a.gain_reason, a.marker, a.date_from, a.date_to))
    return {(r["user_id"], r["server_id"], r["partition_date"]) for r in rows}


def scoped(rows, days):
    if days is None:
        return rows
    keys = ("user_id", "server_id", "partition_date")
    return [r for r in rows if tuple(r[k] for k in keys) in days]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--currency", required=True, help="被消耗的货币道具ID，如罗盘 1057")
    p.add_argument("--yield", dest="yield_id", default="1002", help="产出物道具ID（默认钻石 1002）")
    p.add_argument("--marker", help="该活动线独占的货币ID，用于拆线（如马戏代币 1202）")
    p.add_argument("--spend-reason", default="activity_voyage")
    p.add_argument("--gain-reason", default="activity_voyage_reward")
    p.add_argument("--from", dest="date_from", required=True)
    p.add_argument("--to", dest="date_to", required=True)
    p.add_argument("--top", type=int, default=0, help="额外出 Top N 付费玩家逐人表")
    p.add_argument("--repo", default=RR.DEFAULT_REPO, help="x3-project 仓根/worktree（默认 %(default)s；2026-09-23 已从禁用老仓切过来）")
    a = p.parse_args()

    price = pack_prices(a.repo)
    days = marker_days(a)
    if days is not None:
        print("拆线标记 Item_%s 命中 %d 个 user-day" % (a.marker, len(days)))

    # 1) 供给拆渠道
    sup = scoped(q("SELECT user_id, server_id, partition_date, reason_id, "
                   "sum(TRY_CAST(change_count AS bigint)) c FROM v1090.ods_user_asset "
                   "WHERE asset_id='Item_%s' AND change_type='1' "
                   "AND partition_date BETWEEN '%s' AND '%s' GROUP BY 1,2,3,4"
                   % (a.currency, a.date_from, a.date_to)), days)
    by_reason = {}
    for r in sup:
        by_reason[r["reason_id"]] = by_reason.get(r["reason_id"], 0) + r["c"]
    tot = sum(by_reason.values()) or 1
    print("\n=== Item_%s 供给拆渠道（%s ~ %s）===" % (a.currency, a.date_from, a.date_to))
    for k, v in sorted(by_reason.items(), key=lambda x: -x[1]):
        print("  %-46s %10s  %5.1f%%" % (k, format(v, ","), v / tot * 100))
    print("  %-46s %10s" % ("合计", format(tot, ",")))

    # 2) buy_gift 再拆付费/免费（★头号坑）
    bg = scoped(q("SELECT user_id, server_id, partition_date, reason_sub_id pack_id, "
                  "count(*) buys, sum(TRY_CAST(change_count AS bigint)) c "
                  "FROM v1090.ods_user_asset WHERE asset_id='Item_%s' AND change_type='1' "
                  "AND reason_id='buy_gift' AND partition_date BETWEEN '%s' AND '%s' "
                  "GROUP BY 1,2,3,4" % (a.currency, a.date_from, a.date_to)), days)
    paid_c = free_c = 0
    paid_usd = 0.0
    per_pack, per_user = {}, {}
    for r in bg:
        pid = r["pack_id"]
        if pid not in price:
            free_c += r["c"]
            continue
        amt = price[pid] * r["buys"]
        paid_c += r["c"]
        paid_usd += amt
        x = per_pack.setdefault(pid, [0, 0.0, 0])
        x[0] += r["c"]; x[1] += amt; x[2] += r["buys"]
        y = per_user.setdefault((r["user_id"], r["server_id"]), [0, 0.0])
        y[0] += r["c"]; y[1] += amt
    print("\n=== buy_gift 拆付费/免费 ===")
    print("  付费包 %s 个  花费 $%s  → $%.3f/个   （占全供给 %.1f%%）"
          % (format(paid_c, ","), format(paid_usd, ",.0f"),
             paid_usd / paid_c if paid_c else 0, paid_c / tot * 100))
    print("  免费包 %s 个  ← ★不剔掉会让付费量虚高" % format(free_c, ","))
    if per_pack:
        print("  %-10s %7s %8s %10s %9s" % ("pack", "buys", "unit_$", "count", "$/unit"))
        for pid, (c, u, b) in sorted(per_pack.items(), key=lambda x: -x[1][1])[:15]:
            print("  %-10s %7d %8.2f %10s %9.3f" % (pid, b, price[pid], format(c, ","), u / c))

    # 3) 消耗与产出
    act = scoped(q("SELECT user_id, server_id, partition_date, "
                   "sum(CASE WHEN asset_id='Item_%s' AND change_type='2' AND reason_id='%s' "
                   "THEN TRY_CAST(change_count AS bigint) ELSE 0 END) spend, "
                   "sum(CASE WHEN asset_id='Item_%s' AND change_type='1' AND reason_id='%s' "
                   "THEN TRY_CAST(change_count AS bigint) ELSE 0 END) got "
                   "FROM v1090.ods_user_asset WHERE partition_date BETWEEN '%s' AND '%s' "
                   "AND reason_id IN ('%s','%s') AND asset_id IN ('Item_%s','Item_%s') "
                   "GROUP BY 1,2,3"
                   % (a.currency, a.spend_reason, a.yield_id, a.gain_reason,
                      a.date_from, a.date_to, a.spend_reason, a.gain_reason,
                      a.currency, a.yield_id)), days)
    spend = sum(r["spend"] for r in act)
    got = sum(r["got"] for r in act)
    users = len({(r["user_id"], r["server_id"]) for r in act})
    per = got / spend if spend else 0
    print("\n=== 消耗 / 产出 ===")
    print("  参与 %s 人   消耗 Item_%s %s 次   产出 Item_%s %s   → %.1f /次"
          % (format(users, ","), a.currency, format(spend, ","),
             a.yield_id, format(got, ","), per))

    # 4) 三种 ROI 口径（★别只报 A）
    print("\n=== 「产出/付费$」三种口径 ===")
    if paid_usd and spend:
        unit = paid_usd / paid_c
        print("  A 全部产出 ÷ 直接购买$ = %s /$ (ROI %.1fx)  ← 只能用来证明「不是卖的」，别当礼包ROI"
              % (format(got / paid_usd, ",.0f"), got / paid_usd / USD_PER_DIA))
        print("  B 单个付费单位的产出侧ROI = 花 $%.3f 得 %.1f (=$%.3f) → ROI %.2f  ← ⭐付费者视角，报这个"
              % (unit, per, per / USD_PER_DIA, (per / USD_PER_DIA) / unit))
        print("  C 全供给按付费价折算 = $%s vs 产出 $%s → ROI %.2f"
              % (format(tot * unit, ",.0f"), format(got / USD_PER_DIA, ",.0f"),
                 (got / USD_PER_DIA) / (tot * unit)))
    else:
        print("  窗口内无付费购买或无消耗，跳过")

    # 5) Top N 付费玩家逐人（★按付费排 ≠ 按消耗排，两个人群）
    if a.top:
        ids = {u for u, _ in per_user} | {r["user_id"] for r in act}
        if not ids:
            return
        inlist = ",".join("'%s'" % x for x in sorted(ids))
        pay = {(r["user_id"], r["server_id"]): r["usd"] for r in q(
            "SELECT user_id, server_id, round(sum(CASE WHEN currency_type='usd' "
            "THEN actual_charge ELSE pay_price END),0) usd FROM v1090.ods_user_order "
            "WHERE pay_status=1 AND partition_date BETWEEN '%s' AND '%s' "
            "AND user_id IN (%s) GROUP BY 1,2" % (a.date_from, a.date_to, inlist))}
        agg = {}
        for r in act:
            x = agg.setdefault((r["user_id"], r["server_id"]), [0, 0])
            x[0] += r["spend"]; x[1] += r["got"]
        rank = sorted([k for k in agg if k in pay], key=lambda k: -pay[k])[:a.top]
        print("\n=== Top %d 付费玩家（按窗口内总付费；⚠与按消耗排是两个人群）===" % a.top)
        print("  %-18s %9s %8s %11s %7s %9s %8s %8s %6s"
              % ("player", "usd", "spend", "yield", "per", "paid_cur", "cur_$", "yld/$", "ROI"))
        for k in rank:
            sp, gt = agg[k]
            pc, pu = per_user.get(k, (0, 0.0))
            u = pay[k] or 0
            print("  %-18s %9s %8s %11s %7.1f %9s %8s %8s %6s"
                  % ("%s@%s" % k, format(u, ",.0f"), format(sp, ","), format(gt, ","),
                     gt / sp if sp else 0, format(pc, ","), "$%.0f" % pu,
                     format(gt / pu, ",.0f") if pu else "-",
                     "%.2f" % ((gt / USD_PER_DIA) / pu) if pu else "-"))
        print("  ⚠️混线判据：某人 spend 极小而 paid_cur 很大 = 其购买流向了别的同构线，剔除后再算合计")


if __name__ == "__main__":
    main()
