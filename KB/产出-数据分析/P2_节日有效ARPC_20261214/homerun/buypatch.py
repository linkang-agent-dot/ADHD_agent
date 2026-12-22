from pathlib import Path as P
p=P('game.src')
if not P('beforebuy.src').exists():P('beforebuy.src').write_bytes(p.read_bytes())
a=P('beforebuy.src').read_text(encoding='utf-8-sig')
def sub(x,y,z):
 global a
 i=a.index(x);j=a.index(y,i)
 a=a[:i]+z+a[j:]
a=a.replace('蓄力挥棒 ▾','▶ 看演示').replace('节日活动</b>','节日活动 · 试玩</b>').replace('x3-honey-batting-v1','x3-honey-buy-v1').replace('三种打法共用进度，每完成一棒计一次，免费棒也算。','每购买一棒计一次，演示不计入。').replace('按住蓄力','首购半价').replace('试玩不限次 · 无真实付费 · 成绩仅本次有效','模拟购买 · 不扣款').replace('mode=1,start','mode=0,start').replace('一键挥棒</button>','星光全垒打</button>')
a=a.replace('</style>','''#hit.offer{display:flex;justify-content:center;align-items:center;gap:2cqw;letter-spacing:0;font-size:4.5cqw}#hit.offer strong{font-size:5.9cqw}#hit.offer s{font-size:3.5cqw;color:#805022}#hit.offer span{color:#9b260a}#hit{letter-spacing:0;font-size:4.6cqw}#scene .track{background:linear-gradient(#3282cb,#143767)}#scene .zone{background:linear-gradient(#fff8a6,#f6ad20)}#switch{white-space:nowrap}.offerbox{padding:12px 0;background:#fff3d679;border-radius:10px;margin:12px 0}.offerbox b{font-size:24px;color:#a93811}.offerbox s{margin-left:10px}.pricehint{color:#903718;font-weight:900}.track .pin{transition:none!important}#tip{font-size:3.35cqw}#modes{display:none!important}
</style>''')
sub('function meter(now)','const levels=',"""let spin=null;
const first=()=>rec().length===0,price=()=>first()?15:30;
function meter(v){
 pos=v;$('pin').style.left=v*100+'%';$('track').style.setProperty('--cut',100-v*100+'%');
 $('track').classList.toggle('bull',Math.abs(v-target)<width/8)
}
""")
sub('const gates=', 'function tone',"""const gates=()=>[150,1000,5000,100000,360000000];
const odds='×1　45%　 ·　×2　30%　 ·　×3　15%<br>×5　8%　 ·　×10　2%';
function setup(){
 spin=shot=null;hold=null;lock(false);$('scene').classList.remove('launch','cine');$('ladder').hidden=true;
 $('prizes').innerHTML='每棒必得 · 记录 ›'+loot(1,true);
 $('track').hidden=false;target=.72;width=.25;
 $('zone').style.left=(target-width/2)*100+'%';$('zone').style.width=width*100+'%';meter(.04);
 $('hit').disabled=false;$('hit').classList.add('offer');
 $('hit').innerHTML=first()?'<span>首购半价</span><strong>¥15</strong><s>¥30</s>':'购买一棒　<strong>¥30</strong>';
 $('tag').textContent=first()?'活动首购限定':'第 '+(rec().length+1)+' 棒';
 $('dist').textContent='最高 ×10';$('tip').textContent='自动随机蓄力 · 模拟购买不扣款';
 $('best').textContent=rec().length?fmt(Math.max(...rec()))+' m':'—';$('say').textContent='看我把球打上月球！';updateSkin()
}
function confirmBuy(){
 if(shot||spin||$('pop').open)return;
 show('<h2>'+(first()?'首购半价':'购买一棒')+'</h2><div class=offerbox><b>¥'+price()+'</b>'+(first()?'<s>¥30</s>':'')+'<p>'+(first()?'活动期间仅限首次 · 同奖同概率':'本次购买 1 棒')+'</p>'+loot(1)+'</div><p>以上为必得奖励，最终按随机倍率发放</p><p>'+odds+'</p><p class=pricehint>试玩模式 · 不会真实扣款</p><button class=go id=confirm>模拟购买　¥'+price()+'</button><button class=chip onclick="dismiss()">取消</button>');
 $('confirm').onclick=()=>{dismiss();roll(false)}
}
function roll(demo){
 if(spin||shot||$('pop').open)return;
 let r=Math.random(),tier=demo?4:r<.45?0:r<.75?1:r<.90?2:r<.98?3:4,b=gates(),m=Math.floor(b[tier]*Math.pow((b[tier+1]||405500001)/b[tier],Math.random()));
 let u=Math.random(),stop=tier===4?.701+u*.038:tier===3||tier===2&&u>.5?(Math.random()<.5?.61:.765)+Math.random()*.064:(u<.8?.07+Math.random()*.49:.875+Math.random()*.09);
 spin={tier,m,stop,demo,start:performance.now(),paid:demo?0:price(),old:Math.max(...rec(),0)};
 if(!demo){rec().push(m);logHit(tier,m);save()}
 lock(true);$('hit').classList.remove('offer');$('hit').disabled=true;$('hit').textContent='自动蓄力中';
 $('tag').textContent=demo?'演示 · 指定最高档':'第 '+rec().length+' 棒';$('dist').textContent='蓄力中';
 $('tip').textContent=demo?'演示不发奖 · 保留购买进度':'随机开奖 · 无需操作';tone(330)
}
function animateSpin(now){
 let s=spin,t=clamp((now-s.start)/1320),ph=(4+s.stop)*(1-(1-t)**1.65);
 meter(1-Math.abs(1-ph%2));if(t<1)return;
 let red=s.tier===4,gold=Math.abs(pos-target)<=width/2;
 shot={...s,t:now,p:pos,grade:red?'红心全垒打':gold?'黄金击球':'普通击球',tip:s.paid===15?'首购半价已使用 · 下次 ¥30':'本次模拟购买 ¥30',ok:gold,at:-1};
 spin=null;$('hit').textContent='出棒';$('tip').textContent=shot.grade;$('say').textContent='看我的！';tone(gold?720:440)
}
""")
a=a.replace('if(hold!==null)meter(t)','if(spin)animateSpin(t)').replace('frame=shot?','frame=shot?').replace(':(hold===null?0:1)',':(spin?1:0)').replace("historyLog.push({factor:mult[tier],m,mode})","historyLog.push({factor:mult[tier],m,mode,paid:spin.paid})").replace("+' 棒 · '+fmt(v.m)","+' 棒 · ¥'+v.paid+' · '+fmt(v.m)")
sub(' let {m,ok,grade,tip,tier,bonus}=shot',' tone(win?',""" if(!shot)return;
 if(shot.demo){setup();show('<h2>演示结束</h2><p>本次展示最高档动画，实际抽中 ×10 的概率为 2%。</p><p>不发奖励，不计入皮肤进度，不消耗首购优惠。</p><button class=go onclick="dismiss()">返回球场</button>');return}
 let {m,grade,tip,tier,old}=shot,a=rec(),record=old>0&&m>old,win=record||tier===4;setup();
""")
a=a.replace('继续挑战','返回球场').replace("$('tag').textContent=levels[i]","$('tag').textContent=(s.demo?'演示 · ':'')+levels[i]")
sub("$('help').onclick","$('reset').onclick","""$('help').onclick=()=>show('<h2>星光全垒打</h2><p>活动首次模拟购买 ¥15，之后每棒 ¥30。每棒必得基础奖励，首购和原价概率相同。</p><p>'+odds+'</p><p>购买后自动随机开奖。蓝区 ×1 / ×2 / ×3，金区 ×3 / ×5，红心 ×10。点击时机不影响结果。</p><p>累计购买 10 棒可领取击球皮肤。演示固定展示最高档，不发奖、不消耗优惠。</p><button class=go onclick="dismiss()">知道了</button><button class=settings onclick="document.getElementById(&quot;reset&quot;).click()">重置试玩进度</button>');
$('rank').onclick=()=>board(0);$('close').onclick=dismiss;
$('hit').onclick=()=>{if(shot&&shot.at>=0)result();else confirmBuy()};
$('switch').onclick=()=>roll(true);
""")
sub("document.addEventListener('keydown'","window.onresize=arena","")
a=a.replace('重置成绩、击球进度和皮肤领取状态？','清空试玩记录、恢复首购半价？')
p.write_text(a,encoding='utf8')

