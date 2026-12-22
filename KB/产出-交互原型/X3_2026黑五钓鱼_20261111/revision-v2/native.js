const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const STORE='x3-fishing-runtime-look-v2';
// Presentation scope only: retain all other activity code/assets for restoration.
const MASTER_ONLY=true;
const initial=()=>({bait:29,coin:0,score:0,coinRemainder:0,spent:0,rod:0,multi:1,skip:false,turn:6,bag:Object.fromEntries(X3CFG.levels[0].NewlyUnlockedFishIDs.split('|').map(id=>[id.trim(),1])),first:[],milestones:[],claims:[],cards:0,tokens:0,chests:0,cosmetics:[],shell:3,selected:null,pass:0,puzzle:[],purchases:[],storm:false,targetRound:0,targetHits:[],targetReward:false});
let S=initial();try{let x=JSON.parse(localStorage.getItem(STORE));if(x?.bag&&Array.isArray(x.claims))S={...S,...x}}catch{}
if(S.gmRestore){Object.assign(S,S.gmRestore);delete S.gmRestore}
let phase='idle',tab='main',modal='',bookPage=0,bookIndex=0,timers=[],progress=0,misses=0,needle=.5,raf=0,result=null,phaseStarted=0;
const phaseLog=[],FIRST=[0,3,5,10,20],BONUS=[1,1.2,1.6,2],TABN=['main','exchange','pass','supply','puzzle'];
const QUALITY=['','普通','稀有','史诗','传奇'];
// World-space reference canvas: 720x1280, top-left origin. All basket effects
// share the same plank contact point instead of fixed screen UI coordinates.
const BASKET={x:474,y:1000,width:182,height:169,scale:1.3,sourceSize:256,alphaLeft:19,alphaTop:12,alphaRight:237,alphaBottom:244,mouthX:128,mouthY:130};
const basketEvents=[];
function basketLayout(){const size=Math.min(BASKET.width,BASKET.height),u=size/BASKET.sourceSize,top=-size*BASKET.alphaBottom/BASKET.sourceSize;return {...BASKET,reference:[720,1280],parent:'camera',visual:{left:-BASKET.width/2,top,width:BASKET.width,height:BASKET.height},hit:{left:-size/2+BASKET.alphaLeft*u,top:top+BASKET.alphaTop*u,width:(BASKET.alphaRight-BASKET.alphaLeft)*u,height:(BASKET.alphaBottom-BASKET.alphaTop)*u},mouth:{x:BASKET.x+size*(BASKET.mouthX/BASKET.sourceSize-.5),y:BASKET.y+top+size*BASKET.mouthY/BASKET.sourceSize},pivot:{x:.5,y:1-BASKET.alphaBottom/BASKET.sourceSize}}}
function placeBasket(){const b=basketLayout(),prop=$('#basketProp');prop.style.left=b.x+'px';prop.style.top=b.y+'px';Object.assign($('#basketVisual').style,{left:b.visual.left+'px',top:b.visual.top+'px',width:b.width+'px',height:b.height+'px'});Object.assign($('#basketTarget').style,{left:b.hit.left+'px',top:b.hit.top+'px',width:b.hit.width+'px',height:b.hit.height+'px'});$('#basketVisual').style.transformOrigin=`50% ${-b.visual.top}px`;$('#basketFeedback').style.top=(b.mouth.y-b.y-55)+'px'}
function clearBasketEffects(){for(const id of ['#catchLayer','#basketFeedback'])$(id).replaceChildren();$('#basketVisual').getAnimations().forEach(a=>a.cancel());$('#basketShadow').getAnimations().forEach(a=>a.cancel())}
function basketLand(){const b=basketLayout();$('#basketVisual').animate([{transform:'translateY(0) scale(1)'},{transform:'translateY(2px) scale(1.05,.94)',offset:.22},{transform:'translateY(-8px) scale(.98,1.03)',offset:.55},{transform:'translateY(0) scale(1)'}],{duration:440,easing:'ease-out'});$('#basketShadow').animate([{opacity:.36,transform:'scaleX(1)'},{opacity:.18,transform:'scaleX(.85)',offset:.55},{opacity:.36,transform:'scaleX(1)'}],{duration:440});$('#basketFeedback').innerHTML=`<span class="groundedBasketPlus">+${S.multi}</span>`;basketEvents.push({event:'land',t:performance.now(),anchor:{x:b.x,y:b.y},mouth:b.mouth})}
let pendingCatch=null,gmQuality=0,gmRestore=null,bitePresentation=null,rodLiftRun=null;
const rodLiftEvents=[];
const catchQuality=()=>pendingCatch?.quality||1;
const stormCatch=()=>catchQuality()>=3||S.storm;
function planCatch(){
 const unlocked=X3UI.unlocked(),pool=gmQuality?FISH.filter(f=>f.quality===gmQuality):FISH.filter(f=>unlocked.includes(f.id)),usedShell=!gmQuality&&!!S.selected&&unlocked.includes(S.selected);
 const batch=Array.from({length:S.multi},(_,i)=>i===0&&usedShell?S.selected:pool[(S.turn-1+i)%pool.length].id);
 const spotlight=batch.map(id=>FISH.find(f=>f.id===id)).reduce((a,b)=>b.quality>a.quality?b:a);
 pendingCatch={batch,quality:spotlight.quality,spotlight:spotlight.id,usedShell};gmQuality=0;
 $('#stage').dataset.quality=spotlight.quality;prepareHarvest(pendingCatch);
}
const targetFish=()=>(S.orderFishIds?.length?S.orderFishIds.map(id=>FISH.find(f=>f.id===id)):Array.from({length:3},(_,i)=>FISH[(6+S.targetRound*3+i)%32]));
const decodedAssets=new Map();
function presentedFrame(v){if(document.hidden)return Promise.resolve({mediaTime:v.currentTime,background:true});return new Promise(resolve=>{const done=meta=>{document.removeEventListener('visibilitychange',hidden);resolve(meta)},hidden=()=>{if(document.hidden)done({mediaTime:v.currentTime,background:true})};document.addEventListener('visibilitychange',hidden);v.requestVideoFrameCallback?v.requestVideoFrameCallback((_,meta)=>done(meta)):requestAnimationFrame(()=>done({mediaTime:v.currentTime}))})}
function rewindClip(v){v.pause();if(v.currentTime===0)return Promise.resolve();return new Promise(resolve=>{const done=()=>{v.removeEventListener('seeked',done);v.removeEventListener('error',done);resolve()};v.addEventListener('seeked',done);v.addEventListener('error',done);v.currentTime=0})}
const motion={clips:new Map(),active:null,serial:0,errors:[],switches:[],
 async prepare(){
  await Promise.all(Object.entries(M).map(async([key,info])=>{
   const v=document.createElement('video');v.muted=true;v.playsInline=true;v.preload='auto';v.loop=!['hook','lift'].includes(key);v.dataset.clip=key;$('#motionLayer').append(v);
   try{
    const blob=await (await fetch(info.data)).blob();v.src=URL.createObjectURL(blob);
    await new Promise((resolve,reject)=>{v.onloadeddata=resolve;v.onerror=()=>reject(new Error('video decode: '+key));v.load()});
    await v.play();await presentedFrame(v);await rewindClip(v);this.clips.set(key,v);
   }catch(e){this.errors.push(String(e));v.remove()}
  }));
  if(this.complete())await this.show('idle');
 },
 retire(v){v.classList.remove('active');v.style.zIndex='';v.pause();if(v.dataset.clip!=='idle'&&v.currentTime!==0)v._rewindReady=rewindClip(v)},
 async show(key,{dissolveMs=0,restart=false}={}){
  if(!this.complete())return;
  const token=++this.serial,v=this.clips.get(key),old=this.active;
  for(const w of this.clips.values())w.getAnimations().forEach(a=>a.cancel());
  if(!v){for(const w of this.clips.values())this.retire(w);this.active=null;$('#motionLayer').classList.remove('visible');$('#stage').classList.remove('motionReady');return}
  if(old===v){for(const w of this.clips.values())if(w!==v)this.retire(w);v.style.zIndex='';if(v.paused&&!v.ended)await v.play().catch(()=>{});return}
  try{
   await v._rewindReady;if(restart)await rewindClip(v);if(token!==this.serial)return;const startTime=v.currentTime;await v.play();const first=await presentedFrame(v);
   if(token!==this.serial){if(this.active!==v)v.pause();return}
   for(const w of this.clips.values())if(w!==v&&w!==old)this.retire(w);
   v.classList.add('active');$('#motionLayer').classList.add('visible');$('#stage').classList.add('motionReady');this.active=v;
   const shownAt=Math.round(performance.now());
   if(old&&dissolveMs>0){v.style.zIndex='1';old.style.zIndex='0';await v.animate([{opacity:0},{opacity:1}],{duration:dissolveMs,easing:'linear'}).finished.catch(()=>{});if(token!==this.serial)return}
   if(old)this.retire(old);v.style.zIndex='';
   this.switches.push({key,t:shownAt,readyState:v.readyState,startTime,firstMediaTime:first?.mediaTime,currentTime:v.currentTime,dissolveMs});
  }catch(e){this.errors.push(String(e))}
 },
 complete(){return ['idle','hook','reel'].every(k=>this.clips.has(k))},
 preview(){if(phase!=='idle')return;const v=this.clips.get('idle');if(!v)return;showOverlay('motionpreview','<button class="modalClose previewClose" data-action="close" aria-label="关闭待机视频预览">×</button>');$('#overlayContent').prepend(v);v.classList.add('previewVideo');v.play().catch(()=>{})},
 endPreview(){if(modal!=='motionpreview')return;const v=this.clips.get('idle');v.pause();v.classList.remove('previewVideo');$('#motionLayer').append(v)},
 freeze(){this.serial++;this.active?.pause()},
 snapshot(){return {complete:this.complete(),active:this.active?.dataset.clip||null,errors:this.errors,switches:this.switches,clips:[...this.clips].map(([key,v])=>({key,currentTime:v.currentTime,readyState:v.readyState,quality:{totalVideoFrames:v.getVideoPlaybackQuality().totalVideoFrames,droppedVideoFrames:v.getVideoPlaybackQuality().droppedVideoFrames}}))}}
};
function bindAsset(node,key){if(node.dataset.assetKey===key)return;node.dataset.assetKey=key;node.src=A[key]}
function decodedAsset(key){
 if(decodedAssets.has(key))return decodedAssets.get(key);
 const node=new Image();node.decoding='async';node.dataset.key=key.replace(/^scene_/,'');bindAsset(node,key);
 const entry={node,ready:node.decode()};decodedAssets.set(key,entry);return entry
}
function img(k,cls='',alt=''){return `<img src="${A[k]}" class="${cls}" alt="${alt}">`}
function hit(action,box,label,id=''){return `<button class="hit" data-action="${action}" data-id="${id}" aria-label="${label}" style="left:${box[0]}px;top:${box[1]}px;width:${box[2]}px;height:${box[3]}px"></button>`}
function persist(){try{localStorage.setItem(STORE,JSON.stringify(S))}catch{}hud()}
let toastTimer;function toast(s){$('#toast').textContent=s;$('#toast').hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('#toast').hidden=true,1700)}
function delay(f,ms){timers.push(setTimeout(f,ms))}function clearTimers(){timers.forEach(clearTimeout);timers=[];cancelAnimationFrame(raf);rodLiftRun?.cancel()}
function setPhase(p){phase=p;phaseStarted=performance.now();phaseLog.push({phase:p,t:Math.round(performance.now()),scene:$('#scene').dataset.key});$('#stage').classList.toggle('gameLocked',p!=='idle');$('#stage').classList.toggle('rewardOpen',p==='result');$('#diagnostics').textContent=`阶段：${p} · 消耗 ${S.spent} 饵 · 发现 ${Object.keys(S.bag).length}/32 · 拉杆片：${SLOTS.lift.enabled&&motion.clips.has('lift')?'已接入':'待c6素材'}`;$('#gmStatus').textContent=({idle:'就绪',casting:'抛竿',waiting:'等待咬钩',bite:QUALITY[catchQuality()]+'鱼咬钩',reeling:'摆钩进入捕获区时点击',catch:'提鱼',lifting:'提竿拉线',basket:'入篓',result:QUALITY[result?.quality||1]+'收获',escaped:'脱钩',skip:'结算'})[p]||p;$$('#gmBar [data-action="gmcast"],#gmBar [data-action="previewidle"]').forEach(b=>b.disabled=p!=='idle');hud()}
function scene(k){const node=$('#scene');const stillKey=['catch','basket'].includes(k)?'idle':k;bindAsset(node,'scene_'+stillKey);node.dataset.key=k;
 if(!motion.complete())return;
 const key=({idle:'idle',cast:'idle',wait:'idle',bite:'hook',stormbite:'hook',reel:'reel',stormreel:'reel'})[k];
 if(['catch','basket'].includes(k)&&motion.clips.has('reel'))return;else return motion.show(key);
}
function camera(scale=1.03,x=0,y=0,ms=350){$('#camera').style.transition=`transform ${ms}ms cubic-bezier(.25,.6,.35,1)`;$('#camera').style.transform=`translate(${x}px,${y}px) scale(${scale})`}
function shake(px=5,axis='y'){const d=axis==='x'?v=>`translate3d(${v}px,0,0)`:v=>`translate3d(0,${v}px,0)`;$('#camera').animate([{transform:d(0)},{transform:d(-px)},{transform:d(px)},{transform:d(0)}],{duration:180,easing:'ease-out',composite:'add'})}
function water(kind='ripple'){if(motion.complete()){if(phase==='casting'){const ring=document.createElement('img');ring.src=A.native_ripple;ring.className='castRipple';$('#water').append(ring);setTimeout(()=>ring.remove(),650)}return;}let node=document.createElement('div');node.innerHTML=kind==='ripple'?img('native_ripple','ripple'): '<i class="splash"></i>';$('#water').append(node);if(kind!=='ripple')setTimeout(()=>node.remove(),500)}
function fit(){const h=$('#gmBar').getBoundingClientRect().height;let w=Math.min(innerWidth,(innerHeight-h)*9/16);$('#viewport').style.top=(h+(innerHeight-h)/2)+'px';$('#viewport').style.width=w+'px';$('#viewport').style.height=w*16/9+'px';$('#stage').style.transform=`scale(${w/720})`}
function hud(){
 $('#coin').textContent=S.coin.toLocaleString();$('#bait').textContent=S.bait.toLocaleString();bindAsset($('#castArt'),'native_cast'+S.multi);bindAsset($('#multiArt'),'native_multi'+S.multi);bindAsset($('#skipArt'),'native_skip'+(S.skip?1:0));$('#skipArt').hidden=$('#skip').hidden=S.rod<3;$('#cast').disabled=phase!=='idle';$('#multi').disabled=phase!=='idle';$('#skip').disabled=phase!=='idle';
 bindAsset($('#tabsArt'),'native_tabs'+Math.max(0,TABN.indexOf(tab)));
 $('#stormFlag').textContent=S.storm?'开':'关';bindAsset($('#shellArt'),'native_shell'+Math.min(20,S.shell));
 const mask=targetFish().reduce((v,f,i)=>v|(S.targetHits.includes(f.id)?1<<i:0),0);
 if(window.x3Ready)X3UI.targetArt();else bindAsset($('#targetArt'),'target_'+S.targetRound%32+'_'+mask);$('#targetArt').hidden=tab!=='main';
 let lv=Math.min(8,1+Math.floor(S.spent/20));
 if(window.x3Ready){lv=X3UI.level();const l=X3CFG.levels[lv-1],next=X3CFG.levels[lv];$('#expScalar').textContent=next?(S.levelExp-Number(l.ExpThreshold))+' / '+(Number(next.ExpThreshold)-Number(l.ExpThreshold)):'已满级'}else $('#expScalar').textContent=lv===8?'已满级':(S.spent%20)+'/20';$('#levelScalar').textContent='等级 '+lv;
}
// Rarity atmosphere belongs to the reel phase; never veil the lifted fish or +N.
function clearFishingWeather(){$('#weather').className='';$('#weather').replaceChildren()}
function resetScene(){HARVEST.serial++;clearTimers();clearBasketEffects();if(gmRestore){Object.assign(S,gmRestore);gmRestore=null;delete S.gmRestore;persist()}pendingCatch=null;gmQuality=0;delete $('#stage').dataset.quality;$('#phaseFX').innerHTML='';$('#water').innerHTML='';clearFishingWeather();$('#reel').hidden=true;scene('idle');camera(1.03,0,0,400);setPhase('idle');startBreathing()}
function startBreathing(){cancelAnimationFrame(raf);if(motion.complete()){camera(1,0,0,250);return}let t=performance.now();function tick(now){if(phase!=='idle'||tab!=='main'||modal)return;let d=(now-t)/1000;$('#camera').style.transition='none';$('#camera').style.transform=`translate(${Math.sin(d/6*Math.PI*2)*2.16}px,${Math.sin(d/4.5*Math.PI*2)*5.12}px) scale(${1.03+Math.sin(d/6*Math.PI*2)*.005})`;raf=requestAnimationFrame(tick)}raf=requestAnimationFrame(tick)}
function cast(){if(phase!=='idle'||modal||tab!=='main')return;if(S.bait<S.multi){toast('鱼饵不足');if(MASTER_ONLY)baitPacks();else openTab('supply');return}if(S.targetReward){S.targetRound++;S.targetHits=[];S.targetReward=false}S.bait-=S.multi;S.spent+=S.multi;S.turn++;planCatch();persist();clearTimers();$('#tools').hidden=true;
 if(S.skip&&S.rod===3){setPhase('skip');delay(settle,150);return}
 setPhase('casting');scene('cast');camera(1.03,-11,0,600);delay(()=>{water('splash');shake(4);},600);
 delay(()=>{scene('wait');setPhase('waiting');camera(1.05,0,0,850);water();delay(bite,850)},1000)
}
function bite(){const q=catchQuality(),f=FISH.find(f=>f.id===pendingCatch.spotlight),storm=stormCatch();bitePresentation=scene(storm?'stormbite':'bite');setPhase('bite');camera(storm?1.1:1.08,0,0,120);shake(storm?16:10);$('#phaseFX').innerHTML='<span class="biteMark">!</span>';water('splash');
 if(q>1||storm){$('#phaseFX').innerHTML+=`<div class="warningVignette"></div><div class="rarityWarning"><img src="${A['fish'+f.id]}" alt="${f.name}"><div><strong>${q===1?'强烈咬钩':QUALITY[q]+'鱼咬钩'}</strong><span>${q===4?'深海巨物来袭':q===3?'强烈的拉力！':q===1?'海面起风了':'有大收获！'}</span></div></div>`;delay(()=>{$('#weather').className=storm?'active': 'rareCurrent';$('#weather').innerHTML='<div class="seaAccent"></div>';beginReel()},q===4||S.storm?1500:q===3?1050:650)}else delay(beginReel,300)
}
async function beginReel(){const expected=pendingCatch;await bitePresentation;if(phase!=='bite'||pendingCatch!==expected)return;const hook=motion.clips.get('hook');if(motion.active===hook&&!hook.ended)await new Promise(resolve=>{hook.addEventListener('ended',resolve,{once:true});hook.addEventListener('error',resolve,{once:true})});if(phase!=='bite'||pendingCatch!==expected)return;await scene(stormCatch()?'stormreel':'reel');if(phase!=='bite'||pendingCatch!==expected)return;$('#phaseFX').innerHTML='';$('#reel').hidden=false;progress=0;misses=0;$('#reelProgress').style.transform='scaleX(0)';setPhase('reeling');let t=performance.now();const marker=$('#reelMarker');function tick(now){if(phase!=='reeling')return;needle=.5+.44*Math.sin((now-t)/(stormCatch()?310:430));marker.style.transform=`translate3d(${25+needle*335}px,${30-Math.sin(needle*Math.PI)*25}px,0)`;raf=requestAnimationFrame(tick)}raf=requestAnimationFrame(tick)}
function reel(force){if(phase!=='reeling')return;let success=force===true||(force!==false&&needle>.32&&needle<.68);if(success){progress=Math.min(100,progress+34);$('#reelProgress').style.transform=`scaleX(${progress/100})`;shake(stormCatch()?7:5);water('splash');camera(stormCatch()?1.105:1.085,-11+progress*.18,0,90);if(progress>=100)catchFish()}else{misses++;progress=Math.max(0,progress-12);$('#reelProgress').style.transform=`scaleX(${progress/100})`;shake(8,'x');let flash=document.createElement('div');flash.className='warningVignette';$('#phaseFX').append(flash);setTimeout(()=>flash.remove(),180);if(misses>=3)escapeFish()}}
function catchFish(){if(phase!=='reeling')return;cancelAnimationFrame(raf);clearFishingWeather();$('#reel').hidden=true;scene('catch');setPhase('catch');water('splash');shake(12);camera(SLOTS.lift.enabled?1:1.03,0,SLOTS.lift.enabled?0:38,SLOTS.lift.enabled?150:500);playRodLift(pendingCatch)}
// Optional c6 movie, never a fake timing hold: disabled/missing keeps existing flow.
async function playRodLift(expected){
 const slot=SLOTS.lift,v=motion.clips.get(slot.clip_key),valid=()=>pendingCatch===expected&&['catch','lifting','basket'].includes(phase);
 if(!slot.enabled||!v||!slot.handoff.measured){rodLiftEvents.push({event:'missing-fallback',t:performance.now(),delayMs:slot.missing_fallback_ms});delay(()=>{if(valid())flyToBasket()},slot.missing_fallback_ms);return}
 setPhase('lifting');rodLiftEvents.push({event:'start',t:performance.now(),duration:v.duration,assumptionMs:slot.duration_assumption_ms});
 await motion.show(slot.clip_key,{dissolveMs:slot.transition_ms});if(!valid())return;
 if(motion.active!==v){rodLiftEvents.push({event:'presentation-error',t:performance.now()});delay(()=>{if(valid())flyToBasket()},slot.missing_fallback_ms);return}
 // Handoff marker is the line leaving water (V7d), or the safe no-fish
 // prefix endpoint while waiting for c6. Only the true atlas fish is shown.
 let handed=false;
 const handoff=mediaTime=>{if(handed||!valid()||phase!=='lifting')return;handed=true;rodLiftEvents.push({event:'handoff',t:performance.now(),mediaTime,center:slot.handoff.fish_center});flyToBasket({fromLift:true})};
 const reason=await new Promise(resolve=>{
  let finished=false,watchdog,frameRequest;
  const frame=(_,meta)=>{if(finished)return;if(meta.mediaTime+.0001>=slot.handoff.media_time)handoff(meta.mediaTime);if(!handed)frameRequest=v.requestVideoFrameCallback(frame)};
  const timeUpdate=()=>{if(v.currentTime>=slot.handoff.media_time)handoff(v.currentTime)};
  const done=reason=>{if(finished)return;finished=true;clearTimeout(watchdog);if(frameRequest!==undefined)v.cancelVideoFrameCallback?.(frameRequest);v.removeEventListener('ended',onEnd);v.removeEventListener('error',onError);v.removeEventListener('timeupdate',timeUpdate);if(rodLiftRun===run)rodLiftRun=null;resolve(reason)},onEnd=()=>done('ended'),onError=()=>done('error'),run={cancel:()=>done('cancelled')};
  rodLiftRun=run;v.addEventListener('ended',onEnd,{once:true});v.addEventListener('error',onError,{once:true});
  if(v.requestVideoFrameCallback)frameRequest=v.requestVideoFrameCallback(frame);else v.addEventListener('timeupdate',timeUpdate);
  if(v.ended)done('ended');else watchdog=setTimeout(()=>done('timeout'),Math.max(500,(v.duration-v.currentTime)*1000+750));
 });
 rodLiftEvents.push({event:reason,t:performance.now(),mediaTime:v.currentTime});if(!valid())return;
 if(!handed)handoff(v.currentTime);
 await motion.show('idle',{dissolveMs:slot.baked_exit_dissolve?0:slot.transition_ms,restart:true});
}

function flyToBasket({fromLift=false}={}){
 if(!pendingCatch||!['catch','lifting'].includes(phase))return;
 if(!motion.complete())return flyToBasketLegacy();
 scene('basket');setPhase('basket');const b=basketLayout(),f=FISH.find(f=>f.id===pendingCatch.spotlight),fish=document.createElement('img');fish.src=A['fish'+f.id];fish.className='scene-fish';fish.dataset.fish=f.id;fish.alt=f.name;$('#catchLayer').append(fish);
 const start=fromLift?{x:SLOTS.lift.handoff.fish_center[0],y:SLOTS.lift.handoff.fish_center[1]}:{x:565,y:445},dx=b.mouth.x-start.x,dy=b.mouth.y-start.y;
 fish.style.left=(start.x-65)+'px';fish.style.top=(start.y-65)+'px';
 // A lifted line tip can already be high: keep the rotated130px fish below the60px HUD.
 const rise=fromLift?Math.min(140,Math.max(0,start.y-185)):140;
 let arc,apex={x:start.x-95,y:start.y-rise},control=null;
 if(fromLift){
  // Sample one continuous parabola: no direction or velocity jump at a middle keyframe.
  const u=rise+Math.sqrt(rise*rise+rise*dy),peak=u/(dy+2*u),rot=SLOTS.lift.handoff.start_rotation_deg,scale=SLOTS.lift.handoff.start_scale;
  control={x:start.x-190,y:start.y-u};
  const at=t=>({x:(1-t)*(1-t)*start.x+2*(1-t)*t*control.x+t*t*b.mouth.x,y:(1-t)*(1-t)*start.y+2*(1-t)*t*control.y+t*t*b.mouth.y});
  apex=at(peak);
  arc=Array.from({length:65},(_,i)=>{const t=i/64,p=at(t);return{offset:t,transform:`translate(${p.x-start.x}px,${p.y-start.y}px) rotate(${rot+(105-rot)*t}deg) scale(${scale+(.42-scale)*t})`}});
  fish.animate([{opacity:0},{opacity:1,offset:SLOTS.lift.handoff.fade_ms/660},{opacity:1,offset:.65},{opacity:.15}],{duration:660,easing:'linear',fill:'forwards'});
 }else arc=[{transform:'translate(0,0) rotate(-30deg)',opacity:1},{transform:`translate(-95px,${-rise}px) rotate(30deg) scale(1)`,offset:.35,opacity:1},{transform:`translate(${dx}px,${dy}px) rotate(105deg) scale(.42)`,opacity:.15}];
 fish.animate(arc,{duration:660,easing:fromLift?'linear':'cubic-bezier(.5,.05,.8,.65)',fill:'forwards'});
 basketEvents.push({event:'flight',fishId:f.id,t:performance.now(),start,apex,control,path:fromLift?'quadratic-bezier':'legacy',mouth:b.mouth,anchor:{x:b.x,y:b.y},delta:{x:dx,y:dy}});
 delay(()=>{fish.remove();basketLand();shake(2)},660);delay(settle,1100)
}
function flyToBasketLegacy(){
 // Video flow stays alive while the actual fish flies into the native basket.
 // Legacy still fallback switches its baked landing frame only after the arc.
 scene(motion.clips.has('reel')?'basket':'idle');setPhase('basket');
 const f=FISH.find(f=>f.id===pendingCatch.spotlight);
 let fish=document.createElement('img');fish.src=A['fish'+f.id];fish.className='scene-fish';$('#phaseFX').append(fish);
 fish.animate([{transform:'translate(0,0) rotate(-30deg)',opacity:1},{transform:'translate(-105px,-140px) rotate(30deg)',offset:.35},{transform:'translate(-148px,510px) rotate(105deg) scale(.5)',opacity:0}],{duration:660,easing:'cubic-bezier(.5,.05,.8,.65)',fill:'forwards'});
 delay(()=>{fish.remove();scene('basket');$('#phaseFX').innerHTML=`<div class="basketPulse"></div><span class="basketPlus">+${S.multi}</span>`;shake(2)},660);
 delay(settle,1100)
}
function escapeFish(){if(!['bite','reeling'].includes(phase))return;S.bait+=S.multi;S.spent-=S.multi;persist();cancelAnimationFrame(raf);$('#reel').hidden=true;setPhase('escaped');scene('wait');$('#phaseFX').innerHTML='';$('#water').innerHTML='';camera(1.03,0,0,600);toast('鱼儿脱钩了');delay(resetScene,600)}
function settle(){
 if(!['basket','skip'].includes(phase))return;
 let batch=[],points=0,newIds=[];
 for(let i=0;i<S.multi;i++){
  let f=FISH.find(f=>f.id===pendingCatch.batch[i]);
  if(!S.bag[f.id])newIds.push(f.id);
  S.bag[f.id]=(S.bag[f.id]||0)+1;points+=f.point;batch.push(f.id)
 }
 if(pendingCatch.usedShell)S.selected=null;
 const targetBonus=X3UI.settleTargets(batch),oldLevel=X3UI.level();X3UI.recordCatches(batch);S.levelExp+=batch.length;S.piggyProgress+=batch.length;
 const exact=points*BONUS[S.rod]+S.coinRemainder,coins=Math.floor(exact+1e-8);
 S.coinRemainder=+(exact-coins).toFixed(6);S.coin+=coins;S.score+=coins;S.dailyScore+=coins;
 result={batch,coins,newIds,targetBonus,quality:pendingCatch.quality,spotlight:pendingCatch.spotlight,oldLevel,newLevel:X3UI.level(),worldRecord:S.lastWorldRecord};persist();$('#water').innerHTML='';$('#phaseFX').innerHTML='';setPhase('result');showReward()
}
function showOverlay(name,html){if(phase!=='idle'&&phase!=='result')return;motion.endPreview();cancelAnimationFrame(raf);modal=name;$('#overlayContent').innerHTML=html;$('#overlay').hidden=false;clearTimeout(toastTimer);$('#toast').hidden=true;}
function closeOverlay(){HARVEST.serial++;$('#overlay').getAnimations().forEach(a=>a.cancel());motion.endPreview();modal='';$('#overlay').hidden=true;$('#overlayContent').innerHTML='';if(phase==='idle'&&tab==='main'){motion.show('idle');startBreathing()}}
function rods(){showOverlay('rod',img('native_rod'+S.rod,'fullAsset')+'<div class="assetHotspots">'+hit('close',[636,16,76,76],'关闭鱼竿礼包')+[[42,1024,192,65],[264,1024,192,65],[488,1024,192,65]].map((b,i)=>hit('buyrod',b,'购买第'+(i+1)+'档鱼竿',i+1)).join('')+hit('buyall',[158,1150,435,90],'一键全购')+'</div>')}
function book(){
 if(!S.bag[FISH[bookIndex].id]){const i=FISH.findIndex(f=>S.bag[f.id]);if(i>=0){bookIndex=i;bookPage=Math.floor(i/8)}}let n=Object.keys(S.bag).length,selected=FISH[bookIndex];
 let cards=Array.from({length:8},(_,i)=>{let index=bookPage*8+i,f=FISH[index],state=!S.bag[f.id]?'unknown':S.first.includes(f.id)?'claimed':'new';return `<img class="bookFishCell" data-fish="${f.id}" data-state="${state}" src="${A['book_cell_'+index+'_'+state]}" alt="${state==='unknown'?'未发现':f.name}" style="left:${(102+(i%2)*210)*2/3}px;top:${(548+Math.floor(i/2)*195)*2/3}px">`}).join('');
 let selection=Math.floor(bookIndex/8)===bookPage?`<img class="bookSelectArt" src="${A.book_selection}" alt="选中鱼种" style="left:${(102+(bookIndex%2)*210)*2/3}px;top:${(540+Math.floor((bookIndex%8)/2)*195)*2/3}px">`:'';
 let html=img('native_book','fullAsset')+img('book_shell_'+bookPage+'_'+n,'bookLeft')+cards+img((S.first.includes(selected.id)?'book_right_claimed_':'book_right_')+bookIndex,'bookRight')+selection+'<div class="assetHotspots">'+hit('close',[617,216,61,66],'关闭图鉴')+Array.from({length:8},(_,i)=>hit('bookselect',[(112+(i%2)*210)*2/3,(548+Math.floor(i/2)*195)*2/3,156*2/3,190*2/3],FISH[bookPage*8+i].name,bookPage*8+i)).join('')+hit('first',[598,310,75,70],'领取首次发现奖励')+hit('record',[414,1060,235,64],'查看鱼类记录')+hit('milestone',[55,1008,285,100],'领取图鉴里程碑')+'</div>'+`<div class="bookPageControls"><button data-action="bookprev" aria-label="图鉴上一页">‹</button><span>${bookPage+1} / 4</span><button data-action="booknext" aria-label="图鉴下一页">›</button></div>`;
 showOverlay('book',html);X3UI.updateBookRight()
}
function modalBox(name,title,html){showOverlay(name,`<section class="nativeModal ${name==='piggy'?'piggyModal':''}"><h2>${title}</h2><button class="modalClose" data-action="close" aria-label="关闭弹窗">×</button>${html}</section>`)}
function ranking(daily=false){modalBox(daily?'daily':'world',daily?'每日排名':'世界排名',`<div style="display:flex;gap:15px;justify-content:center"><button class="nativeButton" data-action="world">世界排名</button><button class="nativeButton" data-action="daily">每日排名</button></div><div class="nativeGoldRow">第1名奖励：${daily?'灰鲸潜航号':'钓鱼俱乐部'}</div>${[['海上的旅人',3880],['深海来信',3260],['阿米娜的船员',2890],['乘风入夜',2050],['远航者',1600]].map(([n,p],i)=>`<div class="rankRow"><b>${i+1}</b><span>${n}</span><b>${p}</b></div>`).join('')}<div class="nativeGoldRow">我的累计积分　${S.score}</div>`)}
function basket(){modalBox('basket','鱼篓',`<div class="grid">${FISH.filter(f=>S.bag[f.id]).map(f=>`<div class="item">${img('fish'+f.id)}${f.name}<br>×${S.bag[f.id]}</div>`).join('')}</div>`)}
function select(){modalBox('select','选择鱼种',`<p>使用 1 个海螺，指定下一竿的第一条鱼。持有：${S.shell}</p><div class="grid">${FISH.map((f,i)=>`<button class="item" data-action="choose" data-id="${i}">${img('fish'+f.id)}${f.name}</button>`).join('')}</div>`)}
function piggy(){modalBox('piggy','钓鱼存钱罐',`${img('native_piggy_display','pigImage')}<p>已储存进度 ${Math.min(180,S.spent)} / 180</p>${[[60,129],[120,323],[180,643]].map(([n,b],i)=>`<div class="nativeGoldRow"><p>消耗 ${n} 饵解锁 · 鱼饵 ×${b}</p><button class="nativeButton" data-action="buypiggy" data-id="${i}" ${S.spent<n||S.purchases.includes('piggy'+i)?'disabled':''}>${S.purchases.includes('piggy'+i)?'已领取':S.spent<n?'未解锁':'开启存钱罐'}</button></div>`).join('')}`)}
function achievement(){modalBox('achievement','成就礼包',Array.from({length:7},(_,i)=>i+1).map(n=>`<div class="nativeGoldRow"><h2>钓鱼等级 ${n}</h2><p>鱼饵 ×${[0,15,37,75,150,225,375,750][n]}${n>=4?' · 钓鱼纪念卡 ×'+[0,0,0,0,1,1,2,3][n]:''}</p><button class="nativeButton" data-action="buyachievement" data-id="${n}" ${1+Math.floor(S.spent/20)<n||S.purchases.includes('ach'+n)?'disabled':''}>${S.purchases.includes('ach'+n)?'已领取':'购买礼包'}</button></div>`).join(''))}
function hero(title,subtitle,key='scene_idle'){key=({exchange:'head_exchange',pass:'head_pass',supply:'head_supply',puzzle:'card180112'}[tab]||key);return `<div class="pageHero">${img(key)}<h1>${title}</h1><div class="clock">◷ 04:26:39</div></div><div class="nativePageHead">${subtitle}</div>`}
function rewardCell(key,n,locked=false,action='',id=''){return `<button class="rewardCell ${locked?'locked':''}" style="background-image:url('${A.native_itemframe}')" ${locked?'disabled':''} ${action?'data-action="'+action+'" data-id="'+id+'"':''}>${img(key)}<b>×${n}</b></button>`}
function renderPage(){
 if(tab==='exchange')$('#page').innerHTML=hero('鱼币兑换','持有鱼币 '+S.coin)+`<div class="nativeExchange">${[['钓鱼纪念卡',300,'card180112',9],['传奇信物',100,'token52003',5],['海螺',30,'shell',10],['鱼饵',20,'bait',20],['高级宝箱',700,'gift',3],['专属头像框',1000,'puzzle_art',1]].map(([n,c,k,lim],i)=>`<div class="exchangeCell"><div class="icon" style="background-image:url('${A.native_itemframe}')">${img(k)}</div><p>${n}</p><p>剩余次数：${Math.max(0,lim-S.claims.filter(x=>x==='ex'+i).length)}</p><button class="nativePrice" data-action="exchange" data-id="${i}" ${S.coin<c||S.claims.filter(x=>x==='ex'+i).length>=lim?'disabled':''}>${img('coinicon')}${c.toLocaleString()}</button></div>`).join('')}</div>`;
 if(tab==='pass')$('#page').innerHTML=hero('钓鱼战令','等级 '+Math.min(10,1+Math.floor(S.spent/5))+'　　'+S.spent*20+' / 2000')+`<div class="passHead"><span>等级</span><span>普通战令</span><button class="nativeButton" data-action="buypass" data-id="1">高级</button><button class="nativeButton" data-action="buypass" data-id="2">至尊</button></div>`+Array.from({length:10},(_,i)=>`<div class="passRow"><span>${i+1}</span>${[0,1,2].map(t=>rewardCell('bait',[6,14,20][t],S.spent<(i+1)*5||S.pass<t||S.claims.includes('pass'+i+'-'+t),'passclaim',i+'-'+t)).join('')}</div>`).join('');
 if(tab==='supply')$('#page').innerHTML=hero('每日补给','每天补给，钓趣不断')+[[0,'每日免费补给',20],[1,'钓鱼补给礼包',50],[2,'钓鱼大师补给',100]].map(([n,title,b])=>`<div class="supplyPack">${img(n?'gift':'bait')}<div><h2>${title}</h2><p>鱼饵 ×${b}</p><button class="nativeButton ${n?'':'green'}" data-action="supply" data-id="${n}" ${n===0&&S.claims.includes('daily')?'disabled':''}>${n===0?(S.claims.includes('daily')?'已领取':'免费领取'):'购买补给'}</button></div></div>`).join('');
 if(tab==='puzzle')$('#page').innerHTML=hero('钓鱼拼图','点亮钓鱼拼图，揭开阿米娜「钓鱼大师」纪念卡！')+`<div class="puzzleBoard" style="background-image:url('${A.card180112}')">${Array.from({length:25},(_,i)=>`<button class="${S.puzzle.includes(i)?'on':''}" data-action="piece" data-id="${i}" ${S.puzzle.includes(i)||S.spent<(i+1)*2?'disabled':''} aria-label="点亮第${i+1}块">${img('puzzle_art')}</button>`).join('')}</div><div class="puzzleProgress">${S.puzzle.length} / 25　<button class="nativeButton" data-action="puzzlereward" ${S.puzzle.length<25||S.claims.includes('puzzle')?'disabled':''}>${S.claims.includes('puzzle')?'已领取':'全部点亮'}</button></div><div class="puzzleReward">${rewardCell('card180112',1)}${rewardCell('bait',30)}</div>`;
}
function openTab(key){if(MASTER_ONLY&&key!=='main')return;if(phase!=='idle'){toast('先完成当前这一竿');return}closeOverlay();tab=key;$('#page').hidden=key==='main';$('#mainChrome').hidden=key!=='main';$('#mainControls').hidden=key!=='main';$('#mainHotspots').hidden=key!=='main';$('#extraEntries').hidden=key!=='main';if(key!=='main'){cancelAnimationFrame(raf);motion.active?.pause();renderPage()}else{motion.show('idle');startBreathing()}hud()}
// Bait purchases belong to Fishing Master; the separate daily activity stays hidden.
function baitPacks(){modalBox('baitpacks','鱼饵礼包',[[1,'钓鱼补给礼包',50],[2,'钓鱼大师补给',100]].map(([n,title,b])=>`<div class="supplyPack">${img('gift')}<div><h2>${title}</h2><p>鱼饵 ×${b}</p><button class="nativeButton" data-action="supply" data-id="${n}">购买补给</button></div></div>`).join(''))}
function nativeAction(a,id){
 if(a==='baitpacks')return baitPacks();
 if(a==='previewidle')return motion.preview();
 if(a==='gmtools'){$('#tools').hidden=!$('#tools').hidden;return}
 if(a==='gmcast'){if(phase!=='idle')return;if(S.bait<1){toast('鱼饵不足，点击顶部「+鱼饵」补充');return}closeOverlay();openTab('main');gmRestore={multi:S.multi,skip:S.skip,storm:S.storm};S.gmRestore=gmRestore;S.multi=1;S.skip=false;S.storm=false;gmQuality=+id;cast();return}
 if(['tab'].includes(a))return openTab(id);if(a==='cast')return cast();if(a==='reel')return reel();if(a==='rewardclose')return rewardClose();if(a==='close')return closeOverlay();
 if(a==='multi'){let opts=[1,5,10].filter(x=>x<=[1,5,10,10][S.rod]);S.multi=opts[(opts.indexOf(S.multi)+1)%opts.length];if(opts.length===1)toast('升级鱼竿解锁更多倍数');persist();return}
 if(a==='skip'){if(S.rod<3)return;S.skip=!S.skip;persist();return}
 if(a==='rod')return rods();if(a==='book')return book();if(a==='world')return ranking();if(a==='daily')return ranking(true);if(a==='basket')return basket();if(a==='select')return select();if(a==='piggy')return piggy();if(a==='achievement')return achievement();
 if(a==='bookselect'){if(!S.bag[FISH[+id].id]){toast('尚未发现这个鱼种');return}bookIndex=+id;book();return}if(a==='booknext'){bookPage=(bookPage+1)%4;book();return}if(a==='bookprev'){bookPage=(bookPage+3)%4;book();return}
 if(a==='first'){let f=FISH[bookIndex];if(!S.bag[f.id]){toast('发现这个鱼种后才能领取');return}if(S.first.includes(f.id)){toast('已经领取过了');return}S.first.push(f.id);S.bait+=FIRST[f.quality];persist();book();toast('首次发现奖励：鱼饵 +'+FIRST[f.quality]);return}
 if(a==='record'){modalBox('record','鱼类记录',`<p>${FISH[bookIndex].name}</p><div class="nativeGoldRow">个人记录　3.425 kg</div><div class="nativeGoldRow">世界记录　3.425 kg</div><button class="nativeButton" data-action="book">返回图鉴</button>`);return}
 if(a==='milestone'){let n=Object.keys(S.bag).length,t=[2,4,6,8,12,16,20,22,24,28].find(x=>n>=x&&!S.milestones.includes(x));if(!t){toast('暂无可领取的里程碑');return}S.milestones.push(t);if([16,24,28].includes(t))S.cards+=2;S.tokens=(S.tokens||0)+({2:2,4:2,6:3,8:3,12:4,20:5,22:5,28:6}[t]||0);persist();toast('已领取 '+t+' 种收集奖励');return}
 if(a==='buyrod'){let n=+id;if(n!==S.rod+1){toast(S.rod>=n?'已经拥有此档鱼竿':'请先解锁上一档');return}S.rod=n;persist();rods();toast('鱼竿权益已解锁');return}
 if(a==='buyall'){if(S.rod){toast('已单买过鱼竿，不能一键全购');return}S.rod=3;persist();rods();toast('三档权益已解锁');return}
 if(a==='choose'){if(S.shell<1){toast('海螺不足');return}S.selected=FISH[+id].id;persist();closeOverlay();toast('已选择 '+FISH[+id].name);return}
 if(a==='buypiggy'){let n=+id;if(S.spent<[60,120,180][n]||S.purchases.includes('piggy'+n))return;S.purchases.push('piggy'+n);S.bait+=[129,323,643][n];persist();piggy();toast('存钱罐奖励已到账');return}
 if(a==='buyachievement'){let n=+id;if(1+Math.floor(S.spent/20)<n||S.purchases.includes('ach'+n))return;S.purchases.push('ach'+n);S.bait+=[0,15,37,75,150,225,375,750][n];S.cards+=[0,0,0,0,1,1,2,3][n];persist();achievement();toast('礼包奖励已到账');return}
 if(a==='exchange'){let n=+id,c=[300,100,30,20,700,1000][n],lim=[9,5,10,20,3,1][n];if(S.coin<c||S.claims.filter(x=>x==='ex'+n).length>=lim)return;S.coin-=c;S.claims.push('ex'+n);if(n===0)S.cards++;if(n===1)S.tokens++;if(n===2)S.shell++;if(n===3)S.bait+=5;if(n===4)S.chests++;if(n===5)S.cosmetics.push('fishing-frame');persist();renderPage();toast('兑换成功');return}
 if(a==='buypass'){S.pass=Math.max(S.pass,+id);persist();renderPage();toast('战令已解锁');return}
 if(a==='passclaim'){if(S.claims.includes('pass'+id))return;S.claims.push('pass'+id);S.bait+=[6,14,20][+id.split('-')[1]];persist();renderPage();toast('战令奖励已领取');return}
 if(a==='supply'){let n=+id;if(n===0&&S.claims.includes('daily'))return;if(n===0)S.claims.push('daily');S.bait+=[20,50,100][n];persist();if(modal==='baitpacks')baitPacks();else renderPage();toast('鱼饵已到账');return}
 if(a==='piece'){let n=+id;if(S.spent<(n+1)*2||S.puzzle.includes(n))return;S.puzzle.push(n);persist();renderPage();return}
 if(a==='puzzlereward'){if(S.puzzle.length<25||S.claims.includes('puzzle'))return;S.claims.push('puzzle');S.bait+=30;S.cards++;persist();renderPage();toast('完整拼图奖励已领取');return}
 if(a==='info')return modalBox('info','钓鱼大师','<p>消耗鱼饵抛竿，鱼儿咬钩后，摆钩进入捕获区时点击收线。收获先落入鱼篓，再展示奖励卡。</p><p>升级鱼竿可解锁 ×5、×10 与跳过动画。鱼币用于兑换，累计获得积分参与排名。</p>');
 if(a==='addbait'){S.bait+=100;persist();if(tab!=='main')renderPage();toast('鱼饵 +100');return}if(a==='unlock'){S.rod=3;persist();toast('大师鱼竿已解锁');return}
 if(a==='storm'){S.storm=!S.storm;persist();return}if(a==='forcehit')return reel(true);if(a==='forcemiss')return reel(false);if(a==='escape')return escapeFish();
 if(a==='fillatlas'){FISH.forEach(f=>S.bag[f.id]=S.bag[f.id]||1);persist();book();return}
 if(a==='reset'){clearTimers();gmRestore=null;S=initial();tab='main';closeOverlay();$('#page').hidden=true;$('#mainChrome').hidden=false;$('#mainControls').hidden=false;$('#mainHotspots').hidden=false;$('#extraEntries').hidden=false;resetScene();persist();toast('体验已重置');return}
}
$('#mainChrome').src=A.native_main;$('#hud').src=A.native_hud;$('#tabsArt').src=A.native_tabs0;$('#shellArt').src=A.native_shell;$('#reelArt').src=A.native_reel;$('#basketArt').src=A.native_deck_basket;
$('#mainHotspots').innerHTML=hit(MASTER_ONLY?'baitpacks':'tab',[665,8,47,46],'补充鱼饵','supply')+hit('world',[232,66,150,90],'世界排名')+hit('daily',[432,66,150,90],'每日排名')+hit('info',[664,70,45,50],'活动说明')+hit('achievement',[606,690,110,122],'成就礼包')+hit('rod',[606,817,110,120],'升级鱼竿');
$('#extraEntries').innerHTML=img('native_book_entry','bookEntryArt')+img('native_piggy_entry','pigEntryArt')+hit('book',[500,700,100,133.333],'图鉴收集')+'<span id="levelScalar" class="scalar" style="left:606px;top:233px;width:108px"></span><span id="expScalar" class="scalar" style="left:606px;top:280px;width:108px;font-size:14px"></span>'+hit('piggy',[16,858,112,126],'钓鱼存钱罐');
if(MASTER_ONLY)$('#stage').classList.add('masterOnly');
$('#tabHotspots').innerHTML=MASTER_ONLY?hit('tab',[306,0,108,134],'钓鱼大师','main'):hit('tab',[0,25,112,100],'返回钓鱼','main')+TABN.map((k,i)=>hit('tab',[122+i*116,0,108,134],['钓鱼大师','鱼币兑换','钓鱼战令','每日补给','钓鱼拼图'][i],k)).join('');
document.addEventListener('click',e=>{const b=e.target.closest('[data-action]');if(b&&!b.disabled)onAction(b.dataset.action,b.dataset.id)});
$('#toolsToggle').onclick=()=>$('#tools').hidden=!$('#tools').hidden;$('#closeTools').onclick=()=>$('#tools').hidden=true;
document.addEventListener('keydown',e=>{if(['rewardpreparing','rewardclosing'].includes(modal))return;if(modal==='reward'&&['Enter',' '].includes(e.key)){e.preventDefault();rewardClose()}else if(e.key==='Escape'){if(modal==='reward')rewardClose();else closeOverlay();$('#tools').hidden=true}});
addEventListener('resize',fit);placeBasket();fit();scene('idle');resetScene();persist();
window.fishingPrototype={snapshot:()=>structuredClone(S),getPhase:()=>phase,getTab:()=>tab,phaseLog:()=>structuredClone(phaseLog),needle:()=>needle,progress:()=>progress,misses:()=>misses,selectedFish:()=>FISH[bookIndex].id,lastResult:()=>structuredClone(result),pendingCatch:()=>structuredClone(pendingCatch),motion:()=>motion.snapshot(),basketLayout:()=>basketLayout(),basketEvents:()=>structuredClone(basketEvents),rodLift:()=>({config:structuredClone(SLOTS.lift),available:motion.clips.has(SLOTS.lift.clip_key),events:structuredClone(rodLiftEvents)}),harvest:()=>({events:structuredClone(HARVEST.events),modal,layout:{width:850,height:1198,scale:HARVEST.scale,y:HARVEST.y}}),version:'5.0-approved-harvest',fish:FISH};

async function prepareFishingFrames(){
 const keys=[...['idle','cast','wait','bite','reel','catch','basket','stormbite','stormreel'].map(k=>'scene_'+k),'native_reel','harvest_gold','harvest_purple','harvest_coin','harvest_bait','harvest_tray','native_ripple','coinicon','bait',...FISH.map(f=>'fish'+f.id),...Array.from({length:8},(_,i)=>'target_0_'+i)];
 const entries=keys.map(decodedAsset);await Promise.all([...entries.map(e=>e.ready),motion.prepare()]);await document.fonts.ready;startBreathing();
 // Retain decoded image resources without creating extra full-screen GPU surfaces.
 await Promise.allSettled([...document.images].filter(i=>i.src).map(i=>i.decode()));document.body.classList.add('ready')
}
prepareFishingFrames();
