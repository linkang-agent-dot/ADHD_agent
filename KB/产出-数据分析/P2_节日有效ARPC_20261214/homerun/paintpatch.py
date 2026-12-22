from pathlib import Path as P
p=P('game.src')
if not P('originalworld.src').exists():P('originalworld.src').write_bytes(p.read_bytes())
a=P('originalworld.src').read_text(encoding='utf8')
def sub(start,end,repl):
 global a
 i=a.index(start);j=a.index(end,i)
 a=a[:i]+repl+a[j:]
sub("const sky=$('skyArt')","const clamp=","""const sky=$('skyArt'),park=$('parkArt');
function buildSky(){return places.every(im=>im.complete&&im.naturalWidth>0)}
""")
a=a.replace("['@orbitArt','@moonArt']","['@highArt','@orbitArt','@moonArt']")
sub(' return {sec,phase,cam:', 'function sweep(',''' return {sec,phase,cam:phase}
}
// Coordinates are normalized landmarks of the five full-frame illustrations.
// Entries are [target index, center x, center y, top of object].
const landmarks=[
 [[0,.50,.292,.256],[1,.747,.282,.244],[2,.235,.26,.235],[3,.855,.204,.189]],
 [[1,.50,.355,.210],[2,.191,.134,.116],[3,.836,.13,.113]],
 [[2,.525,.45,.355],[3,.80,.196,.17]],
 [[3,.562,.395,.278]],[]
];
function framing(j,v){
 const z=1+(j===0?.54:j===4?.13:.2)*clamp(v)**1.35;
 return {z,x:(1-z)*.5,y:(1-z)*(j===0?.03:j===4?.65:.15)}
}
function plate(c,p){
 let j=Math.min(shot?shot.tier:0,Math.floor(p)),v=p-j;
 let cam=framing(j,v),{z,x,y}=cam;
 if(p>0&&places[j].naturalWidth)c.drawImage(places[j],x*W,y*H,z*W,z*H);
 for(const [target,px,py,top] of landmarks[j]){
  if(target===j&&v>=.66)continue;
  let ax=x+px*z,ay=y+top*z-.027;
  if(ax<.045||ax>.955||ay<.089)continue;
  if(j===1&&target===2&&ay<.16)continue;
  badge(c,ax*W,ay*H,(target),target===j?(.78+.25*clamp(v*2)):.66)
 }
 if(j>0&&v<.17){c.save();c.fillStyle='rgba(255,236,191,'+(.64*(1-v/.17)**2)+')';c.fillRect(0,0,W,H);c.restore()}
 return cam
}
function impact(j){
 if(j===4)return [.50,.653];
 const [,x,y]=landmarks[j][0],fr=framing(j,.66);
 return [fr.x+x*fr.z,fr.y+y*fr.z]
}
function pathAt(p){
 if(p<=.66){
  let [x,y]=impact(0),v=clamp(p/.66),r=(1-Math.exp(-5*v))/(1-Math.exp(-5));
  return [X+(x*W-X)*r,Y+(y*H-Y)*r-H*.032*Math.sin(PI*v)]
 }
 let j=Math.min(3,Math.floor(p-.66)),v=clamp((p-.66-j)/(j===3?1.12:1));
 const [x0,y0]=impact(j),[x1,y1]=impact(j+1);
 if(shot&&j>=shot.tier)return [W*x0,H*(y0-.045*Math.sin(PI*clamp(v*2.94)))];
 const rise=j===3?.124:.07;
 return [W*(x0+(x1-x0)*v+.051*(j%2?1:-1)*Math.sin(PI*v)),H*(y0+(y1-y0)*v*v-rise*Math.sin(PI*v))]
}
''')
sub('const propSheet=', 'const propNames=', '')
sub('const propCache=', '  if(s.smashed',"""function smash(c,s,j,v){
 if(j>3||v<.66)return;
 const [x,y]=impact(j),color=['#cf7942','#d58948','#f6c581','#98c4dd'][j];
 c.save();c.translate(x*(W-1),y*(H-1));
 {
  let u=clamp((v-.66)/.41);
""")
a=a.replace("   }c.restore()\n  }\n }\n function rising", "   }c.restore()\n  }\n }\n function rising")
a=a.replace("const [x,y]=impact(j),color=","const [ix,iy]=impact(j),x=ix*W,y=iy*H,color=").replace(" c.save();c.translate(x*(W-1),y*(H-1));","")
sub(' if(cam>0&&buildSky())',' if(shot&&u>=.078',""" const camera=plate(c,cam);
 c.save();
 if(cam>=1)c.globalAlpha=0;
 else{c.translate(camera.x*W,camera.y*H);c.scale(camera.z,camera.z);c.globalAlpha=1-clamp((cam-.32)/.46)}
""")
a=a.replace("sky.onload=park.onload=buildSky;buildSky();","")
a=a.replace("if(i===4&&v<.08){c.save();c.globalAlpha=.19*(1-v/.13)**2;c.fillStyle='#fff9db';c.fillRect(0,0,W,H);c.restore()}","")
a=a.replace("const hot=s.tier>=3","const hot=s.tier>=3")
a=a.replace("W*.5,H*.586","W*.5,H*.62")
a=a.replace("if(j===1&&target===2&&ay<.16)continue;","if(j===1&&target===2&&ay<.16)continue;")
a=a.replace('if(j>3||v<.66)return;', 'if(j>3||v<.66)return;')
p.write_text(a,encoding='utf8')
b=P('worldbuild.py').read_text(encoding='utf-8-sig').replace("gr7.path","gr16.path").replace("gr8.path","gr13.path").replace("enumerate(['orbitArt','moonArt','airProps'],9)","[(14,'highArt'),(15,'orbitArt'),(10,'moonArt')]")
P('paintbuild.py').write_text(b,encoding='utf8')
q=P('worldqa.py').read_text(encoding='utf8').replace('world-evidence','painted-evidence').replace('worldreview','paintedreview').replace('propSheet.complete&&propSheet.naturalWidth>0&&','').replace('propSheet.naturalWidth===2048','buildSky()&&places.length===5')
P('paintqa.py').write_text(q,encoding='utf8')
v=P('worldvideo.py').read_text(encoding='utf8').replace('海港全垒打','原画全垒打').replace('worldcheck','paintmovie').replace('propSheet.naturalWidth>0&&','')
P('paintvideo.py').write_text(v,encoding='utf8')
