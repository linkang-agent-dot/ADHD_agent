# -*- coding: utf-8 -*-
r"""节日日报通用模块：「外显投放线」收入 本节日 vs 近两节日（同期对齐；2026-11-19 用户定放进节日日报）。

口径（同 KB\产出-数据分析\X3_节日外显投放线收入_20261119\口径统一.md）：
- 收入＝ods_user_order sum(pay_price)，pay_status=1 AND actual_charge>0；服段＝各节日日报 SERVER_FILTER；只比比率不比人数。
- 付费件→模块：本节日＝日报 load_festival_packs()；对比节日＝其 FINAL 整体回归 gt.json 的 pack_module。模块→投放线＝下方 LINE（唯一真源，报告 compute.py 也 import 它）。
- 同期对齐：本节日开场后已跑 H 小时（向下取整到 6 小时），对比节日各取开场后同样 H 小时；对比节日结果按 H 磁盘缓存。
- ARPU / 付费率分母＝窗口内该服段总付费人数；ARPPU 分母＝该线买家。私密累充是奖励，不单列。

用法（日报脚本写文件前加两行；克隆新节日脚本时保留）：
    from _placement_line import inject_placement
    html = inject_placement(html, query, d0_ts=LAUNCH_TS, end_ts=FESTIVAL_END_TS, pack_module=pack_module,
                            server_filter=SERVER_FILTER, name=FESTIVAL_NAME)
换节日：把刚结束的节日加进 PREV（gt=它的 FINAL 回归目录，daily=它的日报模块名，d0=开场），最老的可以删；新模块名记得进 LINE，没进的会显示在「未归线」。
失败只打日志、原样返回 html（不拖垮日报）。
"""
import importlib, json, os, sys
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "_placement_line_cache.json")
KB = r"C:\ADHD_agent\KB\产出-数据分析"
# 对比节日：(名字, FINAL 回归目录, 日报模块, 开场北京时间, 结束北京时间)
PREV = [("万圣", "X3_万圣_整体回归_20261109", "x3_halloween_daily", "2026-10-16 08:00:00", "2026-11-07 08:00:00"),
        ("周年", "X3_周年庆_整体回归_20261008", "x3_anniversary_daily", "2026-09-04 08:00:00", "2026-10-05 08:00:00")]
LINE = {
    "开箱豪礼连锁": "英雄线·开箱", "钥匙锚点": "英雄线·开箱", "福箱通行证": "英雄线·开箱",
    "万圣福箱·连锁": "英雄线·开箱", "万圣福箱·钥匙锚点": "英雄线·开箱", "黑五福箱·连锁": "英雄线·开箱", "黑五福箱·钥匙锚点": "英雄线·开箱",
    "弹珠直购连锁": "英雄线·第二抽奖", "星光巡演BP": "英雄线·第二抽奖", "弹珠锚点": "英雄线·第二抽奖",
    "阿迪娜弹弹乐·连锁": "英雄线·第二抽奖", "阿迪娜弹弹乐·锚点": "英雄线·第二抽奖", "星光集结": "英雄线·第二抽奖",
    "星璃老虎机·连锁": "英雄线·第二抽奖", "星璃老虎机通行证": "英雄线·第二抽奖",
    "挖孔寻宝": "海妖线·挖孔", "深渊探宝(挖孔)": "海妖线·挖孔", "深渊探宝通行证": "海妖线·挖孔",
    "皮肤礼包": "外显直售", "万圣魔女典藏(哈妮)": "外显直售", "亡灵花祭典藏(露娜)": "外显直售", "万圣魔女·哈妮(CP644)": "外显直售",
    "万圣之约": "外显直售", "黑天鹅典藏(克里斯塔尔)": "外显直售", "秋林宁芙典藏(爱莉希雅)": "外显直售", "黑金至尊直购": "外显直售", "黑五之约": "外显直售",
    "万圣预购": "主城线", "黑五预购": "主城线", "寻宝豪礼阶梯": "主城线", "寻宝门票特惠": "主城线", "寻宝券锚点": "主城线", "拜访礼包": "主城线", "装饰礼包": "主城线",
    "黑五省省卡": "行军线",
    "3735黑五特惠": "专属商店(混合)", "黑金鉴藏册": "集卡册",
    "船长的酒窖(猜酒杯)": "猜酒杯线", "船长的酒窖·朗姆酒券锚点": "猜酒杯线", "猜酒杯通行证": "猜酒杯线",
    "巡游通行证": "大富翁线", "大富翁成就礼包": "大富翁线", "大富翁罗盘连锁": "大富翁线", "存钱罐": "大富翁线", "航海抽奖券": "大富翁线",
    "巡航通行证": "大富翁线", "航海之路·成就礼包": "大富翁线", "航海之路·罗盘连锁": "大富翁线", "航海之路·存钱罐": "大富翁线", "航海之路·抽奖券": "大富翁线",
    "每日礼包": "货架", "万圣每日礼包": "货架", "黑五每日礼包": "货架", "限时抢购": "货架", "许愿池": "货架", "节日周卡": "货架", "扭蛋券礼包": "货架", "万圣扭蛋机": "货架",
    # ---- 2026-12-21 圣诞模块归线（x3_xmas_daily.XM_OVERRIDE 的模块名；见 _自动更新维护_20261221_圣诞\README.md）----
    "圣诞福箱·连锁": "英雄线·开箱", "圣诞福箱·钥匙锚点": "英雄线·开箱",
    "星辉礼堡": "英雄线·第二抽奖", "典藏返场·纪念币礼包": "英雄线·第二抽奖",
    "极地冰海(挖孔)": "海妖线·挖孔", "极地冰海通行证": "海妖线·挖孔",
    "糖杖小红帽典藏(弗莱彻)": "外显直售", "圣夜松翠换装(凌霜)": "外显直售", "冰蓝银霜换装(爱莉希雅)": "外显直售", "圣诞之约": "外显直售",
    "圣诞预购": "主城线",
    "圣夜永冬鉴藏册": "集卡册", "圣夜纪念册S1": "集卡册", "圣夜纪念令": "集卡册",
    "船长的酒窖·成就礼包": "猜酒杯线", "船长的酒窖·通行证": "猜酒杯线", "船长的酒窖·侍酒师特权": "猜酒杯线",
    "船长的酒窖·酒券每日补给": "猜酒杯线", "船长的酒窖·断档补给车": "猜酒杯线",
    "圣夜猎雪·连锁": "大富翁线", "圣夜猎雪·成就礼包": "大富翁线", "圣夜通行证": "大富翁线",
    "圣诞每日礼包": "货架", "双倍券礼包": "货架", "圣诞幸运转盘": "货架",
    "圣诞礼物工坊": "工坊线", "工坊战令": "工坊线",
    "钓鱼大师": "钓鱼线", "钓鱼大师(圣诞)·鱼竿链": "钓鱼线", "钓鱼大师(圣诞)·成就礼包": "钓鱼线",
    "钓鱼大师·鱼饵(节日/常驻共用)": "钓鱼线", "钓鱼大师·存钱罐(节日/常驻共用)": "钓鱼线", "钓鱼大师·战令(节日/常驻共用)": "钓鱼线",
    "圣夜截击·炮手特权": "打飞艇线", "圣夜截击·炮弹补给": "打飞艇线", "圣夜截击·活动福箱连锁": "打飞艇线",
    "截击通行证": "打飞艇线", "截击通行证·圣夜喝彩": "打飞艇线",
}
ORDER = ["英雄线·开箱", "英雄线·第二抽奖", "海妖线·挖孔", "外显直售", "主城线", "行军线", "集卡册", "专属商店(混合)", "猜酒杯线", "大富翁线",
         "工坊线", "钓鱼线", "打飞艇线", "货架"]


def _fmt(ts): return ts.strftime("%Y-%m-%d %H:%M:%S")


def lines_window(query, pack_module, server_filter, t0, t1):
    """返回 {"payers":总付费人数, "fest":节日收入, "lines":{线:{u,rev}}, "unlined":[模块]}"""
    case = "CASE o.iap_id " + " ".join(f"WHEN '{k}' THEN '{LINE.get(v, '未归线:' + v)}'" for k, v in pack_module.items()) + " END"
    p0 = (datetime.strptime(t0, "%Y-%m-%d %H:%M:%S") - timedelta(days=1)).strftime("%Y-%m-%d")
    p1 = (datetime.strptime(t1, "%Y-%m-%d %H:%M:%S") + timedelta(days=1)).strftime("%Y-%m-%d")
    base = (f"FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge > 0 AND o.partition_date BETWEEN '{p0}' AND '{p1}' "
            f"AND o.created_at >= TIMESTAMP '{t0}' AND o.created_at < TIMESTAMP '{t1}' {server_filter}")
    tot = query(f"SELECT count(distinct o.user_id) payers {base}", 10)
    rows = query(f"SELECT ln, count(distinct uid) u, round(sum(r),0) rev FROM (SELECT {case} ln, o.user_id uid, o.pay_price r {base}) t "
                 f"WHERE ln IS NOT NULL GROUP BY ln", 200)
    assert len(rows) < 200
    return {"payers": int(tot[0]["payers"] or 0), "fest": sum(float(r["rev"] or 0) for r in rows),
            "lines": {r["ln"]: {"u": int(r["u"]), "rev": float(r["rev"] or 0)} for r in rows},
            "unlined": sorted({v for v in pack_module.values() if v not in LINE}),
            "mods": {ln: sorted({v for v in pack_module.values() if LINE.get(v) == ln}) for ln in set(LINE.values())}}


def prev_window(query, hours):
    try:
        cache = json.load(open(CACHE, encoding="utf-8"))
    except Exception:
        cache = {}
    out, dirty = {}, False
    for name, gtdir, daily, d0, end in PREV:
        key = f"{name}|{hours}"
        if key not in cache:
            sys.path.insert(0, HERE)
            m = importlib.import_module(daily)
            pm = json.load(open(os.path.join(KB, gtdir, "gt.json"), encoding="utf-8"))["pack_module"]
            t1 = min(datetime.strptime(d0, "%Y-%m-%d %H:%M:%S") + timedelta(hours=hours), datetime.strptime(end, "%Y-%m-%d %H:%M:%S"))
            cache[key] = lines_window(query, pm, m.SERVER_FILTER, d0, _fmt(t1)); dirty = True
        out[name] = cache[key]
    if dirty:
        json.dump(cache, open(CACHE + ".tmp", "w", encoding="utf-8"), ensure_ascii=False); os.replace(CACHE + ".tmp", CACHE)
    return out


def _m(d, ln):
    r = d["lines"].get(ln); P = d["payers"] or 1
    return None if not r else dict(rev=r["rev"], arpu=r["rev"] / P, pr=100 * r["u"] / P, arppu=r["rev"] / max(r["u"], 1))


def _tc(d, cols):   # 合计行只给当期上色（用户 11-19）
    if d is not cols[0][1]: return ""
    a = d['fest'] / max(d['payers'], 1); r = cols[1][1]; b = r['fest'] / max(r['payers'], 1)
    x = a / b - 1 if b else 0
    return "color:#ef4444" if x >= 0.05 else ("color:#22c55e" if x <= -0.10 else "")


def render(cur, prev, name, hours, t1_ts, cur_mods=None):
    cur_mods = cur_mods or {}
    cols = [(name, cur)] + [(n, prev[n]) for n, *_ in PREV]
    hdr = "".join(f"<th colspan=3>{n}</th>" for n, _ in cols)
    sub = "".join("<th>收入</th><th>付费率</th><th>ARPU</th>" for _ in cols)
    tr = ""
    lines = [ln for ln in ORDER if any(_m(d, ln) for _, d in cols)] + sorted({k for _, d in cols for k in d["lines"] if k not in ORDER})
    ref = PREV[0][0]
    for ln in lines:
        tds = ""
        for i, (n, d) in enumerate(cols):
            v = _m(d, ln)
            if not v:
                tds += "<td colspan=3 style='color:#6b7280;text-align:center'>无</td>"; continue
            col = ""
            if i == 0:
                r = _m(prev[ref], ln)
                d = (v["arpu"] / r["arpu"] - 1) if r and r["arpu"] else 0   # 用户 11-19：涨 ≥5% 标红、跌 ≥10% 标绿
                col = ";color:#ef4444" if d >= 0.05 else (";color:#22c55e" if d <= -0.10 else "")
            tds += (f"<td align=right>${v['rev']:,.0f}</td><td align=right>{v['pr']:.1f}%</td>"
                    f"<td align=right style='font-weight:700{col}'>${v['arpu']:.2f}</td>")
        lab = "".join(f"<div style='font-size:11px;color:#60a5fa'>{n}：{'、'.join(d.get('mods', {}).get(ln, [])) or '—'}</div>" for n, d in cols)
        tr += f"<tr><td>{ln}{lab}</td>{tds}</tr>"
    tot = "".join(f"<td align=right><b>${d['fest']:,.0f}</b></td><td align=right style='color:#9ca3af'>{d['payers']:,}人</td>"
                  f"<td align=right style='{_tc(d, cols)}'><b>${d['fest'] / max(d['payers'], 1):.2f}</b></td>" for _, d in cols)
    unl = cur.get("unlined") or []
    return (f'<div class="section"><div class="section-title">外显投放线收入：{name} vs 近两节日（同期 开场后 {hours}h）</div>'
            f"<div style='font-size:12.5px;color:#9ca3af;margin:4px 0 10px'>收入＝节日付费件 pay_price；ARPU / 付费率分母＝窗口内该服段总付费人数；"
            f"{name} 数据到 {t1_ts[5:16]} 北京，对比节日各取开场后同样 {hours} 小时。{name} 的 ARPU 颜色按对{ref}判：涨 ≥5% 红、跌 ≥10% 绿；线名下蓝字＝本节日这条线对应的活动。"
            f"「无」＝该期这段时间还没开这条线。私密累充是奖励不单列。{'未归线模块：' + '、'.join(unl) if unl else ''}</div>"
            f"<table style='border-collapse:collapse;font-size:13px' cellpadding='5'><tr style='color:#9ca3af'><th rowspan=2 align=left>投放线</th>{hdr}</tr>"
            f"<tr style='color:#9ca3af'>{sub}</tr>{tr}<tr style='border-top:1px solid #374151'><td><b>节日合计</b></td>{tot}</tr></table></div>")


def inject_placement(html, query, d0_ts, end_ts, pack_module, server_filter, name, now=None):
    try:
        now = now or datetime.now()   # 本机＝北京时间
        d0 = datetime.strptime(d0_ts, "%Y-%m-%d %H:%M:%S")
        t1 = min(now, datetime.strptime(end_ts, "%Y-%m-%d %H:%M:%S"))
        h = int((t1 - d0).total_seconds() // 3600)
        if h < 6:
            return html
        hp = h // 6 * 6
        t1_ts = _fmt(d0 + timedelta(hours=hp))
        cur = lines_window(query, pack_module, server_filter, d0_ts, t1_ts)
        block = render(cur, prev_window(query, hp), name, hp, t1_ts, {v: LINE[v] for v in set(pack_module.values()) if v in LINE})
        k = html.find('<div class="section-title">关注点</div>')
        i = html.rfind('<div class="section">', 0, k) if k > 0 else -1
        if i > 0:
            return html[:i] + block + html[i:]
        return html.replace('<div class="footer">', block + '<div class="footer">', 1)
    except Exception as e:
        print(f"[placement_line] 跳过: {e}")
        return html


if __name__ == "__main__":   # 自测：python -X utf8 _placement_line.py → 用黑五日报配置出一份独立 HTML
    sys.path.insert(0, HERE); sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
    import x3_blackfriday_daily as m
    _, pm = m.load_festival_packs()
    shell = '<html><body style="background:#0f172a;color:#e5e7eb;font-family:Microsoft YaHei"><div class="footer"></div></body></html>'
    out = inject_placement(shell, m.query, m.LAUNCH_TS, m.FESTIVAL_END_TS, pm, m.SERVER_FILTER, m.FESTIVAL_NAME)
    p = os.path.join(os.environ.get("TEMP", HERE), "placement_selftest.html")
    open(p, "w", encoding="utf-8").write(out); print(p, len(out), "[placement_line]" not in out)
