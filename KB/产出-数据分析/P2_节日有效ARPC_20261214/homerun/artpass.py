from pathlib import Path as P
p=P('game.src')
a=p.read_text(encoding='utf-8-sig')
for old,new in [('const u=shot?Math.max(0,(t-shot.t)/1550):0','const dt=shot?Math.max(0,t-shot.t):0,u=Math.max(0,dt-300)/1550'),('let k=shot?u/.078:0;ball(X+(1-k)*S*.07,Y+(1-k)*S*.045,rad)','let k=shot?Math.min(1,dt/421):0;ball(W*.84+(X-W*.84)*k,H*.47+(Y-H*.47)*k-Math.sin(k*PI)*H*.085,rad*(.46+.54*k))'),("textContent='看球！'","textContent=mode?shot.grade:'看球！'"),('if(u<.23){c.save();','if(u<.23){c.save();c.fillStyle="rgba(255,241,197,"+Math.max(0,(.133-u)*4)+")";c.fillRect(0,0,W,H);')]:
 assert old in a,old
 a=a.replace(old,new)
p.write_text(a,encoding='utf8')
P('artqa.py').write_text(P('skyqa.py').read_text(encoding='utf-8-sig').replace('sky-evidence','art-evidence').replace('timeout(142)','timeout(442)').replace('timeout(470)','timeout(770)'),encoding='utf8')
from PIL import Image
im=Image.open('p2check.png');im.thumbnail((880,640));im.save('p2small.png')
