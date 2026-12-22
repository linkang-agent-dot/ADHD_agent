
'use strict';
const data=JSON.parse(document.getElementById('report-data').textContent);
const Q=(s)=>document.querySelector(s);
const num=new Intl.NumberFormat('zh-CN',{maximumFractionDigits:0});
const pct=(n)=>n==null?'—':Number(n).toFixed(2)+'%';
const esc=(value)=>String(value??'').replace(/[&<>"']/g,(m)=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
const phaseLabels={W1:'W1 · 11/13 08:00 → 11/23 08:00',W2:'W2 · 11/23 08:00 → 11/30 08:00',W3:'W3 · 11/30 08:00 → 12/07 08:00'};
const osLabels={android:'Android',ios:'iOS',mixed:'跨端',unknown:'未知',simulator_seen:'曾用模拟器'};
const metrics={
 hitch:{short:'卡顿',k:'hitch_row_pct',n:'hitch_rows',d:'win_rows',desc:'≥300 ms 卡顿上报行 ÷ 全部有效上报行'},
 dead:{short:'死点',k:'dead_tap_pct',n:'dead_taps',d:'taps',desc:'点到无点击回调的节点 ÷ 全部有效点按（生效 + 被拒 + 死点）'},
 rage:{short:'连点',k:'rage_row_pct',n:'rage_rows',d:'win_rows',desc:'触发连点判定的上报行 ÷ 全部有效上报行'}
};
let mode='hitch';
const phase=Q('#phase'),os=Q('#os'),win=Q('#win');
const human=(w)=>data.window_labels[w]??w;
function updateWindows(){
 const names=[...new Set(data.screens.filter(x=>x.phase===phase.value).map(x=>x.win))].sort((a,b)=>human(a).localeCompare(human(b),'zh-CN'));
 const previous=win.value;win.innerHTML='<option value="">全部界面</option>'+names.map(w=>'<option value="'+esc(w)+'">'+esc(human(w))+'</option>').join('');
 if(names.includes(previous))win.value=previous;
}
function fcell(r,def){
 return '<td class="numeric" data-value="'+esc(r[def.k]??'')+'"><strong>'+pct(r[def.k])+'</strong><br><span class="muted">'+num.format(r[def.n])+' / '+num.format(r[def.d])+'</span></td>';
}
function render(){
 const m=metrics[mode];
 const rows=data.screens.filter(r=>r.phase===phase.value&&(!win.value||r.win===win.value)&&
   (os.value==='all'||(os.value==='both'?['android','ios'].includes(r.os):r.os===os.value)))
 .sort((a,b)=>(b[m.k]??-1)-(a[m.k]??-1)||b.win_rows-a.win_rows||a.win.localeCompare(b.win));
 Q('#metric-caption').textContent=phaseLabels[phase.value]+'（北京时间） · '+m.desc+' · '+rows.length+' 个界面/平台分组';
 const normal=rows.filter(r=>r.win_rows>=100&&r[m.d]>0&&r[m.k]!=null);
 const plotted=normal.slice(0,8);
 const max=Math.min(100,Math.max(10,Math.ceil(Math.max(0,...plotted.map(r=>r[m.k]))/10)*10));
 const leader=plotted[0];
 Q('#chart-insight').textContent=leader
  ? '当前筛选中，'+human(leader.win)+'（'+(osLabels[leader.os]??leader.os)+'）的'+m.short+'占比最高，为 '+pct(leader[m.k])+'。这是观测排序，不判断根因。'
  : '当前没有达到图表样本条件的分组。';

 Q('#chart').innerHTML=plotted.length?plotted.map(r=>{
  const share=100*r[m.k]/max;
  const classname=r.os==='ios'?'ios':r.os==='android'?'':'other';
  const n=num.format(r[m.n]),d=num.format(r[m.d]);
  const label=esc(human(r.win))+' <span class="oslabel">'+esc(osLabels[r.os]??r.os)+'</span>';
  return '<div class="chartrow" data-chart-key="'+esc(r.phase+'|'+r.win+'|'+r.os)+'" data-value="'+r[m.k]+'"><div class="b-title">'+label+'</div><div class="bartrack" aria-hidden="true"><i class="'+classname+'" style="width:'+share+'%"></i></div><div class="n"><strong>'+pct(r[m.k])+'</strong><span class="b-sub">'+n+' / '+d+'</span></div></div>';
 }).join(''):'<p class="empty">没有达到图表样本条件的分组。小样本仍可在下表查看，不填成 0%。</p>';
 Q('#chart-scale').textContent=plotted.length?'条形从 0 起，右端 '+max+'%。仅展示上报行 ≥100、分母不为 0 的前 8 组，不据此判显著性。':'无可绘制数据。';
 Q('#metric-rows').innerHTML=rows.length?rows.map(r=>'<tr data-screen="'+esc(r.phase+'|'+r.win+'|'+r.os)+'"><td>'+esc(human(r.win))+'<br><code>'+esc(r.win)+'</code></td><td>'+esc(osLabels[r.os]??r.os)+'</td><td class="numeric">'+num.format(r.users)+'</td><td class="numeric">'+num.format(r.win_rows)+'</td><td class="numeric">'+num.format(r.taps)+'</td>'+fcell(r,metrics.dead)+fcell(r,metrics.hitch)+fcell(r,metrics.rage)+'</tr>').join(''):'<tr><td colspan="8" class="empty">此筛选组合没有观测行。</td></tr>';
}
function renderCfg(){
 let query=Q('#cfg-query').value.trim().toLowerCase(),state=Q('#cfg-state').value;
 let rows=data.activities.filter(r=>([r.cfg,r.name,r.win].join(' ').toLowerCase().includes(query))&&(!state||(r.seen?state==='seen':state==='missing')));
 Q('#cfg-count').textContent='显示 '+rows.length+' / '+data.activities.length+' 个活动 · 参与服数来自 Datain 观测，不是 UI Tape 采集覆盖';
 Q('#cfg-rows').innerHTML=rows.length?rows.map(r=>'<tr data-cfg="'+esc(r.cfg)+'"><td>'+esc(r.name)+'</td><td class="mono">'+esc(r.cfg)+'</td><td class="numeric">'+(r.servers==null?'—':num.format(r.servers))+'</td><td class="nowrap">'+(r.start?esc(r.start.slice(5,16))+' → '+esc(r.end.slice(5,16)):'未观测')+'</td><td class="numeric">'+(r.clicks==null?'—':num.format(r.clicks))+'</td><td><span class="flag '+(r.seen?'':'warn')+'">'+(r.seen?'有观测':'两路未观测')+'</span></td></tr>').join(''):'<tr><td colspan="6" class="empty">没有与筛选匹配的活动。</td></tr>';
}
phase.addEventListener('change',()=>{updateWindows();render()});
os.addEventListener('change',render);
win.addEventListener('change',render);
document.querySelectorAll('button[data-mode]').forEach(b=>b.addEventListener('click',()=>{
 mode=b.dataset.mode;
 document.querySelectorAll('button[data-mode]').forEach(x=>x.setAttribute('aria-pressed',x===b?'true':'false'));
 render();
}));
Q('#cfg-query').addEventListener('input',renderCfg);Q('#cfg-state').addEventListener('change',renderCfg);
updateWindows();render();renderCfg();
