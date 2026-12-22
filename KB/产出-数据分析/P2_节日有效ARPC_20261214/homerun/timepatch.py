from pathlib import Path as P
p=P('game.src')
if not P('beforetiming.src').exists():P('beforetiming.src').write_bytes(p.read_bytes())
a=P('beforetiming.src').read_text(encoding='utf8')
def sub(x,y,z):
 global a
 i=a.index(x);j=a.index(y,i)
 a=a[:i]+z+a[j:]
a=a.replace('function roll(demo){','function roll(demo,previewTier=4){').replace('tier=demo||guaranteed?4:', 'tier=demo?previewTier:guaranteed?4:').replace("demo?'演示 · 指定最高档'","demo?'演示 · '+stageNames[tier]").replace('now-s.start)/1320','now-s.start)/820')
a=a.replace("shot={...s,t:now,","shot={...s,t:now,times:schedule(s.tier),")
a=a.replace("本次固定展示红心，不改变保底进度。","本次演示不改变保底进度。")
a=a.replace("演示固定展示最高档，不发奖、不消耗优惠。","演示不发奖、不消耗优惠。").replace('不消耗首购优惠。</p><button','不消耗首购优惠。</p>'+ "'+demoLinks()+'"+'<button')
a=a.replace("$('switch').onclick=()=>roll(true);","""function demoLinks(){return '<p>选择演示终点</p><div class="demos">'+mult.map((n,j)=>'<button onclick="dismiss();roll(true,'+j+')">'+stageNames[j]+'<br>×'+n+'</button>').join('')+'</div>'}
$('switch').onclick=()=>roll(true);
document.addEventListener('keydown',e=>{if(!e.repeat&&/^[1-5]$/.test(e.key)&&!$('pop').open)roll(true,Number(e.key)-1)});""")
a=a.replace('</style>','''#scene.launch .live{display:none}#scene.cine .dock .meter{visibility:hidden}#scene.cine .dock #skin{visibility:hidden}#scene.cine #hit{width:76%;justify-self:end;font-size:4cqw;height:12cqw}#scene.cine .dock{background:none}.demos{display:flex;gap:4px;margin:10px 0}.demos button{flex:1;border-radius:6px;background:#5a331c;color:#ffe3a6;padding:8px 0;font-size:13px}#scene.launch .logo{visibility:hidden}</style>''')
sub('function ascent(', 'const landmarks=', '')
sub('function framing(', 'function sweep(', '')
sub('function smash(', 'park.src=',P('livefilm.js').read_text(encoding='utf-8-sig')+'\n')
sub('function fly(', 'function ball(', '')
sub(' if(shot&&!shot.contact&&t-shot.t>=250)', ' const mob=W<=760',""" const dt=shot?Math.max(0,t-shot.t):0,cam=0;
 if(!shot)for(const [j,x,y,top] of landmarks[0])badge(c,x*W,H*(top-.027),j,j?.67:.78);
 c.save();
 if(shot&&!shot.contact){shot.contact=true;$('scene').classList.add('launch');tone(191,.24)}
 if(shot&&dt<235){let shake=(1-dt/235)*W*.016;c.translate(shake*Math.sin(dt*.135),shake*Math.cos(dt*.16))}
""")
a=a.replace("frame=shot?(u<.078?1:u<(shot.ok?.17:.154)?2:3):(spin?1:0)","frame=shot?(dt<162?2:3):(spin?1:0)").replace("if(shot)sweep(c,dt-250,S);","if(shot||spin)sweep(c,shot?dt:t-spin.start-820,S);")
sub(' if(hold!==null&&mode===1',' requestAnimationFrame(paint)',""" if(spin&&t-spin.start>=300){
  const k=clamp((t-spin.start-300)/520)**2;
  const sx=W*.59,sy=H*.407;
  if(k<.12)burst(c,sx,sy,k/.12,W*.009);
  ball(sx+(X-sx)*k,sy+(Y-sy)*k-H*.034*Math.sin(k*PI),rad*(.24+.76*k*k))
 }
 if(shot){
  if(dt<420){
   const k=clamp(dt/420),path=z=>[X-(X-W*.56)*easeOut(z),Y-(Y+H*.062)*easeOut(z)];
   let [x,y]=path(k);trail(c,path,k,rad,.21);
   c.fillStyle='rgba(255,250,225,'+.52*(1-clamp(dt/185))+')';c.fillRect(0,0,W,H);
   burst(c,X,Y,clamp(dt/410),rad*.91);ball(x,y,rad*(1-.8*easeOut(k)))
  }else liveFilm(c,shot,dt-420)
 }
""")
a=a.replace("if(shot&&shot.at>=0)result();else confirmBuy()","if(shot&&shot.at>=0){if(!shot.skipped){shot.skipped=true;shot.t=performance.now()-420-shot.times[shot.tier].stop-350;$('hit').disabled=true}}else confirmBuy()")
a=a.replace("const leg=1130,places","const places").replace('const propNames=','const propNames=')
p.write_text(a,encoding='utf8')
b=P('paintbuild.py').read_text(encoding='utf-8-sig').replace("[(14,'highArt')","[(17,'afterA'),(18,'afterB'),(19,'afterC'),(20,'afterD'),(14,'highArt')")
P('timebuild.py').write_text(b,encoding='utf8')
q=P('paintqa.py').read_text(encoding='utf8').replace('painted-evidence','timing-evidence').replace('paintedreview','timingreview').replace('11500','20000')
q=q.replace("t.wait_for_function(f'performance.now()-shot.t>250+leg*({j}+.35)');snap(name)","t.wait_for_function(f'shot&&performance.now()-shot.t>420+shot.times[{j}].start+shot.times[{j}].flight*.40');snap(name)")
q=q.replace("c('#hit');snap('演示结束')","t.wait_for_function('shot&&shot.finish');snap('登月定格');t.wait_for_selector('dialog[open]');snap('演示结束')")
q=q.replace("t.evaluate('shot.t-=650')","t.evaluate('shot.t-=650')").replace("t.wait_for_selector('.cine');c('#hit');t.wait_for_selector('.result')","t.wait_for_selector('.cine');c('#hit');t.evaluate('shot.t-=1790');t.wait_for_selector('.result')")
q=q.replace("c('#hit');c('dialog .go');assert","c('#hit');c('dialog .go');assert")
P('timeqa.py').write_text(q,encoding='utf8')
v=P('paintvideo.py').read_text(encoding='utf8').replace('原画全垒打','追球小窗').replace('paintmovie','timeframes').replace('places.every','[...places,...reactions].every').replace("t.wait_for_timeout(1500);","t.wait_for_timeout(650);").replace("t.wait_for_timeout(700);v=",'''t.wait_for_timeout(600);t.click('dialog .go');t.keyboard.press('3');t.wait_for_selector('dialog[open]',timeout=24000);t.wait_for_timeout(450);v=''').replace('fps=3,scale=121:-1,tile=7x6','fps=2,scale=118:-1,tile=7x7')
P('timevideo.py').write_text(v,encoding='utf8')

