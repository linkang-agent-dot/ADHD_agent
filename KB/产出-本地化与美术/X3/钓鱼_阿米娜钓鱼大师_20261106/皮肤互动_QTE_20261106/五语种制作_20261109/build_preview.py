"""Build a portable five-language player; UI stays separate from native media."""
from pathlib import Path
import base64,json
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'预览';OUT.mkdir(exist_ok=True)
names={'zh':'中文','en':'English','ru':'Русский','de':'Deutsch','fr':'Français'}
timelines={}
media={}
for code,name in names.items():
    p=ROOT/'成片'/code/'时间轴_UI侧.json'
    if not p.is_file():raise RuntimeError(code+' not assembled yet')
    t=json.loads(p.read_text(encoding='utf-8'));t['name']=name;timelines[code]=t
    media[code]={'video':'data:video/mp4;base64,'+base64.b64encode(Path(t['video']).read_bytes()).decode(),
                 'audio':'data:audio/wav;base64,'+base64.b64encode(Path(t['audio']).read_bytes()).decode()}
(OUT/'五语时间轴_UI侧.json').write_text(json.dumps(timelines,ensure_ascii=False,indent=2),encoding='utf-8')
html=r'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>阿米娜 · 五语互动预览</title><style>
*{box-sizing:border-box}html,body{margin:0;min-height:100%;background:#121516;color:#f2e5d0;font:14px/1.45 "Segoe UI","Microsoft YaHei",sans-serif}
body{min-height:100svh;display:grid;place-items:center;padding:10px}main{width:min(100%,500px)}
header{display:flex;align-items:center;justify-content:space-between;gap:12px;margin:0 auto 10px;max-width:440px}h1{font-size:15px;letter-spacing:.05em;margin:0;font-weight:500}
select,button{font:inherit;background:#252c2d;color:inherit;border:1px solid #5b574b;border-radius:7px;min-height:36px;padding:0 10px;cursor:pointer}
#stage{position:relative;aspect-ratio:9/16;width:min(100%,calc((100svh - 156px)*9/16));margin:auto;background:#080909;overflow:hidden;border-radius:9px;container-type:inline-size}
#film,#uiRoot,#qteLayer{position:absolute;inset:0;width:100%;height:100%}#film{object-fit:contain}#uiRoot{pointer-events:none}
[hidden]{display:none!important}#dialogue{position:absolute;left:5.5%;right:5.5%;bottom:3.6%;padding:2.6% 4%;border-radius:12px;background:linear-gradient(110deg,#17110fe6,#17110fab);text-align:center;border-top:1px solid #cdb98b55}
#speaker{color:#f0cd91;font-size:3.1cqw;margin-bottom:1.2%;letter-spacing:.04em}#line{color:#fff8ed;font-size:4.4cqw;line-height:1.35;white-space:normal;overflow-wrap:break-word;text-wrap:pretty;text-shadow:0 1px 3px #000}
.bar{display:flex;align-items:center;gap:8px;max-width:440px;margin:10px auto 0}button{min-width:38px;padding:0 8px}input{min-width:35px;flex:1;accent-color:#d6b77d;cursor:pointer}#clock{font-size:11px;color:#d1c0a3;white-space:nowrap;font-variant-numeric:tabular-nums}#uiToggle{font-size:11px}
button:focus-visible,select:focus-visible,input:focus-visible{outline:2px solid #e9c88a;outline-offset:2px}footer{text-align:center;color:#a9aaa0;font-size:11px;margin-top:8px}
</style></head><body><main>
<header><h1>阿米娜 · 先别松手</h1><select id="locale" aria-label="语种"><option value="zh">中文</option><option value="en">English</option><option value="ru">Русский</option><option value="de">Deutsch</option><option value="fr">Français</option></select></header>
<div id="stage"><video id="film" playsinline preload="auto"></video><audio id="voice" preload="auto"></audio>
<div id="uiRoot"><div id="dialogue" hidden><div id="speaker"></div><div id="line"></div></div>
<svg id="qteLayer" viewBox="0 0 720 1280" aria-label="手部互动提示"><g id="qte" hidden fill="none" stroke="#fff4d9" stroke-width="2">
<circle r="36"/><circle r="25"/><circle r="3" fill="#fff4d9" stroke="none"/>
<g id="finger"><path d="M12 10 L12 -15 Q12 -20 17 -20 Q22 -20 22 -15 L22 1 L25 -5 Q29 -8 32 -3 L35 1 Q40 -3 43 3 L46 9 Q50 8 52 15 L53 29 L44 42 L22 42 L5 19 Q2 13 7 10 Z" fill="#f7efd8" stroke="#574d3d" stroke-width="1.5"/></g>
</g></svg></div></div>
<div class="bar"><button id="play" aria-label="播放">▶</button><input id="seek" type="range" min="0" max="20" value="0" step=".05" aria-label="播放进度"><span id="clock">0:00 / 0:00</span><button id="mute" aria-label="静音">♪</button><button id="uiToggle" aria-pressed="true">界面 开</button></div>
<footer>开场至第一个QTE · 五语配音与口型候选</footer>
</main><script id="timelineData" type="application/json">__TIMELINES__</script><script id="mediaData" type="application/json">__MEDIA__</script>
<script>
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
</script></body></html>'''
html=html.replace('__TIMELINES__',json.dumps(timelines,ensure_ascii=False).replace('</','<\\/')).replace('__MEDIA__',json.dumps(media))
p=OUT/'阿米娜_五语种_QTE1预览.html';p.write_text(html,encoding='utf-8')
(OUT/'验证').mkdir(exist_ok=True)
(OUT/'验证/player_syntax.js').write_text(html.rsplit('<script>',1)[1].split('</script>',1)[0],encoding='utf-8')
print(p,round(p.stat().st_size/1048576,1),'MiB')
