# -*- coding: utf-8 -*-
"""钓鱼成功经验拆解 + 挖孔/猜酒杯/后续小游戏优化点。只读同目录及钓鱼案 JSON，生成单文件 HTML。
重跑：python render.py → 小游戏优化_钓鱼经验拆解.html
"""
import json, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
FISH = HERE.parent / "X3_黑五钓鱼首日ROI_20261126"
jl = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))

fish_sku = {r["iap_id"]: r for r in jl(FISH / "首日回归_demo" / "fish_sku.json")}
kpi = {r["play"]: r for r in jl(FISH / "首日回归_demo" / "first_day_kpi.json")}
coh = {(r["cohort"] or "total"): r for r in jl(FISH / "cohorts.json")}
cmpj = jl(FISH / "同窗玩法ROI对照" / "comparison.json")
dig_sku = {r["iap_id"]: r for r in jl(HERE / "dig_sku.json")}
cup_sku = {r["iap_id"]: r for r in jl(HERE / "cup_sku.json")}
cup_b = jl(HERE / "cup_buyers.json")[0]
css = re.search(r"<style>(.*?)</style>", (FISH / "首日回归_demo" / "黑五钓鱼首日回归_FINAL.html").read_text(encoding="utf-8"), re.S).group(1)

R = lambda a, b: [str(i) for i in range(a, b + 1)]
TYPES = ["特权（效率/体验）", "通行证", "成就礼包", "存钱罐", "资源补给/券锚点"]
COLORS = ["#a7442d", "#ccad6b", "#6d8fa5", "#235e51", "#b9b7aa"]
FAM = {
 "fish": {"特权（效率/体验）": R(4903086, 4903089), "通行证": ["4903130", "4903131"], "成就礼包": R(4903063, 4903070) + ["4903123", "4903124"],
          "存钱罐": R(4903120, 4903122), "资源补给/券锚点": R(4903077, 4903084)},
 "dig": {"特权（效率/体验）": [], "通行证": ["208561", "208562"], "成就礼包": R(208511, 208525), "存钱罐": R(208531, 208533),
         "资源补给/券锚点": R(208501, 208507) + R(13701, 13705)},
 "cup": {"特权（效率/体验）": [], "通行证": ["920116", "920117"], "成就礼包": R(920101, 920110), "存钱罐": [],
         "资源补给/券锚点": R(920111, 920115) + R(920121, 920138)},
}
SKU = {"fish": fish_sku, "dig": dig_sku, "cup": cup_sku}
PLAY = {
 "fish": dict(name="钓鱼大师", day="黑五 W2 · 11-25", buyers=kpi["fish"]["buyers"], payers=kpi["fish"]["all_payers"]),
 "dig": dict(name="深渊探宝（挖孔）", day="黑五 W2 · 11-23", buyers=kpi["dig"]["buyers"], payers=kpi["dig"]["all_payers"]),
 "cup": dict(name="船长的酒窖（猜酒杯）", day="万圣段2 · 10-26", buyers=cup_b["buyers"], payers=jl(HERE / "cup_sku.json")[0]["all_payers"]),
}
for k, p in PLAY.items():
    p["rev"] = sum(r["rev"] for r in SKU[k].values())
    p["fam"] = {t: sum(SKU[k].get(i, {}).get("rev", 0) for i in FAM[k][t]) for t in TYPES}
    p["n_sku"] = sum(len(v) for v in FAM[k].values())
    p["n_sold"] = sum(1 for v in FAM[k].values() for i in v if i in SKU[k])
    assert abs(sum(p["fam"].values()) - p["rev"]) < 0.01, k

usd = lambda x, d=2: f"${x:,.{d}f}"
pct = lambda x, d=1: f"{x*100:.{d}f}%"
f, d, c = PLAY["fish"], PLAY["dig"], PLAY["cup"]
fs = fish_sku

def stack(p):
    segs = "".join(f'<span style="width:{p["fam"][t]/p["rev"]*100:.2f}%;background:{COLORS[i]}" title="{t} {pct(p["fam"][t]/p["rev"])}"></span>' for i, t in enumerate(TYPES) if p["fam"][t] > 0)
    return f'<div class="srow"><div class="sname"><b>{p["name"]}</b><span>{p["day"]}</span></div><div class="sbar">{segs}</div></div>'
legend = "".join(f'<span><i style="background:{COLORS[i]}"></i>{t}</span>' for i, t in enumerate(TYPES))
kpi_rows = "".join(
    f'<tr class="{"fish" if k=="fish" else ""}"><td>{p["name"]} <span class="quiet">{p["day"]}</span></td><td class="num">{usd(p["rev"])}</td><td class="num">{p["buyers"]}</td><td class="num">{p["payers"]}</td>'
    f'<td class="num"><b>{pct(p["buyers"]/p["payers"])}</b></td><td class="num">{usd(p["rev"]/p["payers"])}</td><td class="num">{usd(p["rev"]/p["buyers"])}</td>'
    + "".join(f'<td class="num">{pct(p["fam"][t]/p["rev"],0) if p["fam"][t] else "—"}</td>' for t in TYPES)
    + f'<td class="num">{p["n_sold"]}/{p["n_sku"]}</td></tr>' for k, p in PLAY.items())

priv = f["fam"]["特权（效率/体验）"]
allc, r5 = coh["all"], coh["rod5"]
zero_fish = [i for v in FAM["fish"].values() for i in v if i not in fish_sku]
cup_chain_sold = sum(1 for i in R(920121, 920138) if i in cup_sku)
dig_ach_hi = sum(1 for i in R(208517, 208525) if i in dig_sku)

def idea(tag, title, body, why):
    cls = {"P0": "", "P1": "p1", "P2": "p2"}[tag]
    return f'<div class="idea"><div><span class="tag {cls}">{tag}</span><b>{title}</b></div><p>{body}</p><p class="why">依据：{why}</p></div>'

EXTRA = """
.srow{display:grid;grid-template-columns:200px 1fr;gap:14px;align-items:center;margin:10px 0}.sname span{display:block;color:var(--muted);font-size:.78rem}.sbar{display:flex;height:30px;border:1px solid var(--line)}.sbar span{display:block;height:100%}
.legend{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:.8rem;color:var(--muted);margin-top:6px}.legend i{display:inline-block;width:10px;height:10px;margin-right:5px;vertical-align:-1px}
.verdict{border-left:4px solid var(--amber);background:#fbf3df;padding:12px 16px;margin:14px 0;font-size:.95rem}.verdict.red{border-color:var(--rust);background:#f8e6de}.verdict.green{border-color:var(--forest);background:#e3efe9}
.note{border-left:3px solid #6d8fa5;background:#eaf0f3;padding:9px 14px;margin:12px 0;font-size:.88rem}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.kpi{background:var(--card);border:1px solid var(--line);padding:16px}.kpi b{display:block;font:700 1.8rem/1.1 var(--serif)}.kpi span{display:block;color:var(--muted);font-size:.8rem;margin-top:6px}
.lessons{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:14px}.lesson{background:var(--card);border:1px solid var(--line);padding:16px}.lesson h3{font:700 1.05rem var(--serif);margin-bottom:6px}.lesson .big{font:700 1.6rem var(--serif);color:var(--rust)}.lesson p{font-size:.88rem;margin-top:6px}
.idea{background:var(--card);border:1px solid var(--line);padding:14px 16px;margin:10px 0}.idea p{font-size:.9rem;margin-top:6px}.idea .why{color:var(--muted);font-size:.8rem}
.tag{display:inline-block;font:700 .7rem var(--mono);padding:1px 6px;margin-right:8px;color:#fff;background:var(--rust)}.tag.p1{background:#b48a2e}.tag.p2{background:#6d8fa5}
section.sec{padding:34px 0 8px}.sec-k{font:700 .75rem var(--mono);letter-spacing:.12em;color:var(--rust)}.sec h2{font:700 clamp(1.4rem,3vw,2rem)/1.25 var(--serif);margin-top:6px}.sec-sub{color:var(--muted);font-size:.88rem;margin-top:6px}
.toc{display:flex;flex-wrap:wrap;gap:6px 22px;padding:14px 0;border-bottom:1px solid var(--line);font-size:.86rem}.toc a{text-decoration:none}.foot-src{font-size:.78rem;color:var(--muted);margin-top:10px}
table.lt td,table.lt th{text-align:left!important}.tpl{counter-reset:t}.tpl li{margin:8px 0}.wide{min-width:1000px}
@media(max-width:760px){.kpis,.lessons{grid-template-columns:1fr}.srow{grid-template-columns:1fr}}
"""

html = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>小游戏付费优化</title><style>{css}{EXTRA}</style></head><body>
<header class="mast" style="background:var(--dark);color:#f4f0e4;border-bottom:5px solid var(--amber)"><div class="wrap">
<div class="mast-meta"><span>X3 / 小游戏付费结构</span><span>钓鱼 · 挖孔 · 猜酒杯 · 各自首日</span></div>
<div class="mast-body"><div><p class="kicker">Fishing playbook → next mini-games</p><h1>钓鱼为什么<em>卖得动</em></h1>
<p>钓鱼首日 {pct(priv/f["rev"],0)} 的收入来自「升级鱼竿」：×5、×10、跳过动画这些一次性的效率特权。挖孔和猜酒杯一个这样的 SKU 都没有，首日付费率分别只有 {pct(d["buyers"]/d["payers"])} 和 {pct(c["buyers"]/c["payers"])}。</p></div>
<div class="hero-quote"><strong>{pct(priv/f["rev"],0)}</strong><span>钓鱼首日收入中，特权 SKU 的占比</span></div></div></div></header>
<main class="wrap">
<nav class="toc"><a href="#s1">01 钓鱼成功在哪</a><a href="#s2">02 三个玩法的付费结构</a><a href="#s3">03 钓鱼还没做好的</a><a href="#s4">04 挖孔优化点</a><a href="#s5">05 猜酒杯优化点</a><a href="#s6">06 后续小游戏模板</a><a href="#s7">口径</a></nav>

<section class="sec" id="s1"><p class="sec-k">01 / 钓鱼成功在哪</p><h2>靠特权 SKU 拉宽，靠一键全购收单</h2>
<div class="lessons">
<div class="lesson"><h3>① 特权是收入主体</h3><div class="big">{usd(priv,0)} · {pct(priv/f["rev"],0)}</div><p>鱼竿链 4 个 SKU 都是买一次、整期有效的效率特权（×5 一次钓 5 条、×10、跳过动画），不是消耗品。同一天鱼饵礼包 8 档只卖了 {usd(f["fam"]["资源补给/券锚点"],0)}（{pct(f["fam"]["资源补给/券锚点"]/f["rev"])}）：<b>玩家愿意为「玩得更爽」付钱，不太愿意为「多玩几次」付钱。</b></p></div>
<div class="lesson"><h3>② $4.99 入口很宽</h3><div class="big">{fs["4903086"]["buyers"]} 人 · {pct(fs["4903086"]["buyers"]/f["buyers"],0)}</div><p>档 1 ×5 竿（$4.99）占钓鱼买家的 {pct(fs["4903086"]["buyers"]/f["buyers"],0)}，相当于同窗全部付费玩家的 {pct(fs["4903086"]["buyers"]/f["payers"])}。体验提升马上就能感到，决策成本低。首日付费率 {pct(f["buyers"]/f["payers"])}，是同窗四个玩法里最高的。</p></div>
<div class="lesson"><h3>③ 一键全购锚定在顶档价</h3><div class="big">{fs["4903089"]["buyers"]} 单 · {pct(fs["4903089"]["rev"]/f["rev"],0)}</div><p>全购 $49.99，和单买顶档同价；逐档买齐要 $74.97，看起来便宜三分之一。一个 SKU 拿下首日 {pct(fs["4903089"]["rev"]/f["rev"])} 的收入。</p></div>
<div class="lesson"><h3>④ 特权买家额外花得更多</h3><div class="big">{usd(allc["spend"]/allc["users"]-49.99)} vs {usd(r5["spend"]/r5["users"]-4.99)}</div><p>全购买家人均 {usd(allc["spend"]/allc["users"])}，扣掉全购后还另花 {usd(allc["spend"]/allc["users"]-49.99)}；只买 ×5 的人扣掉竿后只花 {usd(r5["spend"]/r5["users"]-4.99)}。特权竿同时提高鱼币产出倍率，越玩越划算。<b>这是相关关系，不能说明因果（重度玩家本来就更愿意买全购）。</b></p></div>
</div></section>

<section class="sec" id="s2"><p class="sec-k">02 / 三个玩法的付费结构</p><h2>挖孔和猜酒杯一个特权 SKU 都没有，收入靠通行证撑</h2>
<p class="sec-sub">窗口：各自首日北京 08:00 起 24 小时 · 服段：各自实际开启的服（均为 82 服）· 付费率分母 = 同窗同服全游戏付费人数 · 范围 = 各玩法专属 SKU</p>
<div style="margin-top:14px">{stack(f)}{stack(d)}{stack(c)}</div><div class="legend">{legend}</div>
<div class="table-wrap"><table class="wide"><thead><tr><th>玩法 / 首日</th><th>收入</th><th>买家</th><th>付费玩家</th><th>付费率</th><th>付费玩家 ARPU</th><th>ARPPU</th>{"".join(f"<th>{t}</th>" for t in TYPES)}<th>有成交 SKU</th></tr></thead><tbody>{kpi_rows}</tbody></table></div>
<div class="verdict red">挖孔首日收入 {pct(d["fam"]["通行证"]/d["rev"],0)} 来自通行证、{pct(d["fam"]["成就礼包"]/d["rev"],0)} 来自成就礼包；铲子补给虽然有 {dig_sku["208501"]["buyers"]} 人买了 $0.99 档，但总共只有 {usd(d["fam"]["资源补给/券锚点"],0)}。猜酒杯付费率只有 {pct(c["buyers"]/c["payers"])}，酒券连锁（ChainPack 921）18 个 SKU 首日 {cup_chain_sold} 成交。</div>
<div class="note">三个首日处在不同节日、不同阶段（猜酒杯是万圣段 2，另两个是黑五 W2），所以只比结构和比率。猜酒杯的连锁首日为什么零成交（当时是否已开启），<b>未验证</b>。</div>
<p class="foot-src">来源：③ fish_sku.sql / dig_sku.sql / cup_sku.sql（11-26 跑数）；② Pack__Pack PackType（11=连锁 16=活动礼包 18=通行证 26=成就 30=锚点）、Pack__ChainPack 960/921、Text 礼包名 @origin/dev_festival；① 日报 x3_blackfriday_daily.py / x3_halloween_daily.py 的 SKU 归类。</p></section>

<section class="sec" id="s3"><p class="sec-k">03 / 钓鱼还没做好的</p><h2>宽度够了，深度没接住</h2>
<div class="kpis"><div class="kpi"><b>{usd(kpi["fish"]["max_spend"])}</b><span>首日单人最高（福箱首日 {usd(kpi["box"]["max_spend"])}）</span></div>
<div class="kpi"><b>{float(cmpj["fish"]["all"]["roi_low"]):.2f}×</b><span>前 20 核心奖励 ROI，四个玩法最低</span></div>
<div class="kpi"><b>{len(zero_fish)}/{f["n_sku"]}</b><span>钓鱼 SKU 首日零成交</span></div>
<div class="kpi"><b>{usd(f["fam"]["资源补给/券锚点"],0)}</b><span>鱼饵礼包 8 档的首日收入</span></div></div>
<div class="verdict">全购 $49.99 买完之后，就没有像样的深度付费点了：鱼饵礼包每档限购 1，图鉴信物前 20 每人都在 24–30 个之间封顶。<b>做后续小游戏时，特权层要照抄钓鱼，但还要补一层深度。</b></div></section>

<section class="sec" id="s4"><p class="sec-k">04 / 挖孔（深渊探宝）优化点</p><h2>加一条「挖掘特权」链，同时把奖励压回 6×</h2>
{idea("P0", "加特权链：连挖 ×5 / 连挖 ×10 / 跳过挖掘动画 + 一键全购（定价 = 顶档价）", f"照钓鱼鱼竿链做 ChainPack，三档 $4.99 / $19.99 / $49.99，一键全购 $49.99。连挖 = 一次点击挖开 N 格、按格扣铲，铲子消耗速度不变，玩家只是更快。现在铲子补给 $0.99 档有 {dig_sku['208501']['buyers']} 人买，说明这批人愿意付小钱，但没有能「改善体验」的 SKU 可买。", "钓鱼特权占首日收入 61%；挖孔前 20 首日共 7,168 次扣铲操作，人均约 358 次，操作负担重")}
{idea("P0", "特权带产出加成：顶档或全购后，通关奖励 +X%", "钓鱼的竿同时提高鱼币倍率，所以买特权的人越玩越划算，也愿意继续买入场道具。挖孔可以让顶档特权给通关奖励加成，但加成必须算进 ROI，并和 6× 的下调方案一起定。", "钓鱼全购买家额外再花 $24 vs ×5 买家 $2.9（相关关系）；挖孔 ROI 下调方案见 X3_航海挖孔_ROI下调方案_20261126")}
{idea("P1", "成就礼包高档精简", f"通关 ≥30 关以上的 9 个成就礼包（208517~208525）首日 {dig_ach_hi} 个有成交。首日卖得最好的是 $99.99 的 208516（{dig_sku['208516']['buyers']} 人）。建议把高档合并成 2~3 档，或改成跟特权挂钩的「深渊会员」，减少货架噪音。高档零成交也可能只是首日进度还没到，要等整期数据确认，<b>未验证</b>。", "首日 SKU 明细（dig_sku.json）")}
{idea("P2", "铲子补给连锁的小额档加「首购翻倍」", f"$0.99 / $2.99 档首日 {dig_sku['208501']['buyers']} / {dig_sku['208502']['buyers']} 人，是挖孔最宽的入口；可以在这里挂特权链的引导（买了补给就弹 ×5 连挖的试用）。", "钓鱼 $4.99 ×5 竿占钓鱼买家 57%")}
</section>

<section class="sec" id="s5"><p class="sec-k">05 / 猜酒杯（船长的酒窖）优化点</p><h2>先把付费率从 {pct(c["buyers"]/c["payers"])} 拉起来：入口特权 + 修连锁</h2>
{idea("P0", "加特权链：自动斟酒 / 每关 1 次免费放大镜 / 跳过品酒动画 + 一键全购", "猜酒杯每关要逐杯斟酒、等结果，操作长，正适合卖效率特权。「每关 1 次免费放大镜」是体验型特权（更少串味），它会减少酒券浪费，所以要和酒券产出一起算 ROI；放大镜 ItemRecycle 现在按 100 钻补，可以作为特权的价值锚。", f"猜酒杯首日付费率 {pct(c['buyers']/c['payers'])}，同窗全游戏付费玩家 {c['payers']} 人只有 {c['buyers']} 人买；钓鱼特权入口 $4.99 覆盖了 19% 的付费玩家")}
{idea("P0", "查清酒券连锁 921 为什么首日零成交", f"ChainPack 921（18 个 SKU）首日 {cup_chain_sold} 成交，酒券锚点 5 档反而卖了 {usd(c['fam']['资源补给/券锚点'],0)}。先核当时是否开启、入口是否可见（猜酒杯项目 README 写「11-03 回归 P0」）。如果是没开，圣诞这期要确认已经挂上。", "cup_sku.json；X3_猜酒杯搬运/README_产物目录说明.md")}
{idea("P1", "下调免费产出 + 加一轮阶段奖", "这两条是你 10-30 定的下版本方向：免费酒券产出偏多，会压低付费需求；阶段奖单独列出纪念卡、船只碎片、皮肤。可以和特权链一起在圣诞（阶段 1，12-08~15）上；工期不够就先上特权链。", "X3_猜酒杯搬运 README「下版本优化方向」；万圣碎片节点分析：只拿到 6 片的玩家使用率 0%")}
{idea("P2", "通行证占 35%，保持不动", f"通行证首日 {usd(c['fam']['通行证'],0)}，至尊 {cup_sku['920117']['buyers']} 人、高级 {cup_sku['920116']['buyers']} 人，和挖孔、钓鱼的通行证结构一致，不是问题所在。", "cup_sku.json")}
</section>

<section class="sec" id="s6"><p class="sec-k">06 / 后续小游戏：通用付费模板</p><h2>每个小游戏都配三层：特权、深度、长线</h2>
<ol class="tpl">
<li><b>特权层（必配，拉宽）</b>：3 档效率/体验特权，价格 $4.99 / $19.99 / $49.99，加一键全购，定价 = 顶档价。特权整期有效、不可叠买；顶档带产出加成，加成算进 ROI。</li>
<li><b>深度层（补钓鱼短板）</b>：特权买完之后要有可以持续买的东西，比如不限购的入场道具锚点（ROI 按同模块往期对齐，不能高于普通档）、进度挂钩的成就礼包（少而精，2~3 档）。</li>
<li><b>长线层（保持）</b>：通行证高级 $9.99 + 至尊 $19.99；存钱罐 3 档。三个玩法的通行证都占 15–40%，结构可以直接复用。</li>
<li><b>货架上限</b>：每个小游戏专属 SKU 控制在 15 个左右。钓鱼 {f["n_sku"]} 个里 {len(zero_fish)} 个零成交，猜酒杯 {c["n_sku"]} 个里 {c["n_sku"]-c["n_sold"]} 个零成交。</li>
<li><b>ROI 护栏</b>：首日前 20 核心奖励 ROI 目标约 6×（福箱首期 5.72× 略高，见挖孔/航海下调方案）。特权的产出加成也要计入。</li>
</ol>
<div class="table-wrap"><table class="lt"><thead><tr><th>圣诞后续玩法</th><th>可以卖的特权（建议，<b>未验证</b>）</th></tr></thead><tbody>
<tr><td>猜酒杯（阶段 1 · 12-08~15）</td><td>自动斟酒 / 每关免费放大镜 / 跳过品酒动画（见 05）</td></tr>
<tr><td>挖孔海妖（阶段 2）</td><td>连挖 ×5 / ×10 / 跳过动画（见 04）</td></tr>
<tr><td>圣诞寻宝、普通大富翁 P1/P3、异族大富翁</td><td>多倍骰（一次掷 ×2/×3，按倍数扣罗盘）/ 自动航行 / 跳过移动动画。大富翁已经有倍数按钮的交互可以复用</td></tr>
<tr><td>打飞艇</td><td>连发 / 自动瞄准 / 跳过击落动画</td></tr>
<tr><td>小额随机转盘、贬值转盘、掉落合成</td><td>抽奖类本身就是消耗品付费，特权空间小；可以做「十连跳过动画」，不建议强加</td></tr>
</tbody></table></div>
<div class="note">特权的开发量：钓鱼的 ×5/×10 批量结算和跳过动画都是客户端加服务端一起改（批内逐条结算）。每个玩法都要单独估工期，挖孔的连挖最简单（按格循环），猜酒杯的自动斟酒要接提示逻辑。</div></section>

<section class="sec" id="s7"><p class="sec-k">口径</p><ul style="font-size:.86rem;color:var(--muted)">
<li>窗口：北京时间 08:00 起 24 小时。钓鱼 11-25（AO 10072106），挖孔 11-23（108502），猜酒杯 10-26（109301）。服段为各自实际开启的服（活动开启日志），都是 82 服。</li>
<li>收入：成功订单 pay_status=1，usd 单取 actual_charge，其余取 pay_price。付费率 = 玩法买家 ÷ 同窗同服全游戏付费人数（{f["payers"]} / {d["payers"]} / {c["payers"]}）。</li>
<li>SKU 范围：钓鱼 = 日报 FISHING_PACK_IDS 27 个；挖孔 = 同窗 ROI 对照 dig_orders.sql 的 32 个；猜酒杯 = 920101~920117 + ChainPack 921 的 920121~920138，共 35 个。分类按 PackType 和礼包名。</li>
<li>钓鱼分组数据见 X3_黑五钓鱼首日ROI_20261126/cohorts.json；ROI 见同窗玩法ROI对照。建议类条目标「未验证」的，是还没有数据支撑的推断。</li>
</ul></section>
<p class="foot-src" style="padding:20px 0 40px">X3 小游戏付费结构对比 · 2026-11-26 · 数据 TRINO_HF v1090</p>
</main></body></html>"""
out = HERE / "小游戏优化_钓鱼经验拆解.html"
out.write_text(html, encoding="utf-8")
print(out)
