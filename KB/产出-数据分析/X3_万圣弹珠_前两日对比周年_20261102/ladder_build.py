# -*- coding: utf-8 -*-
"""q2d_raw.json → ladder.json → 分R付费阶梯对比图.html（单文件，无外链）。"""
import json, os, html
HERE = os.path.dirname(os.path.abspath(__file__))
raw = json.load(open(os.path.join(HERE, "q2d_raw.json"), encoding="utf-8"))
M = {"chaoR": "超R", "daR": "大R", "zhongR": "中R", "xiaoR": "小R"}
TIERS = ["超R", "大R", "中R", "小R", "未分级"]
BR = [(0, 10, "≤$10"), (10, 30, "$10–30"), (30, 100, "$30–100"), (100, 300, "$100–300"), (300, 1e9, "$300+")]
ORDER = ["周年福箱池2", "万圣弹珠", "周年弹珠"]
out = {"brackets": [b[2] for b in BR], "series": ORDER, "data": {}}
for basis in ("core", "line"):
    for n in ORDER:
        p = raw[n]; rl = p["rlevel"]; s = p["n_srv"]
        tiers = {t: dict(payers=0, buyers=[0]*5, rev=[0.0]*5) for t in TIERS}
        for u in p["users"]:
            t = M.get(rl.get(u["user_id"]), "未分级"); tiers[t]["payers"] += 1
            core = float(u["chain"]) + float(u["anchor"]); v = core if basis == "core" else core + float(u["bp"]) + float(u["daily"])
            if v <= 0: continue
            for i, (lo, hi, _) in enumerate(BR):
                if lo < v <= hi or (i == 0 and v <= hi):
                    tiers[t]["buyers"][i] += 1; tiers[t]["rev"][i] += v; break
        for t, d in tiers.items():
            out["data"].setdefault(basis, {}).setdefault(t, {})[n] = dict(
                payers=d["payers"], n_srv=s, buyers=d["buyers"], rev=[round(x, 2) for x in d["rev"]],
                pct=[round(b / d["payers"] * 100, 2) if d["payers"] else 0 for b in d["buyers"]],
                per_srv=[round(r / s, 2) for r in d["rev"]])
json.dump(out, open(os.path.join(HERE, "ladder.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

PAGE = r"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>分R付费阶梯对比</title>
<style>
:root{--bg:#f4f3ef;--surface:#fcfcfb;--t1:#0b0b0b;--t2:#52514e;--t3:#8a8984;--grid:#e6e5e0;--s1:#2a78d6;--s2:#eb6834;--s3:#1baf7a;--chip:#ecebe6}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#111110;--surface:#1a1a19;--t1:#f0efec;--t2:#c3c2b7;--t3:#8f8e87;--grid:#2c2c2a;--s1:#3987e5;--s2:#d95926;--s3:#199e70;--chip:#2a2a28}}
:root[data-theme="dark"]{--bg:#111110;--surface:#1a1a19;--t1:#f0efec;--t2:#c3c2b7;--t3:#8f8e87;--grid:#2c2c2a;--s1:#3987e5;--s2:#d95926;--s3:#199e70;--chip:#2a2a28}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--t1);font:14px/1.55 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:24px 16px 48px}
h1{font-size:22px;margin:0 0 4px}.sub{color:var(--t2);margin:0 0 16px}
.ctl{display:flex;flex-wrap:wrap;gap:16px;align-items:center;margin:12px 0 8px}
.seg{display:inline-flex;background:var(--chip);border-radius:8px;padding:3px}
.seg button{border:0;background:transparent;color:var(--t2);padding:6px 12px;border-radius:6px;cursor:pointer;font:inherit}
.seg button.on{background:var(--surface);color:var(--t1);box-shadow:0 1px 2px rgba(0,0,0,.12)}
.legend{display:flex;gap:16px;flex-wrap:wrap;color:var(--t2);font-size:13px}.legend i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px;vertical-align:-1px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:12px}
.card{background:var(--surface);border-radius:12px;padding:14px 14px 8px}
.card h3{margin:0;font-size:15px}.card .meta{color:var(--t3);font-size:12px;margin-bottom:4px}
.note{background:var(--surface);border-radius:12px;padding:14px 16px;margin:12px 0;color:var(--t2)}
.note b{color:var(--t1)}
svg text{fill:var(--t2);font-size:11px}svg .val{fill:var(--t1);font-size:10px}
#tip{position:fixed;pointer-events:none;background:var(--surface);color:var(--t1);border-radius:8px;padding:8px 10px;font-size:12px;box-shadow:0 4px 16px rgba(0,0,0,.18);display:none;z-index:9}
table{border-collapse:collapse;width:100%;font-size:12px;background:var(--surface);border-radius:12px;overflow:hidden}
th,td{padding:6px 8px;text-align:right;border-bottom:1px solid var(--grid)}th:first-child,td:first-child,th:nth-child(2),td:nth-child(2){text-align:left}
details{margin-top:16px}summary{cursor:pointer;color:var(--t2)}
.tw{overflow-x:auto}
</style></head><body><div class="wrap">
<h1>分 R 付费阶梯：周年福箱池2 vs 万圣弹珠（周年弹珠参照）</h1>
<p class="sub">各期开场后前两个完整 UTC 日 · 福箱池2 09-21~22（94 服）· 万圣弹珠 10-31~11-01（82 服）· 周年弹珠 09-14~15（96 服）· 每人按两天内在该玩法线的付费额落档</p>
<div class="note">__CONCL__</div>
<div class="ctl">
 <div class="seg" id="m"><button data-v="pct" class="on">人数占该层付费玩家 %</button><button data-v="per_srv">每服金额 $</button></div>
 <div class="seg" id="b"><button data-v="core" class="on">核心（连锁+锚点）</button><button data-v="line">线合计（+通行证+每日）</button></div>
 <div class="legend" id="lg"></div>
</div>
<div class="grid" id="g"></div>
<p class="sub" style="margin-top:10px;font-size:12px">分母：人数占比 = 该层两天内全游戏付费人数（服数不同也能比）；金额 = 该档付费 ÷ 服数。R 级 = 开场前一天快照，快照没收录的付费玩家记「未分级」。「线合计」里万圣弹珠含每日礼包 800045-49、福箱池2 含周年每日礼包W3 800020-24（送钥匙）；周年弹珠的每日礼包 09-16 才开卖，前两天没有。</p>
<details><summary>数据表</summary><div class="tw"><table id="tb"></table></div></details>
</div><div id="tip"></div>
<script>
const D=__DATA__;const COL={"周年福箱池2":"var(--s1)","万圣弹珠":"var(--s2)","周年弹珠":"var(--s3)"};
let M="pct",B="core";
document.getElementById("lg").innerHTML=D.series.map(s=>`<span><i style="background:${COL[s]}"></i>${s}</span>`).join("");
const tip=document.getElementById("tip");
function fmt(v){return M==="pct"?v.toFixed(1)+"%":"$"+(v>=100?v.toFixed(0):v.toFixed(1))}
function draw(){
 const g=document.getElementById("g");g.innerHTML="";
 const T=Object.keys(D.data[B]);
 for(const t of T){
  const S=D.data[B][t];let mx=0;D.series.forEach(s=>S[s][M].forEach(v=>mx=Math.max(mx,v)));mx=mx||1;
  const W=340,H=210,L=40,R=8,Tp=14,Bt=26,pw=W-L-R,ph=H-Tp-Bt,nb=D.brackets.length,gw=pw/nb,bw=Math.min(18,(gw-12)/3);
  const nice=(x)=>{const p=Math.pow(10,Math.floor(Math.log10(x)));const f=x/p;return (f<=1?1:f<=2?2:f<=5?5:10)*p};const top=nice(mx);
  let sv=`<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="${t} 付费阶梯">`;
  for(let k=0;k<=4;k++){const y=Tp+ph-ph*k/4;sv+=`<line x1="${L}" x2="${W-R}" y1="${y}" y2="${y}" stroke="var(--grid)"/><text x="${L-6}" y="${y+3}" text-anchor="end">${M==="pct"?+(top*k/4).toFixed(2)+"%":"$"+(+(top*k/4).toFixed(2))}</text>`}
  D.brackets.forEach((bk,i)=>{const x0=L+gw*i+(gw-bw*3-4)/2;
   D.series.forEach((s,j)=>{const v=S[s][M][i];const h=v/top*ph;const x=x0+j*(bw+2),y=Tp+ph-h;
    if(h>0)sv+=`<path d="M${x},${Tp+ph}V${y+Math.min(4,h)}a${Math.min(4,h)},${Math.min(4,h)} 0 0 1 ${Math.min(4,h)},-${Math.min(4,h)}H${x+bw-Math.min(4,h)}a${Math.min(4,h)},${Math.min(4,h)} 0 0 1 ${Math.min(4,h)},${Math.min(4,h)}V${Tp+ph}Z" fill="${COL[s]}"/>`;
    sv+=`<rect x="${x-1}" y="${Tp}" width="${bw+2}" height="${ph}" fill="transparent" data-t="${t}" data-s="${s}" data-i="${i}"/>`});
   sv+=`<text x="${L+gw*i+gw/2}" y="${H-8}" text-anchor="middle">${bk}</text>`});
  sv+=`<line x1="${L}" x2="${W-R}" y1="${Tp+ph}" y2="${Tp+ph}" stroke="var(--t3)"/></svg>`;
  const meta=D.series.map(s=>{const b=S[s].buyers.reduce((a,c)=>a+c,0);return `${s.replace("周年","周")} 付费${S[s].payers}·买${b}`}).join(" ｜ ");
  const c=document.createElement("div");c.className="card";c.innerHTML=`<h3>${t}</h3><div class="meta">${meta}</div>`+sv;g.appendChild(c)}
 g.querySelectorAll("rect[data-s]").forEach(r=>{r.onmousemove=e=>{const S=D.data[B][r.dataset.t][r.dataset.s],i=+r.dataset.i;
  tip.innerHTML=`<b>${r.dataset.t} · ${r.dataset.s}</b><br>${D.brackets[i]}：${S.buyers[i]} 人（占该层付费 ${S.pct[i].toFixed(1)}%）<br>金额 $${S.rev[i].toFixed(0)}，每服 $${S.per_srv[i].toFixed(1)}`;
  tip.style.display="block";tip.style.left=Math.min(e.clientX+12,innerWidth-230)+"px";tip.style.top=(e.clientY+12)+"px"};r.onmouseleave=()=>tip.style.display="none"});
 let h=`<tr><th>R级</th><th>期次</th><th>付费人数</th>`+D.brackets.map(b=>`<th>${b} 人</th><th>${b} $</th>`).join("")+`</tr>`;
 for(const t of Object.keys(D.data[B]))for(const s of D.series){const S=D.data[B][t][s];h+=`<tr><td>${t}</td><td>${s}</td><td>${S.payers}</td>`+S.buyers.map((b,i)=>`<td>${b}</td><td>${S.rev[i].toFixed(0)}</td>`).join("")+`</tr>`}
 document.getElementById("tb").innerHTML=h}
for(const id of ["m","b"])document.getElementById(id).onclick=e=>{const v=e.target.dataset.v;if(!v)return;
 document.querySelectorAll(`#${id} button`).forEach(x=>x.classList.toggle("on",x===e.target));if(id==="m")M=v;else B=v;draw()};
draw();
</script></body></html>"""
concl = open(os.path.join(HERE, "ladder_concl.html"), encoding="utf-8").read() if os.path.exists(os.path.join(HERE, "ladder_concl.html")) else "（结论待补）"
open(os.path.join(HERE, "分R付费阶梯对比图.html"), "w", encoding="utf-8").write(
    PAGE.replace("__DATA__", json.dumps(out, ensure_ascii=False)).replace("__CONCL__", concl))
print("ok")
