from pathlib import Path
import re,json
R=Path(__file__).parent;P=R.parents[1];D=P/'revision-v2'
for name in ['native.js','native.css']:(R/('before-'+name+'.txt')).write_text((D/name).read_text(encoding='utf-8'),encoding='utf-8')
f=D/'native.css';s=f.read_text(encoding='utf-8')
pairs={
'#weather{position:absolute;inset:0;pointer-events:none;opacity:0;transition:opacity .3s;background:linear-gradient(#06132877,#0b294b99)}':'#weather{position:absolute;inset:0;pointer-events:none;opacity:0;transition:opacity .18s;background:transparent}',
'#weather .rain{position:absolute;inset:-100px;background:repeating-linear-gradient(108deg,transparent 0 39px,#e1efff88 40px,transparent 42px 70px);animation:rain .3s linear infinite}':'#weather .seaAccent{position:absolute;left:62%;top:35%;width:35%;height:22%;border-radius:50%;background:radial-gradient(ellipse,#61cde91f 0%,#3299bc0d 40%,transparent 72%);animation:seaCurrent 2.4s ease-in-out infinite alternate}',
'.speedRay{position:absolute;inset:0;background:repeating-conic-gradient(from 4deg at 54% 46%,transparent 0 8deg,#e4f4ff55 8.2deg 8.5deg,transparent 8.7deg 19deg);mask:radial-gradient(ellipse,transparent 35%,#000 75%);animation:rays .14s steps(2) infinite}':'',
'#weather.rareCurrent{opacity:1;background:#0a5d8520}':'#weather.rareCurrent{opacity:1;background:transparent}',
'#weather{z-index:4}':'/* Sea atmosphere stays behind the actual fish and grounded basket. */\n#weather{z-index:0}',
'@keyframes rain{to{transform:translate(-30px,100px)}}@keyframes rays{to{transform:rotate(7deg)}}':'@keyframes seaCurrent{from{opacity:.45;transform:scale(.97)}to{opacity:1;transform:scale(1.03)}}'
}
for a,b in pairs.items():
 assert s.count(a)==1,a;s=s.replace(a,b)
f.write_text(s,encoding='utf-8')
f=D/'native.js';s=f.read_text(encoding='utf-8')
a="function resetScene(){HARVEST.serial++;";assert s.count(a)==1
s=s.replace(a,"// Rarity atmosphere belongs to the reel phase; never veil the lifted fish or +N.\nfunction clearFishingWeather(){$('#weather').className='';$('#weather').replaceChildren()}\n"+a)
a="$('#weather').className='';$('#weather').innerHTML='';";assert s.count(a)==1;s=s.replace(a,'clearFishingWeather();')
a="$('#weather').innerHTML=(storm?'<div class=\"rain\"></div>':'')+'<div class=\"speedRay\"></div>';";assert s.count(a)==1;s=s.replace(a,"$('#weather').innerHTML='<div class=\"seaAccent\"></div>';")
a="function catchFish(){if(phase!=='reeling')return;cancelAnimationFrame(raf);";assert s.count(a)==1;s=s.replace(a,a+'clearFishingWeather();')
f.write_text(s,encoding='utf-8')
print('Weather fixed: local transparent sea accent below fish/basket, cleared before lift; approved reward untouched')
