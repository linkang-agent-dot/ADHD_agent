
'use strict';
const timelines=JSON.parse(document.getElementById('timelineData').textContent),media=JSON.parse(document.getElementById('mediaData').textContent);
const v=document.getElementById('film'),a=document.getElementById('voice'),play=document.getElementById('play'),seek=document.getElementById('seek'),ui=document.getElementById('uiRoot'),dialogue=document.getElementById('dialogue'),qte=document.getElementById('qte');
let code='zh',cues=timelines.zh,uiOn=true,audioError=null;
function sync(force=false){if(a.readyState>0&&(force||Math.abs(a.currentTime-v.currentTime)>.12))a.currentTime=Math.min(v.currentTime,cues.duration-.001)}
function startAudio(){if(v.paused||v.seeking)return;sync(true);a.play().catch(e=>{if(e.name!=='AbortError'&&!v.paused)audioError=String(e)})}
async function start(){audioError=null;if(v.ended||v.currentTime>=cues.duration-.05)v.currentTime=0;try{await v.play()}catch(e){a.pause();if(e.name!=='AbortError')audioError=String(e)}}
function setLocale(value){v.pause();a.pause();code=value;cues=timelines[code];audioError=null;v.src=media[code].video;a.src=media[code].audio;v.load();a.load();seek.max=String(cues.duration);dialogue.hidden=true;qte.toggleAttribute('hidden',true);document.getElementById('locale').value=code}
function render(){let t=v.currentTime,cur=cues.dialogue.find(x=>t>=x.start&&t<x.end);dialogue.hidden=!cur;if(cur){document.getElementById('speaker').textContent=cur.speaker;document.getElementById('line').textContent=cur.text}
 let on=t>=cues.qte.start&&t<=cues.qte.end+.1;qte.toggleAttribute('hidden',!on);if(on){qte.setAttribute('transform',`translate(${cues.qte.x} ${cues.qte.y})`);let cycle=(t-cues.qte.start)%2;qte.setAttribute('opacity',String(.82+.15*Math.sin(cycle*Math.PI*2)));let f=document.getElementById('finger');f.style.opacity=cycle<1.2?'1':'0';f.setAttribute('transform',`translate(${cycle<.3?9*(1-cycle/.3):0} ${cycle<.3?9*(1-cycle/.3):0})`)}
 seek.value=String(t);let fmt=x=>'0:'+String(Math.floor(x)).padStart(2,'0');document.getElementById('clock').textContent=fmt(t)+' / '+fmt(cues.duration);play.textContent=v.paused?'▶':'Ⅱ';play.setAttribute('aria-label',v.paused?'播放':'暂停');if(!v.paused&&!v.seeking)sync();requestAnimationFrame(render)}
play.addEventListener('click',()=>v.paused?start():v.pause());document.getElementById('locale').addEventListener('change',e=>setLocale(e.target.value));
v.addEventListener('pause',()=>a.pause());v.addEventListener('ended',()=>a.pause());v.addEventListener('waiting',()=>a.pause());v.addEventListener('playing',startAudio);v.addEventListener('seeking',()=>{a.pause();sync(true)});v.addEventListener('seeked',()=>{sync(true);startAudio()});
seek.addEventListener('input',()=>{v.currentTime=Number(seek.value);sync(true)});
document.getElementById('mute').addEventListener('click',e=>{a.muted=!a.muted;e.currentTarget.textContent=a.muted?'×♪':'♪';e.currentTarget.setAttribute('aria-label',a.muted?'取消静音':'静音')});
document.getElementById('uiToggle').addEventListener('click',e=>{uiOn=!uiOn;ui.hidden=!uiOn;e.currentTarget.textContent='界面 '+(uiOn?'开':'关');e.currentTarget.setAttribute('aria-pressed',String(uiOn))});
document.addEventListener('visibilitychange',()=>{if(document.hidden)v.pause()});
window.LAYERED_REVIEW={snapshot:()=>({lang:code,duration:cues.duration,time:v.currentTime,paused:v.paused,audioTime:a.currentTime,audioPaused:a.paused,audioMuted:a.muted,audioError,uiOn,dialogueText:dialogue.hidden?null:document.getElementById('line').textContent,qteVisible:!qte.hasAttribute('hidden'),videoWidth:v.videoWidth,videoHeight:v.videoHeight}),timeline:()=>cues};
setLocale('zh');render();
