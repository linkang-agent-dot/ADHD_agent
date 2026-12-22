from pathlib import Path
R=Path(__file__).parent;P=R.parents[1];D=P/'revision-v2'
for n in ['native.js','native.css']:(R/('before-'+n+'.txt')).write_text((D/n).read_text(encoding='utf-8'),encoding='utf-8')
f=D/'native.js';s=f.read_text(encoding='utf-8')
a="const STORE='x3-fishing-runtime-look-v2';";assert s.count(a)==1;s=s.replace(a,a+"\n// Presentation scope only: retain all other activity code/assets for restoration.\nconst MASTER_ONLY=true;")
a="if(S.bait<S.multi){toast('鱼饵不足');openTab('supply');return}";assert s.count(a)==1;s=s.replace(a,"if(S.bait<S.multi){toast('鱼饵不足');if(MASTER_ONLY)baitPacks();else openTab('supply');return}")
a="function openTab(key){if(phase!=='idle')";assert s.count(a)==1;s=s.replace(a,"function openTab(key){if(MASTER_ONLY&&key!=='main')return;if(phase!=='idle')")
a="function onAction(a,id){";assert s.count(a)==1;s=s.replace(a,"// Bait purchases belong to Fishing Master; the separate daily activity stays hidden.\nfunction baitPacks(){modalBox('baitpacks','鱼饵礼包',[[1,'钓鱼补给礼包',50],[2,'钓鱼大师补给',100]].map(([n,title,b])=>`<div class=\"supplyPack\">${img('gift')}<div><h2>${title}</h2><p>鱼饵 ×${b}</p><button class=\"nativeButton\" data-action=\"supply\" data-id=\"${n}\">购买补给</button></div></div>`).join(''))}\n"+a+"\n if(a==='baitpacks')return baitPacks();")
a="persist();renderPage();toast('鱼饵已到账');return}";assert s.count(a)==1;s=s.replace(a,"persist();if(modal==='baitpacks')baitPacks();else renderPage();toast('鱼饵已到账');return}")
a="hit('tab',[665,8,47,46],'补充鱼饵','supply')";assert s.count(a)==1;s=s.replace(a,"hit(MASTER_ONLY?'baitpacks':'tab',[665,8,47,46],'补充鱼饵','supply')")
a="$('#tabHotspots').innerHTML=hit('tab',[0,25,112,100],'返回钓鱼','main')+TABN.map((k,i)=>hit('tab',[122+i*116,0,108,134],['钓鱼大师','鱼币兑换','钓鱼战令','每日补给','钓鱼拼图'][i],k)).join('');";assert s.count(a)==1
b="if(MASTER_ONLY)$('#stage').classList.add('masterOnly');\n$('#tabHotspots').innerHTML=MASTER_ONLY?hit('tab',[306,0,108,134],'钓鱼大师','main'):hit('tab',[0,25,112,100],'返回钓鱼','main')+TABN.map((k,i)=>hit('tab',[122+i*116,0,108,134],['钓鱼大师','鱼币兑换','钓鱼战令','每日补给','钓鱼拼图'][i],k)).join('');"
s=s.replace(a,b);f.write_text(s,encoding='utf-8')
f=D/'native.css';s=f.read_text(encoding='utf-8');s+='\n/* Keep the complete native footer asset; reveal its whole Master tile only. */\n.masterOnly #tabsArt{position:absolute;left:184px;top:0;clip-path:inset(0 490px 0 122px)}\n';f.write_text(s,encoding='utf-8');print('Scope flag + complete native Master tile + route guards; all other branches/assets retained')
