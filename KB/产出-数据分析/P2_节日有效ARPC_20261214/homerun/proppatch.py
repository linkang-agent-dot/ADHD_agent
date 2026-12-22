from pathlib import Path as P
p=P('game.src')
if not P('beforeprop.src').exists():P('beforeprop.src').write_bytes(p.read_bytes())
a=P('beforeprop.src').read_text(encoding='utf8')
i=a.index('// A winged medal')
j=a.index('  if(s.smashed',i)
a=a[:i]+r"""
const propSheet=new Image();propSheet.src='@airProps';
const propNames=['彩球','热气球','特技飞机','飞船','月球'];
function badge(c,x,y,j,scale=1){
 c.save();c.translate(x,y);c.scale(W*scale/390,W*scale/390);
 const w=j===4?110:88;
 const f=c.createLinearGradient(0,-19,0,19);
 f.addColorStop(0,j===4?'#ff622a':'#663574');f.addColorStop(1,j===4?'#a20b2d':'#1e123e');
 c.fillStyle=f;c.strokeStyle='#ffe194';c.lineWidth=2.5;c.shadowColor='#39132a';c.shadowBlur=7;
 c.beginPath();c.roundRect(-w/2,-19,w,38,15);c.fill();c.stroke();c.shadowBlur=0;
 c.beginPath();c.moveTo(-7,18);c.lineTo(0,25);c.lineTo(7,18);c.fillStyle='#ffe194';c.fill();
 c.fillStyle='#fff3ad';c.font='italic 1000 31px system-ui';c.textAlign='center';c.textBaseline='middle';c.fillText('×'+mult[j],-1,-1);c.restore()
}
function prop(c,j,x,y,w,angle){
 if(!propSheet.naturalWidth)return;
 c.save();c.translate(x,y);c.rotate(angle);
 const n=propSheet.naturalWidth/2;
 c.drawImage(propSheet,(j%2)*n,Math.floor(j/2)*n,n,n,-w/2,-w/2,w,w);c.restore()
}
function smash(c,s,j,v){
 if(j>3||v<.015)return;
 const d=v-.66,[x,y]=pathAt(j+.66),side=j===2?1:-1;
 const colors=['#47c5ff','#ff6931','#ffbe31','#9a83ff'],color=colors[j];
 const w=W*[.31,.35,.43,.43][j];
 if(d<0){
  const q=clamp((v-.015)/.645),left=1-q;
  const xx=x+W*(j<2?(j?1:-1)*(.22*left+.045*Math.sin(q*PI)):side*.38*left);
  const yy=y-H*(j===0?.093:j===3?.088:.115)*left-W*.021*Math.sin(q*PI);
  c.save();c.globalAlpha=clamp(q*5);
  prop(c,j,xx,yy,w,(j===2?-.25:j===3?.28:.12)*Math.sin(q*PI));
  badge(c,xx,Math.max(H*.205,yy-w*[.55,.54,.415,.355][j]-W*.057),j);
  c.restore()
 }else{
  let u=clamp(d/.41);
  if(j>0&&u<1){
    c.save();c.globalAlpha=1-u*u;
    if(j===1)prop(c,j,x+W*.36*u,y+H*.24*u*u,w,-.92*u);
    if(j===2)prop(c,j,x-W*.76*u,y-H*.19*Math.sin(u*PI),w,-u*PI*1.45);
    if(j===3){
     c.strokeStyle='#83efff';c.lineWidth=3;c.beginPath();c.ellipse(x,y,W*.45*u,H*.09*u,-.24,0,PI*2);c.stroke();
     prop(c,j,x+W*.66*u*u,y-H*.34*u,w,.85*u)
    }
    c.restore()
  }
"""+a[j:]
a=a.replace('const leg=1060','const leg=1240').replace("levels[i]+'　飞行中'","propNames[i]+'　飞行中'").replace("levels[i]+'　命中 ×'","propNames[i]+'　命中 ×'").replace("let title=(final?'本棒奖励':'击穿')","let title=(final?'本棒奖励':'命中')")
i=a.index(' if(moon&&v<.6){');j=a.index('park.src=',i)
a=a[:i]+""" if(moon){
  if(v<.78)badge(c,W*.5,H*.49,4);
  else badge(c,W*.5,H*.48,4,1+.23*Math.sin(clamp((v-.78)/.22)*PI))
 }
}
"""+a[j:]
a=a.replace("if(moon){\n  if(v<.78)badge(c,W*.5,H*.49,4);","if(moon){\n  if(v<.78)badge(c,W*.5,H*(.49-.32*clamp((v-.38)/.22)),4);")
p.write_text(a,encoding='utf8')
b=P('flightbuild.py').read_text(encoding='utf-8-sig').replace("'moonArt']","'moonArt','airProps']")
P('propbuild.py').write_text(b,encoding='utf8')
q=P('pityqa.py').read_text(encoding='utf8').replace('pity-evidence','prop-evidence').replace('pityreview','propreview').replace("t.wait_for_selector('.cine');snap('演示飞行');","""t.wait_for_selector('.cine');assert t.evaluate('propSheet.naturalWidth===2048')
 for j,name in enumerate(['彩球','热气球','飞机','飞船','月面']):
  t.wait_for_function(f'performance.now()-shot.t>250+leg*({j}+.35)');snap(name)
 """)
P('propqa.py').write_text(q,encoding='utf8')
v=P('pityvideo.py').read_text(encoding='utf8').replace('空中击穿','空中目标').replace('air.jpg','propcheck.jpg').replace('fps=4,scale=112:-1,tile=8x6','fps=3,scale=121:-1,tile=7x6').replace('places.every','propSheet.naturalWidth>0&&places.every')
P('propvideo.py').write_text(v,encoding='utf8')
