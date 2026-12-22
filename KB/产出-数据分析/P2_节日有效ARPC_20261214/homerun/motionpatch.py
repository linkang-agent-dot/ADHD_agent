from pathlib import Path as P
p=P('game.src')
if not P('premotion.src').exists():P('premotion.src').write_bytes(p.read_bytes())
a=P('premotion.src').read_text(encoding='utf-8-sig')
def sub(start,end,repl):
 global a
 l=a.index(start);r=a.index(end,l)
 a=a[:l]+repl+a[r:]
a=a.replace('(s.ok?270:190)','121').replace('dt-300','dt-129').replace('dt/421','dt/250')
a=a.replace('clamp((sec-90)/640)**1.45*.77','clamp((sec-64)/830)**1.18*.77')
a=a.replace('if(cam>0&&buildSky())','if(cam>0&&travel.phase<1.2&&buildSky())')
a=a.replace('let z=','let z=').replace('1.42+.07*Math.sin(v*PI)','1.47-.08*v')
sub('function pathAt(p){','function burst(','''function pathAt(p){
 const k=clamp((p-3.84)/.94),s=shot,side=mode?(s.p-target)*.255:0;
 const lead=1-Math.exp(-4.25*p),ease=1-Math.exp(-8.1*p);
 // One launch impulse. The camera follows late, then lets the ball fall into the crater.
 const x=X/W+(.395+side-X/W)*lead+.21*(1-Math.exp(-.19*p*p));
 const y=Y/H+(.291-Y/H)*ease+.13*(1-Math.exp(-1.18*p))**2-.077*(p/4)**3;
 return [W*(x+(.50-x)*k*k),H*(y+(.653-y)*k*k*k)]
}
function sweep(c,t,S){
 if(t< -108||t>132)return;
 const head=clamp((t+108)/108),tail=clamp((t+7)/139);
 c.save();c.globalCompositeOperation='lighter';
 for(let n=0;n<5;n++){
  c.beginPath();
  for(let j=0;j<=28;j++){
   let f=tail+(head-tail)*j/28,a=f*PI*.5;
   let x=X-S*(.704*Math.cos(a)),y=Y-S*(.337*(1-Math.sin(a))+.085*Math.sin(f*PI))+S*(n-2)*.014*Math.sin(f*PI);
   c.lineTo(x,y)
  }
  c.lineCap='round';c.lineWidth=S*(n===2?.023:.008);c.strokeStyle=n===2?'#ffecca':'#ffac38';c.globalAlpha=(1-tail)*head*(n===2?.92:.5);c.stroke()
 }
 c.restore()
}
''')
a=a.replace('r=rad*(1+.35*Math.sin(v*PI)+.22*clamp(p))','r=rad*(1-.39*(1-Math.exp(-p*12))+.62*(1-Math.exp(-p*1.6))-.22*clamp(p-3.8))')
sub(' let f=clamp(sec/235)',' c.restore()\n }\n if(v<.24)', ''' let f=clamp(sec/100)*(1-done),rise=1-clamp((p-3.68)/.59),length=.24+.09*rise;
 // Project a tapered ribbon from recent positions and camera displacement.
 const points=[];
 for(let j=0;j<=22;j++){
  const k=j/22,back=Math.min(p,.19)*k*f,[a,b]=pathAt(p-back);
  points.push([a,b+H*back*(1.48*rise-.46*(1-rise))*clamp(sec/340)])
 }
 for(let [width,color,opacity] of [[1.38,fire,.28],[.89,fire,.89],[.45,'#fff8cd',1]]){
  c.beginPath();
  for(let side of [1,-1])for(let j=0;j<=22;j++){
   let n=side===1?j:22-j,[ax,ay]=points[n],b=points[Math.max(n-1,0)],d=points[Math.min(n+1,22)],dx=d[0]-b[0],dy=d[1]-b[1],l=Math.hypot(dx,dy)||1;
   let w=side*width*r*(1-n/22)**1.35*f;
   c.lineTo(ax+w*dy/l,ay-w*dx/l)
  }
  c.closePath();c.globalAlpha=opacity*f;c.fillStyle=color;c.fill()
 }
''')
a=a.replace('if(v<.24)burst(c,x,y,v/.24,r);','if(i===0&&sec<220)burst(c,X,Y,sec/220,rad);else if(i>0&&v<.24)burst(c,x,y,v/.24,r);')
a=a.replace('if(i>0&&v<.22)','if(i>0&&v<.13)').replace('.42*(1-v/.22)**2','.19*(1-v/.13)**2')
a=a.replace('shot.ok?.245:.19','shot.ok?.17:.154').replace('Y=top+S*.337','Y=top+S*.349')
a=a.replace('if(!shot||u<.078){let k=shot?Math.min(1,dt/250):0;ball(W*.84+(X-W*.84)*k,H*.47+(Y-H*.47)*k-Math.sin(k*PI)*H*.085,rad*(.46+.54*k))}', '''if(shot)sweep(c,dt-250,S);
 if(!shot||u<.078){
 if(shot){const k=clamp(dt/250),h=k*(.66+.34*k);ball(W*1.03+(X-W*1.03)*h,Y-S*(.22*(1-h)+.045*Math.sin(k*PI)),rad*(.52+.48*k))}
 }''')
a=a.replace('if(u<.23){','if(u<.157){').replace('(u-.078)/.152','(u-.078)/.079')
a=a.replace('if(img.complete&&img.naturalWidth){','if(cam<.73&&img.complete&&img.naturalWidth){')
a=a.replace('let f=clamp(sec/100)*(1-done),rise=1-clamp((p-3.68)/.59),length=.24+.09*rise','let f=clamp(sec/100)*(1-done),rise=1-clamp((p-3.68)/.59)')
a=a.replace('if(hold!==null)meter(t)','if(hold!==null)meter(t)').replace('const leg=970','const leg=925')
a=a.replace('for(let c of [ctx,g]){c.canvas.width=W*2;c.canvas.height=H*2;c.setTransform(2,0,0,2,0,0)}','const ratio=Math.min(devicePixelRatio,1.6);for(let c of [ctx,g]){c.canvas.width=Math.round(W*ratio);c.canvas.height=Math.round(H*ratio);c.setTransform(c.canvas.width/W,0,0,c.canvas.height/H,0,0)}')
p.write_text(a,encoding='utf8')
q=P('flightqa.py').read_text(encoding='utf8').replace('hit-evidence','motion-evidence').replace('timeout(442)','timeout(271)').replace('timeout(770)','timeout(480)').replace('timeout(1380)','timeout(1140)')
P('motionqa.py').write_text(q,encoding='utf8')
v=P('double.py').read_text(encoding='utf8').replace('飞行加强版','击球优化').replace('flightcheck','motioncheck')
P('motionvideo.py').write_text(v,encoding='utf8')
