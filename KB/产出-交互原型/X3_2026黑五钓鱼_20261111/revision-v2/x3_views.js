// Native X3 component vocabulary from the user's pageant reference; values from frozen config.
const X3UI={events:[],pigTier:0,packIndex:0,selectedFish:null,pendingPurchase:null,
 log(view,detail={}){this.events.push({view,t:performance.now(),...detail})},
 day(){return Math.floor((S.mockNowMs??Date.now())/86400000)},
 ensure(){
  S.inventory??={};S.packBuys??={};S.piggyProgress??=Math.min(180,S.spent||0);S.piggyBuys??={};
  if(!S.x3Migrated){for(let i=0;i<3;i++)if(S.purchases?.includes('piggy'+i))S.piggyBuys[4903120+i]=this.day();S.x3Migrated=true}
  if(S.piggyLastBuyDay!=null&&S.piggyLastBuyDay<this.day()&&S.piggyResetDay!==this.day()){S.piggyProgress=0;S.piggyResetDay=this.day();S.piggyLastBuyDay=null}
  S.dailyScore??=0;S.records??={};S.recordLog??=[];S.levelExp??=S.spent||0;if(!S.recordSeeded){for(const id of Object.keys(S.bag))if(!S.records[id]&&X3CFG.fish[id])S.records[id]=+X3CFG.fish[id].MinWeightGram;S.recordSeeded=true}
  S.activityStartDay??=this.day();S.activityDay=Math.max(0,this.day()-S.activityStartDay);
  if(S.dailyScoreDay!==this.day()){S.dailyScore=0;S.dailyScoreDay=this.day()}
 },
 text(s){return X3CFG.text?.[s]??(/^(?:Text|TXT|LC)_/.test(s||'')?'':s??'')},
 money(pack){return '$'+Number(X3CFG.prices[X3CFG.packs[pack]?.Price]||0).toFixed(2)},
 reward(pack){return X3CFG.rewards[X3CFG.packs[pack]?.Content]||[]},
 name(id){return this.text(X3CFG.items[id]?.Name)||({'9201070':'鱼饵','9201077':'鱼币','1002':'钻石','2022':'100 VIP点数'}[id])||'奖励'},
 icon(id){return X3CFG.itemAssets[id]||({'9201070':'harvest_bait','9201077':'harvest_coin','1002':'x3_gem'}[id])},
 item(id,n,size=74,tips=true){const icon=this.icon(id),frame=(X3CFG.items[id]?.DK_Background||'DK_Bg_CM_Item4').match(/Item(\d)/)?.[1]||'4';return `<button class="x3Item" ${tips?'data-action="x3item" data-id="'+id+'"':''} style="width:${size}px;height:${size}px;background-image:url('${A['x3_item_frame_'+frame]}')" aria-label="${this.name(id)} ×${n}">${icon?img(icon):''}<b>${Number(n).toLocaleString()}</b></button>`},
 items(items,size=74){return `<div class="x3Items">${items.map(x=>this.item(x.id,x.amount,size)).join('')}</div>`},
 button(label,action,id='',disabled=false,orange=false){return `<button class="x3Button ${orange?'orange':''}" data-action="${action}" data-id="${id}" ${disabled?'disabled':''} style="border-image-source:url('${A[orange?'x3_btn_o':'x3_btn_g']}')">${label}</button>`},
 popup(name,title,body,extra=''){
  showOverlay(name,`<section class="x3Popup ${extra}" data-view="${name}" style="border-image-source:url('${A.x3_tanchu}')"><div class="x3Title" style="background-image:url('${A.x3_biaoti}')">${title}</div><button class="x3Close" aria-label="关闭${title}" data-action="close" style="background-image:url('${A.x3_close}')"></button><div class="x3Body">${body}</div></section>`);this.log(name)
 },
 award(items){for(const r of items){const n=Number(r.amount)||0;if(r.id==='9201070')S.bait+=n;else if(r.id==='9201077'){S.coin+=n;S.score+=n;S.dailyScore+=n}else S.inventory[r.id]=(S.inventory[r.id]||0)+n}},
 piggy(){
  this.ensure();const tiers=X3CFG.rules.filter(x=>x.RuleKind==='PIGGY_TIER').sort((a,b)=>+a.OrderQuality-+b.OrderQuality),tier=tiers[this.pigTier%tiers.length],id=tier.RandomWeight,target=+tier.MatchCount,progress=Math.min(target,S.piggyProgress),full=progress>=target,bought=S.piggyBuys[id]===this.day();
  const desc=bought?'本档今日已购':full?'存钱罐存满了，快去砸开吧！':this.text('Text_FishingGame_EVENT_fishing_piggy_bank_desc')+'1点进度';
  this.popup('piggy','鱼饵存钱罐',`<div class="x3Piggy"><p class="x3Centered">${desc}</p><div class="x3PiggyHero">${img('x3_piggy_hero')}</div><div class="x3Progress" role="progressbar" aria-valuenow="${progress}" aria-valuemax="${target}" style="background-image:url('${A.x3_progress_bg}')"><i style="background-image:url('${A.x3_progress_fill}');transform:scaleX(${progress/target})"></i><b>${progress} / ${target}</b></div><p class="x3Centered x3Subtle">第 ${this.pigTier+1} 档 · 每日限购1次</p>${this.items(this.reward(id),82)}<div class="x3Buttons">${this.button('切换档位','x3pigtier')}${this.button(bought?'今日已购':this.money(id),'buypiggy',this.pigTier,!full||bought,true)}</div><p class="x3Fine">购买后进度当日保留，次日重置；未购买可继续累积。</p></div>`,'x3PiggyPopup');this.log('piggy-state',{tier:this.pigTier,progress,target,full,bought,pack:id})
 },
 buyPiggy(index){
  this.ensure();const tiers=X3CFG.rules.filter(x=>x.RuleKind==='PIGGY_TIER').sort((a,b)=>+a.OrderQuality-+b.OrderQuality),tier=tiers[+index];if(!tier||S.piggyProgress<+tier.MatchCount||S.piggyBuys[tier.RandomWeight]===this.day())return;
  S.piggyBuys[tier.RandomWeight]=this.day();S.piggyLastBuyDay=this.day();this.award(this.reward(tier.RandomWeight));persist();this.log('piggy-purchased',{pack:tier.RandomWeight});this.piggy();toast('存钱罐奖励已到账')
 }
};
Object.assign(X3UI,{
 level(exp=S.levelExp){return X3CFG.levels.filter(l=>+l.ExpThreshold<=exp).at(-1)?.Level*1||1},
 unlocked(exp=S.levelExp){return X3CFG.levels.filter(l=>+l.ExpThreshold<=exp).flatMap(l=>l.NewlyUnlockedFishIDs.split('|').map(x=>x.trim()))},
 pick(rows,weight){const sum=rows.reduce((n,r)=>n+weight(r),0);let v=Math.random()*sum;return rows.find(r=>(v-=weight(r))<0)||rows.at(-1)},
 rollTargets(exp=S.levelExp){
  S.orderQuality=+this.pick(X3CFG.rules.filter(r=>r.RuleKind==='ORDER_QUALITY_WEIGHT'),r=>+r.RandomWeight).OrderQuality;
  const rule=X3CFG.rules.find(r=>r.RuleKind==='FISH_QUALITY_WEIGHT'&&+r.OrderQuality===S.orderQuality),unlocked=this.unlocked(exp),all=FISH.filter(f=>unlocked.includes(f.id)).sort((a,b)=>+a.id-+b.id),selected=[];
  for(let i=0;i<3;i++){const left=all.filter(f=>!selected.includes(f.id)),qs=[1,2,3,4].filter(q=>left.some(f=>f.quality===q));if(!left.length)break;const total=qs.reduce((s,q)=>s+Number(rule['FishQuality'+q+'Weight']),0),q=total?this.pick(qs,q=>+rule['FishQuality'+q+'Weight']):qs[Math.floor(Math.random()*qs.length)],fish=left.filter(f=>f.quality===q);selected.push(fish[Math.floor(Math.random()*fish.length)].id)}
  S.orderFishIds=selected;S.targetHits=[];S.targetReward=false;S.targetRound++;this.log('targets-refreshed',{round:S.targetRound,quality:S.orderQuality,fish:[...selected],exp});return selected
 },
 targetReward(kind,level){const rows=X3CFG.rules.filter(r=>r.RuleKind===kind&&+r.OrderQuality===S.orderQuality&&+r.MatchCount<=level).sort((a,b)=>+b.MatchCount-+a.MatchCount),r=rows[0]||X3CFG.rules.find(r=>r.RuleKind===kind&&+r.OrderQuality===0);return r?JSON.parse(r.RewardOutcomeJson).map(x=>({id:String(x.itemID),amount:x.count})):[]},
 settleTargets(batch){
  this.ensure();if(!S.orderFishIds?.length)this.rollTargets();let bonus=0;
  for(let i=0;i<batch.length;i++){const id=batch[i];if(!S.orderFishIds.includes(id)||S.targetHits.includes(id))continue;S.targetHits.push(id);const level=this.level(S.levelExp+i),grants=this.targetReward('TARGET_HIT_REWARD',level);if(S.orderFishIds.every(x=>S.targetHits.includes(x)))grants.push(...this.targetReward('TARGET_COMPLETE_REWARD',level));
   for(const r of grants){if(r.id==='9201077'){S.coin+=r.amount;bonus+=r.amount;if(+X3CFG.rules.find(r=>r.RuleKind==='TARGET_SCORE')?.MatchCount===1){S.score+=r.amount;S.dailyScore+=r.amount}}else this.award([r])}
   this.log('target-hit',{fish:id,level,grants,round:S.targetRound});if(S.orderFishIds.every(x=>S.targetHits.includes(x))){this.log('targets-complete',{round:S.targetRound,index:i});if(+X3CFG.rules.find(r=>r.RuleKind==='TARGET_REFRESH')?.MatchCount===1)this.rollTargets(S.levelExp+i)}
  }return bonus
 },
 targetArt(){
  const node=$('#targetArt'),signature=JSON.stringify([S.orderFishIds,S.targetHits,S.orderQuality,S.levelExp]);if(node.dataset.x3Signature===signature)return;node.dataset.x3Signature=signature;const previous=node.dataset.x3PaintToken=String(this.targetPaintSerial=(this.targetPaintSerial||0)+1);
  const fish=targetFish(),keys=[...fish.map(f=>'fish'+f.id),...fish.map(f=>'x3_item_frame_'+(f.quality+1)),'x3_gou','x3_target_base','x3_bar_bg','x3_bar_fg'];Promise.all(keys.map(k=>decodedAsset(k).ready)).then(async()=>{if(node.dataset.x3PaintToken!==previous)return;const c=document.createElement('canvas');c.width=108;c.height=466;const g=c.getContext('2d');g.drawImage(decodedAsset('x3_target_base').node,0,0);const level=this.level(),cur=X3CFG.levels[level-1],next=X3CFG.levels[level],ratio=next?(S.levelExp-Number(cur.ExpThreshold))/(Number(next.ExpThreshold)-Number(cur.ExpThreshold)):1;g.drawImage(decodedAsset('x3_bar_bg').node,19,80,70,13);g.save();g.beginPath();g.rect(20,82,68*ratio,9);g.clip();g.drawImage(decodedAsset('x3_bar_fg').node,20,82,68,9);g.restore();for(let i=0;i<fish.length;i++){const f=fish[i],y=192+i*86,frame=decodedAsset('x3_item_frame_'+(f.quality+1)).node,im=decodedAsset('fish'+f.id).node;g.drawImage(frame,19,y,67,67);const s=Math.min(59/im.naturalWidth,52/im.naturalHeight);g.drawImage(im,52-im.naturalWidth*s/2,y+33-im.naturalHeight*s/2,im.naturalWidth*s,im.naturalHeight*s);if(S.targetHits.includes(f.id))g.drawImage(decodedAsset('x3_gou').node,53,y+40,36,32)}const png=await canvasPngData(c);if(node.dataset.x3PaintToken!==previous)return;node.src=png;node.removeAttribute('data-asset-key');this.log('targets-painted',{fish:fish.map(f=>f.id),hits:[...S.targetHits]})}).catch(e=>this.log('target-art-error',{error:String(e)}))
 },
 recordCatches(batch){S.lastWorldRecord=null;for(const id of batch){const f=X3CFG.fish[id],weight=S.forceWorldRecord===id?+f.MaxWeightGram:Math.round(+f.MinWeightGram+Math.random()*(+f.MaxWeightGram-+f.MinWeightGram));if(weight>(S.records[id]||0))S.records[id]=weight;S.recordLog.push({id,weight,t:Date.now()});if(S.forceWorldRecord===id){S.lastWorldRecord={id,weight};S.worldRecords??={};S.worldRecords[id]=weight;delete S.forceWorldRecord}}S.recordLog=S.recordLog.slice(-100)},
 tabs(tabs,active,action){return `<div class="x3Tabs">${tabs.map(([id,label])=>`<button class="x3Tab ${id===active?'active':''}" data-action="${action}" data-id="${id}" style="border-image-source:url('${A[id===active?'x3_tab_s':'x3_tab_n']}')">${label}</button>`).join('')}</div>`},
 rank(daily=false,mode='rank'){
  this.ensure();this.rankDaily=daily;this.rankMode=mode;const cfg=X3CFG.ranks.find(r=>r.Scope===(daily?'DAILY_POINT':'OVERALL_POINT')&&(!daily||+r.DayIndex===(S.activityDay||0)));if(!cfg)return this.popup(daily?'daily':'world',daily?'每日排名':'世界排名','<p class="x3Centered">本日排名已结束</p>');const min=+cfg.MinScore,score=daily?S.dailyScore:S.score,slots=X3CFG.rankSlots.filter(r=>cfg.RewardSlotIDs.split('|').map(x=>x.trim()).includes(r.ID)).sort((a,b)=>+a.RankSlotBegin-+b.RankSlotBegin),rows=[['海上的旅人',min*3.88],['深海来信',min*3.26],['阿米娜的船员',min*2.89],['乘风入夜',min*2.05],['远航者',min*1.6]];
  const header=this.tabs([['rank','排行榜'],['reward','排名奖励']],mode,'x3ranktab');let body;
  if(mode==='reward')body=slots.map(s=>`<div class="x3RankReward"><b>第 ${s.RankSlotBegin}${s.RankSlotBegin===s.RankSlotEnd?'':'—'+s.RankSlotEnd} 名</b>${this.items(X3CFG.rewards[s.RewardID]||[],68)}</div>`).join('');else body=`<div class="x3RankHeader"><span>排名</span><span>指挥官</span><span>积分</span></div>${rows.map(([name,n],i)=>`<div class="x3RankRow" style="border-image-source:url('${A.x3_tab_n}')"><span class="x3Medal">${i<3?img('x3_m'+(i+1)):i+1}</span>${img('x3_av'+i%3,'x3Avatar')}<span class="x3RankName">${name}<small>[SEA] 远航联盟</small></span><b>${Math.floor(n).toLocaleString()}</b></div>`).join('')}<div class="x3SelfRank"><b>${score>=min?'我的积分':'未上榜'}</b><span>我</span><strong>${score.toLocaleString()}</strong></div>`;
  this.popup(daily?'daily':'world',daily?'每日排名':'世界排名',header+`<p class="x3Fine">达到 ${min.toLocaleString()} 积分参与排名${daily?' · 第 '+((S.activityDay||0)+1)+' 天':''}</p><div class="x3RankList">${body}</div>`,'x3RankPopup');this.log('ranking-state',{daily,mode,min,score,rankId:cfg.ID})
 },
 packCard(id,label,disabled=false,action='x3buy',reason=''){const p=X3CFG.packs[id],count=S.packBuys[id]||0,limit=Number(p.BuyCount||1),bought=count>=limit;return `<div class="x3PackCard" style="background-image:url('${A.x3_gp_row}')"><h3>${label||this.text(p.Name)}</h3>${this.items(this.reward(id),70)}<div class="x3PackFoot"><span>${reason||'剩余 '+Math.max(0,limit-count)+' 次'}</span>${this.button(bought?'已购买':this.money(id),action,id,disabled||bought,true)}</div></div>`},
 rods(){
  // User restored the existing complete illustrated page; only transparent inputs vary.
  const ids=['4903086','4903087','4903088'];showOverlay('rod',img('native_rod'+S.rod,'fullAsset')+'<div class="assetHotspots">'+hit('close',[636,16,76,76],'关闭鱼竿礼包')+ids.map((id,i)=>hit('x3rod',[[42,1024,192,65],[264,1024,192,65],[488,1024,192,65]][i],'购买第'+(i+1)+'档鱼竿',id).replace('<button ','<button '+(S.rod!==i?'disabled ':''))).join('')+(S.rod===0?hit('x3rodall',[158,1150,435,90],'一键全购','4903089'):'')+'</div>');this.log('rod',{restoredArtwork:true,tier:S.rod})
 },
 rodBuy(id,confirmed=false){const n=+id-4903085;if(n!==S.rod+1||S.packBuys[id])return;if(S.rod===0&&!confirmed){this.pendingPurchase=id;return this.popup('confirm','提示',`<p class="x3Centered">${this.text('Text_multi_tier_buy_confirm')}</p><div class="x3Buttons">${this.button('取消','rod')}${this.button('确定','x3rodconfirm',id,false,true)}</div>`)}S.rod=n;S.packBuys[id]=1;this.award(this.reward(id));persist();if(S.rod===3)closeOverlay();else this.rods();toast('鱼竿权益已解锁')},
 achievement(){this.ensure();const ids=[...Array.from({length:8},(_,i)=>String(4903063+i)),'4903123','4903124'];this.popup('achievement','成就礼包',`<p class="x3Centered">提升钓鱼等级，解锁成就礼包</p><div class="x3PackList">${ids.map((id,i)=>{const lv=Math.min(8,i+1);return this.packCard(id,'钓鱼等级 '+lv+(i>=8?' · '+this.name(this.reward(id).find(r=>!['9201070','1002','2022'].includes(r.id))?.id):''),this.level()<lv,'x3ach',this.level()<lv?'等级 '+lv+' 解锁':'限购1次')}).join('')}</div>`,'x3GiftPopup')},
 baitPacks(){this.ensure();const ids=Array.from({length:8},(_,i)=>String(4903077+i)),id=ids[this.packIndex%ids.length];this.popup('baitpacks',this.text(X3CFG.packs[id].Name)||'鱼饵礼包',`<div class="x3GiftHero">${img('x3_gift')}</div>${this.packCard(id,'鱼饵补给',false,'x3bait')}<div class="x3Buttons">${this.button('上一档','x3packprev')}<b>${this.packIndex+1} / 8</b>${this.button('下一档','x3packnext')}</div>`,'x3GiftPopup')},
 fishCell(f,action,disabled=false){return `<button class="x3FishCell ${disabled?'locked':''} ${this.selectedFish===f.id?'selected':''}" data-action="${action}" data-id="${f.id}" ${disabled?'disabled':''} style="background-image:url('${A['x3_item_frame_'+(f.quality+1)]}')">${img('fish'+f.id)}<span>${f.name}</span>${S.bag[f.id]?'<b>×'+S.bag[f.id]+'</b>':''}</button>`},
 collection(selecting=false){
  this.ensure();const unlocked=this.unlocked(),list=selecting?[...FISH].sort((a,b)=>Number(unlocked.includes(b.id)&&!!S.bag[b.id])-Number(unlocked.includes(a.id)&&!!S.bag[a.id])||+X3CFG.fish[a.id].DisplayOrder-+X3CFG.fish[b.id].DisplayOrder):FISH.filter(f=>S.bag[f.id]).sort((a,b)=>+X3CFG.fish[b.id].DisplayOrder-+X3CFG.fish[a.id].DisplayOrder),eligible=id=>unlocked.includes(id)&&!!S.bag[id];if(!this.selectedFish||!list.some(f=>f.id===this.selectedFish)||(selecting&&!eligible(this.selectedFish)))this.selectedFish=list[0]?.id;const f=FISH.find(f=>f.id===this.selectedFish),data=f?X3CFG.fish[f.id]:null;
  this.popup(selecting?'select':'basket',selecting?'选择鱼种':'鱼篓',`<p class="x3Fine">${selecting?'选择已解锁并发现的鱼种 · 召唤海螺 '+S.shell:'已收集 '+list.length+' 种鱼'}</p>${list.length?`<div class="x3Collection"><div class="x3FishGrid">${list.map(f=>this.fishCell(f,'x3fish',selecting&&!eligible(f.id))).join('')}</div><div class="x3FishDetail">${f?img('fish'+f.id):''}<h3>${f?.name||''}</h3><p>${this.text(data?.Desc)}</p><p>${selecting?'个人记录：'+(S.records[f.id]?(S.records[f.id]/1000).toFixed(3)+' kg':'暂无记录'):'持有数量：'+S.bag[f.id]}</p></div></div>`:'<p class="x3Centered">鱼篓还是空的，开始钓鱼吧！</p>'}${selecting?`<div class="x3Buttons">${this.button(S.selected?'更换召唤鱼种':'消耗1个海螺召唤','x3choose',this.selectedFish,!f||!eligible(f.id)||(!S.selected&&S.shell<1),true)}</div>`:''}`,'x3CollectionPopup');this.collectionSelecting=selecting
 },
 worldInfo(id){const native=X3CFG.fish[id],mine=S.worldRecords?.[id];return {weight:mine||+native.MaxWeightGram,player:mine?'我':'Player31860',alliance:'SEA',time:S.recordLog.findLast(r=>r.id===id&&r.weight===mine)?.t||S.activityStartDay*86400000}},
 async updateBookRight(){
  const index=bookIndex,f=FISH[index],claimed=S.first.includes(f.id),key=(claimed?'book_right_claimed_':'book_right_')+index,world=this.worldInfo(f.id),personal=S.records[f.id],snapshot=JSON.stringify([f.id,personal,world.weight,world.player]);await decodedAsset(key).ready;if(modal!=='book'||bookIndex!==index)return;
  const c=document.createElement('canvas');c.width=290;c.height=840;const g=c.getContext('2d');g.drawImage(decodedAsset(key).node,0,0,290,840);g.fillStyle='#fbedd0';for(const [x,y,w,h]of [[10,383,267,77],[50,553,206,48],[68,676,192,37],[70,714,190,33]])g.fillRect(x,y,w,h);g.fillStyle='#5c3a1e';g.font='19px GameFont';g.textAlign='left';g.textBaseline='top';let line='',y=385;for(const ch of this.text(X3CFG.fish[f.id].Desc)){if(g.measureText(line+ch).width>258){g.fillText(line,12,y);y+=24;line='';if(y>434)break}line+=ch}g.fillText(line,12,y);g.textAlign='center';g.textBaseline='middle';g.font='22px GameFont';g.fillText(personal?(personal/1000).toFixed(3)+' kg':'暂无纪录',143,577);g.font='17px GameFont';g.fillText(world.player,160,694);g.font='22px GameFont';g.fillText((world.weight/1000).toFixed(3)+' kg',143,730);const node=$('.bookRight');if(node){node.src=c.toDataURL();node.dataset.records=snapshot}this.log('book-records-bound',{id:f.id,personal:personal||null,world})
 },
 record(){const f=FISH[bookIndex],personal=S.records[f.id],world=this.worldInfo(f.id),at=new Date(world.time).toLocaleString('zh-CN',{hour12:false});this.popup('record','鱼类纪录',`<div class="x3RecordFish">${img('fish'+f.id)}<b>${f.name}</b></div><div class="x3RankReward"><b>个人最佳纪录</b><span>${personal?(personal/1000).toFixed(3)+' kg':'暂无纪录'}</span></div><p class="x3Centered">世界纪录</p><div class="x3RankRow" style="border-image-source:url('${A.x3_tab_n}')"><span class="x3Medal">${img('x3_m1')}</span>${img('x3_av1','x3Avatar')}<span class="x3RankName">${world.player}<small>[${world.alliance}] ${at}</small></span><b>${(world.weight/1000).toFixed(3)} kg</b></div><div class="x3Buttons">${this.button('返回图鉴','book')}</div>`)},
 info(){this.popup('info','活动规则',`<div class="x3Rules">${this.text(X3CFG.ruleTexts[0]?.Content).split('\n').filter(Boolean).map(t=>'<p>'+t+'</p>').join('')}</div>`)},
 resultBranch(){const r=result;if(r?.worldRecord)return this.popup('worldrecord','世界纪录',`<div class="x3RecordFish">${img('fish'+r.worldRecord.id)}<h3>${FISH.find(f=>f.id===r.worldRecord.id).name}</h3></div><p class="x3Centered">刷新世界纪录</p><p class="x3RecordWeight">${(r.worldRecord.weight/1000).toFixed(3)} kg</p><div class="x3Buttons">${this.button('继续','x3afterrecord')}</div>`);if(r?.newLevel>r?.oldLevel)return this.levelUp(r.newLevel)},
 levelUp(level){const ids=X3CFG.levels[level-1].NewlyUnlockedFishIDs.split('|').map(x=>x.trim());this.popup('levelup','钓鱼等级提升',`<p class="x3Centered">等级 ${level}</p><p class="x3Centered">解锁新鱼种</p><div class="x3UnlockFish">${ids.map(id=>this.fishCell(FISH.find(f=>f.id===id),'x3noop')).join('')}</div><div class="x3Buttons">${this.button('继续钓鱼','close')}</div>`)}
});
function piggy(){return X3UI.piggy()}
function ranking(daily=false){return X3UI.rank(daily)}
function rods(){return X3UI.rods()}
function achievement(){return X3UI.achievement()}
function baitPacks(){return X3UI.baitPacks()}
function basket(){return X3UI.collection(false)}
function select(){return X3UI.collection(true)}
function onAction(a,id){
 if(a==='first'){const f=FISH[bookIndex];if(!S.bag[f.id])return toast('发现这个鱼种后才能领取');if(S.first.includes(f.id))return toast('已经领取过了');S.first.push(f.id);X3UI.award(X3CFG.rewards[X3CFG.fish[f.id].FirstRewardID]||[]);persist();book();return toast('首次发现奖励已领取')}
 if(a==='milestone'){const n=Object.keys(S.bag).length,m=X3CFG.milestones.find(m=>n>=+m.RequiredUniqueFishCount&&!S.milestones.includes(m.ID));if(!m)return toast('暂无可领取的里程碑');S.milestones.push(m.ID);X3UI.award(X3CFG.rewards[m['适配奖励']]||[]);persist();book();return toast('已领取 '+m.RequiredUniqueFishCount+' 种收集奖励')}
 if(a==='x3ranktab')return X3UI.rank(X3UI.rankDaily,id);
 if(a==='x3rod')return X3UI.rodBuy(id);
 if(a==='x3rodconfirm')return X3UI.rodBuy(id,true);
 if(a==='x3rodall'){if(S.rod||S.packBuys[id])return;S.rod=3;['4903086','4903087','4903088',id].forEach(k=>S.packBuys[k]=1);X3UI.award(X3UI.reward(id));persist();closeOverlay();return toast('全部鱼竿权益已解锁')}
 if(a==='x3ach'||a==='x3bait'){X3UI.ensure();if((S.packBuys[id]||0)>=Number(X3CFG.packs[id]?.BuyCount||1))return;const lv=Math.min(8,+id>=4903123?8:+id-4903062);if(a==='x3ach'&&X3UI.level()<lv)return;S.packBuys[id]=(S.packBuys[id]||0)+1;X3UI.award(X3UI.reward(id));persist();a==='x3ach'?achievement():baitPacks();return toast('礼包奖励已到账')}
 if(a==='x3packnext'||a==='x3packprev'){X3UI.packIndex=(X3UI.packIndex+(a==='x3packnext'?1:7))%8;return baitPacks()}
 if(a==='x3fish'){X3UI.selectedFish=id;return X3UI.collection(X3UI.collectionSelecting)}
 if(a==='x3choose'){if(!X3UI.unlocked().includes(id)||!S.bag[id]||(!S.selected&&S.shell<1))return;if(!S.selected)S.shell--;S.selected=id;persist();closeOverlay();return toast('已选择 '+FISH.find(f=>f.id===id).name)}
 if(a==='record')return X3UI.record();
 if(a==='info')return X3UI.info();
 if(a==='x3noop')return;
 if(a==='x3afterrecord'){closeOverlay();if(result?.newLevel>result?.oldLevel)X3UI.levelUp(result.newLevel);return}
 if(a==='x3pigtier'){X3UI.pigTier=(X3UI.pigTier+1)%3;return X3UI.piggy()}
 if(a==='buypiggy')return X3UI.buyPiggy(+id);
 if(a==='x3item'){X3UI.itemBack=modal;return X3UI.popup('itemtips',X3UI.name(id),`<div class="x3Centered">${X3UI.item(id,1,120,false)}</div><p>${X3UI.text(X3CFG.items[id]?.Desc)||X3UI.name(id)}</p><div class="x3Buttons">${X3UI.button('返回','x3itemback')}</div>`)}
 if(a==='x3itemback'){const back=X3UI.itemBack;if(back==='piggy')return piggy();if(back==='rod')return rods();if(back==='achievement')return achievement();if(back==='baitpacks')return baitPacks();if(back==='world'||back==='daily')return X3UI.rank(back==='daily',X3UI.rankMode);return closeOverlay()}
 if(a==='reset'){nativeAction(a,id);X3UI.ensure();X3UI.rollTargets();persist();return}
 return nativeAction(a,id)
}
X3UI.ensure();
if(!S.orderFishIds?.length)X3UI.rollTargets();
window.x3Ready=true;persist();
