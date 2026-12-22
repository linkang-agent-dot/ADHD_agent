"""节日日报通用模块：ARPC 周走势（核心指标，用户 2026-10-08 定）。

ARPC = 该周流水 ÷ 该周去重付费人数（= 付费玩家 ARPU），按「D0 开场时刻」每 7 天切块，
从 D0 前 BASE_WEEKS 周（节前基线）一直到当前；拆 总 / 节日 / 非节日，给出相对节前基线的变化。
不足 7 天的块按 7 天折算后再比。

用法（任何 x3_*_daily.py 克隆脚本里，html 拼好之后、写文件之前）：
    from _arpc_weekly import inject_arpc
    html = inject_arpc(html, query, d0_ts=..., end_ts=FESTIVAL_END_TS, fest_cond=fest_cond, server_filter=SERVER_FILTER,
                       prev=("上次节日名", "上次D0开场时刻", 周数, 上次节日包iap列表))   # prev 可选：最终核对标准
失败只打日志、原样返回 html，不影响日报。
口径依据：KB\\产出-数据分析\\X3_周年庆_整体回归_20261008\\（compute_payer_arpu.py / 口径统一.md）。
"""
import re
from datetime import datetime, timedelta

BASE_WEEKS = 2
REV = "o.pay_price"              # 收入 = 标价，剔除实付为 0 的测试单
VALID = "o.pay_status=1 AND o.actual_charge > 0"


def compute(query, d0_ts, end_ts, fest_cond, server_filter, now=None):
    d0 = datetime.strptime(d0_ts, "%Y-%m-%d %H:%M:%S")
    end = datetime.strptime(end_ts, "%Y-%m-%d %H:%M:%S")
    now = now or datetime.now()
    upto = min(now, end + timedelta(days=14))
    start = d0 - timedelta(days=7 * BASE_WEEKS)
    sql = f"""SELECT floor(date_diff('second', TIMESTAMP '{d0_ts}', o.created_at) / 604800.0) b,
      count(distinct o.user_id) payers, round(sum({REV}),2) rev,
      round(sum(CASE WHEN {fest_cond} THEN {REV} ELSE 0 END),2) fest, min(o.created_at) f, max(o.created_at) l
      FROM v1090.ods_user_order o WHERE {VALID}
      AND o.partition_date BETWEEN '{(start - timedelta(days=1)):%Y-%m-%d}' AND '{(upto + timedelta(days=1)):%Y-%m-%d}'
      AND o.created_at >= TIMESTAMP '{start:%Y-%m-%d %H:%M:%S}' AND o.created_at < TIMESTAMP '{upto:%Y-%m-%d %H:%M:%S}'
      {server_filter} GROUP BY 1 ORDER BY 1"""
    rows = query(sql)
    out = []
    for r in rows:
        b = int(float(r["b"]))
        ws = d0 + timedelta(days=7 * b); we = min(ws + timedelta(days=7), upto)
        days = round((we - ws).total_seconds() / 86400, 2)
        if days <= 0 or not r["payers"]:
            continue
        p = r["payers"]; rev = float(r["rev"] or 0); fe = float(r["fest"] or 0)
        phase = "节前" if b < 0 else ("节日" if ws < end else "节后")
        out.append({"b": b, "start": ws.strftime("%m-%d"), "days": days, "phase": phase, "payers": p,
                    "arpc": rev / p, "arpc7": rev / p * 7 / days, "fest": fe / p, "nonfest": (rev - fe) / p})
    base = [x["arpc7"] for x in out if x["phase"] == "节前"]
    bl = sum(base) / len(base) if base else None
    for x in out:
        x["vs"] = (x["arpc7"] / bl - 1) if bl else None
    return out, bl


def render(out, bl):
    if not out:
        return ""
    fest = [x for x in out if x["phase"] == "节日"]
    fa = sum(x["arpc7"] for x in fest) / len(fest) if fest else None
    lines = []
    for x in out:
        arpc_txt = f"<b>${x['arpc']:.1f}</b>" + ("" if x["days"] >= 7 else f"（折7天 ${x['arpc7']:.1f}）")
        if x["vs"] is None:
            vs_txt, color = "", "inherit"
        else:
            vs_txt, color = f"{x['vs'] * 100:+.0f}%", ("#22c55e" if x["vs"] > 0 else "#ef4444")
        lines.append(f"<tr><td>{x['start']}</td><td>{x['phase']}</td><td>{x['days']:g}</td><td>{x['payers']:,}</td>"
                     f"<td>{arpc_txt}</td><td style='color:{color}'>{vs_txt}</td>"
                     f"<td>${x['fest']:.1f}</td><td>${x['nonfest']:.1f}</td></tr>")
    tr = "".join(lines)
    head = (f"节前 {BASE_WEEKS} 周 ARPC 基线 <b>${bl:.1f}</b>；节日期各周平均 <b>${fa:.1f}</b>（{(fa / bl - 1) * 100:+.1f}%）。"
            if (bl and fa) else "")
    return f"""  <div class="section">
    <div class="section-title">ARPC 周走势（核心指标：流水 ÷ 去重付费人数）</div>
    <div style="font-size:12px;color:var(--text-muted);margin-bottom:8px">{head}每周从 D0 开场时刻起切；「节日 / 非节日」= 该周节日包流水 / 其余流水各自 ÷ 同一付费人数。节日 ARPC 涨、非节日 ARPC 同步跌 = 替代。</div>
    <table style="width:100%;border-collapse:collapse;font-size:12px">
      <tr style="text-align:left;color:var(--text-muted)"><th>周起始</th><th>阶段</th><th>天数</th><th>付费人数</th><th>ARPC</th><th>vs 节前</th><th>其中节日</th><th>其中非节日</th></tr>
      {tr}
    </table>
  </div>
"""


def prev_festival_arpc(query, prev, server_filter):
    """上次节日期 ARPC（🔒 最终核对标准：本次节日期 ARPC vs 上次节日期 ARPC，同服段、各自 D0 起每 7 天切、节日周平均）。
    prev = (名字, d0_ts, 周数, 节日包 iap 列表)。"""
    name, d0_ts, nweeks, packs = prev
    d0 = datetime.strptime(d0_ts, "%Y-%m-%d %H:%M:%S"); end = d0 + timedelta(days=7 * nweeks)
    inl = ",".join(f"'{x}'" for x in packs)
    rows = query(f"""SELECT floor(date_diff('second', TIMESTAMP '{d0_ts}', o.created_at) / 604800.0) b, count(distinct o.user_id) payers,
      round(sum({REV}),2) rev, round(sum(CASE WHEN o.iap_id IN ({inl}) THEN {REV} ELSE 0 END),2) fest
      FROM v1090.ods_user_order o WHERE {VALID} AND o.partition_date BETWEEN '{(d0 - timedelta(days=1)):%Y-%m-%d}' AND '{(end + timedelta(days=1)):%Y-%m-%d}'
      AND o.created_at >= TIMESTAMP '{d0_ts}' AND o.created_at < TIMESTAMP '{end:%Y-%m-%d %H:%M:%S}' {server_filter} GROUP BY 1""")
    wk = [r for r in rows if r["payers"]]
    if not wk:
        return None
    return {"name": name, "arpc": sum(float(r["rev"]) / r["payers"] for r in wk) / len(wk),
            "fest": sum(float(r["fest"]) / r["payers"] for r in wk) / len(wk), "weeks": len(wk)}


def inject_arpc(html, query, d0_ts, end_ts, fest_cond, server_filter, prev=None):
    try:
        out, bl = compute(query, d0_ts, end_ts, fest_cond, server_filter)
        block = render(out, bl)
        if block and prev:
            pv = prev_festival_arpc(query, prev, server_filter)
            fest = [x for x in out if x["phase"] == "节日"]
            if pv and fest:
                fa = sum(x["arpc7"] for x in fest) / len(fest); ff = sum(x["fest"] * 7 / x["days"] for x in fest) / len(fest)
                line = (f"<div style='font-size:13px;margin:6px 0 8px'>🔒 <b>最终核对：本次节日期 ARPC ${fa:.1f} vs 上次节日（{pv['name']}，{pv['weeks']} 周）${pv['arpc']:.1f} → "
                        f"<span style='color:{'#22c55e' if fa >= pv['arpc'] else '#ef4444'}'>{(fa / pv['arpc'] - 1) * 100:+.1f}%</span></b>；"
                        f"节日部分 ${pv['fest']:.1f} → ${ff:.1f}（同服段）。</div>")
                block = block.replace('<div class="section-title">ARPC 周走势（核心指标：流水 ÷ 去重付费人数）</div>',
                                      '<div class="section-title">ARPC 周走势（核心指标：流水 ÷ 去重付费人数）</div>' + line, 1)
        if not block:
            return html
        k = html.find('<div class="section-title">关注点</div>')
        i = html.rfind('<div class="section">', 0, k) if k > 0 else -1
        if i > 0:
            return html[:i] + block + html[i:]
        return html.replace('<div class="footer">', block + '<div class="footer">', 1)
    except Exception as e:  # 不影响日报
        print(f"[arpc_weekly] 跳过: {e}")
        return html
