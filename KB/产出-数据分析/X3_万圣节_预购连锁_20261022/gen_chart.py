# -*- coding: utf-8 -*-
"""读 summary_<tag>.json → 万圣预购连锁_对比图_<tag>.html（单文件、无外链；数字只取 JSON）。
用法：python gen_chart.py now
配色经 dataviz validate_palette.js 校验：light #2a78d6/#eb6834、dark #3987e5/#d95926 全 PASS。"""
import sys, json, os
sys.stdout.reconfigure(encoding="utf-8")
D = os.path.dirname(os.path.abspath(__file__))
tag = sys.argv[1] if len(sys.argv) > 1 else "now"
S = json.load(open(os.path.join(D, f"summary_{tag}.json"), encoding="utf-8"))
M = S["meta"]
R = ["超R", "大R", "中R", "小R", "快照外"]
rate = [dict(k=k, rate=S["by_r"][k]["buy_rate"] or 0, b=S["by_r"][k]["buyers"], n=S["by_r"][k]["payers"]) for k in R + ["合计"]]
comp = [dict(k=k, b=S["composition"][k]) for k in R]
shift = [dict(k=k, b=S["shift"][k]["buyers"]["fest_excl_pre"], nb=S["shift"][k]["nonbuyers"]["fest_excl_pre"],
              fb=S["shift"][k]["buyers"]["fubox"], fnb=S["shift"][k]["nonbuyers"]["fubox"]) for k in ["超R", "大R", "合计"]]
A = S["by_r"]["合计"]
data = dict(rate=rate, comp=comp, shift=shift, p2=S["p2"], kpi=dict(rev=A["rev"], buyers=A["buyers"], payers=A["payers"],
            rate=A["buy_rate"], arppu=A["arppu"], d3=S["d3"]["claimed"], d3n=S["d3"]["buyers"], share=A["pre_share_of_fest"]),
            meta=dict(L=M["L"][:16], E=M["E"][:16], h=S["H_window"], hp=S["H_pre"], n_srv=M["n_servers"], rl=M["rl_date"]))

HTML = r"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>万圣预购连锁</title>
<style>
:root{--surface:#fcfcfb;--card:#ffffff;--ink:#0b0b0b;--ink2:#52514e;--muted:#8a8984;--grid:#e6e5e1;--s1:#2a78d6;--s2:#eb6834;--ref:#52514e;color-scheme:light}
@media (prefers-color-scheme:dark){:root:where(:not([data-theme="light"])){--surface:#1a1a19;--card:#232321;--ink:#ffffff;--ink2:#c3c2b7;--muted:#8f8e86;--grid:#383835;--s1:#3987e5;--s2:#d95926;--ref:#c3c2b7;color-scheme:dark}}
:root[data-theme="dark"]{--surface:#1a1a19;--card:#232321;--ink:#ffffff;--ink2:#c3c2b7;--muted:#8f8e86;--grid:#383835;--s1:#3987e5;--s2:#d95926;--ref:#c3c2b7;color-scheme:dark}
*{box-sizing:border-box}html,body{overflow-x:hidden}body{margin:0;background:var(--surface);color:var(--ink);font:14px/1.55 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif}
.wrap{max-width:1080px;margin:0 auto;padding:24px 16px 40px}h1{font-size:22px;margin:0 0 4px}.sub{color:var(--ink2);font-size:13px;margin:0 0 18px}
.verdict{border-left:4px solid #c98500;background:var(--card);padding:12px 14px;border-radius:6px;margin-bottom:16px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin-bottom:16px}
.kpi{background:var(--card);border:1px solid var(--grid);border-radius:8px;padding:10px 12px}.kpi .v{font-size:22px;font-weight:600}.kpi .l{color:var(--ink2);font-size:12px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}@media(max-width:760px){.grid{grid-template-columns:1fr}}
.grid>*,.kpis>*{min-width:0}.card{background:var(--card);border:1px solid var(--grid);border-radius:8px;padding:14px}.card.full{grid-column:1/-1}
.card h2{font-size:15px;margin:0 0 2px}.card .con{font-size:13px;color:var(--ink);margin:0 0 8px;border-left:3px solid var(--s1);padding-left:8px}
.note{color:var(--muted);font-size:12px;margin-top:6px}svg{width:100%;height:auto;display:block}
svg text{fill:var(--ink2);font-size:12px}svg .val{fill:var(--ink);font-weight:600}.legend{display:flex;gap:16px;font-size:12px;color:var(--ink2);margin:4px 0}
.sw{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:-1px}
#tip{position:fixed;pointer-events:none;background:var(--card);color:var(--ink);border:1px solid var(--grid);border-radius:6px;padding:6px 9px;font-size:12px;box-shadow:0 2px 8px rgba(0,0,0,.15);display:none;max-width:280px}
details{margin-top:14px;background:var(--card);border:1px solid var(--grid);border-radius:8px;padding:10px 14px}table{border-collapse:collapse;width:100%;font-size:12px}
td,th{border-bottom:1px solid var(--grid);padding:4px 6px;text-align:right}td:first-child,th:first-child{text-align:left}.tw{overflow-x:auto}
</style></head><body><div class="wrap">
<h1>万圣预购连锁 106910 · 卖得怎么样 / 是不是收鲸口</h1>
<p class="sub" id="sub"></p>
<div class="verdict" id="verdict"></div>
<p class="sub" id="design"></p>
<div class="kpis" id="kpis"></div>
<div class="grid">
 <div class="card" id="sec-rate"><h2>按 R 级购买率 vs P2 预购中位 2.0%</h2><p class="con" id="c1"></p><div id="g1"></div>
  <div class="note">分母 = 该 R 级在 82 服、预购窗口内付过费的玩家；R 级 = 10-18 快照；「快照外」= 快照里没有的付费玩家（n 小）。P2 中位 2.0% / $167.7 的分母口径未核，且 P2 是多档、这里单档，仅同名参考。</div></div>
 <div class="card" id="sec-comp"><h2>买家的 R 级构成（21 人）</h2><p class="con" id="c2"></p><div id="g2"></div>
  <div class="note">单档 $99.99 限购 1 次，ARPPU 固定 $99.99，结构上到不了 P2 的 $167.7。</div></div>
 <div class="card full" id="sec-shift"><h2>新增还是分流：节日（除预购）每小时花费，预购窗 ÷ 预购前窗</h2><p class="con" id="c3"></p>
  <div class="legend"><span><span class="sw" style="background:var(--s1)"></span>预购买家</span><span><span class="sw" style="background:var(--s2)"></span>同 R 级没买预购的付费玩家</span><span>虚线 = 1.0×（没变）</span></div>
  <div id="g3"></div><div class="note" id="n3"></div></div>
</div>
<details><summary>数据表</summary><div class="tw" id="tbl"></div><div class="note">分母：购买率、ARPU = 该 R 级预购窗口付费人（合计 N=1,290）；÷节日付费人 = 同窗买过节日 SKU 的付费人（合计 N=636）；ARPPU = 买家。收入 = sum(pay_price)，pay_status=1 且 actual_charge&gt;0。</div></details>
</div><div id="tip"></div>
<script>
const D=__DATA__;
const $=id=>document.getElementById(id),pc=x=>(x*100).toFixed(1)+'%',mo=x=>'$'+Number(x).toLocaleString('en-US',{maximumFractionDigits:2});
const m=D.meta,k=D.kpi;
$('sub').textContent=`窗口 ${m.L} → ${m.E} 北京（${m.h.toFixed(1)}h，预购审批放行后）· ${m.n_srv} 服（W1 102 服里 20 服 10-19 中午已合服）· R 级 ${m.rl} 快照 · 收入 sum(pay_price) 剔测试单`;
$('verdict').innerHTML=`<b>判词（方向，窗口只有 ${m.h.toFixed(0)}h）：</b>买家确实以超R/大R 为主，但这是「$99.99 一次性门票」，不是收鲸口——<a href="#sec-rate">超R 只有 1/8 买</a>，摊到每个付费超R 只多 $12.5；<a href="#sec-shift">超R 买家买完后其他节日花费速度掉到 0.33×（没买的超R 1.22×）</a>，大R 方向相反（2.27× vs 1.48×），合计偏「分流」，n 只有 7~19，未验证。<a href="#sec-comp">买家构成 →</a>`;
[[mo(k.rev),'预购收入'],[k.buyers+' 人','买家（付费玩家 '+k.payers+'）'],[pc(k.rate),'购买率（P2 中位 2.0%）'],[mo(k.arppu),'ARPPU（P2 中位 $167.7）'],[k.d3+'/'+k.d3n,'D3 钥匙档已领'],[pc(k.share),'占同窗节日流水']].forEach(([v,l])=>{$('kpis').insertAdjacentHTML('beforeend',`<div class="kpi"><div class="v">${v}</div><div class="l">${l}</div></div>`)});
$('design').innerHTML='<b>设计对账</b>（排期评估 2026-10-08 第 36 行）：意图＝新增收鲸口、内容和福箱连锁 716 错开 → 实际：人群命中（超R/大R 占买家 2/3）/ 深度没拉（单档 $99.99 封顶）/ 内容没错开（D0 档＝716 的 $99.99 档把 400 钥匙换成岛屿皮+信物，D3 免费档又发 125 钥匙）。';
const tip=$('tip');document.addEventListener('mousemove',e=>{const t=e.target.closest('[data-tip]');if(!t){tip.style.display='none';return}tip.innerHTML=t.dataset.tip;tip.style.display='block';tip.style.left=Math.min(e.clientX+12,innerWidth-290)+'px';tip.style.top=(e.clientY+12)+'px'});
function hbars(el,rows,{max,fmt,label,ref,refLabel,color}){const W=480,lh=34,top=10,left=64,right=120,H=top+rows.length*lh+26,w=W-left-right,x=v=>left+w*v/max;
 let s=`<svg viewBox="0 0 ${W} ${H}" role="img">`;for(let i=0;i<=4;i++){const v=max*i/4,xx=x(v);s+=`<line x1="${xx}" x2="${xx}" y1="${top}" y2="${H-22}" stroke="var(--grid)"/><text x="${xx}" y="${H-6}" text-anchor="middle">${fmt(v)}</text>`}
 rows.forEach((r,i)=>{const y=top+i*lh+6,bw=Math.max(x(r.v)-left,2);s+=`<text x="${left-8}" y="${y+14}" text-anchor="end">${r.k}</text><g data-tip="${r.tip}"><rect x="${left}" y="${y-4}" width="${w+right-10}" height="${lh-4}" fill="transparent"/><rect x="${left}" y="${y}" width="${bw}" height="20" rx="4" fill="${color(r)}"/></g><text class="val" x="${Math.max(left+bw,ref!=null&&x(ref)+4>left+bw&&x(ref)-left-bw<40?x(ref)+2:0)+6}" y="${y+14}">${label(r)}</text>`});
 if(ref!=null){const xx=x(ref);s+=`<line x1="${xx}" x2="${xx}" y1="${top-4}" y2="${H-22}" stroke="var(--ref)" stroke-width="1.5" stroke-dasharray="5 4"/><text x="${xx+4}" y="${top+4}" style="fill:var(--ink)">${refLabel}</text>`}
 el.innerHTML=s+'</svg>'}
const r1=D.rate.map(r=>({k:r.k,v:r.rate,tip:`${r.k}：${r.b} / ${r.n} 付费玩家 = ${pc(r.rate)}${r.n<15||r.b<15?'（n 小，波动大）':''}`,r}));
hbars($('g1'),r1,{max:0.15,fmt:v=>(v*100).toFixed(0)+'%',label:r=>`${pc(r.v)}（${r.r.b}/${r.r.n}）`,ref:D.p2.pay_rate,refLabel:'P2 2.0%',color:r=>r.k==='合计'?'var(--ink2)':'var(--s1)'});
const sR=D.rate.find(r=>r.k==='超R'),aR=D.rate.find(r=>r.k==='合计');
$('c1').textContent=`超R ${pc(sR.rate)}、大R ${pc(D.rate[1].rate)} 远高于 P2 中位；中R/小R 不到 1%。合计 ${pc(aR.rate)}，略低于 P2 中位（窗口只有 3 天、活动还剩 15 天，方向不差）。`;
const tot=D.comp.reduce((a,b)=>a+b.b,0);
hbars($('g2'),D.comp.map(r=>({k:r.k,v:r.b,tip:`${r.k}：${r.b} 人，占买家 ${pc(r.b/tot)}`})),{max:8,fmt:v=>v.toFixed(0),label:r=>`${r.v} 人 · ${pc(r.v/tot)}`,color:()=>'var(--s1)'});
$('c2').textContent=`超R+大R ${D.comp[0].b+D.comp[1].b}/${tot} 人（${pc((D.comp[0].b+D.comp[1].b)/tot)}）：买的人确实偏头部，但每人只能买一份 $99.99。`;
// 分组柱：每组两根（买家/非买家），比值
(function(){const W=960,H=240,top=16,left=60,bot=40,gw=(W-left-20)/D.shift.length,max=1.6,y=v=>top+(H-top-bot)*(1-Math.min(v,max)/max);
 let s=`<svg viewBox="0 0 ${W} ${H}" role="img">`;[0,0.5,1,1.5].forEach(v=>{s+=`<line x1="${left}" x2="${W-10}" y1="${y(v)}" y2="${y(v)}" stroke="var(--grid)"/><text x="${left-8}" y="${y(v)+4}" text-anchor="end">${v.toFixed(1)}×</text>`});
 s+=`<line x1="${left}" x2="${W-10}" y1="${y(1)}" y2="${y(1)}" stroke="var(--ref)" stroke-width="1.5" stroke-dasharray="5 4"/>`;
 D.shift.forEach((g,i)=>{const cx=left+gw*i+gw/2,bw=46;[[g.b,g.fb,'var(--s1)','买家',-bw-2],[g.nb,g.fnb,'var(--s2)','非买家',2]].forEach(([a,f,c,nm,dx])=>{const v=a.ratio||0,yy=y(v);
  s+=`<g data-tip="${g.k}·${nm}（两段窗都付费 n=${a.n}）<br>节日除预购：${mo(a.pre_per_h)}/h → ${mo(a.win_per_h)}/h = ${v.toFixed(2)}×<br>其中福箱族：${(f.ratio||0).toFixed(2)}×<br>人数 升 ${a.n_up} / 降 ${a.n_down}"><rect x="${cx+dx}" y="${yy}" width="${bw}" height="${y(0)-yy}" rx="4" fill="${c}"/></g><text class="val" x="${cx+dx+bw/2}" y="${yy-5}" text-anchor="middle">${v.toFixed(2)}×</text>`});
  s+=`<text x="${cx}" y="${H-20}" text-anchor="middle" style="fill:var(--ink)">${g.k}</text><text x="${cx}" y="${H-5}" text-anchor="middle">n 买家 ${g.b.n} / 非买家 ${g.nb.n}</text>`});
 $('g3').innerHTML=s+'</svg>'})();
const g=D.shift.find(x=>x.k==='合计');
$('c3').textContent=`买家在预购窗里的其他节日花费速度是之前的 ${g.b.ratio.toFixed(2)}×（${g.b.n_down}/${g.b.n} 人下降），同 R 级没买的人是 ${g.nb.ratio.toFixed(2)}×；福箱族 ${g.fb.ratio.toFixed(2)}× vs ${g.fnb.ratio.toFixed(2)}×。方向偏「分流」，未验证。`;
$('n3').textContent=`人群 = 两段窗都付过费的人（买家/非买家同条件）。前窗 = 万圣开场 10-16 15:46 → 预购放行（${m.hp.toFixed(1)}h），含节日开场峰；买家 n 只有个位到 19，单个大户能改方向（超R 买家前窗有 1 人福箱 $1,020），只给方向。`;
let t='<table><tr><th>R 级</th><th>窗口付费人</th><th>节日付费人</th><th>买家</th><th>购买率</th><th>÷节日付费人</th><th>收入</th><th>ARPU</th><th>ARPPU</th></tr>';
__TBL__.forEach(r=>{t+=`<tr><td>${r.k}</td><td>${r.payers}</td><td>${r.fest_payers}</td><td>${r.buyers}</td><td>${pc(r.buy_rate||0)}</td><td>${pc(r.buy_rate_of_fest_payers||0)}</td><td>${mo(r.rev)}</td><td>${mo(r.arpu||0)}</td><td>${r.arppu?mo(r.arppu):'-'}</td></tr>`});
$('tbl').innerHTML=t+'</table>';
</script></body></html>"""
tbl = [dict(k=k, **S["by_r"][k]) for k in R + ["合计"]]
out = HTML.replace("__DATA__", json.dumps(data, ensure_ascii=False)).replace("__TBL__", json.dumps(tbl, ensure_ascii=False))
fn = os.path.join(D, f"万圣预购连锁_对比图_{tag}.html")
open(fn, "w", encoding="utf-8").write(out)
print("saved", fn)
