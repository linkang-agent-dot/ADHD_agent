"use strict";
const G=JSON.parse(document.querySelector('#evidence').textContent);
const $=id=>document.getElementById(id);
const h=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const num=(v,n=0)=>new Intl.NumberFormat('en-US',{minimumFractionDigits:n,maximumFractionDigits:n}).format(v);
const usd=(v,n=0)=>'$'+num(v,n);
const pct=(v,n=1)=>num(v*100,n)+'%';
const u=(v,n=0)=>typeof v==='number'?usd(v,n):'—';
const ratio=(x,y)=>y?x/y:0;
const sum=xs=>xs.reduce((a,b)=>a+b,0);
const span=(a,b)=>a===b?'D'+a:'D'+a+'–'+b;
const cssColors={complete:'#08776b',historic:'#607ea2',recent:'#bc5a34'};
const C=G.cohorts.complete, E=G.evidence;
const d0=n=>C.daily[n-1];
const N=C.window.nile, W=C.window.firstweek;
const fest=src=>(src.cat.nile||0)+(src.cat.voy||0)+(src.cat.calendar||0);
const M={arpu:['每活跃流水','USD / DAU',x=>usd(x,2)],revd:['每服流水','USD / 服日',x=>usd(x)],daud:['每服活跃','人 / 服日',x=>num(x)],rate:['付费率','商品买家 / DAU',pct],arppu:['买家客单','USD / 商品买家',x=>usd(x,2)],first:['首次买家','每服 / 日',x=>num(x,1)]};
let activeC='complete',metric='arpu',day=16,skuRange='all',skuCat='all',limit=12;
const cv=()=>G.cohorts[activeC];
const dateRange=(co,n)=>co.dates[n][0]+' 至 '+co.dates[n][1];
const dayVal=(d,k)=>k==='first'?d.first/d.servers:d[k];
const kpi=(lbl,value,sub,attr='')=>'<div class="tile" '+attr+'><label>'+lbl+'</label><strong>'+value+'</strong><small>'+sub+'</small></div>';
function resp(){
 $('cutoff').textContent=G.cutoff;
 $('heroText').innerHTML='最近完整 '+C.ns+' 服里，<b>D1–7 已完成 '+pct(W.first/C.total.first)+' 的首次商品购买</b>。开服潮之后，两次强势高点跟着海妖上新走。尼罗有自己的窗口，但不负责整月的付费底盘。';
 $('kpis').innerHTML=[
  kpi('D1–D32 商品流水',usd(C.total.rev),'16 服 · 美元标价口径','data-k="rev"'),
  kpi('D1–7 首次买家占比',pct(W.first/C.total.first),num(W.first)+' / '+num(C.total.first)+' 人','data-k="first"'),
  kpi('D14 每活跃流水',usd(d0(14).arpu,2),'提亚马特首发 · '+pct(d0(14).cat.siren/d0(14).rev)+' 来自海妖','data-k="d14"'),
  kpi('D19–28 两条尼罗线',pct(fest(N)/N.rev),usd(fest(N))+' / '+usd(N.rev),'data-k="nile"')
 ].join('');
 $('rhythmCall').innerHTML='<b>D14–15 → D16–18，核心变化是客单回落。</b> 买家客单 '+usd(C.stages[3].arppu,2)+' → '+usd(C.stages[4].arppu,2)+'，商品付费率只从 '+pct(C.stages[3].rate)+' 到 '+pct(C.stages[4].rate)+'；每活跃玩家流水 '+usd(C.stages[3].arpu,2)+' → '+usd(C.stages[4].arpu,2)+'。 <a href="#festival">看 D16 怎么试</a>';
 $('scheduleCall').innerHTML='<b>D16–18 有开场空间，但不是无人竞争。</b> D16–17 还碰到常规航海，D17–19 是旧钓鱼。D19 尼罗之辉开，D22 尼罗航行接上，D28 海妖再上新。 <a href="#mix">看流水构成</a>';
 $('skuCall').innerHTML='<b>别只按活动名字看。</b> 三选一、队列、酒馆礼包带首单；海妖高点主要是上新链。搜索“异国美酒”“提亚马特”“航海罗盘”，可以看到持续卖与集中卖的区别。 <a href="#rhythm">回到走势</a>';
 $('configVer').textContent='master '+G.sha+' / dev_festival '+G.df;
 $('verifiedCount').textContent=num(G.validation.server_days)+' 服日 · '+num(G.validation.sku_count)+' 条 SKU 日聚合 · '+num(G.validation.shared_orders)+' 笔共享 SKU 对账';
 const xy=(v,i)=>[8+i*10,73-v*13];
 const points=C.daily.map((p,i)=>xy(p.arpu,i).join(',')).join(' ');
 $('pulse').innerHTML='<svg viewBox="0 0 338 81" preserveAspectRatio="none" role="img" aria-label="最近完整批次单活跃流水走势"><path d="M0 75H338 M0 43H338 M0 11H338" stroke="#58768b" stroke-dasharray="3 5"/><polyline points="'+points+'" fill="none" stroke="#81edd2" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'+[14,28,29].map(i=>{const [x,y]=xy(d0(i).arpu,i-1);return '<circle cx="'+x+'" cy="'+y+'" r="3.6" fill="#f9b85f"/>'}).join('')+'</svg>';
}
function table(head,body){return '<table><thead><tr>'+head.map((t,i)=>'<th scope="col"'+(i===1?' class="left"':'')+'>'+h(t)+'</th>').join('')+'</tr></thead><tbody>'+body.join('')+'</tbody></table>'}
function row(cells,attr=''){return '<tr '+attr+'>'+cells.map((t,i)=>'<td'+(i===1?' class="left"':'')+'>'+t+'</td>').join('')+'</tr>'}
function pills(){
 $('cohortControls').innerHTML=Object.entries(G.cohorts).map(([k,v])=>'<button type="button" data-cohort="'+k+'" aria-pressed="'+(k===activeC)+'">'+h(v.label)+'</button>').join('');
 $('metricControls').innerHTML=Object.entries(M).map(([k,v])=>'<button type="button" data-metric="'+k+'" aria-pressed="'+(k===metric)+'">'+v[0]+'</button>').join('');
}
function line(){
 const cohort=cv(), vals=Object.values(G.cohorts).flatMap(v=>v.daily.map(d=>dayVal(d,metric)));
 const max=Math.max(...vals), base=Math.pow(10,Math.floor(Math.log10(max))), step=base*(max/base>6?2:max/base>3?1:.5);
 const ymax=Math.ceil(max/step)*step, x0=78, x1=1050, y0=29,y1=261;
 const X=(d)=>x0+(x1-x0)*(d-1)/32, Y=v=>y1-(y1-y0)*v/ymax, pitch=(x1-x0)/32;
 const fx=M[metric][2], fm=v=>metric==='rate'?pct(v,1):metric==='arpu'?usd(v,1):fx(v);
 const lines=[], grids=[], dots=[], hits=[];
 for(let i=0;i<=Math.round(ymax/step);i++){const v=i*step,y=Y(v);grids.push('<line x1="'+x0+'" x2="'+x1+'" y1="'+y+'" y2="'+y+'" stroke="#dbe6ea"/><text text-anchor="end" x="'+(x0-9)+'" y="'+(y+4)+'">'+fm(v)+'</text>')}
 for(let i=1;i<=33;i++){
  const x=X(i), bold=[1,8,14,16,19,22,28,32,33].includes(i);
  if(bold||i%2===0)grids.push('<text x="'+x+'" y="'+(y1+21)+'" text-anchor="middle"'+(bold?' style="font-weight:750"':'')+'>'+i+'</text>');
 }
 for(const [k,v] of Object.entries(G.cohorts).sort((a,b)=>Number(a[0]===activeC)-Number(b[0]===activeC))){
  const p=v.daily.map(d=>X(d.d).toFixed(2)+','+Y(dayVal(d,metric)).toFixed(2)).join(' ');
  lines.push('<polyline data-series="'+k+'" points="'+p+'" fill="none" stroke="'+cssColors[k]+'" stroke-width="'+(k===activeC?'3':'1.8')+'" stroke-opacity="'+(k===activeC?'1':'.56')+'" '+(k==='recent'?'stroke-dasharray="6 5"':'')+' stroke-linejoin="round" stroke-linecap="round"/>');
 }
 for(const d of cohort.daily){
  const x=X(d.d),y=Y(dayVal(d,metric)), selected=d.d===day;
  if(selected||[14,19,22,28,29,33].includes(d.d))dots.push('<circle cx="'+x+'" cy="'+y+'" r="'+(selected?5:3.5)+'" fill="'+(selected?'#e7942f':cssColors[activeC])+'" stroke="white" stroke-width="1.4" />');
  const desc='D'+d.d+'，'+fx(dayVal(d,metric))+'，'+d.servers+' 服';
  hits.push('<rect class="hit" tabindex="0" role="button" aria-label="'+h(desc)+'" data-day="'+d.d+'" x="'+(x-pitch/2)+'" y="'+y0+'" width="'+pitch+'" height="'+(y1-y0)+'" fill="transparent"><title>'+h(desc)+'</title></rect>');
 }
 const sel=cohort.daily.find(d=>d.d===day);
 const xx=X(day);
 const shades=[[14,15,'#eee7fc'],[16,18,'#e9f6f3'],[19,27,'#fff4df'],[28,29,'#eee7fc'],[33,33,'#e9edf2']]
  .map(([a,b,col])=>'<rect x="'+(X(a)-pitch/2)+'" y="'+y0+'" width="'+((b-a+1)*pitch)+'" height="'+(y1-y0)+'" fill="'+col+'" opacity=".6"/>').join('');
 $('line').innerHTML='<svg viewBox="0 0 1080 299" role="group" aria-label="从 D1 到 D33 的付费走势，可选择任一天"><text x="'+x0+'" y="15">'+M[metric][1]+'</text>'+shades+grids.join('')+
   (sel?'<line data-selected-day="'+day+'" x1="'+xx+'" x2="'+xx+'" y1="'+y0+'" y2="'+y1+'" stroke="#c57a28" stroke-dasharray="5 4" stroke-width="1.1"/>':'')+lines.join('')+dots.join('')+hits.join('')+'</svg>';
 $('lineLegend').innerHTML=Object.entries(G.cohorts).map(([k,v])=>'<span><i class="dot" style="background:'+cssColors[k]+'"></i>'+h(v.label)+' ('+v.range+')'+(k===activeC?' · 已选':'')+'</span>').join('');
 $('cohortNote').textContent=activeC==='recent'?'近期批次 D1 有 16 服，D16 有 '+(cohort.daily.find(d=>d.d===16)?.servers||0)+' 服，D28 有 '+(cohort.daily.find(d=>d.d===28)?.servers||0)+' 服。虚线不代表同一批完整服的纵向趋势。观察跨度 '+dateRange(cohort,33)+'（北京）。':'当前样本 '+cohort.range+'，'+cohort.ns+' 个服全部走完 D33。对照曲线同一服龄口径。观察跨度 '+dateRange(cohort,33)+'（北京）。';
 if(sel){
  const bits=[['服龄 / 样本','D'+day+' / '+sel.servers+' 服'],['每服商品流水',usd(sel.revd)],['每服日活 / 买家',num(sel.daud)+' / '+num(sel.buyers/sel.servers,1)],['付费率 / 买家客单',pct(sel.rate)+' / '+usd(sel.arppu,1)],['首次买家 / 金砖占比',num(sel.first)+' / '+pct(sel.token/sel.rev)]];
  $('daydetail').innerHTML=bits.map(([a,b])=>'<div>'+a+'<strong>'+b+'</strong></div>').join('');
 }
 $('dailytable').innerHTML=table(['服龄','样本','商品流水','每服流水','每服活跃','商品买家人次','付费率','每活跃流水','买家客单','首次买家'],cohort.daily.map(d=>row(['D'+d.d,d.servers+' 服',usd(d.rev),usd(d.revd),num(d.daud),num(d.buyers),pct(d.rate),usd(d.arpu,2),usd(d.arppu,2),num(d.first)],'data-d="'+d.d+'" '+(d.d===day?'class="mark"':''))));
}
function scheduled(){
 let a='<div class="lab">关键线上活动 / 方案</div><div class="axis">';
 for(let i=1;i<=33;i++)a+='<span>'+([1,5,8,12,14,16,19,22,25,28,33].includes(i)?i:'')+'</span>';
 a+='</div>';
 for(const r of G.timeline){
  if(!r.a||!r.b)continue;
  const last=Math.min(33,r.b), hit=r.cohorts.complete[0], ti=r.note+(hit?' 主样本 '+hit+' 服见上线记录。':'');
  a+='<div class="lab" title="'+h(ti)+'">'+h(r.label)+'</div><div class="lane"><button type="button" class="bar '+r.tag+'" style="grid-column:'+r.a+' / '+(last+1)+'" data-schedule="'+r.a+'" title="'+h(ti)+'" aria-label="'+h(r.label+' '+span(r.a,r.b)+'。'+ti)+'">'+span(r.a,r.b)+'</button></div>';
 }
 $('lanes').innerHTML=a;
 const cohort=cv();
 $('stagetable').innerHTML=table(['服龄','关键阶段','完整服数','每服日均','每服活跃','商品付费率','单活跃流水','买家客单','首次买家'],cohort.stages.map((m,i)=>m?row([span(m.a,m.b),h(m.title),m.servers,usd(m.revd),num(m.daud),pct(m.rate),usd(m.arpu,2),usd(m.arppu,2),num(m.first)],i===4||i===6?'class="mark"':''):row([span(...G.stages[i]),'暂无完整段','—','—','—','—','—','—','—'])));
}
function bars(list,den){
 return list.map(([label,v,color])=>'<div class="barrow"><span>'+h(label)+'</span><span class="barbg"><i style="background:'+color+';width:'+Math.max(v>0?1:0,100*v/den)+'%"></i></span><b>'+usd(v)+' · '+pct(v/den)+'</b></div>').join('');
}
function composition(){
 const cohort=cv(), ct=cohort.total, v=cohort.cat;
 const stable=(v.onboard||0)+(v.hero||0)+(v.siren||0)+(v.ongoing||0)+(v.normal||0);
 $('mixCall').innerHTML='<b>'+h(cohort.label)+'，已归为非节日 '+pct(stable/ct.rev)+'。</b> 英雄与皮肤 '+pct((v.hero||0)/ct.rev)+'，海妖 '+pct((v.siren||0)/ct.rev)+'，常驻与周期补给 '+pct((v.ongoing||0)/ct.rev)+'。两条尼罗线在主样本 D19–28 合计 '+pct(fest(N)/N.rev)+'，和整段占比不是同一个分母。 <a href="#festival">看尼罗独立窗口</a>';
 $('mixHead1').textContent='卖的是什么 · '+h(cohort.label);
 $('mixbars').innerHTML=bars(Object.entries(G.cats).map(([k,[name,color]])=>[name,v[k]||0,color]).sort((a,b)=>b[1]-a[1]),ct.rev);
 $('formbars').innerHTML=bars(Object.entries(cohort.form).map(([k,val],i)=>[k,val,['#247e93','#4b88ba','#49a18b','#688ac2'][i%4]]).sort((a,b)=>b[1]-a[1]),ct.rev);
 $('cashNote').textContent=cohort.range+' · D1–D32，观察跨度 '+dateRange(cohort,32)+'（北京）。商品：现金方式 '+usd(ct.direct)+'，金砖消费 '+usd(ct.token)+'（'+pct(ct.token/ct.rev)+'）；另有网页金砖充值 '+usd(cohort.gold)+'，不和商品流水相加。';
 $('formCall').textContent='触发弹窗贡献 '+pct((cohort.form['触发弹窗']||0)/ct.rev)+'，是最主要的售卖形式。活动礼包和链式礼包分别占 '+pct((cohort.form['活动礼包']||0)/ct.rev)+'、'+pct((cohort.form['链式礼包']||0)/ct.rev)+'。';
 const first=(G.firstSku||[]).filter(r=>r.cohort===activeC);
 const rows=[];
 for(const win of ['D1–3','D4–7']){
  const selected=first.filter(r=>r.win===win).sort((a,b)=>b.firsts-a.firsts);
  const total=sum(selected.map(x=>x.firsts)); const pu=G.skuWindows[activeC][win==='D1–3'?'1':'2'].buyers;
  for(const a of selected.slice(0,6))rows.push(row([win,h(G.skuMeta[a.iap_id]?.[0]||a.iap_id)+' <span class="tie">'+h(a.iap_id)+'</span>',num(a.firsts),pct(ratio(a.firsts,total)),pct(ratio(a.firsts,pu)),usd(ratio(a.rev,pu),2),usd(a.rev)]));
 }
 $('firstTable').innerHTML=table(['服龄','首单商品（前六）','首次买家','占该窗首单人数','付费玩家首单渗透','付费玩家 ARPU','首单流水'],rows);
}
function festival(){
 const act=E.ach, soft=C.window.soft, low=C.window.low, anchor=C.window.second;
 $('festivalCall').innerHTML='<b>先把“叠加”改成“换挡”看。</b> 线上 16/16 服 D22 启动尼罗航行，df 当前配置 D16–22 开新钓鱼，同时撤掉尼罗航行的自动排期。新钓鱼还没有线上前期样本，不能把它的毛流水当成净增。 <a href="#method">看数据边界</a>';
 $('windows').innerHTML=[
  ['D16–18','首选轻量起跑','每服每天 '+usd(soft.revd)+'，单活跃 '+usd(soft.arpu,2)+'；比 D14–15 低 '+pct(1-soft.arpu/C.stages[3].arpu)+'。但近期 D17 的前五位买家占 '+pct(G.cohorts.recent.daily[16].top5_share)+'，不是每批都见谷。'],
  ['D19–28','尼罗已有承接','尼罗之辉 '+usd(N.cat.nile)+'，航行 '+usd(N.cat.voy)+'。D25–27 每服每天 '+usd(low.revd)+'，优先做低打扰的回访进度，有旧钓鱼/冠军之路等重叠。'],
  ['D28–29','保留海妖主峰','每个活跃玩家 '+usd(anchor.arpu,2)+'。D31 也有高点，其前五买家贡献 '+pct(E.tophot['31'][0])+'；不按一个尖峰定整月节日排期。']
 ].map(([d,t,p])=>'<div class="mini"><div class="eyebrow">'+d+'</div><h3>'+t+'</h3><p>'+p+'</p></div>').join('');
 const hist=E.nilePrior.base, fish=E.fishingPrior, fp=fish.period;
 const eRows=[
  row(['尼罗之辉','D19–28 · 46 服',usd(hist.nile.rev),num(hist.nile.buyers)+' / '+num(hist.nile.payers_all),pct(hist.nile.payrate),usd(hist.nile.arpu_payer,2),usd(hist.nile.arppu,2)]),
  row(['尼罗航行','旧 D19–28 / 新 D22–28 · 46 服',usd(hist.voy.rev),num(hist.voy.buyers)+' / '+num(hist.voy.payers_all),pct(hist.voy.payrate),usd(hist.voy.arpu_payer,2),usd(hist.voy.arppu,2)]),
 ];
 $('moduleEvidence').innerHTML='<div class="mini"><h3>尼罗 · 主题拉深，航行拉宽</h3><p>旧回归的航行买家更多、客单更低；若取消，不仅少一个付费入口，也可能少一个参与入口。<b>成就包已不是“全服 0 单”</b>：master 组 110 已指 102810，'+act.servers.join(' / ')+' 回查 '+act.orders+' 笔、'+usd(act.rev,2)+'，未测全量实机覆盖。</p><div class="tablebox">'+table(['模块','独立窗口','流水','买家 / 总付费玩家','付费玩家购买率','付费玩家 ARPU','买家客单'],eRows)+'</div><p class="fine">11-27 前期服回归，2600–3050 服（07-28 至 10-30 开服，窗口覆盖 08-15 至 11-27）。分母见各行同窗同服全游戏去重付费玩家。旧/新排期不等长，不直接比较总额。</p></div>'+
  '<div class="mini"><h3>钓鱼 · 开场拉宽，之后需要回访理由</h3><p>黑五成熟服钓鱼在窗口内买家比例高，但一次性鱼竿特权占 '+pct(fish.family.find(x=>x.code==='rod').share)+'；活动 D5 流水只剩开场 '+pct(fish.daily[4].vs_d1)+'，多日复购 '+pct(fp.multi_day_rate)+'。前期测试优先做低门槛小目标和免费回访，不照搬 82 个成熟服的流水。</p><div class="tablebox">'+
  table(['模块','独立窗口','流水','买家 / 总付费玩家','付费玩家购买率','付费玩家 ARPU','买家客单'],[row(['钓鱼大师','11-25 08:00–11-30 08:00 · 82 服',usd(fp.rev),num(fp.buyers)+' / '+num(fp.all_payers),pct(fp.payrate),usd(fp.arpu,2),usd(fp.arppu,2)])])+'</div><p class="fine">11-30 黑五回归，按 AO10072106 的 82 个实际目标服，仅成熟服活动 D1–D5。分母为同窗全游戏去重付费玩家，仅作形态参照。</p></div>';
 const actList=[
  ['P0 / 节日','先跑 D16 轻开场，避免重复入口','D16–18 给玩法和低门槛货架，D19 后只续任务/兑换，别和尼罗同天上新的大额货架。先核旧夜玫瑰钓鱼入口怎么交接，别让玩家同时看到两份“钓鱼”。','看 D16–18 首购与活跃，D19–28 看全游戏每活跃流水和尼罗两线，必要时保留一组尼罗航行对照。'],
  ['P1 / 节日','尼罗优先做进度承接','保留尼罗之辉擅长的通行证/外观。若测试保留大富翁，先验证修复后的低中价成就档和旧 BP / 新 BP 切换，不先加 $49.99 / $99.99 档。','看各自窗口购买率、D3+ 多日复购、主线被挤占多少。'],
  ['P1 / 非节日','保留开服破冰与两次海妖上新的主舞台','D1–7 用队列、首单、英雄养成接力，大节日优先免费引导或后置；D12–15、D28–29 不再放一个完整高压付费开场。','同服龄分批，对照现金方式、金砖消费、商品首购和英雄/海妖原货架。']
 ];
 $('actions').innerHTML=actList.map(([t,hh,pp,check])=>'<article class="mini"><div class="priority">'+t+'</div><h3>'+hh+'</h3><p>'+pp+'</p><p class="fine"><b>验证</b> '+check+'</p></article>').join('');
}
function goodsControl(){
 const rs=[['all','D1–32 全段'],...G.stages.map(([a,b],i)=>['p'+i,span(a,b)]),...cv().daily.map(d=>['d'+d.d,'D'+d.d+' 单日'])];
 if(!rs.some(x=>x[0]===skuRange))skuRange='all';
 $('skuSpan').innerHTML=rs.map(([k,l])=>'<option value="'+k+'" '+(k===skuRange?'selected':'')+'>'+l+'</option>').join('');
 $('skuCat').innerHTML=[['all',['全部类别']],...Object.entries(G.cats)].map(([k,[l]])=>'<option value="'+k+'" '+(k===skuCat?'selected':'')+'>'+l+'</option>').join('');
}
function goods(){
 const bounds=skuRange==='all'?[1,32]:skuRange[0]==='p'?G.stages[+skuRange.slice(1)]:[+skuRange.slice(1),+skuRange.slice(1)];
 const [a,b]=bounds, term=$('skuSearch').value.trim().toLowerCase();
 const selectedDay=a===b?cv().daily.find(x=>x.d===a):null;
 const w=skuRange==='all'?'0':skuRange[0]==='p'?String(+skuRange.slice(1)+1):null;
 const official=w?G.skuWindows[activeC][w]:null;
 const pu=selectedDay?.buyers||official?.buyers||0;
 const dateScope={complete:'2026-09-30 至 10-30 开服，全部走完 D33',historic:'2026-07-28 至 09-28 开服，全部走完 D33',recent:'2026-11-01 至 12-01 开服，按已完成服日'}[activeC];
 $('goodsScope').textContent=cv().range+' 服 · '+dateScope+' · 公历总观察跨度 '+dateRange(cv(),b===33?33:32)+'（北京） · 所选 '+span(a,b)+' · 全游戏商品买家 '+num(pu)+' 人。';
 const found=new Map();
 for(const [d,k,rev,orders,buyers,cats,token] of cv().sku){
  if(d<a||d>b)continue;
  const m=G.skuMeta[k]||['未标注','未标注','未标注'];
  if(term&&!(k+' '+m.join(' ')).toLowerCase().includes(term))continue;
  let item=found.get(k);
  if(!item){item={k,m,rev:0,token:0,orders:0,buyers:0,cats:new Set()};found.set(k,item)}
  item.rev+=rev;item.orders+=orders;item.buyers+=buyers;item.token+=token;
  for(const c of cats.split(','))item.cats.add(c);
 }
 const list=[...found.values()].filter(i=>skuCat==='all'||i.cats.has(skuCat)).sort((a,b)=>b.rev-a.rev||a.k.localeCompare(b.k));
 const shown=list.slice(0,limit);
 const body=shown.map(x=>row([h(x.k||'空'),h(x.m[0]),h(x.m[1]),[...x.cats].map(y=>h(G.cats[y]?.[0]||y)).join(' / '),usd(x.rev,2),num(x.orders),num(selectedDay?x.buyers:(official?.sku[x.k]||0)),pct(ratio(selectedDay?x.buyers:(official?.sku[x.k]||0),pu)),usd(ratio(x.rev,pu),2),pct(ratio(x.token,x.rev))]));
 $('skuTable').innerHTML=table(['SKU','商品','销售形态','归属','SKU 流水','订单','SKU 买家','付费玩家购买率','付费玩家 ARPU','金砖占比'],body.length?body:[row(['—','没有匹配记录','—','—','—','—','—','—','—','—'])]);
 $('skuCount').textContent=h(cv().range)+' 服 · '+span(a,b)+' · 显示 '+shown.length+' / '+list.length+' 个 SKU';
 $('moreBtn').disabled=shown.length===list.length;
}
function selectDay(d,focusChart=false){
 if(!cv().daily.some(x=>x.d===d)){activeC='complete';pills();scheduled();composition()}
 day=d;skuRange='d'+d;limit=12;line();goodsControl();goods();
 if(focusChart)$('line').querySelector('[data-day="'+d+'"]')?.focus();
}
document.body.addEventListener('click',e=>{
 const b=e.target.closest('button,[data-day],tr[data-d]');
 if(!b)return;
 if(b.dataset.cohort){
  activeC=b.dataset.cohort;
  if(!cv().daily.some(x=>x.d===day))day=cv().daily.at(-1).d;
  pills();line();scheduled();composition();goodsControl();goods();
 }else if(b.dataset.metric){metric=b.dataset.metric;pills();line()}
 else if(b.dataset.day)selectDay(+b.dataset.day);
 else if(b.dataset.d)selectDay(+b.dataset.d);
 else if(b.dataset.schedule)selectDay(+b.dataset.schedule);
 else if(b.id==='moreBtn'){limit+=30;goods()}
});
document.body.addEventListener('keydown',e=>{
 const b=e.target.closest('[data-day]');if(!b)return;
 if(e.key==='Enter'||e.key===' '){e.preventDefault();selectDay(+b.dataset.day,true)}
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();const d=+b.dataset.day+(e.key==='ArrowLeft'?-1:1);if(cv().daily.some(x=>x.d===d))selectDay(d,true)}
});
$('skuSpan').addEventListener('change',e=>{skuRange=e.target.value;limit=12;goods()});
$('skuCat').addEventListener('change',e=>{skuCat=e.target.value;limit=12;goods()});
$('skuSearch').addEventListener('input',()=>{limit=12;goods()});
resp();pills();line();scheduled();composition();festival();goodsControl();goods();
