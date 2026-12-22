from pathlib import Path as P
p=P('game.src');a=p.read_text(encoding='utf-8-sig')
if 'function backdrop(' not in a:P('preflight.src').write_text(a,encoding='utf8')
a=P('preflight.src').read_text(encoding='utf8')
a=a[:a.index('function ascent')]+r"""const leg=970,places=[park,...['@cityArt','@cloudArt','@orbitArt','@moonArt'].map(src=>{let im=new Image();im.src=src;return im})];
function ascent(ms,s){
 const sec=Math.max(0,ms-(s.ok?270:190)),phase=Math.min(s.tier+1,sec/leg);
 return {sec,phase,cam:clamp((sec-90)/640)**1.45*.77}
}
function backdrop(c,t,s){
 let p=t.phase,i=Math.min(s.tier,Math.floor(p)),v=p-i;
 if(i===0)return;
 const im=places[i];if(!im.naturalWidth)return;
 let fade=clamp(v*5),z=i===4?1.35-.35*Math.sin(clamp(v/.79)*PI/2):1.42+.07*Math.sin(v*PI);
 let y=i===4?(1-z)*.62:(1-z)*(1-v),x=(1-z)*(i%2?.30+.4*v:.70-.4*v);
 c.save();c.globalAlpha=fade;c.drawImage(im,x*W,y*H,W*z,H*z);c.restore()
}
function pathAt(p){
 let a=clamp(p/.82),b=1-(1-a)**2;
 if(p<1)return [X+(.38*W-X)*b+W*.082*Math.sin(a*PI),Y+(.353*H-Y)*b-H*.062*Math.sin(a*PI)];
 if(p<4){let d=p-1;return [W*(.50-.12*Math.cos(PI*d)),H*(.353+.127*Math.sin(PI*d)**2-.025*Math.sin(2*PI*d))]}
 let k=clamp((p-4)/.78);return [W*(.62-.12*k),H*(.353-.13*Math.sin(k*PI)+.30*k*k)]
}
function burst(c,x,y,k,r,impact=false){
 c.save();c.translate(x,y);c.globalCompositeOperation='lighter';
 c.globalAlpha=(1-k)**2;c.strokeStyle='#fff3ae';c.lineWidth=2+9*(1-k);
 c.beginPath();c.ellipse(0,0,r*(.8+9*k),r*(.8+9*k)*(impact?.32:.67),0,0,2*PI);c.stroke();
 for(let j=0;j<44;j++){let a=j*2.4,d=r*(1+k*(3+((j*37)%19))),u=Math.cos(a),v=impact?-Math.abs(Math.sin(a))*.67+k*.48:Math.sin(a);
 c.lineWidth=j%3+1;c.strokeStyle=j%3?'#ffa01b':'#fffcec';c.beginPath();c.moveTo(u*d,v*d);c.lineTo(u*d*1.23,v*d*1.23);c.stroke()}
 c.restore()
}
function rising(c,ms,s,rad,t){
 const {sec,phase:p}=t,i=Math.min(s.tier,Math.floor(p)),v=p-i,moon=i===4,end=moon?4.78:s.tier+1;
 backdrop(c,t,s);
 let [x,y]=pathAt(p),r=rad*(1+.35*Math.sin(v*PI)+.22*clamp(p)),done=clamp((sec/leg-end)*2.1);
 const hot=s.tier>=3,fire=hot?'#ff4414':'#ffb208';
 if(sec>0){
 c.save();c.globalCompositeOperation='lighter';
 for(let j=0;j<56;j++){
 let side=j%2?1:-1,dist=.24+.33*((j*47%59)/59),h=(j*.618+sec*(.0011+.00027*(j%5)))%1;
 c.globalAlpha=(1-done)*clamp(sec/240)*(.12+.35*(j%4)/4)*Math.sin(h*PI);
 c.strokeStyle=j%4?'#e1f9ff':'#ffcf60';c.lineWidth=W*(.001+j%4*.0012);
 c.beginPath();c.moveTo(W*(.5+side*dist*(.55+h)),H*h);c.lineTo(W*(.5+side*dist*(.68+h)),H*(h+.14));c.stroke()}
 let f=clamp(sec/235)*(1-done),sign=moon?-1:1;
 for(let j=36;j>0;j--){
 let k=j/36,[a,b]=pathAt(Math.max(0,p-k*.31*f)),[d,e]=pathAt(Math.max(0,p-(k-1/36)*.31*f));
 c.beginPath();c.moveTo(a,b+sign*k*.31*H*f);c.lineTo(d,e+sign*(k-1/36)*.31*H*f);c.lineCap='round';
 for(let [w,color,opacity] of [[3.3,fire,.23],[1.85,fire,.86],[.84,'#fff9cb',1]]){
 c.strokeStyle=color;c.lineWidth=Math.max(.2,w*r*(1-k**.87));c.globalAlpha=opacity*(1-k)*f;c.stroke()}
 }
 c.restore()
 }
 if(v<.24)burst(c,x,y,v/.24,r);
 if(i>0&&v<.22){c.save();c.globalAlpha=.42*(1-v/.22)**2;c.fillStyle='#fff9db';c.fillRect(0,0,W,H);c.restore()}
 if(moon&&p>=4.78){let k=clamp((sec/leg-4.78)/.66);burst(c,x,y,k,r,true);
 c.save();c.fillStyle='#281e3d99';c.beginPath();c.ellipse(x,y+r*.4,r*1.8,r*.48,0,0,2*PI);c.fill();c.restore();y-=Math.abs(Math.sin(k*PI*2))*(1-k)*H*.102;r*=.72}
 else if(done>0)burst(c,x,y,done,r);
 c.save();c.translate(x,y);c.rotate(sec*.019*(1-done));c.shadowBlur=28;c.shadowColor=fire;c.fillStyle=fire;c.beginPath();c.arc(0,0,r+3,0,PI*2);c.fill();ball(0,0,r);c.restore();
 if(i>0&&v<.78){
 c.save();c.translate(W*.5,H*.207);c.scale(1,1);c.globalAlpha=clamp((.78-v)*6)*clamp(v*12);c.textAlign='center';c.font='italic 1000 '+W*(.083+.018*Math.sin(clamp(v*5)*PI))+'px system-ui';c.strokeStyle='#52233f';c.lineWidth=W*.017;c.lineJoin='round';c.fillStyle='#ffdf65';let label=['','飞越楼顶','冲破云海','进入太空','直冲月球'][i]+' ×'+mult[i];c.strokeText(label,0,0);c.fillText(label,0,0);c.restore()
 }
}
"""+a[a.index('park.src='):]
a=a.replace("sign=moon?-1:1","sign=moon?1-2*clamp(v*4):1").replace("sec*.019*(1-done)","(sec-230*done*done)*.019")
a=a.replace("['球场','云层'","['球场','城市'").replace('))/610),i=', '))/leg),i=').replace("if(travel.sec>320)","if(travel.sec>150)").replace("if(mode===2){let x=W","if(mode===2&&cam===0){let x=W")
a=a.replace("$('hit').textContent='飞行中';","$('hit').textContent='跳过演出 ›';$('hit').disabled=false;").replace("btn.onclick=()=>{if(!mode)fire()}","btn.onclick=()=>{if(shot&&shot.at>=0){result();return}if(!mode)fire()}")
a=a[:a.index(' if(ms>1920')]+""" if(ms>(s.ok?270:190)+(s.tier+1)*leg+470)result()
}
"""+a[a.index('function ball('):]
a=a.replace("if(v>.99&&i===s.tier)","if((v>.99||i===4&&v>.78)&&i===s.tier)").replace("let a=steps[i],b=","if(i===4&&v>.78&&!s.landed){s.landed=true;tone(106,.38);tone(920,.32)} let a=steps[i],b=")
a=a.replace("</style>","""#scene.cine .live{left:4%;top:8.8%}#scene.cine .live small{font-size:3.3cqw}#scene.cine .live b{font-size:6.3cqw}#scene.cine #hit{font-size:4.3cqw}#ladder span.earned{background:linear-gradient(#fff5b8,#ffb32b);box-shadow:0 0 8px #ffa03e88}
</style>""")
p.write_text(a,encoding='utf8')
b=P('build.py').read_text(encoding='utf-8-sig').replace("P('全垒打.html').write", """for i,key in enumerate(['cityArt','cloudArt','orbitArt','moonArt'],2):
 raw=P(P(f'gr{i}.path').read_text(encoding='utf8')).read_bytes()
 data=data.replace('@'+key,'data:image/png;base64,'+base64.b64encode(raw).decode())
P('全垒打.html').write""")
P('flightbuild.py').write_text(b,encoding='utf8')
q=P('artqa.py').read_text(encoding='utf8').replace('art-evidence','hit-evidence').replace('timeout(7000)','timeout(11500)').replace("timeout(950);snap('月球')","timeout(1350);snap('轨道');t.wait_for_timeout(1380);snap('月球')").replace("snap('原版');c('#hit');c('.result .go')","snap('原版');c('#hit');t.wait_for_selector('.cine');c('#hit');assert t.evaluate('total()===3');c('.result .go')")
P('flightqa.py').write_text(q,encoding='utf8')
v=P('skyvideo.py').read_text(encoding='utf-8-sig').replace('升空试玩','飞行加强版').replace('moviecheck','flightcheck').replace('fps=1,scale=145:-1,tile=5x2','fps=2,scale=145:-1,tile=6x5')
P('flightvideo.py').write_text(v,encoding='utf8')
