#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 D7 CSV 生成自包含 HTML 回归报告。"""

from __future__ import annotations

import csv
import html
from pathlib import Path
from string import Template


ROOT = Path(__file__).resolve().parent
OLD_ROOT = ROOT.parent / "X3_纪念卡航海尼罗收入_20260824"


def read_csv(name: str, root: Path = ROOT) -> list[dict[str, str]]:
    with (root / name).open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def f(row: dict, key: str) -> float:
    value = row.get(key, "")
    return float(value) if value not in (None, "") else 0.0


def money(value: float) -> str:
    return f"${value:,.2f}"


def pct(value: float, sign: bool = False) -> str:
    return f"{value:+.1f}%" if sign else f"{value:.1f}%"


def sparkline(values: list[float], color: str, baseline: float | None = None) -> str:
    width, height, pad = 520, 150, 18
    candidates = list(values) + ([baseline] if baseline is not None else [])
    top = max(candidates) * 1.08 if max(candidates) else 1
    bottom = 0
    points = []
    for i, value in enumerate(values):
        x = pad + i * (width - 2 * pad) / max(len(values) - 1, 1)
        y = height - pad - (value - bottom) / (top - bottom) * (height - 2 * pad)
        points.append((x, y))
    path = " ".join(("M" if i == 0 else "L") + f" {x:.1f} {y:.1f}" for i, (x, y) in enumerate(points))
    circles = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{color}"/>' for x, y in points)
    baseline_svg = ""
    if baseline is not None:
        y = height - pad - baseline / top * (height - 2 * pad)
        baseline_svg = f'<line x1="{pad}" y1="{y:.1f}" x2="{width-pad}" y2="{y:.1f}" stroke="#94a3b8" stroke-dasharray="6 5"/><text x="{width-pad}" y="{y-6:.1f}" text-anchor="end" fill="#64748b" font-size="11">上线前日均 {money(baseline)}</text>'
    labels = "".join(f'<text x="{x:.1f}" y="{height-2}" text-anchor="middle" fill="#64748b" font-size="10">D{i+1}</text>' for i, (x, _) in enumerate(points))
    return f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="七日收入走势">{baseline_svg}<path d="{path}" fill="none" stroke="{color}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>{circles}{labels}</svg>'


def rows_by(rows: list[dict], **conditions) -> list[dict]:
    return [r for r in rows if all(r.get(k) == str(v) for k, v in conditions.items())]


daily = read_csv("自然日收入.csv")
pay7 = read_csv("付费三指标_D7.csv")
pay3 = read_csv("付费三指标_D3复核.csv")
cards = read_csv("卡片生命周期_D7.csv")
depth7 = read_csv("玩家7天总深度.csv")
super_cards = read_csv("超R卡片深度.csv")
super_pay = read_csv("超R付费.csv")
nile_lifecycle = read_csv("尼罗生命周期模块拆分_D7.csv")
overlap = read_csv("尼罗D7付费重合.csv")
upgrades = read_csv("升级深度_D7.csv")
ui = read_csv("UI兴趣代理_D7.csv")
old_super = read_csv("超R新老卡D3累计深度.csv", OLD_ROOT)


def sum_daily(activity: str, start: str, end: str, module: str | None = None) -> float:
    return sum(
        f(r, "revenue_usd")
        for r in daily
        if r["activity"] == activity
        and start <= r["natural_date"] <= end
        and (module is None or r["module_part"] == module)
    )


voy_pre = sum_daily("航海之路", "2026-08-10", "2026-08-19")
voy_post = sum_daily("航海之路", "2026-08-21", "2026-08-27")
nile_pre = sum_daily("尼罗整模块", "2026-08-11", "2026-08-20")
nile_post = sum_daily("尼罗整模块", "2026-08-21", "2026-08-27")
nile_core = sum_daily("尼罗整模块", "2026-08-21", "2026-08-27", "原有主模块")
nile_child = sum_daily("尼罗整模块", "2026-08-21", "2026-08-27", "航海纪念卡子模块")

voy_pre_avg, voy_post_avg = voy_pre / 10, voy_post / 7
nile_pre_avg, nile_post_avg = nile_pre / 10, nile_post / 7
nile_core_avg, nile_child_avg = nile_core / 7, nile_child / 7
voy_lift = (voy_post_avg / voy_pre_avg - 1) * 100
nile_lift = (nile_post_avg / nile_pre_avg - 1) * 100
core_lift = (nile_core_avg / nile_pre_avg - 1) * 100

voy_daily = [sum_daily("航海之路", d, d) for d in [f"2026-08-{x:02d}" for x in range(21, 28)]]
nile_daily = [sum_daily("尼罗整模块", d, d) for d in [f"2026-08-{x:02d}" for x in range(21, 28)]]

pay7_cum = {r["activity"]: r for r in pay7 if "累计" in r["window"]}
pay3_cum = {r["activity"]: r for r in pay3 if "累计" in r["window"]}

voy_d5_new = rows_by(cards, activity="航海之路", version_cohort="新服有新卡", lifecycle_day="D5")[0]
voy_d5_old = rows_by(cards, activity="航海之路", version_cohort="老服无新卡", lifecycle_day="D5")[0]
nile_d7_new = rows_by(cards, activity="尼罗航海", version_cohort="新服有新卡", lifecycle_day="D7")[0]
nile_d7_old = rows_by(cards, activity="尼罗航海", version_cohort="老服无新卡", lifecycle_day="D7")[0]
voy_d3_new = rows_by(cards, activity="航海之路", version_cohort="新服有新卡", lifecycle_day="D3")[0]
nile_d3_new = rows_by(cards, activity="尼罗航海", version_cohort="新服有新卡", lifecycle_day="D3")[0]

voy_depth7_new = rows_by(depth7, activity="航海之路", version_cohort="新服有新卡")[0]
voy_depth7_old = rows_by(depth7, activity="航海之路", version_cohort="老服无新卡")[0]
nile_depth7_new = rows_by(depth7, activity="尼罗航海", version_cohort="新服有新卡")[0]
nile_depth7_old = rows_by(depth7, activity="尼罗航海", version_cohort="老服无新卡")[0]

voy_depth_player_ratio = f(voy_depth7_new, "avg_copies_per_participant") / f(voy_depth7_old, "avg_copies_per_participant")
nile_depth_player_ratio = f(nile_depth7_new, "avg_copies_per_participant") / f(nile_depth7_old, "avg_copies_per_participant")
voy_depth_owner_lift = (f(voy_depth7_new, "avg_copies_per_owner") / f(voy_depth7_old, "avg_copies_per_owner") - 1) * 100
nile_depth_owner_lift = (f(nile_depth7_new, "avg_copies_per_owner") / f(nile_depth7_old, "avg_copies_per_owner") - 1) * 100

voy_upgrade = rows_by(upgrades, activity="航海之路")[0]
nile_upgrade = rows_by(upgrades, activity="尼罗航海")[0]
voy_ui = rows_by(ui, card_id="89")[0]
nile_ui = rows_by(ui, card_id="88")[0]

voy_super_d3 = rows_by(super_cards, activity="航海之路", lifecycle_day="D3")[0]
voy_super_d5 = rows_by(super_cards, activity="航海之路", lifecycle_day="D5")[0]
nile_super_d3 = rows_by(super_cards, activity="尼罗航海", lifecycle_day="D3")[0]
nile_super_d7 = rows_by(super_cards, activity="尼罗航海", lifecycle_day="D7")[0]
voy_old_super_d3 = rows_by(old_super, activity="航海之路", version_cohort="老服无新卡")[0]
nile_old_super_d3 = rows_by(old_super, activity="尼罗航海", version_cohort="老服无新卡")[0]

voy_super_pay_d5 = rows_by(super_pay, activity="航海之路", version_cohort="新服有新卡", lifecycle_day="D5")[0]
voy_old_super_pay_d5 = rows_by(super_pay, activity="航海之路", version_cohort="老服无新卡", lifecycle_day="D5")[0]
nile_super_pay_d7 = rows_by(super_pay, activity="尼罗航海", version_cohort="新服有新卡", lifecycle_day="D7")[0]
nile_old_super_pay_d7 = rows_by(super_pay, activity="尼罗航海", version_cohort="老服无新卡", lifecycle_day="D7")[0]

overlap_map = {r["payer_segment"]: r for r in overlap}
child_payers = f(overlap_map["两模块都买"], "payers") + f(overlap_map["只买纪念卡子模块"], "payers")
child_only_share = f(overlap_map["只买纪念卡子模块"], "payers") / child_payers * 100


def acquisition_rows(activity: str, max_day: int) -> str:
    result = []
    for day in range(1, max_day + 1):
        new = rows_by(cards, activity=activity, version_cohort="新服有新卡", lifecycle_day=f"D{day}")[0]
        old = rows_by(cards, activity=activity, version_cohort="老服无新卡", lifecycle_day=f"D{day}")[0]
        new_rate, old_rate = f(new, "cumulative_acquisition_rate_pct"), f(old, "cumulative_acquisition_rate_pct")
        scale = max(new_rate, old_rate, 0.1)
        result.append(
            f'<div class="bar-row"><div class="day">D{day}</div><div class="bar-pair">'
            f'<div class="track"><span class="bar new" style="width:{new_rate/scale*100:.1f}%"></span><b>{new_rate:.2f}% 新</b></div>'
            f'<div class="track"><span class="bar old" style="width:{old_rate/scale*100:.1f}%"></span><b>{old_rate:.2f}% 旧</b></div>'
            '</div></div>'
        )
    return "".join(result)


def nile_split_rows() -> str:
    result = []
    for day in range(1, 8):
        core = rows_by(nile_lifecycle, version_cohort="新服有新卡", lifecycle_day=f"D{day}", module_part="原有尼罗主模块")[0]
        child = rows_by(nile_lifecycle, version_cohort="新服有新卡", lifecycle_day=f"D{day}", module_part="航海纪念卡子模块")[0]
        old = rows_by(nile_lifecycle, version_cohort="老服无新卡", lifecycle_day=f"D{day}", module_part="原有尼罗主模块")[0]
        core_v, child_v, old_v = f(core, "avg_revenue_per_server"), f(child, "avg_revenue_per_server"), f(old, "avg_revenue_per_server")
        scale = max(core_v + child_v, old_v, 1)
        result.append(
            f'<div class="split-row"><div class="day">D{day}</div><div class="split-track">'
            f'<span class="seg core" style="width:{core_v/scale*100:.1f}%"></span>'
            f'<span class="seg child" style="width:{child_v/scale*100:.1f}%"></span>'
            f'</div><div class="split-num">新 {money(core_v+child_v)} / 服<br><small>旧主模块 {money(old_v)}</small></div></div>'
        )
    return "".join(result)


def card_table_rows(activity: str, max_day: int) -> str:
    rows = []
    for day in range(1, max_day + 1):
        new = rows_by(cards, activity=activity, version_cohort="新服有新卡", lifecycle_day=f"D{day}")[0]
        old = rows_by(cards, activity=activity, version_cohort="老服无新卡", lifecycle_day=f"D{day}")[0]
        rows.append(
            "<tr>"
            f"<td>D{day}</td><td>{new['available_servers']}</td>"
            f"<td>{f(new,'cumulative_acquisition_rate_pct'):.2f}%</td><td>{f(old,'cumulative_acquisition_rate_pct'):.2f}%</td>"
            f"<td>{f(new,'cumulative_avg_depth'):.2f}</td><td>{f(old,'cumulative_avg_depth'):.2f}</td>"
            "</tr>"
        )
    return "".join(rows)


def fixed_depth_rows() -> str:
    result = []
    for activity in ("航海之路", "尼罗航海"):
        for version in ("新服有新卡", "老服无新卡"):
            row = rows_by(depth7, activity=activity, version_cohort=version)[0]
            result.append(
                "<tr>"
                f"<td>{activity}</td><td>{version}</td><td>{row['available_servers']}</td>"
                f"<td>{row['participant_players']}</td><td>{f(row,'acquisition_rate_pct'):.2f}%</td>"
                f"<td>{f(row,'total_copies'):.0f}</td><td>{f(row,'avg_copies_per_participant'):.3f}</td>"
                f"<td>{f(row,'avg_copies_per_owner'):.3f}</td><td>{f(row,'owner_p90_copies'):.2f}</td>"
                f"<td>{f(row,'max_copies'):.0f}</td><td>{row['depth_10_plus_players']}</td>"
                "</tr>"
            )
    return "".join(result)


template = Template(r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>X3 纪念卡版本效果回归 · D7</title>
<style>
:root{--ink:#172033;--muted:#64748b;--line:#dbe4ef;--paper:#f4f7fb;--card:#fff;--blue:#2563eb;--cyan:#0891b2;--green:#0f9f6e;--orange:#e8791f;--red:#d14343;--violet:#7c3aed}
*{box-sizing:border-box} body{margin:0;background:var(--paper);color:var(--ink);font-family:"Microsoft YaHei","PingFang SC",system-ui,sans-serif;line-height:1.65;font-size:16px}
.shell{max-width:1220px;margin:auto;padding:36px 28px 72px}.hero{background:linear-gradient(135deg,#10233f,#173b68 55%,#0e7490);color:white;border-radius:26px;padding:38px 42px;box-shadow:0 22px 60px #10233f25}
.eyebrow{font-size:13px;letter-spacing:.16em;text-transform:uppercase;color:#bae6fd}.hero h1{font-size:38px;line-height:1.22;margin:8px 0 12px}.hero p{max-width:920px;color:#dbeafe;margin:0}.hero .verdict{margin-top:24px;background:#ffffff12;border:1px solid #ffffff24;border-radius:18px;padding:18px 22px;font-size:20px;font-weight:700}.jump{display:inline-block;margin-left:8px;font-size:13px;font-weight:700;color:var(--blue);text-decoration:none}.hero .jump{color:#bae6fd}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin:20px 0}.kpi,.panel{background:var(--card);border:1px solid var(--line);border-radius:20px;box-shadow:0 8px 28px #3341550b}.kpi{padding:21px}.kpi .label{font-size:13px;color:var(--muted)}.kpi .value{font-size:30px;font-weight:800;margin:2px 0}.kpi .delta{font-size:14px}.good{color:var(--green)}.warn{color:var(--orange)}.bad{color:var(--red)}
nav{position:sticky;top:10px;z-index:3;margin:22px 0;display:flex;gap:8px;flex-wrap:wrap;background:#ffffffee;backdrop-filter:blur(10px);padding:10px;border:1px solid var(--line);border-radius:16px}nav a{color:#334155;text-decoration:none;padding:7px 12px;border-radius:10px;font-size:14px}nav a:hover{background:#eaf2ff;color:var(--blue)}
section{margin-top:30px}.section-head{display:flex;align-items:end;justify-content:space-between;margin-bottom:12px}.section-head h2{font-size:26px;margin:0}.section-head p{margin:0;color:var(--muted);font-size:14px}.panel{padding:24px}.grid2{display:grid;grid-template-columns:1fr 1fr;gap:18px}.conclusion{border-left:5px solid var(--blue);background:#eff6ff;border-radius:14px;padding:15px 17px;margin:14px 0}.conclusion.warnbox{border-color:var(--orange);background:#fff7ed}.conclusion.badbox{border-color:var(--red);background:#fff1f2}.conclusion strong{display:block;margin-bottom:4px}
table{width:100%;border-collapse:collapse;font-size:14px}th{text-align:left;color:#475569;background:#f8fafc}th,td{padding:10px 11px;border-bottom:1px solid #e5edf5}td.num{text-align:right;font-variant-numeric:tabular-nums}.tag{display:inline-block;padding:3px 8px;border-radius:999px;font-size:12px;font-weight:700}.tag.green{background:#dcfce7;color:#15803d}.tag.orange{background:#ffedd5;color:#c2410c}.tag.red{background:#fee2e2;color:#b91c1c}.tag.blue{background:#dbeafe;color:#1d4ed8}
.spark h3{margin:0 0 6px}.spark svg{width:100%;display:block}.mini-note{font-size:13px;color:var(--muted)}
.bar-row,.split-row{display:grid;grid-template-columns:38px 1fr;gap:10px;align-items:center;margin:10px 0}.bar-pair{display:grid;gap:5px}.track{height:23px;background:#edf2f7;border-radius:8px;overflow:hidden;position:relative}.bar{position:absolute;left:0;top:0;height:100%;opacity:.55}.bar.new{background:var(--blue)}.bar.old{background:#94a3b8}.track b{position:relative;z-index:1;font-size:12px;padding-left:8px;line-height:23px}.day{font-weight:800;color:#475569}.split-row{grid-template-columns:38px 1fr 145px}.split-track{height:25px;border-radius:8px;background:#edf2f7;overflow:hidden;display:flex}.seg{height:100%}.seg.core{background:#f59e0b}.seg.child{background:#06b6d4}.split-num{font-size:13px;line-height:1.3}.legend{display:flex;gap:14px;font-size:13px;color:var(--muted);margin:8px 0}.dot{width:10px;height:10px;border-radius:3px;display:inline-block;margin-right:4px}
.logic{display:grid;grid-template-columns:1fr auto 1fr auto 1fr;gap:12px;align-items:center;text-align:center;margin:18px 0}.logic .node{border:1px solid var(--line);border-radius:16px;padding:16px;background:#fff}.logic .arrow{font-size:24px;color:#94a3b8}.node b{font-size:22px;display:block}.foot{margin-top:34px;color:var(--muted);font-size:13px}.callout-list{display:grid;gap:10px}.callout{padding:13px 15px;border-radius:13px;background:#f8fafc;border:1px solid var(--line)}
@media(max-width:900px){.kpis{grid-template-columns:1fr 1fr}.grid2{grid-template-columns:1fr}.hero h1{font-size:31px}.logic{grid-template-columns:1fr}.logic .arrow{transform:rotate(90deg)}}
@media(max-width:560px){.shell{padding:18px 12px 48px}.hero{padding:26px 22px}.kpis{grid-template-columns:1fr}.split-row{grid-template-columns:32px 1fr}.split-num{grid-column:2}}
</style>
</head>
<body><main class="shell">
<header class="hero"><div class="eyebrow">X3 · Memorial Card Regression · D7</div><h1>纪念卡版本效果回归</h1><p>延续 2026-08-24 的 3 天版口径，收入扩到 8/21–8/27 七个完整自然日；卡片深度按完整生命周期日复核，航海跑到 D5、尼罗跑到 D7。</p><div class="verdict">[关注] 覆盖提升已坐实，但 3 日收入红利没有完整续航：航海仍净增，尼罗整模块转负。<a class="jump" href="#revenue">看收入证据 →</a><a class="jump" href="#cards">看覆盖证据 →</a></div></header>

<div class="kpis">
<div class="kpi"><div class="label">航海之路 · D7 日均</div><div class="value">$voy_post_avg</div><div class="delta good">较上线前 $voy_lift</div></div>
<div class="kpi"><div class="label">尼罗整模块 · D7 日均</div><div class="value">$nile_post_avg</div><div class="delta bad">较上线前 $nile_lift</div></div>
<div class="kpi"><div class="label">航海新卡 · D5 获取率</div><div class="value">$voy_d5_rate</div><div class="delta good">旧卡同期 $voy_old_d5_rate</div></div>
<div class="kpi"><div class="label">尼罗新卡 · D7 获取率</div><div class="value">$nile_d7_rate</div><div class="delta good">旧卡同期 $nile_old_d7_rate</div></div>
</div>

<nav><a href="#verdict">结论变化</a><a href="#revenue">收入续航</a><a href="#nile">尼罗挤压</a><a href="#cards">覆盖与深度</a><a href="#super">超R</a><a href="#upgrade">升级与界面</a><a href="#actions">动作建议</a><a href="#scope">口径</a></nav>

<section id="verdict"><div class="section-head"><h2>01 · 3 天判断到 7 天判断</h2><p>D3=2026-08-21–08-23；D7=2026-08-21–08-27；服段沿用各模块新卡服</p></div><div class="panel">
<div class="conclusion badbox"><strong>收入结论发生实质变化</strong>航海日均提升从 +52.0% 收敛到 $voy_lift；尼罗整模块从 +13.0% 反转到 $nile_lift。在本次描述性对比中，尼罗不能再写成净增；该变化不能单独归因于纪念卡改动。<a class="jump" href="#revenue">看 7 日流水 →</a></div>
<table><thead><tr><th>判断项</th><th>3 天版</th><th>7 天版</th><th>判词</th></tr></thead><tbody>
<tr><td>航海之路日均收入</td><td>+52.0%</td><td>$voy_lift</td><td><span class="tag orange">净增保留，幅度回落</span></td></tr>
<tr><td>尼罗整模块日均收入</td><td>+13.0%</td><td>$nile_lift</td><td><span class="tag red">由正转负</span></td></tr>
<tr><td>航海 D3 新卡获取率</td><td>12.18%</td><td>$voy_d3_rate</td><td><span class="tag green">覆盖结论稳定</span></td></tr>
<tr><td>尼罗 D3 新卡获取率</td><td>21.18%</td><td>$nile_d3_rate</td><td><span class="tag green">覆盖结论稳定</span></td></tr>
<tr><td>航海超R D3 持卡深度</td><td>8.75 张 / 4人</td><td>$voy_super_d3_depth 张 / $voy_super_d3_owners人</td><td><span class="tag orange">方向保留，幅度收敛</span></td></tr>
<tr><td>尼罗超R D3 持卡深度</td><td>5.00 张 / 1人</td><td>$nile_super_d3_depth 张 / $nile_super_d3_owners人</td><td><span class="tag orange">仍是小样本</span></td></tr>
</tbody></table></div></section>

<section id="revenue"><div class="section-head"><h2>02 · 收入续航</h2><p>收入窗 2026-08-21–08-27；首实例服：航海 2700–2730，尼罗 2660–2700</p></div><div class="grid2">
<div class="panel spark"><h3>航海之路</h3><div class="mini-note">D7 累计 $voy_post_total，日均 $voy_post_avg；基线=2026-08-10–08-19 的 10 日均 $voy_pre_avg。窗口时长与服批次不同，仅作趋势参照。</div><div class="conclusion"><strong>[有效但衰减] 仍高于基线 14.4%</strong>D1 冲高后快速回落，D5 出现第二个售卖峰。它有净增，但不应继续用前三天 +52% 代表整窗效果。<a class="jump" href="#scope">看比较边界 →</a></div>$voy_spark</div>
<div class="panel spark"><h3>尼罗整模块</h3><div class="mini-note">D7 累计 $nile_post_total，日均 $nile_post_avg；基线=2026-08-11–08-20 的 10 日均 $nile_pre_avg。窗口时长与服批次不同，仅作趋势参照。</div><div class="conclusion badbox"><strong>[未达成] 整模块日均低于基线 12.7%</strong>子模块记账流水没有覆盖原有主模块下滑，3 天版的正向判断被 D4–D7 数据推翻。<a class="jump" href="#nile">看模块拆分 →</a></div>$nile_spark</div>
</div>
<div class="panel" style="margin-top:18px"><div class="logic"><div class="node"><span>原主模块日均</span><b class="bad">$nile_core_avg</b><small>较基线 $core_lift</small></div><div class="arrow">+</div><div class="node"><span>纪念卡子模块日均</span><b class="good">$nile_child_avg</b><small>独立记账流水</small></div><div class="arrow">=</div><div class="node"><span>尼罗整模块日均</span><b>$nile_post_avg</b><small>仍低于基线 $nile_shortfall / 日</small></div></div></div>
</section>

<section id="nile"><div class="section-head"><h2>03 · 尼罗主模块挤压</h2><p>固定 cohort：旧服 2440–2490 各自 D1–D7；新服 2660/2670，2026-08-21 08:00–08-28 08:00</p></div><div class="grid2">
<div class="panel"><h3 style="margin-top:0">D1–D7 单服日流水</h3><div class="conclusion badbox"><strong>[异常] 新服原模块 D4–D5 为 0</strong>后两日仅恢复到合计 $$14.49/服，明显低于旧服同生命周期日。<a class="jump" href="#actions">看错峰动作 →</a></div><div class="legend"><span><i class="dot" style="background:#f59e0b"></i>新服原主模块</span><span><i class="dot" style="background:#06b6d4"></i>新服纪念卡子模块</span></div>$nile_split</div>
<div class="panel"><div class="conclusion badbox"><strong>[异常] 原模块没有在 D4–D7 恢复</strong>新 cohort D4–D5 原模块为 0，D6–D7 仅 $$14.49/服；旧版同日仍有 $$124.79 / $$27.48 / $$33.31 / $$38.85 每服。<a class="jump" href="#scope">看 cohort 口径 →</a></div><div class="callout-list"><div class="callout"><b>D7 付费人群</b><br>只买原模块 54 人；两边都买 29 人；只买纪念卡子模块 56 人。</div><div class="callout"><b>子模块的扩圈仍成立</b><br>子模块 85 名买家中，$child_only_share 只买子模块；它不是纯粹把原模块买家搬过去。</div><div class="callout"><b>排期判断不变</b><br>大富翁/纪念卡与开箱分开，仍是当前最稳妥的保护动作。</div></div></div>
</div></section>

<section id="cards"><div class="section-head"><h2>04 · 卡片覆盖与深度</h2><p>生命周期截止 2026-08-28 08:00；航海旧 2520–2670 / 新 2700–2730，尼罗旧 2440–2490 / 新 2660–2700</p></div><div class="grid2">
<div class="panel"><h3 style="margin-top:0">航海 · 获取率（各服开日 D1–D5）</h3><div class="conclusion"><strong>[覆盖坐实] D5 新卡获取率 21.75%</strong>旧卡同期仅 1.79%，但持卡者人均仍只有 1.87 张。<a class="jump" href="#actions">看深度动作 →</a></div>$voy_acq<table><thead><tr><th>日</th><th>新服数</th><th>新卡获取率</th><th>旧卡获取率</th><th>新卡深度</th><th>旧卡深度</th></tr></thead><tbody>$voy_card_rows</tbody></table></div>
<div class="panel"><h3 style="margin-top:0">尼罗 · 获取率（各服开日 D1–D7）</h3><div class="conclusion"><strong>[覆盖坐实] D7 新卡获取率 18.66%</strong>旧卡同期 3.33%，但持卡者人均仍只有 2.00 张。<a class="jump" href="#actions">看深度动作 →</a></div>$nile_acq<table><thead><tr><th>日</th><th>新服数</th><th>新卡获取率</th><th>旧卡获取率</th><th>新卡深度</th><th>旧卡深度</th></tr></thead><tbody>$nile_card_rows</tbody></table></div>
</div>
<div class="conclusion" style="margin-top:18px"><strong>[达到目的] 新版确实把更多人拉进卡片链路</strong>航海 D5 获取率 21.75%（旧 1.79%，12.2 倍），尼罗 D7 18.66%（旧 3.33%，5.6 倍）。持卡者人均仅 1.87 / 2.00 张，说明“覆盖”强于“深挖”。不同生命周期日纳入的滚动服批次不同，不把 D5→D7 的表面波动解释为单 cohort 下滑。<a class="jump" href="#scope">看滚动样本边界 →</a></div>
<div class="panel" style="margin-top:18px"><h3 style="margin-top:0">固定 7 天 · 玩家累计获取总深度</h3><div class="conclusion"><strong>[拉通后] 全体参与玩家的人均总获取显著上升，但主要仍来自扩圈</strong>航海新卡人均 $voy_depth_player_new 张，是旧卡的 $voy_depth_player_ratio 倍；尼罗新卡人均 $nile_depth_player_new 张，是旧卡的 $nile_depth_player_ratio 倍。持卡者人均分别提升 $voy_depth_owner_lift / $nile_depth_owner_lift，明显小于含零玩家口径的增幅；两项新卡都只有 3 名玩家达到 10 张以上。<a class="jump" href="#scope">看固定7天口径 →</a></div><table><thead><tr><th>活动</th><th>版本</th><th>完整7天服</th><th>参与玩家</th><th>获取率</th><th>总张数</th><th>参与者人均</th><th>持卡者人均</th><th>持卡P90</th><th>最高</th><th>10张+</th></tr></thead><tbody>$fixed_depth_rows</tbody></table><div class="mini-note">分母=完整服批内活动参与玩家，未拿卡玩家按 0 张计；资产窗=各服开日后完整 7 天。航海活动实际开放 5 天，D6–D7仅继续观察资产变化。</div><div class="callout" style="margin-top:14px"><b>设计对账｜实际 vs 62张终局</b><br>新卡持卡者7天人均仅航海1.923张、尼罗2.059张；P90仅3.55/3.38张。覆盖目标已明显改善，但实际深度仍远未接近62张终局，需要拆D3/D5/终局阶段靶。</div></div>
</section>

<section id="super"><div class="section-head"><h2>05 · 超R深度</h2><p>各服活动开始前一日 R 快照；观测至 2026-08-28 08:00；服段同 04 章；n&lt;15 标小样本</p></div><div class="grid2">
<div class="panel"><h3 style="margin-top:0">航海：方向继续成立</h3><div class="conclusion"><strong>[有效·小样本] 航海对超R深度有效</strong>D5 仍只有 6 名超R参与，样本不足以把幅度当稳定预测值，但方向比 3 天版更可信。<a class="jump" href="#scope">看样本边界 →</a></div><table><tbody><tr><th>D3 超R参与 / 持卡</th><td>$voy_super_d3_n / $voy_super_d3_owners</td></tr><tr><th>D3 持卡者人均</th><td>$voy_super_d3_depth 张（旧版 $voy_old_super_depth）</td></tr><tr><th>D5 持卡者人均</th><td>$voy_super_d5_depth 张</td></tr></tbody></table></div>
<div class="panel"><h3 style="margin-top:0">尼罗：幅度仍不稳定</h3><div class="conclusion warnbox"><strong>[观察] 尼罗仍由单个超R主导</strong>D7 完整 cohort 只有 1 名超R持卡者，不能外推。保留“可能拉深”的方向，不把它写成已证实的稳定增幅。<a class="jump" href="#scope">看样本边界 →</a></div><table><tbody><tr><th>D3 超R参与 / 持卡</th><td>$nile_super_d3_n / $nile_super_d3_owners</td></tr><tr><th>D3 持卡者人均</th><td>$nile_super_d3_depth 张（旧版 $nile_old_super_depth）</td></tr><tr><th>D7 超R参与 / 持卡</th><td>$nile_super_d7_n / $nile_super_d7_owners</td></tr></tbody></table></div>
</div></section>

<section id="upgrade"><div class="section-head"><h2>06 · 升级与界面兴趣</h2><p>升级=新服各自开日到 2026-08-28 08:00（航海2700–2730、尼罗2660–2700）；UI=2026-08-21–08-27 全服</p></div><div class="grid2">
<div class="panel"><h3 style="margin-top:0">真实升级</h3><div class="conclusion warnbox"><strong>[关注] 升级率有所改善，但 91%+ 仍停在 1 级</strong>航海由 3 天的 5.43% 提高到 8.86%，尼罗由 2.76% 提高到 6.33%；改善来自时间累积，不代表坑深已经跑通。<a class="jump" href="#actions">看下期动作 →</a></div><table><thead><tr><th>卡</th><th>1级人数</th><th>升级人数</th><th>升级率</th><th>最高级</th></tr></thead><tbody><tr><td>航海卡 89</td><td>$voy_level1</td><td>$voy_upgraded</td><td>$voy_upgrade_rate</td><td>$voy_max_level</td></tr><tr><td>尼罗卡 88</td><td>$nile_level1</td><td>$nile_upgraded</td><td>$nile_upgrade_rate</td><td>$nile_max_level</td></tr></tbody></table></div>
<div class="panel"><h3 style="margin-top:0">UI 兴趣代理</h3><div class="conclusion"><strong>[正常] 约 23% 的打开者会尝试附加内容</strong>界面兴趣率与 3 天版基本一致；绝大多数操作发生在锁定态，瓶颈仍在获取/升级条件，而非玩家看不到功能。<a class="jump" href="#scope">看代理指标定义 →</a></div><table><thead><tr><th>卡</th><th>打开人数</th><th>内容操作</th><th>操作率</th><th>锁定态操作</th></tr></thead><tbody><tr><td>航海卡 89</td><td>$voy_ui_open</td><td>$voy_ui_action</td><td>$voy_ui_rate</td><td>$voy_ui_locked</td></tr><tr><td>尼罗卡 88</td><td>$nile_ui_open</td><td>$nile_ui_action</td><td>$nile_ui_rate</td><td>$nile_ui_locked</td></tr></tbody></table></div>
</div></section>

<section id="actions"><div class="section-head"><h2>07 · 下期动作</h2><p>依据 2026-08-21–08-27 D7 结果；适用服段为本轮新卡 cohort</p></div><div class="panel"><div class="callout-list">
<div class="callout"><span class="tag red">P0</span> <b>继续执行错峰：</b>尼罗主模块独占 D1–D3，大富翁/纪念卡 D4–D7 开；不要再与开箱同期开。</div>
<div class="callout"><span class="tag orange">P1</span> <b>优化 D2–D5 深度供给：</b>覆盖已足够，不再加入口曝光；把资源集中到升级节点、可控付费档和中段追赶机制。</div>
<div class="callout"><span class="tag orange">P1</span> <b>把 62 张终局拆成阶段靶：</b>下一期至少明确 D3 / D5 / 终局三档目标，日报用“获取率 + 持卡深度 + 升级率”同时验，不再只看收入。</div>
<div class="callout"><span class="tag blue">P2</span> <b>超R继续扩样：</b>航海方向可用于方案判断，尼罗必须等 ≥15 名超R参与后再定幅度和 ROI。</div>
</div></div></section>

<section id="scope"><div class="section-head"><h2>口径与质量说明</h2></div><div class="panel mini-note"><ul>
<li>收入窗：2026-08-21–08-27 七个完整自然日；8/28 之后不进入 D7 收入。航海首实例服 2700–2730，尼罗新服 2660–2700。</li><li>上线前基线：航海=2026-08-10–08-19 的 10 日均；尼罗=2026-08-11–08-20 的 10 日均。基线与 D7 窗口时长、服批次不同，仅作趋势参照，不做因果识别。</li><li>生命周期截止：2026-08-28 08:00；航海活动时长 5 天，故滚动生命周期只报 D1–D5；尼罗报 D1–D7。</li><li>固定7天玩家深度：统一截止 2026-08-31 08:00，只纳入已完整跑满7天的服批；航海旧16服/新2服，尼罗旧6服/新3服。分母为活动参与玩家，未获卡计0张；不做跨服批因果识别。</li><li>收入：X3 v1090.dl_user_order 的 sum(pay_price)，USD。活动付费族与 3 天版一致。</li><li>重复实例：同 cfg_id + server_id 只保留固定 TC 的首个实例。3 天版 8/22 航海日参与分母曾混入第二实例，本版已修；流水与 D3 累计主指标不受影响。</li><li>滚动 cohort：每个生命周期日只纳入已完整跑满该日的服务器，因此不同 D 的新服集合可能不同；跨日曲线不直接当作同 cohort 留存曲线。</li><li>超R原始玩家名单仅在内存中交集，不落盘；所有交付 CSV 只含聚合结果。</li><li>数据新鲜度：订单、活动、资产、事件、点击五表均已更新至 2026-08-31。</li></ul></div></section>
<div class="foot">FINAL · 2026-08-31 · 生成源：run_d7_regression.py + build_report.py · 旧版 3 天报告保留在原目录</div>
</main></body></html>""")

output = template.substitute(
    voy_post_avg=money(voy_post_avg), voy_lift=pct(voy_lift, True), nile_post_avg=money(nile_post_avg), nile_lift=pct(nile_lift, True),
    voy_d5_rate=f"{f(voy_d5_new,'cumulative_acquisition_rate_pct'):.2f}%", voy_old_d5_rate=f"{f(voy_d5_old,'cumulative_acquisition_rate_pct'):.2f}%",
    nile_d7_rate=f"{f(nile_d7_new,'cumulative_acquisition_rate_pct'):.2f}%", nile_old_d7_rate=f"{f(nile_d7_old,'cumulative_acquisition_rate_pct'):.2f}%",
    voy_d3_rate=f"{f(voy_d3_new,'cumulative_acquisition_rate_pct'):.2f}%", nile_d3_rate=f"{f(nile_d3_new,'cumulative_acquisition_rate_pct'):.2f}%",
    voy_super_d3_depth=f"{f(voy_super_d3,'avg_copies_per_owner'):.2f}", voy_super_d3_owners=voy_super_d3["super_r_owners"],
    nile_super_d3_depth=f"{f(nile_super_d3,'avg_copies_per_owner'):.2f}", nile_super_d3_owners=nile_super_d3["super_r_owners"],
    voy_post_total=money(voy_post), voy_pre_avg=money(voy_pre_avg), voy_spark=sparkline(voy_daily, "#2563eb", voy_pre_avg),
    nile_post_total=money(nile_post), nile_pre_avg=money(nile_pre_avg), nile_spark=sparkline(nile_daily, "#d14343", nile_pre_avg),
    nile_core_avg=money(nile_core_avg), core_lift=pct(core_lift, True), nile_child_avg=money(nile_child_avg), nile_shortfall=money(nile_pre_avg-nile_post_avg),
    nile_split=nile_split_rows(), child_only_share=f"{child_only_share:.1f}%",
    voy_acq=acquisition_rows("航海之路", 5), nile_acq=acquisition_rows("尼罗航海", 7),
    voy_card_rows=card_table_rows("航海之路", 5), nile_card_rows=card_table_rows("尼罗航海", 7),
    fixed_depth_rows=fixed_depth_rows(),
    voy_depth_player_new=f"{f(voy_depth7_new,'avg_copies_per_participant'):.3f}", voy_depth_player_ratio=f"{voy_depth_player_ratio:.1f}",
    nile_depth_player_new=f"{f(nile_depth7_new,'avg_copies_per_participant'):.3f}", nile_depth_player_ratio=f"{nile_depth_player_ratio:.1f}",
    voy_depth_owner_lift=pct(voy_depth_owner_lift, True), nile_depth_owner_lift=pct(nile_depth_owner_lift, True),
    voy_super_d3_n=voy_super_d3["super_r_participants"], voy_super_d5_depth=f"{f(voy_super_d5,'avg_copies_per_owner'):.2f}", voy_old_super_depth=f"{f(voy_old_super_d3,'avg_copies_per_owner'):.2f}",
    voy_super_pay_new=money(f(voy_super_pay_d5,"super_r_arppu_usd")), voy_super_pay_old=money(f(voy_old_super_pay_d5,"super_r_arppu_usd")),
    nile_super_d3_n=nile_super_d3["super_r_participants"], nile_super_d7_n=nile_super_d7["super_r_participants"], nile_super_d7_owners=nile_super_d7["super_r_owners"], nile_old_super_depth=f"{f(nile_old_super_d3,'avg_copies_per_owner'):.2f}",
    nile_super_pay_new=money(f(nile_super_pay_d7,"super_r_arppu_usd")), nile_super_pay_old=money(f(nile_old_super_pay_d7,"super_r_arppu_usd")),
    voy_level1=voy_upgrade["level1_users"], voy_upgraded=voy_upgrade["upgraded_users"], voy_upgrade_rate=f"{f(voy_upgrade,'upgrade_rate_pct'):.2f}%", voy_max_level=voy_upgrade["max_level"],
    nile_level1=nile_upgrade["level1_users"], nile_upgraded=nile_upgrade["upgraded_users"], nile_upgrade_rate=f"{f(nile_upgrade,'upgrade_rate_pct'):.2f}%", nile_max_level=nile_upgrade["max_level"],
    voy_ui_open=voy_ui["ui_open_users"], voy_ui_action=voy_ui["ui_action_users"], voy_ui_rate=f"{f(voy_ui,'ui_action_rate_pct'):.2f}%", voy_ui_locked=voy_ui["locked_action_users"],
    nile_ui_open=nile_ui["ui_open_users"], nile_ui_action=nile_ui["ui_action_users"], nile_ui_rate=f"{f(nile_ui,'ui_action_rate_pct'):.2f}%", nile_ui_locked=nile_ui["locked_action_users"],
)

(ROOT / "纪念卡版本效果回归_D7_20260831.html").write_text(output, encoding="utf-8")
print(ROOT / "纪念卡版本效果回归_D7_20260831.html")
