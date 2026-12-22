from pathlib import Path as P
import re
o=P('premarina.src')
if not o.exists():o.write_bytes(P('game.src').read_bytes())
s=o.read_text(encoding='utf-8-sig')
s=re.sub('<div class=score>.*\n','',s)
s=re.sub(r"\$\('best'\).*?;","",s)
s=re.sub(r'<button class=status id=skin>.*?</button>','<div id=skin></div>',s)
s=s.replace('<canvas id=bg>', ''.join(f'<img hidden id="{k}" src="data:image/png;base64,{k}IMG">' for k in ['avatar','emoji','ear','heart'])+'<canvas id=bg>')
for a,b in [('HONEY','MARINA'),('哈妮','玛琳娜'),('honey','marina'),('goalN=10','goalN=11'),('taken=false','claimed=[]'),('taken=v.taken','claimed=v.claimed'),('records,taken','records,claimed'),('¥15','$4.99'),('¥30','$9.99'),('¥','$'),('15:30','4.99:9.99'),('paid===15','paid===4.99'),('累计购买 10 棒可领取击球皮肤','累计购买 3 棒领表情，5 棒领玛琳娜棒球服，8 和 11 棒分别领两枚皮肤互动信物'),('领取击球皮肤','领取累计奖励'),("record=old>0&&m>old,win=record||","win="),("record?'　新纪录':","")]:s=s.replace(a,b)
s=re.sub(r"</strong><p>'\+\(record\?.*?<p class=gain>","</strong><p class=gain>",s)
s=s[:s.index('function total()')]+"""
const awards=[[3,'emoji','表情','全垒打！'],[5,'avatar','皮肤','王牌击球手'],[8,'ear','信物Ⅰ','耳语'],[11,'heart','信物Ⅱ','亲昵']];
const total=()=>rec().length,can=i=>total()>=awards[i][0]&&!claimed.includes(i),ready=()=>awards.some((_,i)=>can(i));
function rewardText(){
 const x=awards.find((a,i)=>!claimed.includes(i));
 return !x?'累计奖励已领齐':(ready()?'可领取':'再击 '+(x[0]-total())+' 棒领')+x[2]+' · '+x[3]
}
function row(){
 return '<span>累计击球<br><strong>'+total()+' 棒</strong></span>'+awards.map(([n,id,name],i)=>'<button data-i="'+i+'" class="'+(can(i)?'available':'')+'"><span class="icon '+id+'"></span><span>'+name+'<br><b>'+(claimed.includes(i)?'已领':can(i)?'领取':n+'棒')+'</b></span></button>').join('')
}
function bind(box){
 box.querySelectorAll('[data-i]').forEach(b=>{let i=+b.dataset.i;b.querySelector('.icon').append($(awards[i][1]).cloneNode());let im=b.querySelector('img');im.removeAttribute('id');im.hidden=false;b.onclick=()=>preview(i)})
}
function updateSkin(){
 $('skin').innerHTML=row();bind($('skin'));
 document.querySelector('footer span').textContent='无真实付费 · '+(local?'进度保存在本机':'进度仅本次有效')
}
function preview(i=awards.findIndex((_,j)=>can(j))){
 if(shot||spin||hold!==null)return;
 if(i<0)i=1;
 let [n,id,label,name]=awards[i];
 show('<div class=skinpanel><small class=gold>玛琳娜 · '+(i>1?'皮肤互动信物 '+(i-1):i?'棒球服皮肤':'动态表情')+'</small><h2>'+name+'</h2><div id=display></div><div id=rail>'+row()+'</div><p>累计击球 '+total()+' 棒　·　'+(claimed.includes(i)?'已领取':can(i)?'已达成':'还差 '+(n-total())+' 棒')+'</p><button class=go id=claim>'+(can(i)?'领取'+label:'返回球场')+'</button></div>');
 let im=$(id).cloneNode();im.removeAttribute('id');im.hidden=false;$('display').append(im);
 bind($('rail'));$('rail').children[i+1].classList.add('sel');
 $('claim').onclick=()=>{if(!can(i)){dismiss();return}claimed.push(i);save();updateSkin();tone(880);preview(i)}
}
"""+s[s.index('let hold=null'):]
s=s.replace('img,i%2*sw,i>1?sh*1.014:0,sw,sh*.986','img,i%2*sw,i>1?sh:0,sw,sh')
s=s.replace('</style>',""" 
.dock{display:block;height:28%;pointer-events:none;padding:0}
#skin,#rail{display:flex;align-items:center;justify-content:space-evenly;background:linear-gradient(#492d1ede,#291810ef);border-block:1px solid #dca357;color:#ffdf99;font-size:3cqw;text-align:center;line-height:1.4}
#skin{position:absolute;width:100%;top:0;height:31%;pointer-events:auto}
#skin button,#rail button{padding:0;background:none;display:flex;align-items:center;color:#ffebc6;font-size:inherit;border:1px solid transparent;border-radius:6px;line-height:1.35}
#skin b,#rail b,#skin strong{color:#ffcd63}
.icon{width:10cqw;height:10cqw;display:block;overflow:hidden}
.icon img{width:100%;height:100%;object-fit:contain}
.icon.avatar{background:#a96827;border:1px solid gold;border-radius:5px}
.icon.avatar img{width:140%;height:auto;margin:-4% 0 0 -16%}
#rail{font-size:clamp(10px,2.8vw,13px);padding:6px 0}
#rail .icon{width:min(9vw,44px);height:min(9vw,44px)}
#rail>span{display:none}
#rail .sel,#skin .available,#rail .available{border-color:#ffcf64;background:#895721}
#display{height:min(41svh,400px);margin:8px auto}
#display img{height:100%;max-width:90%;object-fit:contain}
.meter{position:absolute;top:33%;width:89%;left:5.5%}
#scene .dock #hit{position:absolute;right:4%;bottom:4%;width:59%;height:28%;pointer-events:auto}
#scene #prizes{left:4%;right:auto;bottom:1%;width:31%;padding:.7cqw;z-index:5;font-size:3cqw}
#prizes .mini img{width:6cqw;height:6cqw}
#prizes .mini span{font-size:2.9cqw}
#inside .result .actor img{clip-path:none;top:-1%;height:260%;transform:translateX(-50%);bottom:auto}
</style>""")
s=s.replace('anchor=W*.181','anchor=W*.394').replace('.254,.247,.226,.24','.603,.502,.563,.53').replace('(.955-.226)','(.907-.563)').replace('top+S*.349','top+S*.157').replace('anchor+S*.22,top','anchor,top')
P('game.src').write_text(s,encoding='utf8')
b=P('timebuild.py').read_text(encoding='utf8')
b=re.sub('for k,v in .*',"""for k,v in zip(['ARTDATA','FACESHEET','avatarIMG','emojiIMG','earIMG','heartIMG'],['swing','cheer','cover','emote','ear','heart']):data=data.replace(k,base64.b64encode(P(v+'.png').read_bytes()).decode())""",b)
P('marbuild.py').write_text(b,encoding='utf8')

