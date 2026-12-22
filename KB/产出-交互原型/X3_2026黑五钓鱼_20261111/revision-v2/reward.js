// User-approved after.png: uniform design coordinates, complete native bitmap modules.
const HARVEST={width:850,height:1198,scale:720/850,y:38,card:{x:425,y:332,width:400,height:460},serial:0,events:[]};
// Preserve the exact PNG bitmap while yielding encoding/base64 work to the browser.
function canvasPngData(canvas){return new Promise((resolve,reject)=>canvas.toBlob(blob=>{
 if(!blob){reject(new Error('PNG encoding failed'));return}
 const reader=new FileReader();reader.onload=()=>resolve(reader.result);reader.onerror=()=>reject(reader.error);reader.readAsDataURL(blob);
},'image/png'))}
function prepareHarvest(catchData){
 for(const first of [0,1])decodedAsset(`harvest_card_${catchData.spotlight}_${first}`).ready.catch(()=>{});
}
async function renderHarvest(r){
 const first=r.newIds.includes(r.spotlight),key=`harvest_card_${r.spotlight}_${first?1:0}`,counts=new Map();r.batch.forEach(id=>counts.set(id,(counts.get(id)||0)+1));
 const keys=[key,'harvest_gold','harvest_purple','harvest_coin','harvest_bait','harvest_tray',...counts.keys()].map(k=>A[k]?k:'fish'+k);
 keys.push(...[...counts.keys()].map(id=>fishQualityFrame(FISH.find(f=>f.id===id).quality)));
 await Promise.all(keys.map(k=>decodedAsset(k).ready));await document.fonts.load('52px GameFont');
 const c=document.createElement('canvas');c.width=850;c.height=1198;const g=c.getContext('2d');g.imageSmoothingQuality='high';
 const image=k=>decodedAsset(k).node;
 function text(x,y,s,size,fill='#ffedc7',stroke='#391f0b',sw=2,align='center',baseline='middle'){
  g.font=`${size}px GameFont`;g.textAlign=align;g.textBaseline=baseline;g.lineJoin='round';g.lineWidth=sw*2;g.strokeStyle=stroke;g.strokeText(String(s),x,y);g.fillStyle=fill;g.fillText(String(s),x,y);
 }
 function unit(key,n,x,y,size,frame='harvest_gold',padding=.84){
  g.drawImage(image(frame),x,y,size,size);const im=image(key),s=Math.min(size*padding/im.naturalWidth,size*padding/im.naturalHeight);const w=im.naturalWidth*s,h=im.naturalHeight*s;g.drawImage(im,x+(size-w)/2,y+(size-h)/2-2,w,h);text(x+size-5,y+size-6,n,size*.29,'white','#14141e',Math.max(1,Math.round(size/40)),'right','alphabetic');
 }
 const qualityColors=fishQuality(r.quality);
 text(425,61,QUALITY[r.quality]+'收获',52,qualityColors.label,qualityColors.dark,3);
 const rewards=r.targetBonus?[{key:'harvest_coin',n:r.coins,x:291,frame:'harvest_gold',label:'鱼币',padding:.76},{key:'harvest_coin',n:r.targetBonus,x:455,frame:'harvest_gold',label:'目标达成奖励',padding:.76}]:[{key:'harvest_coin',n:r.coins,x:373,frame:'harvest_gold',label:'鱼币',padding:.76}];
 for(const u of rewards){unit(u.key,u.n,u.x,565,104,u.frame,u.padding);text(u.x+52,692,u.label,20,'#ffedc7','#391f0b',1)}
 let hintY=780;
 if(r.batch.length>1){
  const list=[...counts],rows=Math.ceil(list.length/5),height=rows>1?190:118;g.drawImage(image('harvest_tray'),98,710,654,height);text(425,732,'本次收获 · '+r.batch.length+'条',24,'#ffeecc','#44210c',2);
  for(let i=0;i<list.length;i++){const [id,n]=list[i],row=Math.floor(i/5),rowCount=Math.min(5,list.length-row*5),left=425-(rowCount-1)*116/2-34;unit('fish'+id,n,left+(i%5)*116,748+row*72,68,fishQualityFrame(FISH.find(f=>f.id===id).quality))}
  hintY=710+height+23;
 }
 text(425,hintY,'轻触继续钓鱼',21,'#e8e2d2','#111318',1);
 return {extras:await canvasPngData(c),card:A[key],first,counts:[...counts],cardKey:key,hintY};
}
async function showReward(){
 clearTimeout(toastTimer);$('#toast').hidden=true;clearBasketEffects();cancelAnimationFrame(raf);$('#weather').className='';$('#weather').innerHTML='';
 const expected=result,token=++HARVEST.serial;modal='rewardpreparing';
 await scene('idle');if(token!==HARVEST.serial||phase!=='result'||result!==expected)return;motion.freeze();
 const visual=await renderHarvest(expected);if(token!==HARVEST.serial||phase!=='result'||result!==expected||modal!=='rewardpreparing')return;
 const f=FISH.find(f=>f.id===expected.spotlight),label=`${QUALITY[expected.quality]}收获，${f.name}${visual.first?'，首次发现NEW':''}，鱼币${expected.coins}${expected.targetBonus?'，额外目标奖励鱼币'+expected.targetBonus:''}，本次${expected.batch.length}条。轻触继续钓鱼`;
 $('#overlayContent').innerHTML=`<div class="harvestLayer" data-quality="${expected.quality}" style="--harvest-halo:${fishQuality(expected.quality).halo}" data-action="rewardclose" role="button" tabindex="0" aria-label="${label}" data-new="${visual.first}" data-spotlight="${f.id}" data-coins="${expected.coins}" data-target="${expected.targetBonus}" data-batch-size="${expected.batch.length}"><div class="harvestDesign"><img class="harvestExtras" src="${visual.extras}" alt="${label}"><div id="rewardCard" class="harvestCard"><img src="${visual.card}" alt="${f.name}${visual.first?' NEW!':''}"></div></div></div>`;
 await Promise.allSettled([...$('#overlayContent').querySelectorAll('img')].map(im=>im.decode()));if(token!==HARVEST.serial||phase!=='result'||modal!=='rewardpreparing')return;
 $('#overlay').hidden=false;modal='reward';$('#rewardCard').animate([{transform:'translateY(24px) scale(.88) rotate(-3deg)',opacity:0},{transform:'none',opacity:1}],{duration:280,easing:'cubic-bezier(.16,1,.3,1)'});$('.harvestExtras').animate([{opacity:0},{opacity:1}],{duration:220,delay:90,fill:'backwards'});
 HARVEST.events.push({event:'shown',t:performance.now(),quality:expected.quality,spotlight:f.id,first:visual.first,coins:expected.coins,targetBonus:expected.targetBonus,batch:expected.batch,counts:visual.counts,paused:motion.active?.paused,mediaTime:motion.active?.currentTime});
}
function rewardClose(){
 if(modal!=='reward')return;modal='rewardclosing';const card=$('#rewardCard'),design=$('.harvestDesign'),r=card.getBoundingClientRect(),world=$('#camera').getBoundingClientRect(),mouth=basketLayout().mouth,s=design.getBoundingClientRect().width/850;
 const target={x:world.left+mouth.x*world.width/720,y:world.top+mouth.y*world.height/1280},delta={x:(target.x-r.x-r.width/2)/s,y:(target.y-r.y-r.height/2)/s};card.getAnimations().forEach(a=>a.cancel());
 card.animate([{transform:'none',opacity:1},{transform:`translate(${delta.x}px,${delta.y}px) scale(.08) rotate(12deg)`,opacity:.25}],{duration:350,easing:'cubic-bezier(.4,0,.8,.6)',fill:'forwards'});$('.harvestExtras').animate([{opacity:1},{opacity:0}],{duration:180,fill:'forwards'});$('#overlay').animate([{background:'rgba(0,0,0,.6)'},{background:'rgba(0,0,0,0)'}],{duration:350,fill:'forwards'});
 HARVEST.events.push({event:'close',t:performance.now(),target,delta,balance:{coin:S.coin,bait:S.bait}});
 delay(()=>{HARVEST.events.push({event:'closed',t:performance.now(),balance:{coin:S.coin,bait:S.bait}});closeOverlay();resetScene();X3UI.resultBranch()},350);
}
