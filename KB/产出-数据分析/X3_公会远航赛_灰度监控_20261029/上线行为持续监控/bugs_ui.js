/* AICS feedback, evidence-backed plans, and follow-up. Same offline snapshot. */
(()=>{
const B=D.bugs||{records:[],fetch_status:'not_collected'}, records=B.records||[];
const time=v=>v?String(v).slice(0,19).replace('T',' '):'尚未成功检索';
const phase=r=>r.followup?.phase||'待排查';
const safeLink=(url,label)=>{try{const u=new URL(url);if(u.protocol==='https:'&&['igame.tap4fun.com','jira.tap4fun.com','git.tap4fun.com'].includes(u.hostname))return `<a href="${esc(u.href)}" target="_blank" rel="noopener noreferrer">${esc(label)}</a>`;}catch{}return esc(label);};
const statusNames={AI_PROCESSING:'AI处理中',CUSTOMER_PROCESSING:'客服处理中',WAITING_ASSIGN:'待分配客服',COMPLETED:'客服已结单',SOLVED:'客服已解决',CLOSED:'客服已关闭',WAITING:'待客服处理'};
const age=Date.now()-Date.parse(B.last_success_at||B.collected_at||'');
const unhealthy=B.fetch_status!=='ok'||age>2*3600000;
const source=$('bug-source');source.classList.toggle('bug-warning',unhealthy);
source.textContent=B.fetch_status==='error'?`${B.error||'检索失败'}。上次成功：${time(B.last_success_at)}。`:B.fetch_status!=='ok'?'尚未完成AICS检索，不能把空列表当作没有BUG。':`AICS检索成功：${time(B.last_success_at||B.collected_at)}${age>2*3600000?' · 快照较旧':''}。随现有监控每小时更新。`;
$('bug-scope').textContent=B.scan?.coverage||'沿用已有AICS BUG检索，合入已跟进存量；检索失败时保留上次数据。';
cards('bug-cards',[
 ['相关AICS反馈',B.fetch_status!=='ok'&&!records.length?'—':fmt(records.length),'按完整客服工单号去重'],
 ['有处理方向',fmt(records.filter(r=>r.followup?.plan?.length).length),'含待证据后决定的条件方案'],
 ['排查与方案待跟进',fmt(records.filter(r=>!r.followup?.verified_online).length),'工单结单与线上修复分别看'],
 ['线上验证通过',fmt(records.filter(r=>r.followup?.verified_online&&r.followup?.evidence_file).length),'需有明确验证证据']
]);
const steps=[['investigation','排查'],['code','修复提交'],['merge','合入'],['hotfix','热更'],['verification','线上验证']];
function renderBugs(){
 const q=$('bug-search').value.trim().toLocaleLowerCase(),f=$('bug-phase').value;
 const visible=records.filter(r=>(f==='all'||phase(r)===f)&&[r.id,r.summary,r.user_id,r.server_id,...r.jira_keys||[],r.followup?.title,r.followup?.diagnosis].join(' ').toLocaleLowerCase().includes(q));
 const priority={'排查中':0,'方案待确认':1,'待排查':2,'待验证':3,'已验证':4};
 visible.sort((a,b)=>(priority[phase(a)]??9)-(priority[phase(b)]??9)||b.id.localeCompare(a.id));
 $('bug-count').textContent=`显示 ${visible.length} / ${records.length} 条`;
 $('bug-list').innerHTML=visible.length?visible.map(r=>{
   const x=r.followup||{},title=x.title||r.summary,links=[safeLink(r.aics_url,'AICS原单'),...(r.jira||[]).map(j=>safeLink(j.url,j.key))].join(' · ');
   const jira=(r.jira||[]).map(j=>`${j.key}：${j.status}${j.assignee?' / '+j.assignee:''}`).join('；')||'尚未关联研发单';
   return `<article class="bug-entry" data-bug-id="${esc(r.id)}"><div class="bug-entry-head"><div><h3>${esc(title)}</h3><p class="note">玩家 ${esc(r.user_id||'待核')} · ${esc(r.server_id||'待核')}服 · ${links}</p></div><span class="tag">${esc(phase(r))}</span></div><p class="bug-diagnosis">${esc(x.diagnosis||'新反馈已检出，尚待核对玩家原话与运行时证据。')}</p><p class="note bug-jira">AICS：${esc(statusNames[r.aics_status]||r.aics_status||'未回读')} · ${esc(jira)}</p><details class="bug-details"><summary>查看修复方案与后续跟进</summary>${x.evidence?`<p><strong>已核证据：</strong>${esc(x.evidence)}</p>`:''}<p><strong>修复／处理方向</strong></p>${x.plan?.length?`<ol>${x.plan.map(s=>`<li>${esc(s)}</li>`).join('')}</ol>`:'<p class="note">待排查形成方案，不预填根因或修复完成。</p>'}<div class="bug-steps">${steps.map(([key,label])=>`<div><span>${label}</span><p>${esc(x.milestones?.[key]||'未记录')}</p></div>`).join('')}</div><p class="bug-next"><strong>下一步：</strong>${esc(x.next_step||'核实玩家原话、任务状态和日志，再列修复方案。')}</p>${r.player_quotes?.length?`<details class="bug-player"><summary>玩家原话节选</summary>${r.player_quotes.map(t=>`<p>${esc(t)}</p>`).join('')}</details>`:''}<p class="note">反馈编号：${esc(r.id)}${x.updated_at?' · 跟进更新 '+esc(x.updated_at):''}</p></details></article>`;
 }).join(''):'<div class="empty" id="bug-empty">没有符合当前筛选的反馈；可清空关键词或切换“全部”。</div>';
}
$('bug-search').addEventListener('input',renderBugs);$('bug-phase').addEventListener('change',renderBugs);
$('bug-reset').addEventListener('click',()=>{$('bug-search').value='';$('bug-phase').value='all';renderBugs();});
renderBugs();
})();
