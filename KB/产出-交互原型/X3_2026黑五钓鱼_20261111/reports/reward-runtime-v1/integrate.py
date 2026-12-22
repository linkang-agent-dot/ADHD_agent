from pathlib import Path
import shutil
P=Path(r'C:\ADHD_agent\KB\产出-交互原型\X3_2026黑五钓鱼_20261111');R=P/'revision-v2';backup=P/'reports'/'reward-runtime-v1'/'before';backup.mkdir(exist_ok=True)
for n in ['native.js','native.css','build_v2.py']:shutil.copy2(R/n,backup/n)
p=R/'native.js';s=p.read_text(encoding='utf-8');a=s.index('function showReward(){');b=s.index('function showOverlay(',a);s=s[:a]+s[b:]
s=s.replace("function resetScene(){clearTimers();", "function resetScene(){HARVEST.serial++;clearTimers();")
s=s.replace("function closeOverlay(){motion.endPreview();", "function closeOverlay(){HARVEST.serial++;$('#overlay').getAnimations().forEach(a=>a.cancel());motion.endPreview();")
s=s.replace("$('#stage').dataset.quality=spotlight.quality;", "$('#stage').dataset.quality=spotlight.quality;prepareHarvest(pendingCatch);")
s=s.replace("document.addEventListener('keydown',e=>{if(e.key==='Escape'){if(modal==='reward')rewardClose();else closeOverlay();$('#tools').hidden=true}});", "document.addEventListener('keydown',e=>{if(['rewardpreparing','rewardclosing'].includes(modal))return;if(modal==='reward'&&['Enter',' '].includes(e.key)){e.preventDefault();rewardClose()}else if(e.key==='Escape'){if(modal==='reward')rewardClose();else closeOverlay();$('#tools').hidden=true}});")
s=s.replace("version:'4.0-fidelity'", "harvest:()=>({events:structuredClone(HARVEST.events),modal,layout:{width:850,height:1198,scale:HARVEST.scale,y:HARVEST.y}}),version:'5.0-approved-harvest'")
s=s.replace("'native_reel','reward_empty_frame','reward_glow','native_ripple'", "'native_reel','harvest_gold','harvest_purple','harvest_coin','harvest_bait','harvest_tray','native_ripple'")
p.write_text(s,encoding='utf-8')
p=R/'build_v2.py';s=p.read_text(encoding='utf-8');s=s.replace("# Keep all live UI state families", "from reward_modules import add_reward_modules\nadd_reward_modules(A,F)\n# Keep all live UI state families");s=s.replace("source=(R/'native.js').read_text(encoding='utf-8')+", "source=(R/'reward.js').read_text(encoding='utf-8')+(R/'native.js').read_text(encoding='utf-8')+")
s=s.replace("family=r'(scene_.*|", "family=r'(harvest_.*|scene_.*|")
s=s.replace("['app_v2.html','native.css','native.js']", "['app_v2.html','native.css','native.js','reward.js']")
s=s.replace(".replace('__NATIVE_JS__',(R/'native.js').read_text(encoding='utf-8'))", ".replace('__NATIVE_JS__',(R/'reward.js').read_text(encoding='utf-8')+'\\n'+(R/'native.js').read_text(encoding='utf-8'))")
p.write_text(s,encoding='utf-8')
p=R/'native.css';s=p.read_text(encoding='utf-8');s+='\n/* Approved harvest bitmap modules. 850 design pixels fit720, preserving proportions. */\n.harvestLayer{position:absolute;inset:0;cursor:pointer;outline:none}.harvestDesign{position:absolute;left:0;top:38px;width:850px;height:1198px;transform:scale(.8470588235294118);transform-origin:0 0;pointer-events:none}.harvestExtras{position:absolute;inset:0;width:850px;height:1198px;object-fit:contain}.harvestCard{position:absolute;left:225px;top:102px;width:400px;height:460px;transform-origin:50% 50%}.harvestCard>img{display:block;width:100%;height:100%;object-fit:contain}\n';p.write_text(s,encoding='utf-8')
print('Bound approved harvest modules and lifecycle')
