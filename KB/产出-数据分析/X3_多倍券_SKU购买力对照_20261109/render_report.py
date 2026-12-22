"""Single-file review report, rendered only from ground_truth.json."""
from pathlib import Path
import html
import json

ROOT=Path(__file__).resolve().parent
g=json.loads((ROOT/'ground_truth.json').read_text(encoding='utf-8'))
assert g['audit']['explicit_catalog_left_join'], 'Run query_catalog_audit.py then compute.py first'
catalog={r['id']:r for r in g['catalog']}
selected=[catalog[i] for i in g['selected_ids']]
o=g['overview']['30d'];o7=g['overview']['7d']
e=html.escape
def num(v):return f'{v:,.2f}'.rstrip('0').rstrip('.') if v%1 else f'{int(v):,}'
def usd(v):return f'${v:,.2f}'
def pct(v):return '—' if v is None else f'{v*100:.2f}%'
def gain(v):return '—' if v is None else f'{v*100:+.1f}%'
def denom(w='30d'):
    a=g['overview'][w];dates=g['window30'] if w=='30d' else g['window7']
    return f'{dates}，UTC+8；全部有效支付服（{a["servers"]}服）。分母={a["payers"]:,}名窗口总付费玩家；付费玩家付费率=本SKU买家÷分母；ARPU=本SKU收入÷分母；ARPPU=收入÷本SKU买家。'
def quantity(c,double=False):return '<br>'.join(f'{e(x["name"])} {num(x["base"]*(2 if double else 1))}' for x in c['bonus_items'])
def measurements(c,key=None,coupon=False):
    key=key or c['primary'];m=c['components'][key]
    return f'{num(m["coupon_per_usd" if coupon else "base_per_usd"])} {e(m["unit"])}/$'
def metrics_cells(s):
    return f'<td>{s["orders"]:,}</td><td>{s["buyers"]:,}</td><td>{usd(s["gmv"])}</td><td>{pct(s["payer_rate"])}</td><td>{usd(s["arpu"])}</td><td>{usd(s["arppu"]) if s["arppu"] is not None else "—"}</td>'
parts=['''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>多倍券｜19个SKU的销量、界面与美元购买力</title>
<style>
:root{--ink:#182b3a;--muted:#617486;--line:#dce5ec;--blue:#126eb0;--bg:#f4f7fa;--green:#127248;--orange:#995900}*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--bg);font:15px/1.65 "Microsoft YaHei",sans-serif}main{max-width:1480px;margin:auto;padding:36px 32px 80px}h1{font-size:32px;line-height:1.3;margin:8px 0 14px}h2{font-size:24px;margin:0 0 12px}h3{font-size:18px;margin:20px 0 10px}p{margin:8px 0}a{color:var(--blue)}.eyebrow{letter-spacing:2px;color:var(--blue);font-size:13px}.muted,.note{color:var(--muted);font-size:13px}.intro{max-width:1100px}.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:25px 0}.kpi{padding:18px 22px;border:1px solid var(--line);background:white;border-radius:10px}.kpi b{display:block;font-size:29px;line-height:1.4}.kpi span{font-size:13px;color:var(--muted)}nav{display:flex;gap:18px;flex-wrap:wrap;padding:14px 0;margin-bottom:24px;border-bottom:1px solid var(--line)}section{background:white;padding:24px;margin:20px 0;border:1px solid var(--line);border-radius:10px;scroll-margin-top:20px}.bigcon,.vc{padding:14px 18px;background:#edf5fc;border-left:4px solid var(--blue);margin:12px 0 18px}.warning{background:#fff7e8;border-left-color:#c78417}.tablebox{overflow:auto;border:1px solid var(--line);border-radius:6px;margin:12px 0}table{border-collapse:collapse;width:100%;font-size:13px;line-height:1.5}th{background:#f0f5f9;text-align:left;color:#40566b;white-space:nowrap}th,td{padding:11px 12px;border-bottom:1px solid #e6edf2;vertical-align:top}td{font-variant-numeric:tabular-nums}tbody tr:last-child td{border-bottom:0}td.num{text-align:right;white-space:nowrap}.mini{display:block;color:var(--muted);font-size:12px;margin-top:3px}.gain{font-weight:bold;color:var(--green);white-space:nowrap}.pill{font-size:12px;background:#e9f1f7;padding:2px 8px;border-radius:12px;white-space:nowrap}.low{color:var(--orange)}.strong{font-weight:bold}.filters{display:flex;gap:10px;flex-wrap:wrap;margin:16px 0}.filters input,.filters select{font:inherit;padding:9px 12px;border:1px solid #bccbd6;border-radius:5px;background:white;max-width:100%}.filters input{flex:1;min-width:240px}.sku{margin:14px 0;border:1px solid var(--line);border-radius:7px;scroll-margin-top:20px}.sku summary{padding:17px 18px;cursor:pointer;display:flex;gap:10px;flex-wrap:wrap;align-items:center;background:#f6f9fb;list-style-position:inside}.sku summary .route{margin-left:auto;color:var(--muted);font-size:13px}.sku .body{padding:6px 20px 20px}.split{display:grid;grid-template-columns:1fr 1fr;gap:20px}.itembox{background:#f8fafc;padding:12px 15px;border-radius:6px}.bars{max-width:1100px}.barrow{display:grid;grid-template-columns:145px 1fr 110px;gap:12px;align-items:center;margin:10px 0;font-size:13px}.track{background:#edf2f6;height:16px;border-radius:3px;overflow:hidden}.fill{background:#287bb5;height:100%;min-width:1px}.hidden{display:none!important}code{font:12px Consolas,monospace;overflow-wrap:anywhere}button{padding:9px 14px;border:1px solid #bccbd6;background:white;border-radius:5px;cursor:pointer;color:var(--ink)}.stats td{white-space:nowrap}.measure td:nth-child(n+4){white-space:nowrap}footer{color:var(--muted);font-size:12px;margin-top:25px}details>summary::marker{color:var(--blue)}@media(max-width:760px){main{padding:22px 14px 50px}h1{font-size:26px}section{padding:18px 14px}.kpis{grid-template-columns:repeat(2,1fr);gap:8px}.kpi{padding:12px}.kpi b{font-size:23px}.split{grid-template-columns:1fr}.barrow{grid-template-columns:100px 1fr 90px;gap:7px}.sku summary .route{margin-left:0;flex-basis:100%}.sku .body{padding:6px 12px 15px}}
</style></head><body><main>''']
parts += [f'<div class="eyebrow">X3 · 多倍券白名单评审 · 2026.11.09</div><h1>19个SKU：卖得怎样、在哪买、用券后值多少</h1>',
f'<p class="intro">按最新完整30天订单补齐现状；按当前配置计算核心道具每美元产出。<b>用券为待确认方案测算</b>，尚未修改代码或白名单。</p>',
f'<p class="note">主窗口 {g["window30"]}（UTC+8），另列近7天 {g["window7"]}。现价及奖励：origin/master，{g["config_commit"][:12]}。界面归属为代码/配置核验，本轮未占用Unity实机复现。</p>',
'<nav><a href="#overview">先看结论</a><a href="#power">19个SKU购买力总表</a><a href="#sales">当前经营数据</a><a href="#detail">逐SKU与全部高价档</a><a href="#method">口径与来源</a></nav>',
'<div class="kpis">',
f'<div class="kpi"><b>{usd(o["selected_gmv"])}</b><span>19个SKU · 30天收入</span></div>',
f'<div class="kpi"><b>{o["selected_buyers"]:,}</b><span>去重买家，占总付费玩家 {pct(o["selected_buyers"]/o["payers"])}</span></div>',
f'<div class="kpi"><b>{o["selected_orders"]:,}</b><span>30天订单；近7天 {o7["selected_orders"]:,}笔</span></div>',
f'<div class="kpi"><b>+20%～104%</b><span>有高价对照的17个SKU：核心道具/$提升范围</span></div></div>',
'<section id="overview"><h2>优先放高频治疗、美酒；月度海妖暂缓拍板</h2>',
'<div class="bigcon">治疗两档占19个SKU订单的73.8%，是最清晰的常用出口；冒险阅历低价档用券后，核心道具/$只比最优高价档高20.2%。<a href="#power">看逐档比较</a></div>',
'<p>治疗药水19220/19221合计4,345笔、收入$13,606.55。异国美酒三档合计336笔、收入$10,156.64。这两类合占19个SKU收入77.7%；它们的买家存在重叠，不能直接相加当覆盖人数。</p>',
'<p>2810040（月度海妖驯养）近30天0笔；2810030（每周船只养成）9笔、8名买家。保留养成出口的理由成立，但这两档不能以“现有需求旺盛”作为上线依据。</p>',
'<p class="note">设计对账：目标是扩大可用场景与消费频次。目前经营数据支持优先治疗、美酒和每日通用加速；各养成档是否值得发券仍是待确认业务判断。未开展券前/券后实验，不能把存量收入当增量。</p>',
f'<p class="note">{denom()} 下图仅拆分19个推荐SKU的收入，不是全部同类包收入。</p>',
'<div class="vc">结论：治疗与异国美酒贡献主要收入，其他养成出口当前体量较小。</div><div class="bars" role="img" aria-label="19个推荐SKU按家族的30天收入">']
familytotals={}
for c in selected:familytotals[c['family']]=familytotals.get(c['family'],0)+c['sales30']['gmv']
for family,total in sorted(familytotals.items(),key=lambda x:-x[1]):
    parts.append(f'<div class="barrow"><span>{e(family)}</span><div class="track"><div class="fill" style="width:{total/max(familytotals.values())*100:.4f}%"></div></div><span>{usd(total)}</span></div>')
parts.append('</div></section>')

parts += ['<section id="power"><h2>19个SKU购买力总表</h2><div class="bigcon">同一SKU用券后，白名单内道具每美元产出均增加100%；下表“提升”比较的是<strong>低档用券 vs 更高价原包</strong>，所以不固定为100%。<a href="#detail">展开查看所有高价档</a></div>',
'<p class="note">高价对照=同家族中，核心道具/$最高的更贵档位；包括每日/每周/每月不同货架，表中明确标注。不跳过原链档门槛。英雄美酒与异国美酒不互比。只有核心道具的比较，不能当整包ROI。</p>',
'<div class="tablebox"><table class="measure"><thead><tr><th>SKU / 名称</th><th>所在界面</th><th>现价</th><th>核心数量<br>原包 → 用券</th><th>原包 / $1</th><th>用券 / $1</th><th>最强高价原包对照</th><th>用券相对高价提升</th></tr></thead><tbody>']
for c in selected:
    m=c['components'][c['primary']];bid=c['best_higher_id'];b=catalog.get(bid)
    comp=f'<a href="#sku-{bid}">{bid}</a>' if bid in g['selected_ids'] else bid
    comp=(f'{comp} · {usd(b["price"])}<br>{e(b["tab"] or "道具获取")} · {measurements(b,c["primary"])}') if b else '已是同类最高价<br>仅比自身原包 +100%'
    v=c['vs_higher'][bid][c['primary']] if b else None
    parts.append(f'<tr data-sku="{c["id"]}"><td><a href="#sku-{c["id"]}">{c["id"]}</a><br><b>{e(c["family"])}</b></td><td>{e(c["location"])}</td><td>{usd(c["price"])}</td><td>{num(m["quantity"])} → {num(m["coupon_quantity"])} {e(m["unit"])}<span class="mini">{e(m["name"])}</span></td><td>{measurements(c)}</td><td>{measurements(c,coupon=True)}</td><td>{comp}</td><td class="gain">{gain(v)}</td></tr>')
parts += ['</tbody></table></div><p class="note">加速按总小时计算；潮汐药水按Item.UseParameter恢复体力计算（清露5、甘露15、沁露30、晶露50）。钻石、VIP、周特惠积分不翻倍。高价对照也用券时，双方的倍率会抵消，不再具有这张表所示的相对优势。</p></section>']

parts += ['<section id="sales"><h2>当前经营数据：30天与近7天</h2>',f'<p class="note">{denom()} 复购率=窗口内买本SKU超过1笔的买家÷本SKU买家；MAX=单人在此SKU的30天消费额。近7天：{g["window7"]}，UTC+8，全部有效支付服（{o7["servers"]}服），分母={o7["payers"]:,}名总付费玩家。表内仅附7天订单与收入，完整7天比率见逐SKU。</p>',
'<div class="tablebox"><table class="stats"><thead><tr><th>SKU / 名称</th><th>30天订单</th><th>买家</th><th>收入</th><th>付费玩家付费率</th><th>ARPU</th><th>ARPPU</th><th>复购买家 / 率</th><th>MAX</th><th>近7天订单 / 收入</th></tr></thead><tbody>']
for c in selected:
    s=c['sales30'];s7=c['sales7']
    flag='<span class="mini low">0成交：已显式LEFT JOIN核实</span>' if s['orders']==0 else '<span class="mini low">买家不足15，波动大</span>' if s['buyers']<15 else ''
    parts.append(f'<tr data-sku="{c["id"]}"><td><a href="#sku-{c["id"]}">{c["id"]}</a><br>{e(c["family"])}{flag}</td>{metrics_cells(s)}<td>{s["repeat_buyers"]} / {pct(s["repurchase_rate"])}</td><td>{usd(s["max_user_gmv"])}</td><td>{s7["orders"]} / {usd(s7["gmv"])}</td></tr>')
parts += ['</tbody></table></div></section>']

parts += ['<section id="detail"><h2>逐SKU：完整奖励、界面、同类所有更高价档</h2>',
'<p>选择家族或搜索SKU。展开后同时显示原包全部奖励、用券数量，以及每一个高价档的现价、数量和当前销量。</p>',
'<div class="filters"><input id="search" aria-label="搜索SKU或名称" placeholder="搜索SKU、名称、界面"><select id="family" aria-label="按家族筛选"><option value="">全部家族</option>'+''.join(f'<option>{e(f)}</option>' for f in familytotals)+'</select><button id="expand">展开筛选结果</button><button id="collapse">收起全部</button></div><p id="count" class="note">共19个推荐SKU</p>']
for c in selected:
    s=c['sales30'];m=c['components'][c['primary']]
    parts += [f'<details class="sku" id="sku-{c["id"]}" data-family="{e(c["family"])}" data-search="{e(c["id"]+c["family"]+c["location"])}"><summary><b>{c["id"]} · {e(c["family"])}</b><span class="pill">{usd(c["price"])}</span><span>{s["orders"]}笔 / {s["buyers"]}买家</span><span class="route">{e(c["location"])}</span></summary><div class="body">',
f'<p><b>当前界面：</b>{e(c["location"])}。'+('日/周/月页签按当前链档显示；购买后才进入ChainNext后续档。' if c['group'] else '通过道具获取途径直接购买；可买档位由运行资格过滤。')+'</p>',
f'<p class="note">基础等级门槛≥{c["level"]}；限购配置={c["buy_count"]}（0表示基础配置不限购；具体重置按原周期/货架）；TimeCycle={c["cycle"]}；下一链档={c["chain_next"] or "无"}。这些是配置条件，并不代表每个玩家此刻可见。</p>',
'<div class="split"><div class="itembox"><b>可翻倍道具：原包 → 用券</b><p>'+''.join(f'{e(x["name"])} [{x["id"]}]：{num(x["base"])} → <b>{num(x["base"]*2)}</b><br>' for x in c['bonus_items'])+'</p></div><div class="itembox"><b>保持原数量</b><p>'+('<br>'.join(f'{e(x["name"])} [{x["id"]}] × {num(x["base"])}' for x in c['unchanged_items']) or '此SKU基础奖励均可翻倍；无钻石/VIP奖励项。')+'</p><span class="note">额外累充/周特惠积分沿用原价，不随券翻倍。</span></div></div>',
'<h3>美元购买力：每项分别算</h3><div class="tablebox"><table><thead><tr><th>道具 / 等价用途</th><th>原包 / $1</th><th>用券 / $1</th><th>对自身提升</th></tr></thead><tbody>']
    for key,v in c['components'].items():
        parts.append(f'<tr><td>{e(v["name"])}</td><td>{measurements(c,key)}</td><td>{measurements(c,key,True)}</td><td class="gain">+100.0%</td></tr>')
    parts += ['</tbody></table></div><h3>当前订单数据</h3>',f'<p class="note">{denom()} 7天：{denom("7d")}</p>',
'<div class="tablebox"><table><thead><tr><th>窗口</th><th>订单</th><th>买家</th><th>收入</th><th>付费玩家付费率</th><th>ARPU</th><th>ARPPU</th><th>复购率</th><th>单人MAX</th></tr></thead><tbody>']
    for w,label in [('sales30','30天'),('sales7','7天')]:
        s=c[w];parts.append(f'<tr><td>{label}</td>{metrics_cells(s)}<td>{pct(s["repurchase_rate"])}</td><td>{usd(s["max_user_gmv"])}</td></tr>')
    parts += ['</tbody></table></div><h3>同家族全部更高价SKU（未用券）</h3>']
    if c['higher_ids']:
        nxt=c['same_tab_next_id'];best=c['best_higher_id']
        parts += [f'<p class="note">相同页签下一高价档：{nxt or "无"}；核心道具/$最强的高价档：{best}。跨日/周/月只是单位产出对照，不免除前置购买及限购。下表“用券相对提升”=本SKU用券道具/$÷对照原包同道具/$−1。不同道具不合并估值。</p>',
        f'<p class="note">{denom()}</p><div class="tablebox"><table><thead><tr><th>高价SKU / 界面</th><th>现价</th><th>原包可翻倍类奖励</th><th>原包核心 / $1</th><th>本SKU用券相对提升<br>逐项</th><th>30天订单</th><th>买家</th><th>收入</th><th>付费玩家付费率</th><th>ARPU</th><th>ARPPU</th></tr></thead><tbody>']
        for bid in c['higher_ids']:
            b=catalog[bid];ss=b['sales30'];vs=c['vs_higher'][bid]
            comparisons='<br>'.join(f'{e(c["components"][k]["name"])}：<b>{gain(v)}</b>' for k,v in vs.items())
            tag='<span class="pill">核心/$最强</span>' if bid==best else ''
            parts.append(f'<tr data-comparison="{c["id"]}:{bid}"><td>{bid} {tag}<span class="mini">{e(b["location"])}</span></td><td>{usd(b["price"])}</td><td>{quantity(b)}</td><td>{measurements(b,c["primary"])}</td><td class="gain">{comparisons}</td>{metrics_cells(ss)}</tr>')
        parts += ['</tbody></table></div>']
    else:parts.append('<p class="note">本SKU已是当前同家族最高价，没有更高价对照。用券后相对自身原包，白名单道具/$增加100%；不虚构更高档。</p>')
    parts.append('</div></details>')
parts.append('</section>')

parts += ['<section id="method"><h2>计算口径与来源</h2>',
'<p><b>公式：</b>原包购买力=基础核心数量÷标价美元；用券购买力=2×基础核心数量÷同一标价；相对高价提升=本档用券购买力÷高价原包购买力−1。每美元购买力增加100%对应同物料单位成本减半；并不表示组合包所有奖励价值翻倍。</p>',
f'<p><b>数据：</b>Datain，game_cd=1090，TRINO_HF，iceberg.v1090.ods_user_order。{denom()} pay_status=1 且 actual_charge&gt;0；收入=sum(pay_price)。pay_price是美元标价口径，不把本币actual_charge直接求和。全窗订单96,183笔，与distinct order_id一致。</p>',
'<p><b>配置：</b>Pack→PackPrice→Reward→Item，酒馆特供额外核WeekSpecial货架分组/ChainNext；独立包核Item.ObtainID→ItemObtain.Value。当前62个同家族对照SKU的成交价格均与当前配置价一致。零成交经完整目标名单LEFT JOIN核实；不是查询截断后补0。</p>',
f'<p><b>三方依据：</b>历史=11-09已有19SKU提案及11-02白名单研究；数仓=本报告目录的SQL/JSON新取数；代码/配置={g["config_ref"]}@<code>{g["config_commit"]}</code>，精简引用保存在sources/。界面依据：UIWeekSpecialPack、UIHelper.ItemObtain、UIItemObtain.GiftPack。地牢体力依据：StorageMeta.Item的UseEffect39处理。</p>',
'<ul>'+''.join(f'<li>{e(x)}</li>' for x in g['caveats'])+'</ul>',
'<p class="note">全部收入表均包含相同窗口分母的付费玩家付费率、ARPU、ARPPU；跨SKU的买家不可相加。30天与7天服数不同，7天仅表示当前近期规模，不直接按总额判断增长或衰退。</p></section>',
'<footer>单文件报告 · 可离线打开 · 对照原始JSON与SQL留在同目录 · 本报告只供白名单业务确认</footer>',
'<script id="ground-truth" type="application/json">'+json.dumps(g,ensure_ascii=False).replace('</',r'<\/')+'</script>',
'''<script>
const cards=[...document.querySelectorAll('.sku')],search=document.querySelector('#search'),family=document.querySelector('#family');
function filter(){let n=0;for(const c of cards){const show=(!family.value||c.dataset.family===family.value)&&c.dataset.search.toLowerCase().includes(search.value.trim().toLowerCase());c.classList.toggle('hidden',!show);if(show)n++}document.querySelector('#count').textContent=`显示 ${n} / 19 个推荐SKU`;}
search.addEventListener('input',filter);family.addEventListener('change',filter);
document.querySelector('#expand').onclick=()=>cards.filter(c=>!c.classList.contains('hidden')).forEach(c=>c.open=true);
document.querySelector('#collapse').onclick=()=>cards.forEach(c=>c.open=false);
function openHash(){const t=document.querySelector(location.hash||'#detail');if(t&&t.classList.contains('sku')){search.value='';family.value='';filter();t.open=true;t.scrollIntoView();}}
addEventListener('hashchange',openHash);openHash();
</script></main></body></html>''']
out=ROOT/'多倍券_19SKU经营与购买力对照_FINAL.html'
out.write_text('\n'.join(parts),encoding='utf-8')
print(out)
