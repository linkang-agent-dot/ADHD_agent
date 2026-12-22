r"""挖孔玩家通关曲线（到达率 vs 关卡）。读上级目录 dig_level_funnel_result.json（每人最远关卡，精度约 2 关），出单文件 HTML。
跑法：python curve.py  → 同目录 挖孔通关曲线.html"""
import json, os, statistics, collections

HERE = os.path.dirname(os.path.abspath(__file__))
rows = [r for r in json.load(open(os.path.join(HERE, "..", "dig_level_funnel_result.json"), encoding="utf-8")) if r["user_id"] != "2105947"]
# rb 字段在源 json 里编码坏了：按人数从多到少对回 无付费历史 / 小R / 中R / 大R / 超R（10-08 核过人数 4597/2988/1088/142/62）
names = ["无付费历史", "小R", "中R", "大R", "超R"]
rbmap = {k: names[i] for i, (k, _) in enumerate(collections.Counter(r["rb"] for r in rows).most_common())}
for r in rows:
    r["rb"] = rbmap[r["rb"]]
N = len(rows)
LV = list(range(1, 101))


def reach(sub):
    n = len(sub) or 1
    return [100 * sum(1 for r in sub if r["maxlv"] >= l) / n for l in LV]


groups = {
    "全部": (rows, "#0ea5e9"),
    "挖孔付费": ([r for r in rows if r["usd"] > 0], "#f59e0b"),
    "挖孔未付费": ([r for r in rows if r["usd"] <= 0], "#94a3b8"),
}
rgroups = {k: ([r for r in rows if r["rb"] == k], c) for k, c in
           zip(names, ["#94a3b8", "#22c55e", "#0ea5e9", "#a855f7", "#ef4444"])}

W, H, PL, PR, PT, PB = 860, 360, 48, 16, 16, 36
def x(l): return PL + (l - 1) / 99 * (W - PL - PR)
def y(p): return PT + (1 - p / 100) * (H - PT - PB)


def chart(gs, marks=True):
    s = [f'<svg viewBox="0 0 {W} {H}" class="ch">']
    for p in (0, 25, 50, 75, 100):
        s.append(f'<line x1="{PL}" x2="{W-PR}" y1="{y(p):.1f}" y2="{y(p):.1f}" class="grid"/><text x="{PL-6}" y="{y(p)+4:.1f}" class="ax" text-anchor="end">{p}%</text>')
    for l in (1, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100):
        s.append(f'<text x="{x(l):.1f}" y="{H-14}" class="ax" text-anchor="middle">L{l}</text>')
    if marks:
        for l in range(11, 100, 10):
            s.append(f'<line x1="{x(l):.1f}" x2="{x(l):.1f}" y1="{PT}" y2="{H-PB}" class="cost"/>')
        for a, b, t in ((7, 11, "墙1 免费铲用完"), (12, 16, "墙2 单格消耗翻倍")):
            s.append(f'<rect x="{x(a):.1f}" y="{PT}" width="{x(b)-x(a):.1f}" height="{H-PT-PB}" class="wall"/><text x="{x(b)+4:.1f}" y="{PT+14 + (0 if a == 7 else 16)}" class="wt">{t}</text>')
    for name, (sub, c) in gs.items():
        pts = " ".join(f"{x(l):.1f},{y(p):.1f}" for l, p in zip(LV, reach(sub)))
        s.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="2.2"/>')
    s.append("</svg>")
    leg = "".join(f'<span><i style="background:{c}"></i>{k}（{len(sub):,} 人）</span>' for k, (sub, c) in gs.items())
    return "".join(s) + f'<div class="leg">{leg}</div>'


# 关键关卡表
KEY = [4, 7, 11, 12, 16, 21, 30, 40, 50, 60, 80, 100]
def pct(sub, l): return 100 * sum(1 for r in sub if r["maxlv"] >= l) / (len(sub) or 1)
trs = []
for l in KEY:
    at = [r for r in rows if r["maxlv"] >= l]
    payr = 100 * sum(1 for r in at if r["usd"] > 0) / (len(at) or 1)
    stop = [r["usd"] for r in rows if r["maxlv"] >= l and r["usd"] > 0]
    trs.append(f"<tr><td>L{l}</td><td>{len(at):,}</td><td><b>{pct(rows, l):.1f}%</b></td><td>{pct(groups['挖孔付费'][0], l):.1f}%</td>"
               f"<td>{pct(groups['挖孔未付费'][0], l):.1f}%</td><td>{payr:.0f}%</td><td>${statistics.median(stop) if stop else 0:.0f}</td></tr>")

# 停留点分布
stopc = collections.Counter(r["maxlv"] for r in rows)
mx = max(stopc.values())
bars = []
for l in LV:
    v = stopc.get(l, 0)
    if v:
        h = (H - PT - PB) * v / mx
        bars.append(f'<rect x="{x(l)-3:.1f}" y="{H-PB-h:.1f}" width="6" height="{h:.1f}" fill="#0ea5e9"><title>L{l}：{v} 人停在这</title></rect>')
        if v > 300:
            bars.append(f'<text x="{x(l):.1f}" y="{H-PB-h-4:.1f}" class="ax" text-anchor="middle">{v:,}</text>')
hist = (f'<svg viewBox="0 0 {W} {H}" class="ch">' + "".join(
    f'<text x="{x(l):.1f}" y="{H-14}" class="ax" text-anchor="middle">L{l}</text>' for l in (1, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100))
        + "".join(bars) + "</svg>")

# 付费玩家逐点流失（10-08 用户：只看付费玩家更匹配）。停在 Lx 实际 = Lx ~ 下一个可还原关-1
pay = groups["挖孔付费"][0]
pc = collections.Counter(r["maxlv"] for r in pay); plv = sorted(pc); cum = len(pay); ptr = []
for i, l in enumerate(plv):
    hi = (plv[i + 1] - 1) if i + 1 < len(plv) else l
    sp = [r["usd"] for r in pay if r["maxlv"] == l]; loss = 100 * pc[l] / cum
    hot = " style='background:rgba(239,68,68,.12)'" if loss >= 20 and pc[l] >= 15 else ""
    ptr.append(f"<tr{hot}><td>L{l}{'' if hi == l else f'~{hi}'}</td><td>{cum:,}</td><td>{100*cum/len(pay):.1f}%</td><td>{pc[l]}</td><td><b>{loss:.0f}%</b></td><td>${statistics.median(sp):.0f}</td></tr>")
    cum -= pc[l]
PAYTAB = "".join(ptr)
# ★逐关精确版（10-08）：行为日志 ods_user_activity type=19 每挖一格一条，带 levelId ⇒ level_exact.json（q_level_exact.py 出）
import subprocess, csv as _csv
def _git(path):
    return subprocess.run(["git", "-C", "C:/x3-project", "show", f"origin/master:gdconfig/tsv/{path}"], capture_output=True).stdout.decode("utf-8")
_rw = collections.defaultdict(list)
for r in _csv.reader(_git("Reward__Reward.tsv").splitlines(), delimiter="\t"):
    if len(r) > 5 and r[1].isdigit(): _rw[r[1]].append(f"{r[4]}×{r[5]}")
LVINFO = {}
for r in _csv.reader(_git("ActvDigKeys__ActvDigKeysLevel.tsv").splitlines(), delimiter="\t"):
    if r and r[0].isdigit() and r[1].isdigit(): LVINFO[int(r[1])] = (r[3], "；".join(_rw.get(r[8], [])))
ex = json.load(open(os.path.join(HERE, "level_exact.json"), encoding="utf-8"))
for r in ex:
    r["cur"] = min(r["cur"], 101)
xp = {}   # 停在该关的付费人数 / 其中已通该关 / 花费中位
for r in ex:
    if r["payer"]: xp[r["cur"]] = [r["u"], r["cur_cleared"], r["usd_p50"]]
NP = sum(v[0] for v in xp.values()); cum = NP; xtr = []; xreach = []
for l in range(1, 102):
    u, c, med = xp.get(l, [0, 0, 0])
    xreach.append(100 * cum / NP)
    if 6 <= l <= 60:
        loss = 100 * u / cum if cum else 0
        cost, rwd = LVINFO.get(l, ("", ""))
        hot = " style='background:rgba(239,68,68,.12)'" if loss >= 10 and u >= 15 else ""
        xtr.append(f"<tr{hot}><td>L{l}</td><td>{cum}</td><td>{u}</td><td><b>{loss:.0f}%</b></td><td>{u-c}</td><td>${med:.2f}</td><td>{cost}</td><td style='text-align:left'>{rwd}</td></tr>")
    cum -= u
XTAB = "".join(xtr)
XPTS = " ".join(f"{x(l):.1f},{y(p):.1f}" for l, p in zip(range(1, 101), xreach))
XGRID = "".join(f'<line x1="{PL}" x2="{W-PR}" y1="{y(p):.1f}" y2="{y(p):.1f}" class="grid"/><text x="{PL-6}" y="{y(p)+4:.1f}" class="ax" text-anchor="end">{p}%</text>' for p in (0, 25, 50, 75, 100))
XGRID += "".join(f'<text x="{x(l):.1f}" y="{H-14}" class="ax" text-anchor="middle">L{l}</text>' for l in (1, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100))
XGRID += "".join(f'<line x1="{x(l):.1f}" x2="{x(l):.1f}" y1="{PT}" y2="{H-PB}" class="cost"/>' for l in (16, 26, 36, 46, 56, 66, 71, 76, 81, 86, 91))
html = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>挖孔通关曲线</title><style>
:root{{--bg:#fff;--fg:#0f172a;--mut:#64748b;--line:#e2e8f0;--card:#f8fafc}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#0b1220;--fg:#e2e8f0;--mut:#94a3b8;--line:#1e293b;--card:#111a2e}}}}
:root[data-theme="dark"]{{--bg:#0b1220;--fg:#e2e8f0;--mut:#94a3b8;--line:#1e293b;--card:#111a2e}}
body{{background:var(--bg);color:var(--fg);font:14px/1.6 -apple-system,"Microsoft YaHei",sans-serif;margin:0;padding:24px 16px}}
.wrap{{max-width:900px;margin:auto}} h1{{font-size:20px;margin:0 0 4px}} h2{{font-size:16px;margin:28px 0 8px}}
.mut{{color:var(--mut);font-size:12px}} .box{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 14px;margin:10px 0}}
.ch{{width:100%;height:auto}} .grid{{stroke:var(--line)}} .ax{{fill:var(--mut);font-size:11px}} .cost{{stroke:var(--line);stroke-dasharray:3 3}}
.wall{{fill:#ef4444;opacity:.10}} .wt{{fill:#ef4444;font-size:11px}}
.leg span{{margin-right:16px;font-size:12px}} .leg i{{display:inline-block;width:12px;height:3px;margin-right:4px;vertical-align:middle}}
table{{border-collapse:collapse;width:100%;font-size:13px}} td,th{{border-bottom:1px solid var(--line);padding:5px 8px;text-align:right}} td:first-child,th:first-child{{text-align:left}}
.tw{{overflow-x:auto}}
</style></head><body><div class="wrap">
<h1>挖孔（海底探秘）玩家通关曲线</h1>
<div class="mut">周年 W4 09-28~10-05 · 96 服 · {N:,} 个挖过的玩家（剔除测试号 2105947）· 最远关卡由「通关奖励指纹」还原，精度约 2 关，所以曲线在部分关卡是台阶</div>
<div class="box">一句话：<b>44% 的人停在 L7</b>（免费铲用完）；到 L11 只剩 33%，L16 剩 9%，L21 以后不到 5%。付费的人到 L21 还有 40%，没付费的到 L16 只剩 3%。</div>
<h2>到达率曲线（到过第 N 关的人 ÷ 全部挖过的人）</h2>
{chart(groups)}
<div class="mut">红底 = 两道墙；虚线 = 单格消耗 +1 的关（每 10 关一次）。</div>
<h2>★只看付费玩家 · 逐关精确（{NP} 人，行为日志每格一条）</h2>
<div class="box">「停在 L」= 挖过的最高一关；绝大多数是<b>挖到一半铲子没了</b>（见「挖到一半」列）。付费玩家真正的卡点：<b>L13</b>（$0.99 一次性买家，刚领完 L12 万能信物×2）、<b>L16~L19 连续四关各流失 11~13%</b>（单格 1→2，每关 22~29 铲，L17 的万能信物×3 有 69 人没拿到）、<b>L36~L37</b>（L36 单格 3→4）、<b>L39 单关流失 20%</b>（约 94 铲只换冒险阅历 7.4 万，紧跟 L38 深海自选箱，连着两关最不值）、<b>L47~L48</b>（单格 5）。</div>
<svg viewBox="0 0 {W} {H}" class="ch">{XGRID}<polyline points="{XPTS}" fill="none" stroke="#f59e0b" stroke-width="2.2"/></svg>
<div class="mut">付费玩家到达率；虚线 = 单格消耗上调的关。</div>
<div class="tw"><table><tr><th>关</th><th>到达</th><th>停在这</th><th>本关流失</th><th>挖到一半</th><th>停者花费中位</th><th>单格消耗</th><th>这关的通关奖励（没拿到）</th></tr>{XTAB}</table></div>
<div class="mut">标红 = 本关流失 ≥10% 且 ≥15 人。奖励取 origin/master 线上配置。L61 以后人数太少未列。脚本 q_level_exact.py → level_exact.json。</div>
<details><summary class="mut">（旧）按奖励指纹分段，精度约 2 关，已被上表取代</summary>
<h2>只看付费玩家：每个停留点流失多少（{len(pay)} 人）</h2>
<div class="box">付费玩家的陡降点 = <b>L16~20（流失 40%）</b>、<b>L12~15（26%，多是只买了 $0.99 的）</b>、<b>L36~38（35%）/ L34~35（23%）</b>、<b>L42~45（约 21%）</b>，都贴着单格消耗上调的关（L16 1→2、L36 3→4、L46 4→5）。停下的人花费中位按 $1 → $4 → $10 → $20~27 → $35~50 → $100+ 往上走：付费玩家走多远基本由花多少钱决定。</div>
<div class="tw"><table><tr><th>停在</th><th>到达人数</th><th>到达率</th><th>停在这</th><th>本点流失</th><th>停者花费中位</th></tr>{PAYTAB}</table></div>
<div class="mut">标红 = 本点流失 ≥20% 且 ≥15 人。</div></details>
<h2>按 R 级（开卖前一天快照）</h2>
{chart(rgroups, marks=False)}
<h2>关键关卡</h2>
<div class="tw"><table><tr><th>关卡</th><th>到达人数</th><th>全部到达率</th><th>付费者到达率</th><th>未付费到达率</th><th>到达者里付费占比</th><th>到达者付费中位</th></tr>{"".join(trs)}</table></div>
<h2>停在哪一关（每人最远关卡）</h2>
{hist}
<div class="mut">柱子集中在 L7 / L11-12 / L16，中间没有柱子的关是「奖励指纹不唯一、没法还原」，停在那里的人被记到前一个可还原的关。数据：dig_level_funnel_result.json；脚本：细看\\curve.py。</div>
</div></body></html>"""
open(os.path.join(HERE, "挖孔通关曲线.html"), "w", encoding="utf-8").write(html)
print("ok", N)
