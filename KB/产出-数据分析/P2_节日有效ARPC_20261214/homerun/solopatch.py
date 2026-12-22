from pathlib import Path as P
import re
p=P('game.src')
a=p.read_text(encoding='utf-8-sig')
if 'function board(' in a:P('presolo.src').write_text(a,encoding='utf8')
a=P('presolo.src').read_text(encoding='utf8')
a=re.sub(r'<button id=rank>.*?</button>','',a).replace('<div><span>幸运距离</span><strong>1314 <em>m</em></strong></div>','')
a=a.replace("$('rank'),","").replace("$('rank').onclick=()=>board(0);","")
a=a[:a.index('function board(')]+a[a.index("$('help').onclick"):]
a=a.replace(' let gap=Math.abs(1314-m);','').replace("gap===0?'正中幸运数字！':'距幸运数字差 '+fmt(gap)+' 米'","'个人最远 '+fmt(Math.max(old,m))+' 米'").replace('<button class=chip onclick="board(0)">查看双榜</button>','')
a=re.sub(r'#rank(?: img| span)?\{[^}]*\}','',a).replace(',#rank','')
a=a.replace('</style>','''#scene .score{width:fit-content;max-width:93%;left:4%;top:19.5%}#scene .score div{gap:2.4cqw;padding:1.3cqw 3cqw;border-left:2px solid #ffd67f;white-space:nowrap}#scene .score strong,#scene .score span{font-size:3.5cqw}#scene #prizes{padding:1.8cqw 2.3cqw;font-size:3.45cqw}#prizes .mini img{width:8cqw;height:8cqw}#prizes .mini span{font-size:3.25cqw}#scene #power{color:#ffe292;font-size:3.15cqw}#inside .result .go{width:94%;margin-top:12px}</style>''')
for l in a.splitlines():
 if re.search('rank|board\(|1314|幸运|榜',l):print(l[:190])
assert not re.search('board\(|1314|幸运|榜',a)
p.write_text(a,encoding='utf8')
q=P('buyqa.py').read_text(encoding='utf-8-sig').replace('buy-evidence','solo-evidence').replace("c('#rank');snap('模拟排行');c('#close');","").replace("snap('购买结算');","snap('购买结算');assert '个人最远' in t.inner_text('.result');").replace(" check();snap('首购半价')"," check();assert not t.locator('#rank').count();snap('首购半价')").replace("snap('小屏首购')","snap('小屏首购');assert not t.locator('#rank').count()").replace('review.png','soloreview.png')
P('soloqa.py').write_text(q,encoding='utf8')
