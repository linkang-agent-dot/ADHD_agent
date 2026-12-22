# -*- coding: utf-8 -*-
"""万圣 vs 周年：节日花费逐级到达率折线图（分母 ≥$100 / ≥$200 两张小图）。
读 gt_144h.json（compute.py 产物）→ 输出 万圣vs周年_逐级转化_144h.html（单文件、无外链）。
换期复跑：换 GT 文件名与标题里的小时数即可。"""
import io
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
GT = os.path.join(HERE, 'gt_144h.json')
OUT = os.path.join(HERE, '万圣vs周年_逐级转化_144h.html')
STEPS = [200, 400, 600, 800]
BASES = [100, 200]
GROUPS = {'超R': ('chaoR',), '大R': ('daR',), '超R+大R': ('chaoR', 'daR')}

d = json.load(io.open(GT, encoding='utf-8'))
keys = [k for k in d if k != 'meta']
HW, AN = keys[0], keys[1]          # compute.py 写入顺序：万圣在前、周年在后
assert d[HW] and d[AN]


def series(rows, rls, base):
    v = [r['frev'] for r in rows if r['rlevel'] in rls and r['rev'] > 0]
    b = sum(1 for x in v if x >= base)
    pts = []
    for t in STEPS:
        if t <= base:
            continue
        k = sum(1 for x in v if x >= t)
        pts.append({'t': t, 'k': k, 'pct': round(k / b * 100, 1) if b else 0})
    return {'n': b, 'pts': pts}


data = {g: {str(b): {'hw': series(d[HW], rls, b), 'an': series(d[AN], rls, b)} for b in BASES}
        for g, rls in GROUPS.items()}
meta = d['meta']

HTML = r"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>累充逐级转化</title>
<style>
:root{--page:#f9f9f7;--surface:#fcfcfb;--ink:#1f1f1e;--ink2:#5c5c58;--muted:#8a8a85;--grid:#e6e6e2;--hw:#eb6834;--an:#2a78d6;--note:#f3f2ee}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--page:#0d0d0d;--surface:#1a1a19;--ink:#ededea;--ink2:#b4b4ae;--muted:#86867f;--grid:#2c2c2a;--hw:#d95926;--an:#3987e5;--note:#232321}}
:root[data-theme="dark"]{--page:#0d0d0d;--surface:#1a1a19;--ink:#ededea;--ink2:#b4b4ae;--muted:#86867f;--grid:#2c2c2a;--hw:#d95926;--an:#3987e5;--note:#232321}
*{box-sizing:border-box}body{margin:0;background:var(--page);color:var(--ink);font:14px/1.55 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif}
.wrap{max-width:1040px;margin:0 auto;padding:24px 16px 48px}
h1{font-size:20px;margin:0 0 4px}.sub{color:var(--ink2);margin:0 0 16px}
.verdict{background:var(--note);border-left:4px solid var(--hw);padding:10px 14px;border-radius:6px;margin:0 0 16px}
.bar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:0 0 12px}
.pill{border:1px solid var(--grid);background:var(--surface);color:var(--ink);padding:6px 14px;border-radius:999px;cursor:pointer;font:inherit}
.pill[aria-pressed="true"]{border-color:var(--ink);font-weight:600}
.legend{display:flex;gap:16px;color:var(--ink2);margin-left:auto}.legend i{display:inline-block;width:18px;height:2px;vertical-align:middle;margin-right:6px}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px}
.card{background:var(--surface);border:1px solid var(--grid);border-radius:10px;padding:14px 14px 8px;position:relative}
.card h2{font-size:15px;margin:0 0 2px}.card .n{color:var(--muted);font-size:12px;margin:0 0 6px}
svg{width:100%;height:auto;display:block;overflow:visible}
.tip{position:absolute;pointer-events:none;background:var(--ink);color:var(--surface);padding:6px 9px;border-radius:6px;font-size:12px;opacity:0;transition:opacity .1s;white-space:nowrap}
table{width:100%;border-collapse:collapse;margin-top:18px;background:var(--surface);font-size:13px}
th,td{border-bottom:1px solid var(--grid);padding:6px 8px;text-align:right}th:first-child,td:first-child{text-align:left}
th{color:var(--ink2);font-weight:600}
.foot{color:var(--muted);font-size:12px;margin-top:14px}
</style></head><body><div class="wrap">
<h1>加了 $800 累充后，超R 从 $200 往上走得更远了</h1>
<p class="sub">万圣（有夜玫瑰私密 $800 累充） vs 周年（无皮肤累充）· 开场后 144h 对齐 · 分母 = 节日花费达到起点的玩家</p>
<div class="verdict" id="verdict"></div>
<div class="bar" role="group" aria-label="人群">
<span id="pills"></span>
<span class="legend"><span><i style="background:var(--hw)"></i>万圣</span><span><i style="background:var(--an)"></i>周年</span></span>
</div>
<div class="grid2" id="charts"></div>
<table id="tbl"></table>
<p class="foot" id="foot"></p>
</div>
<script>
const DATA=__DATA__, META=__META__;
const VERDICT={
 '超R':'超R：$200→$400、$400→$600 两段都高于周年（分母 $200：76% vs 59%、60% vs 50%），到 $800 持平（窗口未结束，1 期到 10-27）。分母仅 25~41 人，方向判断，未验证。',
 '大R':'大R：两条线几乎重合，累充（门槛 $800）对大R没有可见作用。',
 '超R+大R':'合并看：$400、$600 两点万圣高 4~8 个百分点，$800 持平。'};
let cur='超R';
const css=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
function pills(){const box=document.getElementById('pills');box.innerHTML='';
 Object.keys(DATA).forEach(g=>{const b=document.createElement('button');b.className='pill';b.textContent=g;b.setAttribute('aria-pressed',g===cur);
 b.onclick=()=>{cur=g;render()};box.appendChild(b)});}
function chart(base){
 const s=DATA[cur][base], W=460,H=280,L=44,R=64,T=16,B=34;
 const xs=s.hw.pts.map(p=>p.t), x0=xs[0], x1=xs[xs.length-1];
 const X=t=>L+(xs.length===1?0:(t-x0)/(x1-x0))*(W-L-R), Y=v=>T+(1-v/100)*(H-T-B);
 let g='';
 for(let v=0;v<=100;v+=25){g+=`<line x1="${L}" x2="${W-R}" y1="${Y(v)}" y2="${Y(v)}" stroke="var(--grid)" stroke-width="1"/>`+
  `<text x="${L-8}" y="${Y(v)+4}" text-anchor="end" font-size="11" fill="var(--muted)">${v}%</text>`;}
 xs.forEach(t=>{g+=`<text x="${X(t)}" y="${H-12}" text-anchor="middle" font-size="12" fill="var(--ink2)">≥$${t}</text>`;});
 const line=(k,col)=>{const p=s[k].pts;const dpath=p.map((q,i)=>(i?'L':'M')+X(q.t)+' '+Y(q.pct)).join(' ');
  let o=`<path d="${dpath}" fill="none" stroke="${col}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>`;
  p.forEach(q=>{o+=`<circle cx="${X(q.t)}" cy="${Y(q.pct)}" r="4.5" fill="${col}" stroke="var(--surface)" stroke-width="2"/>`;});
  return o;};
 g+=line('an','var(--an)')+line('hw','var(--hw)');
 // 直标：末点右侧，避免重叠
 const eh=s.hw.pts.at(-1), ea=s.an.pts.at(-1); let yh=Y(eh.pct), ya=Y(ea.pct);
 if(Math.abs(yh-ya)<14){if(yh<ya){yh-=7;ya+=7}else{yh+=7;ya-=7}}
 g+=`<text x="${X(eh.t)+10}" y="${yh+4}" font-size="12" fill="var(--ink)">万圣 ${eh.pct}%</text>`;
 g+=`<text x="${X(ea.t)+10}" y="${ya+4}" font-size="12" fill="var(--ink2)">周年 ${ea.pct}%</text>`;
 // 悬停热区：每个阈值一条竖带
 xs.forEach((t,i)=>{const w=(W-L-R)/Math.max(xs.length-1,1);g+=`<rect class="hit" data-i="${i}" x="${X(t)-w/2}" y="${T}" width="${w}" height="${H-T-B}" fill="transparent"/>`;});
 return {svg:`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="分母 ≥$${base}：万圣与周年逐级到达率">${g}</svg>`, s, X, W};
}
function render(){pills();document.getElementById('verdict').textContent=VERDICT[cur];
 const box=document.getElementById('charts');box.innerHTML='';
 ['100','200'].forEach(base=>{const c=chart(base);const card=document.createElement('div');card.className='card';
  card.innerHTML=`<h2>分母：节日花费 ≥$${base} 的${cur}</h2><p class="n">万圣 ${c.s.hw.n} 人 · 周年 ${c.s.an.n} 人</p>${c.svg}<div class="tip"></div>`;
  box.appendChild(card);const tip=card.querySelector('.tip'), svg=card.querySelector('svg');
  card.querySelectorAll('.hit').forEach(r=>{r.addEventListener('mousemove',e=>{const i=+r.dataset.i,h=c.s.hw.pts[i],a=c.s.an.pts[i];
   tip.innerHTML=`到达 ≥$${h.t}<br>万圣 ${h.pct}%（${h.k}/${c.s.hw.n}）<br>周年 ${a.pct}%（${a.k}/${c.s.an.n}）<br>差 ${(h.pct-a.pct>0?'+':'')+(h.pct-a.pct).toFixed(1)} pp`;
   const rc=card.getBoundingClientRect();let lx=e.clientX-rc.left+12;if(lx>rc.width-170)lx-=190;tip.style.left=lx+'px';tip.style.top=(e.clientY-rc.top-10)+'px';tip.style.opacity=1;});
   r.addEventListener('mouseleave',()=>tip.style.opacity=0);});});
 let t='<tr><th>分母</th><th>阈值</th><th>万圣</th><th>周年</th><th>差</th></tr>';
 ['100','200'].forEach(b=>{const s=DATA[cur][b];s.hw.pts.forEach((h,i)=>{const a=s.an.pts[i];
  t+=`<tr><td>≥$${b}（${s.hw.n} / ${s.an.n} 人）</td><td>≥$${h.t}</td><td>${h.pct}%（${h.k}）</td><td>${a.pct}%（${a.k}）</td><td>${(h.pct-a.pct>0?'+':'')+(h.pct-a.pct).toFixed(1)} pp</td></tr>`;});});
 document.getElementById('tbl').innerHTML=t;
}
document.getElementById('foot').textContent=`口径：R 级=开场前一天快照；节日花费=节日白名单 SKU sum(pay_price)，pay_status=1；万圣 ${META.n_srv_hw} 服（10-16 15:46 开场）vs 周年 ${META.n_srv_an} 服（09-04 08:00）；各取开场后 ${META.hours}h；数据截至 ${META.data_max}。共同 94 服复核方向一致。人数少（20~40），差 2~3 人比例明显变化，结论为方向判断（未验证）。来源：KB\\产出-数据分析\\X3_万圣节_累充超R转化_20261022\\（gt_144h.json / gen_chart_funnel.py）。`;
render();
</script></body></html>"""

io.open(OUT, 'w', encoding='utf-8').write(
    HTML.replace('__DATA__', json.dumps(data, ensure_ascii=False)).replace('__META__', json.dumps(
        {k: meta[k] for k in ('hours', 'data_max', 'n_srv_hw', 'n_srv_an')}, ensure_ascii=False)))
print('ok', OUT)
for g in data:
    for b in data[g]:
        print(g, b, data[g][b]['hw']['n'], [p['pct'] for p in data[g][b]['hw']['pts']], data[g][b]['an']['n'], [p['pct'] for p in data[g][b]['an']['pts']])
