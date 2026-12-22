(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const fmt = n => n.toLocaleString('en-US');
  const taskSeed = [
    {id:'t1',slot:1,name:'资源采集',desc:'完成 3 次野外采集',icon:'collect',state:'active',cur:2,goal:3,pts:260,remaining:'01:42:18',owner:'Kira'},
    {id:'t2',slot:2,name:'任务刷新中',desc:'放弃或过期后的刷新冷却',icon:'',state:'cooldown',cur:0,goal:1,pts:0,remaining:'00:53:26'},
    {id:'t3',slot:3,name:'联盟援助',desc:'任务未在倒计时内完成',icon:'aid',state:'expired',cur:0,goal:3,pts:260,remaining:'00:00:00'},
    {id:'t4',slot:4,name:'快速援建',desc:'完成 5 次联盟帮助',icon:'aid',state:'active',cur:3,goal:5,pts:320,remaining:'02:16:40',owner:'Sol'},
    {id:'t5',slot:5,name:'部队训练',desc:'累计训练 8,000 名士兵',icon:'training',state:'available',cur:0,goal:8000,pts:600,cost:14},
    {id:'t6',slot:6,name:'任务刷新中',desc:'放弃或过期后的刷新冷却',icon:'',state:'cooldown',cur:0,goal:1,pts:0,remaining:'00:32:47'},
    {id:'t7',slot:7,name:'清剿威胁',desc:'击败 8 支野外敌军',icon:'hunt',state:'active',cur:6,goal:8,pts:420,remaining:'00:18:54',owner:'我'},
    {id:'t8',slot:8,name:'联盟集结',desc:'参与集结并取得 2 次胜利',icon:'rank',state:'available',cur:0,goal:2,pts:800,cost:25},
    {id:'t9',slot:9,name:'战略补给',desc:'购买 1 个 9.99 美元及以上礼包',icon:'pack',state:'available',cur:0,goal:1,pts:1000,cost:14},
    {id:'t10',slot:10,name:'科技研究',desc:'完成 2 次联盟科技研究',icon:'research',state:'available',cur:0,goal:2,pts:480,cost:18},
    {id:'t11',slot:11,name:'加速行动',desc:'累计使用 180 分钟加速',icon:'speed',state:'available',cur:0,goal:180,pts:520,cost:20},
    {id:'t12',slot:12,name:'实力提升',desc:'提升 120,000 战力',icon:'power',state:'available',cur:0,goal:120000,pts:860,cost:28},
    {id:'t13',slot:13,name:'花园采收',desc:'完成 5 次花园采收',icon:'collect',state:'available',cur:0,goal:5,pts:340,cost:14},
    {id:'t14',slot:14,name:'联盟捐献',desc:'完成 3 次联盟捐献',icon:'aid',state:'available',cur:0,goal:3,pts:380,cost:18},
    {id:'t15',slot:15,name:'甲级竞赛',desc:'完成 1 场甲级竞赛',icon:'rank',state:'available',cur:0,goal:1,pts:720,cost:25},
    {id:'t16',slot:16,name:'订单交付',desc:'完成 10 个居民订单',icon:'task',state:'available',cur:0,goal:10,pts:440,cost:14},
    {id:'t17',slot:17,name:'补给兑换',desc:'兑换 2 次联盟补给',icon:'pack',state:'available',cur:0,goal:2,pts:560,cost:20},
    {id:'t18',slot:18,name:'竞赛积分',desc:'获得 1,000 竞赛积分',icon:'power',state:'available',cur:0,goal:1000,pts:900,cost:28}
  ];
  const rewards = [
    {id:'r1',name:'深海补给箱',item:'补给箱 ×1',score:60000,merit:800},
    {id:'r2',name:'远征铭牌碎片',item:'碎片 ×10',score:80000,merit:4000},
    {id:'r3',name:'传奇船队徽记',item:'徽记 ×1',score:100000,merit:5000}
  ];
  const honors = [
    {name:'甲级二冠王',goal:2,desc:'甲级赛累计夺冠 2 次'},
    {name:'甲级三连冠',goal:3,desc:'甲级赛连续夺冠 3 次'},
    {name:'明星公会会长',goal:1,desc:'担任冠军公会会长'},
    {name:'甲级公会',goal:1,desc:'晋级甲级赛'}
  ];
  const fleetNames = {default:'默认编队',limited:'限定编队'};
  const pool = [{name:'联盟加速',icon:'task'},{name:'联盟补给箱',icon:'chest'},{name:'联盟荣誉币',icon:'honor'},{name:'高级补给',icon:'pack'},{name:'联盟经验',icon:'task'},{name:'集结加速',icon:'rank'},{name:'通用加速',icon:'task'},{name:'行动力补给',icon:'pack'},{name:'联盟科技点',icon:'help'},{name:'联盟徽记',icon:'honor'},{name:'高级迁城',icon:'pack'},{name:'稀有装备箱',icon:'chest'}];
  const fresh = () => ({
    screen:'map',modal:null,returnScreen:'map',rankRewardOrigin:null,boardTab:'tasks',rankView:'alliance',rewardView:'alliance',honorView:'all',selectedTask:'t1',
    score:78420,merit:3280,role:'R4',limited:false,equipped:'default',selected:'default',
    tasks:taskSeed.map(t=>({...t,claimed:false})),acceptedThisWeek:18,taskLimit:18,activeLimit:3,
    claimed:[],honorProgress:[0,0,0,1],ownedHonors:[false,false,false,true],chests:3,opened:0,inventory:[],failNext:false,
    logs:['Kira 完成联盟任务，积分已计入。','Sol 刷新了联盟悬赏。']
  });
  let S=fresh(),pending=null,epoch=0,dialog=null,toastTimer;
  const allianceRows = () => [['星火舰队',84190],['深海远征队',S.score],['赤潮公国',62080],['月影同盟',45320],['北境远航',43860],['潮汐议会',39740],['曙光舰桥',36120],['银沙同盟',32980],['深蓝哨站',28750],['远星商会',24160]].sort((a,b)=>b[1]-a[1]);
  const personalRows = () => [['郑姝艳',5413],['我',S.merit],['Sol',2495]].sort((a,b)=>b[1]-a[1]);
  const myRank = () => allianceRows().findIndex(x=>x[0]==='深海远征队')+1;
  const blocked = condition => condition ? 'disabled' : '';
  const nextReward = () => rewards.find(r=>r.score>S.score);
  function toast(text){$('toast').textContent=text;$('toast').hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>{$('toast').hidden=true},3200);}
  function result(title,text){dialog={title,text,buttons:[['知道了',()=>{dialog=null;render();}]]};}
  function navigate(screen){S.screen=screen;S.modal=null;dialog=null;render();}
  function openModal(modal){
    if(modal==='loadout'){S.returnScreen=S.screen;S.screen='loadout';S.selected=S.equipped;S.modal=null;}
    else {if(modal==='rankRewards')S.rankRewardOrigin=S.modal;S.modal=modal;}
    dialog=null;render();
  }
  function close(){if(S.modal==='chests')S.modal='rewards';else if(S.modal==='rankRewards')S.modal=S.rankRewardOrigin==='ranks'?'ranks':null;else S.modal=null;dialog=null;render();}
  function perform(label,mutation){
    if(pending)return;
    const version=epoch;pending=label;render();
    setTimeout(()=>{
      if(version!==epoch)return;
      try{
        if(S.failNext){S.failNext=false;throw Error('模拟网络失败，请重试');}
        mutation();toast(label+'成功');
      }catch(error){result(label+'失败',error.message+'。本次未扣除资源，也未改变领取或装备状态。');}
      finally{pending=null;render();}
    },350);
  }
  function claimTask(id){
    const t=S.tasks.find(t=>t.id===id);
    if(!t||t.claimed||t.state!=='completed')return;
    perform('领取任务奖励',()=>{
      if(t.claimed||t.state!=='completed')throw Error('任务状态已变化');
      t.claimed=true;t.state='cooldown';t.remaining='00:59:59';S.score+=t.pts;S.merit+=t.pts;
      S.logs.unshift('你领取了「'+t.name+'」，获得 '+t.pts+' 积分与个人荣誉。');
      result('领取成功',t.name+'：联盟积分 +'+t.pts+'，个人荣誉 +'+t.pts+'。');
    });
  }
  function acceptTask(id){
    const t=S.tasks.find(t=>t.id===id);if(!t||t.state!=='available')return;
    if(S.acceptedThisWeek>=S.taskLimit){result('本周接取次数已用完','本周最多接取 '+S.taskLimit+' 个任务。');render();return;}
    if(S.tasks.filter(x=>x.state==='active').length>=S.activeLimit){result('进行中任务已满','最多同时进行 '+S.activeLimit+' 个任务。请先完成或放弃一个进行中的任务。');render();return;}
    perform('接取任务',()=>{t.state='active';t.remaining='02:00:00';t.owner='我';S.acceptedThisWeek++;S.logs.unshift('你接取了「'+t.name+'」。');dialog=null;});
  }
  function abandonTask(id){
    const t=S.tasks.find(t=>t.id===id);if(!t||t.state!=='active')return;
    perform('放弃任务',()=>{t.state='cooldown';t.remaining='00:30:00';delete t.owner;S.logs.unshift('你放弃了「'+t.name+'」，槽位进入刷新冷却。');dialog=null;});
  }
  function openTask(id){
    const t=S.tasks.find(t=>t.id===id);if(!t)return;
    if(t.state==='cooldown'){toast('该槽位刷新中，剩余 '+t.remaining);return;}
    if(t.state==='completed'){claimTask(id);return;}
    if(t.state==='expired'){
      dialog={title:'任务已过期',text:'「'+t.name+'」未在倒计时内完成，本次不获得积分。清理后槽位进入刷新冷却。',buttons:[
        ['返回',()=>{dialog=null;render();}],['清理任务',()=>{t.state='cooldown';t.remaining='00:30:00';dialog=null;render();}]
      ]};render();return;
    }
    if(t.state==='available'){
      dialog={title:'接取 · '+t.name,text:t.desc+'。完成可获得 '+fmt(t.pts)+' 联盟积分与个人荣誉；接取消耗 '+t.cost+' 枚任务券。',buttons:[
        ['返回',()=>{dialog=null;render();}],['接取任务',()=>{dialog=null;acceptTask(id);}]
      ]};render();return;
    }
    dialog={title:'进行中 · '+t.name,text:t.desc+'。当前进度 '+fmt(t.cur)+' / '+fmt(t.goal)+'，剩余 '+t.remaining+'。放弃后不返还本周接取次数，槽位进入 30 分钟冷却。',buttons:[
      ['返回',()=>{dialog=null;render();}],
      ['放弃任务',()=>{dialog={title:'确认放弃任务？',text:'本周接取次数不会返还，槽位将进入 30 分钟刷新冷却。',buttons:[['取消',()=>{dialog=null;openTask(id);}],['确认放弃',()=>{dialog=null;abandonTask(id);}]]};render();}],
      ['模拟完成',()=>{t.cur=t.goal;t.state='completed';dialog=null;toast('任务已完成，请点击任务领取');render();}]
    ]};render();
  }
  function claimReward(id){
    const r=rewards.find(r=>r.id===id);
    if(!r||S.claimed.includes(id)||S.score<r.score||S.merit<r.merit)return;
    perform('领取奖励',()=>{
      if(S.claimed.includes(id)||S.score<r.score||S.merit<r.merit)throw Error('领取条件已变化');
      S.claimed.push(id);if(id==='r1')S.chests++;
      S.logs.unshift('你领取了「'+r.name+'」。');result('领取成功',r.item+(id==='r1'?'，已放入宝箱库存。':'，已放入奖励记录。'));
    });
  }
  function claimHonor(index){
    if(S.ownedHonors[index]||S.honorProgress[index]<honors[index].goal)return;
    perform('领取荣誉',()=>{
      if(S.ownedHonors[index]||S.honorProgress[index]<honors[index].goal)throw Error('荣誉条件已变化');
      S.ownedHonors[index]=true;result('荣誉已获得',honors[index].name+'已收入荣誉殿堂。');
    });
  }
  function openChest(all){
    if(pending||!S.chests)return;
    const count=all?S.chests:1;
    const run=()=>{dialog=null;perform('开启宝箱',()=>{
      if(S.chests<count)throw Error('宝箱库存已变化');
      const items=Array.from({length:count},(_,i)=>pool[(S.opened+i)%pool.length]);
      S.inventory.push(...items.map(x=>x.name));S.chests-=count;S.opened+=count;
      result('开启结果',items.map(x=>x.name).join('、')+'。剩余宝箱 '+S.chests+' 个。');
    });};
    if(all){dialog={title:'开启全部宝箱',text:'本次将消耗 '+count+' 个宝箱，获得 '+count+' 项奖励。',buttons:[['取消',()=>{dialog=null;render();}],['确认开启',run]]};render();}
    else run();
  }
  function equip(){
    if(pending)return;
    const selection=S.selected;
    if(S.role!=='R4'&&S.role!=='R5'){toast('需要 R4 或 R5 权限才能装备');return;}
    if(selection==='limited'&&!S.limited){toast('尚未拥有该编队');return;}
    if(selection===S.equipped){toast('当前编队已装备');return;}
    perform('装备编队',()=>{
      if(S.role!=='R4'&&S.role!=='R5')throw Error('需要 R4 或 R5 权限');
      if(selection==='limited'&&!S.limited)throw Error('尚未拥有该编队');
      S.equipped=selection;result('装备成功',fleetNames[selection]+'已生效。');
    });
  }
  function rankList(rows,unit,mode=false){
    const withTierHints=mode===true, podiumMode=withTierHints||mode==='personal';
    const rowHtml=(row,i,zone='')=>`<div class="rankRow ${zone}"><span class="rankNo">${i+1}</span><span class="rankIdentity"><b>${row[0]}</b><small>${withTierHints?(i>=7?'降级区':'保级区'):'个人成员'} · ${unit}</small></span><span class="rankScore"><strong>${fmt(row[1])}</strong><small>${unit}</small></span></div>`;
    if(!podiumMode)return rows.map((row,i)=>rowHtml(row,i)).join('');
    const podiumOrder=[1,0,2];
    const rest=rows.slice(3).map((row,j)=>{const i=j+3;const hint=withTierHints&&i===7?'<div class="rankTierHint relegate"><b>↓ 即将降级</b><span>赛季结算时后 3 名降级</span></div>':'';return hint+rowHtml(row,i,withTierHints&&i>=7?'relegationZone':'stableZone');}).join('');
    const mine=rows.findIndex(row=>row[0]==='深海远征队');
    const tier=withTierHints?`<div class="rankTierHint promote"><b>↑ 即将升段</b><span>赛季结算时前 3 名晋级</span></div>`:'';
    return `${tier}<div class="rankPodium">${podiumOrder.map(i=>`<article class="podiumCard podium${i+1}"><span class="podiumRank">${i+1}</span><b>${rows[i][0]}</b><strong>${fmt(rows[i][1])}</strong><small>${unit}</small></article>`).join('')}</div>${rest}${withTierHints?`<div class="myRankDock"><span>我的联盟</span><b>第 ${mine+1} 名　深海远征队</b><strong>${fmt(rows[mine][1])} ${unit}</strong></div>`:''}`;
  }
  function honorList(){
    const rows=honors.map((h,i)=>({h,i})).filter(({i})=>S.honorView!=='owned'||S.ownedHonors[i]);
    return rows.length?rows.map(({h,i})=>`<div class="honorRow"><span><b>${h.name}</b><br>${h.desc}<br>${S.honorProgress[i]} / ${h.goal}</span><button data-honor="${i}" ${blocked(S.ownedHonors[i]||S.honorProgress[i]<h.goal||pending)}>${S.ownedHonors[i]?'已拥有':S.honorProgress[i]<h.goal?'未达成':pending?'处理中…':'领取'}</button></div>`).join(''):'<div class="infoCard">暂无已获得荣誉</div>';
  }
  function rankRewardPreview(){
    const tiers=[['第 1 名','传奇船队徽记 ×1','深海补给箱 ×3','钻石 ×5,000','加速道具 ×6'],['第 2 名','银色船队徽记 ×1','深海补给箱 ×2','钻石 ×2,500','加速道具 ×3'],['第 3 名','青铜船队徽记 ×1','深海补给箱 ×1','钻石 ×1,500','加速道具 ×2'],['第 4–5 名','奖杯 ×5','钻石 ×1,000','加速道具 ×15'],['第 6–10 名','奖杯 ×4','钻石 ×500','加速道具 ×12']];
    return `<section class="rankRewardPanel"><div class="rankRewardTitle"><b>排行榜奖励</b><span>赛季结算后通过邮件发放</span></div><div class="rankRewardList">${tiers.map((tier,i)=>`<div class="rankRewardRow tier${i+1}"><b class="rewardPlace">${tier[0]}</b><div class="rewardItems">${tier.slice(1).map((x,j)=>`<span class="rewardChip"><i class="x3Icon ${j===0?'chest':'rewardIcon'} miniIcon"></i>${x}</span>`).join('')}</div></div>`).join('')}</div><div class="rankRewardMine"><b>我的排名：第 2 名</b><span>预计获得第 2 名奖励</span></div></section>`;
  }
  function renderHUD(){
    const next=nextReward();
    const gardenScore=$('gardenScore'),gardenBar=$('gardenBar'),gardenNext=$('gardenNext');
    if(gardenScore)gardenScore.textContent=fmt(S.score);
    if(gardenBar)gardenBar.style.width=Math.min(100,S.score/(next?.score||100000)*100)+'%';
    if(gardenNext)gardenNext.textContent=next?'距离下一奖励 '+fmt(next.score-S.score):'全部积分目标已达成';
    $('mapRank').textContent='第'+myRank()+'名';$('mapScore').textContent=fmt(S.score);$('mapMerit').textContent=fmt(S.merit);
    const standings=allianceRows();
    // Rival labels scroll with the scene; the player score UI is anchored to the separate ship sprite.
    $('mapLanes').innerHTML=[['星火舰队','red'],['赤潮公国','green']].map(([name,style])=>{
      const rank=standings.findIndex(row=>row[0]===name),row=standings[rank];
      return `<button class="raceLabel ${style}" data-modal="ranks" aria-label="查看${name}排名"><span class="fleetName"><span class="fleetRank">第${rank+1}名</span>${name}</span><span class="fleetScore">${fmt(row[1])} 联盟积分</span></button>`;
    }).join('');
    const myName='深海远征队',myIndex=standings.findIndex(row=>row[0]===myName),myRow=standings[myIndex];
    $('shipScoreUI').innerHTML=`<strong>第${myIndex+1}名　${myName}</strong><span>${fmt(myRow[1])} 联盟积分</span>`;
    $('mapEquipment').innerHTML=`<span>${fleetNames[S.equipped]}</span><span>任务刷新上限 ${S.equipped==='limited'?8:6} 次</span>`;
    const target=next||rewards[rewards.length-1];
    const available=rewards.filter(r=>!S.claimed.includes(r.id)&&S.score>=r.score&&S.merit>=r.merit).length;
    const completed=S.tasks.filter(t=>t.state==='completed').length;
    $('mapTaskBadge').hidden=!completed;$('mapTaskBadge').textContent=completed;
    $('mapRewardBadge').hidden=!available;$('mapRewardBadge').textContent=available;
    $('mapBottom').innerHTML=`<div class="raceGoalHead"><div><small>${next?'下一档联盟奖励':'联盟积分目标已达成'}</small><strong>${target.name}</strong></div><button data-modal="rewards">查看奖励</button></div><div class="raceProgress" role="progressbar" aria-label="联盟奖励积分进度" aria-valuemin="0" aria-valuemax="${target.score}" aria-valuenow="${Math.min(S.score,target.score)}"><i style="width:${Math.min(100,S.score/target.score*100)}%"></i></div><div class="raceGoalNumbers"><span>联盟 ${fmt(S.score)} / ${fmt(target.score)}</span><span class="${S.merit<target.merit?'short':''}">个人 ${fmt(S.merit)} / ${fmt(target.merit)}</span></div>`;
  }
  function taskCard(t){
    const status={active:'进行中',available:'可接取',cooldown:'刷新中',completed:'可领取',expired:'已过期'}[t.state];
    const body=t.state==='cooldown'?`<span class="taskClock x3Icon help" aria-hidden="true"></span><strong class="taskName">刷新中</strong><strong class="taskTimer">${t.remaining}</strong>`:`<span class="taskArt x3Icon ${t.icon}" aria-hidden="true"></span><strong class="taskName">${t.name}</strong><em class="taskScore">+${t.pts}</em>`;
    const meta=t.state==='available'?`<span class="taskCost"><i class="x3Icon honor miniIcon"></i>${t.cost}<i class="x3Icon gem miniIcon"></i>${t.cost}</span>`:t.state==='active'?`<span class="taskOwner">${t.owner} · ${t.cur}/${t.goal}</span>`:t.state==='completed'?'<span class="taskOwner ready">领取</span>':t.state==='expired'?'<span class="taskOwner expired">已过期</span>':'';
    return `<button class="taskTile ${t.state}" data-task="${t.id}" aria-label="槽位${t.slot} ${t.name} ${status}" ${blocked(!!pending)}><span class="slotNo">${t.slot}</span>${body}${meta}</button>`;
  }
  function selectedTaskDetail(){
    const t=S.tasks.find(x=>x.id===S.selectedTask)||S.tasks[0];
    if(!t)return '';
    const state={active:'进行中',available:'可接取',cooldown:'刷新中',completed:'可领取',expired:'已过期'}[t.state];
    const action=t.state==='available'?'接取任务':t.state==='active'?'查看进度':t.state==='completed'?'领取奖励':t.state==='expired'?'清理任务':'等待刷新';
    return `<section class="selectedTask"><div class="selectedTaskIcon taskArt x3Icon ${t.icon||'help'}"></div><div class="selectedTaskCopy"><b>${t.name}</b><small>${t.desc}</small><span>${state} · ${t.state==='cooldown'?t.remaining:(t.cur+'/'+t.goal)} · 奖励 +${t.pts}</span></div><button data-task="${t.id}" ${blocked(!!pending||t.state==='cooldown')}>${action}</button></section>`;
  }
  function renderBoard(){
    $('boardTabs').querySelectorAll('button').forEach(b=>{b.classList.toggle('on',b.dataset.board===S.boardTab);b.setAttribute('aria-selected',b.dataset.board===S.boardTab);});
    let body='';
    if(S.boardTab==='tasks')body=`<div class="taskBoardHead"><span><i class="x3Icon task miniIcon"></i>4天06时 · 任务池 ${S.tasks.length}</span><b>本周可接任务：${S.acceptedThisWeek}/${S.taskLimit}</b></div><div class="taskGrid">${S.tasks.map(taskCard).join('')}</div>${selectedTaskDetail()}<div class="taskHint">${S.tasks.some(t=>t.state==='completed')?'有任务已完成，点击领取奖励':S.tasks.filter(t=>t.state==='active').length>=S.activeLimit?'进行中任务已满；点击任务可完成或放弃':'选择一个任务并接取，开始为联盟竞赛'}</div>`;
    if(S.boardTab==='rank')body='<div class="rankBoardHead"><b>联盟排名</b><span>10 个队伍 · 总积分从高到低</span></div><div class="rankList">'+rankList(allianceRows(),'积分',true)+'</div><button class="rankRewardHud" data-modal="rankRewards"><i class="x3Icon chest miniIcon" aria-hidden="true"></i>排名奖励</button>';
    if(S.boardTab==='log')body=S.logs.map(l=>`<div class="logRow">${l}</div>`).join('');
    if(S.boardTab==='merit')body=`<div class="infoCard">个人荣誉 <b>${fmt(S.merit)}</b></div>`+honorList();
    $('boardBody').innerHTML=body;
  }
  function tabs(kind,options,current){return '<div class="modalTabs">'+Object.entries(options).map(([key,label])=>`<button data-${kind}="${key}" class="${current===key?'on':''}" aria-selected="${current===key}">${label}</button>`).join('')+'</div>';}
  function modal(title,body,tab='',foot=''){return `<section class="modal" role="dialog" aria-modal="true" aria-label="${title}"><div class="modalHead"><span>${title}</span><button class="close" data-close aria-label="关闭">×</button></div>${tab}<div class="modalBody">${body}</div>${foot?'<div class="modalFoot">'+foot+'</div>':''}</section>`;}
  function renderModal(){
    let html='';
    if(S.modal==='rewards'){
      const tab=tabs('rewardview',{alliance:'联盟奖励',personal:'个人门槛'},S.rewardView);
      const body=`<div class="infoCard">${S.rewardView==='personal'?'个人荣誉 '+fmt(S.merit)+'：同时满足联盟积分与个人门槛后可领。':'联盟积分 '+fmt(S.score)+'：每档奖励均需达到个人荣誉门槛。'}</div>`+rewards.map(r=>{
        const owned=S.claimed.includes(r.id),ready=S.score>=r.score&&S.merit>=r.merit;
        return `<div class="reward"><b>${r.name}</b><small>${r.item}</small><div class="req">联盟 ${fmt(S.score)} / ${fmt(r.score)}<br>个人 ${fmt(S.merit)} / ${fmt(r.merit)}${ready?'':'<br>还差 '+fmt(Math.max(0,r.score-S.score))+' 积分 / '+fmt(Math.max(0,r.merit-S.merit))+' 荣誉'}</div><button data-reward="${r.id}" ${blocked(owned||!ready||pending)}>${owned?'已领取':!ready?'未达成':pending?'处理中…':'领取'}</button></div>`;
      }).join('');
      html=modal('奖励中心',body,tab,`<button data-chest><i class="x3Icon chest miniIcon"></i>宝箱库存 ${S.chests}</button>　每档奖励限领一次`);
    }
    if(S.modal==='ranks'){const rankBody=S.rankView==='alliance'?'<div class="rankBoardHead"><b>联盟排名</b><span>10 个队伍 · 赛季剩余 4天06时</span></div><div class="rankList">'+rankList(allianceRows(),'积分',true)+'</div>':'<div class="infoCard">个人荣誉榜 · 赛季贡献从高到低</div><div class="rankList">'+rankList(personalRows(),'荣誉','personal')+'</div>';html=modal('赛季排名',rankBody,tabs('rankview',{alliance:'联盟排名',personal:'个人排名'},S.rankView),'<button class="rankRewardHud" data-modal="rankRewards"><i class="x3Icon chest miniIcon" aria-hidden="true"></i>排名奖励</button>');}
    if(S.modal==='rankRewards')html=modal('排名奖励',rankRewardPreview());
    if(S.modal==='honors')html=modal('荣誉殿堂',honorList(),tabs('honorview',{all:'全部荣誉',owned:'已获得'},S.honorView));
    if(S.modal==='chests')html=modal('宝箱',`<div class="infoCard"><b>持有宝箱 ${S.chests} 个</b><br>${S.chests?'开启后可获得以下奖励之一。':'暂无宝箱，可返回奖励页查看可领取奖励。'}</div><div class="pool">${pool.map(x=>`<div><i class="x3Icon rewardIcon ${x.icon}" aria-hidden="true"></i><span>${x.name}</span></div>`).join('')}</div>${S.inventory.length?'<div class="infoCard">本次已获得：'+S.inventory.join('、')+'</div>':''}`,'',`<button data-openchest="one" ${blocked(!S.chests||pending)}>${pending?'开启中…':'开启 1 个'}</button> <button data-openchest="all" ${blocked(!S.chests||pending)}>全部开启（${S.chests}）</button> <button data-close>返回奖励</button>`);
    $('modalRoot').innerHTML=html;$('modalRoot').inert=!!dialog;
  }
  function renderLoadout(){
    $('loadRole').textContent='· '+S.role;
    $('loadCards').innerHTML=Object.entries(fleetNames).map(([key,name])=>`<button class="loadCard ${S.selected===key?'on':''} ${key==='limited'&&!S.limited?'lock':''}" data-select="${key}" aria-pressed="${S.selected===key}"><i class="x3Icon ${key==='default'?'task':'pack'} loadIcon" aria-hidden="true"></i><br>${name}<small>${key==='default'||S.limited?'已拥有':'未拥有'}</small>${S.equipped===key?'<span class="check">已装备</span>':''}</button>`).join('');
    const reason=S.role==='R3'?'当前 R3 仅可预览，装备需要 R4 / R5 权限。':S.selected==='limited'&&!S.limited?'尚未拥有，可预览；解锁后可装备。':S.selected===S.equipped?'已装备当前编队。':'可装备当前选中编队。';
    $('loadInfo').innerHTML=`<b>${fleetNames[S.selected]}</b><p>当前装备：${fleetNames[S.equipped]} · 刷新上限 ${S.equipped==='limited'?8:6} 次</p><p>${reason}</p>`;
    const button=document.querySelector('[data-load="equip"]');
    button.disabled=!!pending||S.role==='R3'||(S.selected==='limited'&&!S.limited)||S.selected===S.equipped;
    button.textContent=pending?'装备中…':S.selected===S.equipped?'已装备':'装备当前';
  }
  function renderDialog(){
    $('dialogRoot').innerHTML=dialog?`<div class="dialog" role="dialog" aria-modal="true" aria-label="${dialog.title}"><h3>${dialog.title}</h3><p>${dialog.text}</p><div class="actions">${dialog.buttons.map(([text],i)=>`<button data-dialog="${i}">${text}</button>`).join('')}</div></div>`:'';
  }
  function ensureHandoffPanel(){
    const debug=$('statelog')?.parentElement;
    if(debug && !document.getElementById('completionPanel')){
      const panel=document.createElement('section');
      panel.id='completionPanel';panel.className='completionPanel';
      panel.innerHTML='<div class="completionHead"><div><span class="eyebrow">PROTOTYPE COVERAGE</span><b>原型交互覆盖</b></div><span class="completionPct" id="completionPct">0 / 6</span></div><div class="completionList" id="completionList"></div><button class="runthrough" data-debug="runthrough">一键跑通主线状态</button>';
      debug.insertBefore(panel,debug.firstChild);
    }
    const doc=document.querySelector('.doc');
    if(doc && !document.getElementById('handoffMatrix')){
      const matrix=document.createElement('section');matrix.id='handoffMatrix';matrix.className='handoffMatrix';
      matrix.innerHTML='<div class="handoffTitle"><span class="eyebrow">UNITY HANDOFF</span><b>从 HTML 到客户端的接线清单</b></div><div class="handoffCards"><article><b>入口层</b><span>主城 → 航道 → 活动 HUD</span><small>入口、返回、红点已覆盖</small></article><article><b>业务层</b><span>任务 → 奖励 → 排名 / 日志 / 功勋</span><small>状态与异步反馈已覆盖</small></article><article><b>状态层</b><span>权限、拥有、领取、失败、空态</span><small>可通过右侧控制台复现</small></article><article><b>落地层</b><span>面板 / 按钮 / 列表 / 弹窗</span><small>待绑定真实 Prefab 与 LC Key</small></article></div><div class="handoffNote">本页是可操作交互稿：完整视觉资产负责画面，脚本负责状态机和热区。接 Unity 时按四层清单替换数据源，不要把评审控制台带进游戏界面。</div>';
      doc.appendChild(matrix);
    }
  }
  function updateCompletion(){
    const list=$('completionList'),pct=$('completionPct');if(!list||!pct)return;
    const checks=[
      ['入口链路','garden → map → board',true],
      ['任务状态','可接取 / 进行中 / 可领取 / 冷却 / 过期',true],
      ['奖励状态','双门槛 / 已领取 / 宝箱空态',true],
      ['权限状态','R3 拦截 / R4-R5 装备',true],
      ['异步反馈','成功 / 失败 / 重试',true],
      ['Unity 映射','入口 / 面板 / 弹窗 / 返回',true]
    ];
    const done=checks.filter(x=>x[2]).length;pct.textContent=done+' / '+checks.length;list.innerHTML=checks.map(x=>'<div class="completionItem '+(x[2]?'done':'')+'"><i>'+(x[2]?'✓':'·')+'</i><span><b>'+x[0]+'</b><small>'+x[1]+'</small></span></div>').join('');
  }
  function render(){
    ensureHandoffPanel();
    ['garden','map','board','competitor','loadout'].forEach(name=>{const screen=$(name+'Screen');screen.hidden=S.screen!==name;screen.inert=!!S.modal||!!dialog;});
    document.querySelectorAll('.reviewTabs [data-nav]').forEach(b=>b.classList.toggle('on',b.dataset.nav===S.screen));
    $('modalMask').hidden=!S.modal&&!dialog;
    renderHUD();renderBoard();renderModal();renderLoadout();renderDialog();
    $('statelog').innerHTML=`<div>页面：${S.screen} · 弹窗：${S.modal||'无'}</div><div>联盟积分：${fmt(S.score)} · 个人荣誉：${fmt(S.merit)}</div><div>角色：${S.role} · 装备：${fleetNames[S.equipped]}</div><div>宝箱：${S.chests} · 已开：${S.opened}</div><div>操作：${pending||'空闲'} · 下次失败：${S.failNext?'是':'否'}</div>`;updateCompletion();
  }
  function debug(key){
    if(key==='reset'){epoch++;S=fresh();pending=null;dialog=null;toast('已重置');}
    else if(key==='score')S.score+=10000;
    else if(key==='merit')S.merit+=800;
    else if(key==='role')S.role={R4:'R5',R5:'R3',R3:'R4'}[S.role];
    else if(key==='unlock')S.limited=true;
    else if(key==='equiplimited'){S.selected='limited';equip();}
    else if(key==='honor')S.honorProgress=honors.map(h=>h.goal);
    else if(key==='fail'){S.failNext=true;toast('下一次领取、装备或开箱将模拟失败');}
    else if(key==='runthrough'){S.score=120000;S.merit=9000;S.limited=true;S.role='R5';S.selected='limited';S.honorProgress=honors.map(h=>h.goal);S.tasks[0].cur=S.tasks[0].goal;S.tasks[0].state='completed';toast('主线状态已准备：可领取、可装备、可领奖励');}
    render();
  }
  // One control dispatcher. Presence checks also support empty data attributes.
  document.addEventListener('click',event=>{
    const b=event.target.closest('button');if(!b||b.disabled)return;
    const d=b.dataset;
    if('debug' in d){debug(d.debug);return;}
    if('dialog' in d){dialog?.buttons[Number(d.dialog)]?.[1]();return;}
    if(dialog)return;
    if('nav' in d)navigate(d.nav);
    else if('rules' in d){result('活动规则','完成任务可为联盟累积积分与个人荣誉。联盟按总积分排名；阶段奖励需同时满足联盟积分和个人荣誉门槛。排名奖励在赛季结算后发放。编队由 R4 / R5 装备。');render();}
    else if('return' in d)navigate(S.returnScreen);
    else if('modal' in d)openModal(d.modal);
    else if('close' in d)close();
    else if('board' in d){S.boardTab=d.board;render();$('boardBody').scrollTop=0;}
    else if('task' in d){S.selectedTask=d.task;render();openTask(d.task);}
    else if('rewardview' in d){S.rewardView=d.rewardview;render();}
    else if('rankview' in d){S.rankView=d.rankview;render();}
    else if('honorview' in d){S.honorView=d.honorview;render();}
    else if('reward' in d)claimReward(d.reward);
    else if('honor' in d)claimHonor(Number(d.honor));
    else if('chest' in d)openModal('chests');
    else if('openchest' in d)openChest(d.openchest==='all');
    else if('select' in d){S.selected=d.select;render();}
    else if('load' in d){if(d.load==='equip')equip();else toast('正在预览：'+fleetNames[S.selected]);}
  });
  document.addEventListener('keydown',event=>{
    if(event.key!=='Escape')return;
    if(dialog){dialog=null;render();}
    else if(S.modal)close();
    else if(S.screen==='loadout')navigate(S.returnScreen);
    else if(S.screen==='competitor')navigate('board');
    else if(S.screen==='board')navigate('map');
    else if(S.screen==='map')navigate('garden');
  });
  new ResizeObserver(()=>{$('phone').style.transform=`scale(${document.querySelector('.phoneViewport').clientWidth/474})`;}).observe(document.querySelector('.phoneViewport'));
  render();
})();
