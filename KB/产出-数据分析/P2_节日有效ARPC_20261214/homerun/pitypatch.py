from pathlib import Path as P
p=P('game.src')
if not P('beforepity.src').exists():P('beforepity.src').write_bytes(p.read_bytes())
a=P('beforepity.src').read_text(encoding='utf-8-sig')
a=a[:a.index('function fire()')]+a[a.index('const sky='):]
a=a.replace('const odds=',"""const pityLimit=10;
function leftToRed(){
 let list=rec(),n=0;
 for(let i=list.length-1;i>=0&&list[i]<gates()[4];i--)n++;
 return Math.max(1,pityLimit-n)
}
function promiseText(){
 let n=leftToRed();return n===1?'下一棒必出红心 ×10':'再抽 '+n+' 次内必出红心 ×10'
}
const odds=""").replace("const odds='×1","const odds='普通棒概率<br>×1")
a=a.replace("$('tip').textContent='自动随机蓄力 · 模拟购买不扣款';","""$('tip').innerHTML='<b class="pledge">'+promiseText()+'</b>';
 $('track').classList.toggle('due',leftToRed()===1);""").replace('</style>','''.pledge{font-size:3.85cqw;color:#ffe095;text-shadow:0 2px 3px #45111a}.track.due .zone:after{box-shadow:0 0 4px 2px #fff4aa,0 0 16px 6px #ff3415}.due~*{pointer-events:none}.guarantee{font-weight:900;color:#ad2e17}#inside .offerbox{margin:6px 0;padding:7px 0}#inside .offerbox p{margin:5px 0}</style>''')
a=a.replace("以上为必得奖励，最终按随机倍率发放</p><p>'+odds+'","<b class=guarantee>'+promiseText()+'</b></p><p>'+(leftToRed()===1?'本棒红心概率 100% · 基础奖励 ×10':odds)+'")
a=a.replace(" let r=Math.random(),tier=demo?4:"," const guaranteed=!demo&&leftToRed()===1;\n let r=Math.random(),tier=demo||guaranteed?4:").replace("spin={tier,m,stop,demo,","spin={tier,m,stop,demo,guaranteed,")
a=a.replace("lock(true);$('hit')","$('track').classList.remove('due');lock(true);$('hit')").replace(":'随机开奖 · 无需操作';",":guaranteed?'本棒保底 · 红心 ×10':'随机开奖 · 无需操作';").replace("grade:red?","grade:s.guaranteed?'保底红心':red?")
a=a.replace("本次展示最高档动画，实际抽中 ×10 的概率为 2%。","本次固定展示红心，不改变保底进度。").replace("首购和原价概率相同。","首购和原价共用保底。").replace("购买后自动随机开奖。","连续 '+(pityLimit-1)+' 棒未出红心，下一棒必出红心 ×10。提前命中即重新计数，跨日保留，演示不计。购买后自动随机开奖。")
a=a.replace("+'<div class=detail>'+tip+'<br><b>'","+'<div class=detail><span class=guarantee>'+(tier===4?'红心已命中 · 保底重新计数':promiseText())+'</span><br><b>'")
a=a.replace("mode,paid:spin.paid","mode,paid:spin.paid,guaranteed:spin.guaranteed").replace("+' 棒 · ¥'+v.paid","+' 棒'+(v.guaranteed?' · 保底':'')+' · ¥'+v.paid")
a=a.replace('const leg=925','const leg=1060')
a=a.replace("return [W*(x+(.50-x)*k*k),H*(y+(.653-y)*k*k*k)]","""let j=Math.min(3,Math.floor(p)),v=p-j;
 const approach=clamp((p-.1)/.43)*(1-clamp((p-3.65)/.41));
 const kick=v<.66?0:Math.sin(PI*clamp((v-.66)/.34));
 return [W*(x+(.50-x)*k*k+.048*kick*(j%2?1:-1)),H*(y+(.653-y)*k*k*k+approach*(.075-.088*kick))]""")
a=a.replace('function rising(',r"""
// A winged medal crosses the moving ball at the same projected point every time.
function smash(c,s,j,v){
 if(j>3||v<.13)return;
 const d=v-.66,[x,y]=pathAt(j+.66),side=j%2?1:-1;
 const colors=['#47c5ff','#33e2dd','#bc83ff','#ff7034'],color=colors[j];
 if(d<0){
  let q=clamp((v-.13)/.53),r=W*(.075+.055*q);
  c.save();c.globalAlpha=clamp(q*6);
  c.translate(x+side*W*.39*(1-q)**1.4,y-H*(.065*(1-q)+.23*(1-q*q)));
  c.rotate(side*(1-q)*.5);c.scale(r,r);
  for(let sign of [-1,1]){
   c.save();c.scale(sign,1);
   for(let k=0;k<3;k++){
    c.save();c.translate(.61,-.53+k*.32);c.beginPath();c.moveTo(0,0);c.lineTo(1.15-k*.18,-.23);c.lineTo(.91-k*.18,.10);c.lineTo(0,.36);c.closePath();c.lineWidth=.065;c.strokeStyle='#692a20';c.stroke();c.fillStyle=k===0?'#fff4bc':'#ffbd43';c.fill();c.restore()
   }
   c.restore()
  }
  function disc(radius,fill){c.fillStyle=fill;c.beginPath();c.arc(0,0,radius,0,PI*2);c.fill()}
  let rim=c.createLinearGradient(0,-1,0,1);rim.addColorStop(0,'#ffffd9');rim.addColorStop(.42,'#ffa825');rim.addColorStop(.72,'#a34409');rim.addColorStop(1,'#ffec83');
  disc(1.045,'#502041');disc(1,rim);disc(.83,'#582423');disc(.77,color);disc(.67,'#261b45');
  c.fillStyle='#fff9ca';c.textAlign='center';c.textBaseline='middle';c.font='italic 1000 .82px system-ui';c.fillText('×'+mult[j],0,-.02);c.restore()
 }else{
  let u=clamp(d/.45);
  if(s.smashed!==j){s.smashed=j;tone(170+j*45,.11);tone(650+j*134,.32)}
  burst(c,x,y,clamp(u*1.3),W*.037);
  c.save();c.translate(x,y);c.globalAlpha=1-u;
  for(let n=0;n<30;n++){
   let a=n*2.4,k=(n%7)/7,l=W*(.08+u*(.27+.42*k));
   c.save();c.translate(Math.cos(a)*l,Math.sin(a)*l+u*u*H*.18);c.rotate(n+u*8);
   c.fillStyle=[color,'#fff6cb','#ffbe34'][n%3];c.fillRect(-W*.016,-W*.035,W*.031,W*(.038+k*.059));c.restore()
  }c.restore()
 }
}
function rising(""")
a=a.replace("if(i===0&&sec<220)burst(c,X,Y,sec/220,rad);else if(i>0&&v<.24)burst(c,x,y,v/.24,r);","""if(i===0&&sec<220)burst(c,X,Y,sec/220,rad);
 if(!moon)smash(c,s,i,sec/leg-i);""")
a=a.replace("if(i>0&&v<.78){","""if(moon&&v<.6){""").replace("c.translate(W*.5,H*.207)","c.translate(W*.5,H*.192)")
a=a.replace("if(moon&&v<.6){","""if(!moon&&v>=.66){
 let u=clamp((sec/leg-i-.66)/.32),final=i===s.tier;
 c.save();c.translate(W*.5,H*.595);c.textAlign='center';c.lineJoin='round';c.globalAlpha=final?1:1-u**4;
 c.font='italic 1000 '+W*(.09+.026*Math.sin(PI*u))+'px system-ui';c.strokeStyle='#481735';c.lineWidth=W*.02;c.fillStyle='#fff1a6';
 let title=(final?'本棒奖励':'击穿')+' ×'+mult[i];c.strokeText(title,0,0);c.fillText(title,0,0);c.restore()
 }
 if(moon&&v<.6){""")
a=a.replace("levels[i]+'　已获 ×'+mult[i]","levels[i]+'　飞行中'").replace("if(i===4&&v>.78&&!s.landed)","""if(v>=(i===4?.78:.66))$('tag').textContent=(s.demo?'演示 · ':'')+levels[i]+'　命中 ×'+mult[i];
 if(i===4&&v>.78&&!s.landed)""")
a=a.replace(":'登月成功！';tone",":'正在接近月面';tone")
p.write_text(a,encoding='utf8')
from pathlib import Path as P
q=P('soloqa.py').read_text(encoding='utf8').replace('solo-evidence','pity-evidence').replace('soloreview','pityreview')
q=q.replace(" t.goto(", " t.add_init_script('Math.random=()=>0.12');t.goto(")
q=q.replace("  c('#hit');c('#confirm');t.evaluate('spin.start-=1400')","""  if i==7:
   assert t.evaluate('leftToRed()===1');snap('必出红心');c('#hit');snap('保底确认');c('.chip')
   c('#switch');t.wait_for_selector('.cine');c('#hit');c('dialog .go');assert t.evaluate('leftToRed()===1')
  c('#hit');c('#confirm');t.evaluate('spin.start-=1400')""")
q=q.replace("if i==7:snap('累计十棒')","if i==7:assert t.evaluate('historyLog[9].guaranteed&&historyLog[9].factor===10&&leftToRed()===10');snap('累计十棒')")
q=q.replace(" c('#help');c('.settings');c('#clear');check();", """ t.evaluate('Math.random=()=>0.12');c('#hit');c('#confirm');t.reload();assert t.evaluate('leftToRed()===9')
 t.evaluate('Math.random=()=>0.99');c('#hit');c('#confirm');assert t.evaluate('spin.tier===4&&!spin.guaranteed&&leftToRed()===10')
 t.reload();assert t.evaluate('leftToRed()===10&&taken')
 c('#help');c('.settings');c('#clear');check();""")
P('pityqa.py').write_text(q,encoding='utf8')

