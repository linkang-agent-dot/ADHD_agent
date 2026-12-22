# -*- coding: utf-8 -*-
"""双倍券专用SKU付费观察。金额已计日报总额，本模块仅拆分展示，不二次累加。"""
import html as htmllib
import json
import os
from datetime import datetime, timedelta

PACK_IDS = tuple(str(i) for i in range(3740001, 3740020))
FAMILIES = {1: "治疗", 2: "加速", 3: "传奇信物", 4: "英雄美酒", 5: "冒险阅历",
            6: "船材", 7: "船只养成", 8: "海妖", 9: "异国美酒", 10: "地牢"}
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "_coupon_pack_payments_latest.json")


def _table(rows, required):
    header = next(r for r in rows[:20] if all(c in r for c in required))
    return {r[0]: dict(zip(header, r)) for r in rows if r and r[0].isdigit()}


def load_scope(config_rows):
    rules = _table(config_rows("ActvGiftCouponPack__ActvGiftCouponPack.tsv"), ["ID", "OriginalPackID", "CouponItemID"])
    packs = _table(config_rows("Pack__Pack.tsv"), ["ID", "Price", "PackType"])
    prices = _table(config_rows("Pack__PackPrice.tsv"), ["Id", "Dollar"])
    result = []
    for pid in PACK_IDS:
        rule, pack = rules[pid], packs[pid]
        if rule["ActivityID"] != "103741" or rule["CouponItemID"] != "3740000" or pack["PackType"] != "30":
            raise ValueError(f"双倍券配置范围变化，须核对：{pid}")
        result.append({"iap_id": pid, "original_pack_id": rule["OriginalPackID"],
                       "family": FAMILIES[int(rule["Family"])],
                       "price_usd": int(prices[pack["Price"]]["Dollar"]) / 100})
    return result


def collect(query, d0_ts, cutoff_ts, server_filter, rev_expr, scope):
    ids = ",".join("'" + p + "'" for p in PACK_IDS)
    q = f"""WITH x AS (
      SELECT o.iap_id, upper(o.currency_type) currency_type, o.user_id, o.created_at,
             date_format(o.created_at - INTERVAL '8' HOUR, '%Y-%m-%d') ud, {rev_expr} revenue
      FROM v1090.ods_user_order o
      WHERE o.pay_status=1 AND o.partition_date BETWEEN '{d0_ts[:10]}' AND '{cutoff_ts[:10]}'
        AND o.created_at >= TIMESTAMP '{d0_ts}' AND o.created_at < TIMESTAMP '{cutoff_ts}'
        AND o.iap_id IN ({ids}) {server_filter})
      SELECT CASE WHEN grouping(iap_id)=0 THEN 'pack' WHEN grouping(currency_type)=0 THEN 'currency'
                  WHEN grouping(ud)=0 THEN 'day' ELSE 'total' END kind,
             iap_id, currency_type, ud, count(*) orders, count(distinct user_id) buyers,
             round(sum(revenue),2) revenue, min(created_at) first_at, max(created_at) last_at
      FROM x GROUP BY GROUPING SETS ((iap_id),(currency_type),(ud),())"""
    rows = query(q, limit=150)
    total = next(r for r in rows if r["kind"] == "total")
    result = {"generated_at": datetime.now().isoformat(timespec="seconds"), "d0_ts": d0_ts,
              "cutoff_ts": cutoff_ts, "scope": scope, "sql": q,
              "rows": rows, "total": total, "accounting": "included_once_in_festival_total"}
    tmp = CACHE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, default=str)
    os.replace(tmp, CACHE)
    return result


def _money(value):
    return f"${float(value or 0):,.2f}"


def render(data):
    esc = lambda x: htmllib.escape(str(x if x is not None else "—"))
    total, rows = data["total"], data["rows"]
    by_id = {r["iap_id"]: r for r in rows if r["kind"] == "pack"}
    channels = [r for r in rows if r["kind"] == "currency"]
    days = sorted((r for r in rows if r["kind"] == "day"), key=lambda r: r["ud"])
    pack_rows = "".join(
        f"<tr><td>{s['iap_id']}</td><td>{esc(s['family'])}</td><td>{s['original_pack_id']}</td>"
        f"<td>{_money(s['price_usd'])}</td><td>{_money(by_id.get(s['iap_id'],{}).get('revenue'))}</td>"
        f"<td>{by_id.get(s['iap_id'],{}).get('buyers',0)}</td><td>{by_id.get(s['iap_id'],{}).get('orders',0)}</td></tr>"
        for s in data["scope"])
    channel_rows = "".join(
        f"<tr><td>{'金砖消费（TOKEN）' if r['currency_type']=='TOKEN' else '现金支付（'+esc(r['currency_type'])+'）'}</td>"
        f"<td>{_money(r['revenue'])}</td><td>{r['buyers']}</td><td>{r['orders']}</td>"
        f"<td>{esc(r['first_at'])}</td><td>{esc(r['last_at'])}</td></tr>"
        for r in sorted(channels, key=lambda r: r["currency_type"]))
    day_rows = "".join(f"<tr><td>{esc(r['ud'])}</td><td>{_money(r['revenue'])}</td>"
                       f"<td>{r['buyers']}</td><td>{r['orders']}</td></tr>" for r in days)
    card = lambda label, value: f"<div style='min-width:120px;padding:10px 14px;background:#182438;border-radius:8px'><div style='color:#9ca3af;font-size:12px'>{label}</div><b style='font-size:23px;color:#fbbf24'>{value}</b></div>"
    table = lambda header, body: "<div style='overflow-x:auto'><table style='width:100%;border-collapse:collapse;white-space:nowrap;font-size:13px' cellpadding='8'><thead><tr style='color:#9ca3af;text-align:left'>" + "".join("<th>"+x+"</th>" for x in header) + "</tr></thead><tbody>"+body+"</tbody></table></div>"
    kpis = card("双倍券礼包成交", _money(total["revenue"])) + card("去重买家", str(total["buyers"])) + card("成功订单", str(total["orders"]))
    return ("<div class='section' id='coupon-pack-payments'><div class='section-title'>双倍券礼包付费</div>"
            f"<div style='display:flex;flex-wrap:wrap;gap:12px;margin:12px 0'>{kpis}</div>"
            f"<div style='color:#9ca3af;font-size:12px;line-height:1.8'>沿用黑五93服；北京时间 {esc(data['d0_ts'])} 至 {esc(data['cutoff_ts'])}，按UTC日切。"
            "19个专用SKU 3740001–3740019；每次购买必须消耗券3740000，原礼包ID仅作对应信息、不连带计入。"
            "<b style='color:#e5e7eb'>本表金额已计入节日收入及模块曲线，不再相加。</b> TOKEN为金砖消费的美元归一金额，不等于本期新充值现金；现金与金砖均按日报原收入口径取数。"
            "未支付、预占券、取消不算订单；当日数据未完结，现金支付异常时段不能据零成交判断需求。各渠道买家可能重叠，不可相加。</div>"
            "<h4>支付方式</h4>" + table(["方式", "成交额", "买家", "订单", "首笔（北京）", "末笔（北京）"], channel_rows)
            + "<details open><summary style='cursor:pointer;margin:12px 0'>19款礼包明细（含零成交）</summary>"
            + table(["双倍SKU", "类别", "原礼包", "定价", "成交额", "买家", "订单"], pack_rows) + "</details>"
            + "<details><summary style='cursor:pointer;margin:12px 0'>每日成交（UTC日）</summary>"
            + table(["UTC日期", "成交额", "买家", "订单"], day_rows) + "</details></div>")


def inject_coupon_payments(html, query, d0_ts, cutoff_ts, server_filter, rev_expr, config_rows, name):
    try:
        block = render(collect(query, d0_ts, cutoff_ts, server_filter, rev_expr, load_scope(config_rows)))
    except Exception as error:
        print(f"[coupon_payments] 取数失败：{error}")
        block = "<div class='section' id='coupon-pack-payments'><div class='section-title'>双倍券礼包付费</div><p>本轮明细取数失败，数据未核；不以0替代。节日总额仍按19个专用SKU统计。</p></div>"
    return html.replace('<div class="footer">', block + '<div class="footer">', 1)
