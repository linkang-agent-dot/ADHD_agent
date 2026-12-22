const reactions=['@afterA','@afterB','@afterC','@afterD'].map(url=>{let im=new Image();im.src=url;return im});
const easeOut=v=>v*(2-v);
const stageNames=['彩球','热气球','特技飞机','飞艇','月球'];
function schedule(tier){
 let at=320;
 return Array.from({length:tier+1},(_,j)=>{
  const start=at+270,flight=j===4?1300:j===0?900:j===tier?800:620;
  const stop=start+flight;at=stop;return {start,stop,flight}
 })
}
function trail(c,loc,k,r,tail){
 c.save();c.lineCap='round';c.globalCompositeOperation='lighter';
 for(let i=12;i>0;i--){
  let a=loc(Math.max(0,k-tail*i/12)),b=loc(Math.max(0,k-tail*(i-1)/12));
  c.beginPath();c.moveTo(...a);c.lineTo(...b);
  c.lineWidth=r*(1.6-i*.102);c.globalAlpha=.87*(1-i/13);c.strokeStyle='#ffb13e';c.stroke();
  c.lineWidth*=.45;c.strokeStyle='#fff7be';c.stroke()
 }c.restore()
}
function liveFilm(c,s,ms){
 const times=s.times,final=times[s.tier],end=ms-final.stop;
 if(end>=2300){result();return}
 if(s.at<0){
  $('scene').classList.add('cine');$('track').hidden=true;$('hit').disabled=false;$('hit').textContent='跳过演出 ›';
  $('tip').textContent=s.demo?'演示 · 不计入进度':'飞行距离决定最终倍率'
 }
 const index=times.findIndex(step=>ms<step.stop+110),j=index<0?s.tier:index;
 s.at=j;
 let {start,stop,flight}=times[j],v=clamp((ms-start)/flight),last=j===s.tier,moon=j===4;
 const enter=easeOut(clamp(ms/320)),exit=clamp((end-2050)/250),scale=.78+.22*enter-.18*exit;
 const w=Math.min(W*.69,H*.345),h=w*.93,foot=w*.154;
 const top=H*.092,right=W*.965;
 c.save();c.translate(right,top);c.scale(scale,scale);c.translate(-w,0);
 c.globalAlpha=enter*(1-exit);
 const opacity=c.globalAlpha;
 const offset=end>0?Math.sin(end*.098)*w*.023*(1-clamp(end/330)):0;
 c.translate(offset,-offset*.5);
 c.shadowBlur=18;c.shadowColor='#140804c0';c.fillStyle='#ffe3aa';c.fillRect(-2,-2,w+4,h+foot+4);c.shadowBlur=0;
 c.save();c.beginPath();c.rect(0,0,w,h);c.clip();
 const [idx,px,py]=moon?[4,.5,.653]:landmarks[j][0];
 const art=end>85&&!moon&&reactions[j].naturalWidth?reactions[j]:places[j];
 const z=moon?1.3-.2*v:(j===0?1.62:1.27)-.09*v;
 const aw=w*z,ah=aw*16/9;
 const tx=w*(last?(moon?.5:j===0?.61:.54):.73);
 const ty=h*(moon?.69:last?.30+.16*v:.28+.37*v);
 const ax=Math.max(w-aw,Math.min(0,tx-px*aw)),ay=Math.max(h-ah,Math.min(0,ty-py*ah));
 const cx=px*aw+ax,cy=py*ah+ay;
 if(art.naturalWidth)c.drawImage(art,ax,ay,aw,ah);
 if(ms>=start&&end<0){
  const loc=k=>moon?[w*(.865-.365*k),h*.07+(cy-h*.07)*k*k]:
    last?[w*.17+(cx-w*.17)*k,h*1.07+(cy-h*1.07)*easeOut(k)-h*.055*Math.sin(k*PI)]:
    [w*(.08+.49*k+.028*Math.sin(PI*k)),h*(1.07-1.22*k)];
  const r=w*(moon?.012+.038*v*v:.038-.005*v);
  let [bx,by]=loc(v);
  trail(c,loc,v,r,.19);c.save();c.translate(bx,by);c.rotate(v*13);ball(0,0,r);c.restore()
 }
 if(end>=0){
  if(!s.finish){s.finish=true;tone(135,.26);setTimeout(()=>tone(740,.21),120)}
  let k=clamp(end/730);
  if(moon){
   c.save();c.translate(cx,cy);let q=easeOut(clamp(end/300));
   c.fillStyle='#1b1212dc';c.strokeStyle='#c5aa8f';c.lineWidth=3;
   c.beginPath();c.ellipse(0,0,w*.18*q,h*.048*q,0,0,2*PI);c.fill();c.stroke();
   for(let i=0;i<36;i++){
    const t=clamp(end/(700+i%7*100));c.globalAlpha=opacity*(1-t);
    c.fillStyle=['#e1ceb1','#80685c','#fff7db'][i%3];let a=i*2.4;
    c.fillRect(w*.43*t*Math.cos(a),-h*t*(1-t)*(.27+.18*(i%6)),w*.014,w*.019)
   }
   c.restore();ball(cx,cy,w*.039)
  }
  burst(c,cx,cy,k,w*.042,moon);
  c.fillStyle='rgba(255,248,200,'+(.92*(1-clamp(end/(moon?500:340))))+')';c.fillRect(0,0,w,h);
  if(end>150){
   c.textAlign='center';c.lineJoin='round';c.lineWidth=w*.018;c.strokeStyle='#431f0b';c.fillStyle='#ffe498';
   c.font='italic 900 '+w*.085+'px system-ui';const caption=moon?'登月成功！':'命中'+stageNames[j]+'！';
   c.strokeText(caption,w*.5,h*.87);c.fillText(caption,w*.5,h*.87)
  }
 }
 let fade=ms<start?clamp((start-ms)/160):!last?clamp((ms-stop)/110):0;
 if(ms<320)fade=0;else if(j===0&&ms<430)fade=(ms-320)/110;
 if(fade>0){c.fillStyle='rgba(255,253,235,'+.91*fade+')';c.fillRect(0,0,w,h)}
 c.restore();
 const base=j===0?0:gates()[j],to=last?s.m:gates()[j+1];
 const meters=last&&end>=0?s.m:Math.floor(base+(to-base)*(moon?easeOut(v):v));
 c.fillStyle='#120f16';c.fillRect(0,h,w,foot);
 c.textAlign='center';c.textBaseline='middle';c.fillStyle='#ffdc7d';c.font='italic 900 '+w*.081+'px system-ui';
 c.fillText(fmt(meters)+' 米',w*.5,h+foot*.48,w*.95);
 c.fillStyle='#25181bc9';c.fillRect(7,7,w*.25,w*.082);c.fillStyle='#fff0d7';c.font='bold '+w*.047+'px system-ui';
 c.fillText(s.demo?'演示':'追球',7+w*.125,7+w*.041);c.restore()
}

