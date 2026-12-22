from pathlib import Path as P
p=P('game.src')
if not P('preworld.src').exists():P('preworld.src').write_bytes(p.read_bytes())
a=P('preworld.src').read_text(encoding='utf8')
def sub(start,end,repl):
 global a
 i=a.index(start);j=a.index(end,i)
 a=a[:i]+repl+a[j:]
a=a.replace("['球场','城市','高空','太空','月球']","['球场','海湾','高空','太空','月球']")
a=a.replace("places=[park,...['@cityArt','@cloudArt','@orbitArt','@moonArt']","places=[park,sky,...['@orbitArt','@moonArt']")
a=a.replace('const w=pan.width=864,h=1536;pan.height=h*2;','const w=pan.width=864,h=1536;pan.height=h*2;').replace('0,0,w,h*1.11','0,-h*.16,w,h*1.35').replace('h*.106','h*.185')
sub(' return {sec,phase,cam:', 'function pathAt(',''' return {sec,phase,cam:Math.min(1,Math.max(0,phase-.065)**1.35*.30)}
}
function backdrop(c,t,s){
 const p=t.phase;
 for(let i=2;i<4;i++){
  const im=places[i],v=clamp((p-(i===2?2.56:3.83))/(i===2?.79:.64));
  if(!v||!im.naturalWidth)continue;
  const a=v*v*(3-2*v),q=clamp((p-(i===2?2.56:3.83))/(i===2?1.6:.96)),z=i===2?1.36:1+.24*(1-q);
  c.save();c.globalAlpha=a;
  c.drawImage(im,W*(1-z)*.5,H*(1-z)*(i===2?1-q:.65),W*z,H*z);c.restore()
 }
}
''')
sub(' const w=j===4?110:88;', 'const propCache=',""" c.font='900 31px Georgia,serif';c.textAlign='center';c.textBaseline='middle';c.lineJoin='round';
 const label='×'+mult[j],f=c.createLinearGradient(0,-14,0,13);
 f.addColorStop(0,'#fffce5');f.addColorStop(.48,'#ffebad');f.addColorStop(1,j===4?'#ff872c':'#e8ad58');
 c.shadowColor='#150d09';c.shadowBlur=5;c.shadowOffsetY=2;c.strokeStyle='#331e11';c.lineWidth=4;c.strokeText(label,0,0);c.shadowBlur=0;c.shadowOffsetY=0;c.fillStyle=f;c.fillText(label,0,0);
 c.restore()
}
""")
sub('function smash(c,s,j,v){','  if(s.smashed',"""// Targets share the same camera timeline. Project from far to near even before the pitch.
const objects=[
 {x:.473,y:.321,near:.268,far:.177},
 {x:.767,y:.258,near:.313,far:.139},
 {x:.198,y:.251,near:.404,far:.154},
 {x:.898,y:.128,near:.416,far:.125}
];
function scenery(c,p,time){
 if(!propSheet.naturalWidth)return;
 for(let j=3;j>=0;j--){
  const obj=objects[j],contact=j+.66;
  if(p>=contact)continue;
  const [tx,ty]=pathAt(contact),v=clamp(p/contact),drift=time*.0012+j*1.74;
  const depth=(Math.exp(v*(1.6+j*.44))-1)/(Math.exp(1.6+j*.44)-1);
  const reach=j===0?v*v*(3-2*v):depth;
  let x=obj.x*W+(tx-obj.x*W)*reach,y=obj.y*H+(ty-obj.y*H)*reach;
  const far=1-reach;
  x+=W*far*((j<2?.013:.036)*Math.sin(drift*.83)+(j===2?-.04:j===3?-.05:.012)*Math.sin(v*PI));
  y+=H*far*.006*Math.cos(drift);
  const w=W*(obj.far+(obj.near-obj.far)*reach);
  c.save();c.globalAlpha=1-far*[.04,.13,.18,.22][j];
  if(j===0&&p<.66){
    c.strokeStyle='rgba(230,201,148,'+(.62*far)+')';c.lineWidth=.9;c.beginPath();c.moveTo(x,y+w*.33);c.quadraticCurveTo(x+W*.009,y+w*.48,x-W*.017,H*(.41+Math.pow(Math.max(0,p-.065),1.35)*.30));c.stroke()
  }
  prop(c,j,x,y,w,Math.sin(drift)*.04+(j===2?-.10:j===3?.03:0));
  c.restore();
  const labelY=y-w*[.435,.47,.32,.26][j]-W*(.036+.008*reach);
  badge(c,x,Math.max(H*.094,labelY),j,.64+.35*reach)
 }
}
function smash(c,s,j,v){
 if(j>3||v<.66)return;
 const d=v-.66,[x,y]=pathAt(j+.66);
 const color=['#cf7942','#d58948','#f6c581','#98c4dd'][j],w=W*objects[j].near;
 {
  let u=clamp(d/.41);
""")
a=a.replace(' backdrop(c,t,s);','').replace('if(cam>0&&travel.phase<1.2&&buildSky())','if(cam>0&&buildSky())').replace(' c.save();c.translate(0,cam*H);',""" if(travel)backdrop(c,travel,shot);
 scenery(c,travel?travel.phase:0,t);
 c.save();c.translate(0,cam*H);""")
a=a.replace('if(i>0&&v<.13)','if(i===4&&v<.08)').replace('for(let j=0;j<56;j++)','for(let j=0;j<26;j++)').replace('(.12+.35*(j%4)/4)','(.08+.22*(j%4)/4)').replace("c.strokeStyle='#481735'","c.strokeStyle='#381c0d'").replace('W*.5,H*.595','W*.5,H*.586')
a=a.replace("const leg=1240","const leg=1130").replace("if(cam<.73&&img.complete","if(cam<.79&&img.complete")
a=a.replace('</style>','''#scene:not(.launch) .live{display:none}#scene .score{top:9.7%;left:2.7%}#scene .score div{display:grid;gap:.3cqw;border:0;background:none;padding:0;text-align:left}#scene .score strong{font-size:3.1cqw}#scene .score span{font-size:2.9cqw;color:#f4dcaf}#scene .logo{left:24%;width:52%;top:8.9%;font-size:7.6cqw;letter-spacing:0;transform:none;font-family:"Microsoft Yahei",serif;color:#ffebbd;filter:drop-shadow(0 2px 0 #442313);-webkit-text-stroke:.12cqw #ffe6ab;text-shadow:0 2px 6px #100b05}#scene .logo span{color:#ffcf7e;-webkit-text-stroke:.12cqw #ffd999}#scene .logo small{display:block;color:#d5b27e;font:700 2cqw Georgia;letter-spacing:.35cqw;margin-top:.6cqw;background:none;transform:none;padding:0;text-shadow:0 1px 3px #120c0a}#scene .track{background:linear-gradient(#0b1c29,#426485 52%,#1a364e)}#scene #prizes{background:linear-gradient(#382417e8,#22150beb);border-color:#c49a5d}#scene .score strong{white-space:nowrap}#scene.cine .live b{color:#ffecb4}#scene .logo small:before,#scene .logo small:after{display:none}</style>''')
a=a.replace('if(!propSheet.naturalWidth)return;','if(!propSheet.naturalWidth||!propSheet.complete)return;')
p.write_text(a,encoding='utf8')
b=P('propbuild.py').read_text(encoding='utf-8-sig').replace("gr0.path","gr7.path").replace("gr1.path","gr8.path").replace("['cityArt','cloudArt','orbitArt','moonArt','airProps'],2","['orbitArt','moonArt','airProps'],9")
P('worldbuild.py').write_text(b,encoding='utf8')
q=P('propqa.py').read_text(encoding='utf8').replace('prop-evidence','world-evidence').replace('propreview','worldreview').replace("check();assert not t.locator('#rank')","t.wait_for_function('propSheet.complete&&propSheet.naturalWidth>0&&places.every(i=>i.complete)');check();assert not t.locator('#rank')")
P('worldqa.py').write_text(q,encoding='utf8')
v=P('propvideo.py').read_text(encoding='utf8').replace('空中目标','海港全垒打').replace('propcheck','worldcheck').replace(" t.click('#switch');"," t.wait_for_timeout(1500);t.click('#switch');")
P('worldvideo.py').write_text(v,encoding='utf8')
