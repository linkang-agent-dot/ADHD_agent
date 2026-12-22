
'use strict';
const cues=JSON.parse(document.getElementById('timelineData').textContent);
const v=document.getElementById('film'),a=document.getElementById('voice');
const play=document.getElementById('play'),seek=document.getElementById('seek'),ui=document.getElementById('uiRoot');
const dialogue=document.getElementById('dialogue'),qte=document.getElementById('qte');
let uiOn=true,audioError=null;
function sync(force=false){if(a.readyState>0&&(force||Math.abs(a.currentTime-v.currentTime)>.12))a.currentTime=Math.min(v.currentTime,19.999)}
function render(){
 const t=v.currentTime,cur=cues.dialogue.find(x=>t>=x.start&&t<x.end);
 dialogue.style.display=cur?'':'none';dialogue.toggleAttribute('hidden',!cur);
 if(cur){document.getElementById('speaker').textContent=cur.speaker;document.getElementById('line').textContent=cur.text}
 const on=t>=cues.qte.start&&t<cues.qte.end;qte.style.display=on?'':'none';qte.toggleAttribute('hidden',!on);
 if(on){const track=cues.qte.tracking;let p=track[0];for(const row of track){if(row.t<=t)p=row;else break}
  qte.setAttribute('transform',`translate(${p.x} ${p.y})`);
  qte.setAttribute('opacity',String(.82+.15*Math.sin((t-16)*Math.PI*2)));
  const cycle=(t-16)%2;const f=document.getElementById('finger');f.style.opacity=cycle<1.2?'1':'0';
  f.setAttribute('transform',`translate(${cycle<.3?9*(1-cycle/.3):0} ${cycle<.3?9*(1-cycle/.3):0})`)
 }
 seek.value=String(t);document.getElementById('clock').textContent=`0:${String(Math.floor(t)).padStart(2,'0')} / 0:20`;
 play.textContent=v.paused?'▶':'Ⅱ';play.setAttribute('aria-label',v.paused?'播放':'暂停');
 if(!v.paused&&!v.seeking)sync();requestAnimationFrame(render);
}
function startAudio(){if(v.paused||v.seeking)return;sync(true);a.play().catch(e=>{if(e.name!=='AbortError'&&!v.paused)audioError=String(e)})}
async function start(){audioError=null;if(v.ended||v.currentTime>=19.95)v.currentTime=0;try{await v.play()}catch(e){a.pause();if(e.name!=='AbortError')audioError=String(e)}}
play.addEventListener('click',()=>v.paused?start():v.pause());
v.addEventListener('pause',()=>a.pause());v.addEventListener('ended',()=>a.pause());
v.addEventListener('waiting',()=>a.pause());v.addEventListener('playing',startAudio);
v.addEventListener('seeking',()=>{a.pause();sync(true)});
v.addEventListener('seeked',()=>{sync(true);startAudio()});
seek.addEventListener('input',()=>{v.currentTime=Number(seek.value);sync(true)});
document.getElementById('mute').addEventListener('click',e=>{a.muted=!a.muted;e.currentTarget.textContent=a.muted?'×♪':'♪';e.currentTarget.setAttribute('aria-label',a.muted?'取消静音':'静音')});
document.getElementById('uiToggle').addEventListener('click',e=>{uiOn=!uiOn;ui.style.display=uiOn?'':'none';e.currentTarget.textContent='界面 '+(uiOn?'开':'关');e.currentTarget.setAttribute('aria-pressed',String(uiOn))});
document.addEventListener('visibilitychange',()=>{if(document.hidden)v.pause()});
window.LAYERED_REVIEW={snapshot:()=>({time:v.currentTime,paused:v.paused,audioTime:a.currentTime,audioPaused:a.paused,audioMuted:a.muted,audioError,uiOn,dialogueText:dialogue.style.display==='none'?null:document.getElementById('line').textContent,qteVisible:qte.style.display!=='none',videoWidth:v.videoWidth,videoHeight:v.videoHeight})};
render();
