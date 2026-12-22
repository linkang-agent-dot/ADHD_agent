"""Build a self-contained review player with separate video, audio and runtime UI."""
from pathlib import Path
import base64, json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '分层预览'
OUT.mkdir(exist_ok=True)
meta = json.loads((ROOT / '剪辑与核验.json').read_text(encoding='utf-8'))
timeline = {
    'duration': 20,
    'video': '../先别松手_20s_干净底片.mp4',
    'audio': '../配音候选/阿米娜_20s_独立对白轨.wav',
    'logical_size': [720, 1280],
    'dialogue': [
        {'start': .3, 'end': 3.5, 'speaker': '阿米娜', 'text': '来，帮我握一下。', 'voice': 'Amina_L01_配音候选.wav'},
        {'start': 4.15, 'end': 8.35, 'speaker': '阿米娜', 'text': '另一只手，扶这里。', 'voice': 'Amina_L02_配音候选.wav'},
        {'start': 9.1, 'end': 12.35, 'speaker': '你', 'text': '你这样，我看不见浮漂。', 'voice': None},
        {'start': 12.85, 'end': 15.7, 'speaker': '阿米娜', 'text': '那我往前一点？', 'voice': 'Amina_L03_配音候选.wav'},
    ],
    'qte': {'start': 16, 'end': 20, 'kind': 'hold_waist_hand', 'render_only': True,
            'tracking': meta['cue_tracking'], 'text_button': False},
    'layer_contract': '视频无对白框/字幕/QTE；UI侧以播放时钟绑定文本、提示与独立音轨。此HTML亦如此，不将UI合成进视频。',
    'voice_status': 'Gemini/Kore三句配音候选，未定稿；本播放器原动作未改口型，第一镜video_avatar另作对比。',
}
(OUT / '时间轴_UI侧.json').write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding='utf-8')
video = base64.b64encode((ROOT / '先别松手_20s_干净底片.mp4').read_bytes()).decode()
audio = base64.b64encode((ROOT / '配音候选/阿米娜_20s_独立对白轨.wav').read_bytes()).decode()
html = r'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>先别松手 · 首段有声预览</title>
<style>
*{box-sizing:border-box}html,body{margin:0;min-height:100%;background:#11151a;color:#f8ecd7;font:15px/1.5 "Microsoft YaHei",sans-serif}
body{display:grid;place-items:center;min-height:100svh;padding:12px}main{width:min(100%,440px)}
#stage{position:relative;aspect-ratio:9/16;width:min(100%,calc((100svh - 130px)*9/16));margin:auto;background:#080a0d;overflow:hidden;border-radius:10px}
video,#uiRoot{position:absolute;inset:0;width:100%;height:100%}video{object-fit:contain}#uiRoot{pointer-events:none;overflow:visible}
[hidden]{display:none!important}.bar{display:flex;align-items:center;gap:10px;padding:12px 2px 4px;margin:auto;max-width:420px}
button{background:#26313a;border:1px solid #47525a;border-radius:8px;color:inherit;height:36px;min-width:38px;cursor:pointer;font:inherit;white-space:nowrap}
button:focus-visible,input:focus-visible{outline:2px solid #e9c88a;outline-offset:3px}input{min-width:40px;flex:1;accent-color:#dfbc80;cursor:pointer}
#clock{font-size:12px;white-space:nowrap;color:#d1c0a3;font-variant-numeric:tabular-nums}#uiToggle{font-size:12px;padding:0 8px}
p{font-size:12px;color:#a9aaa8;text-align:center;margin:6px 0 0}
</style></head><body><main>
<div id="stage">
<video id="film" playsinline preload="auto" src="data:video/mp4;base64,__VIDEO__"></video>
<audio id="voice" preload="auto" src="data:audio/wav;base64,__AUDIO__"></audio>
<svg id="uiRoot" viewBox="0 0 720 1280" aria-label="对话与互动提示">
 <g id="dialogue" hidden>
  <rect x="40" y="1134" width="640" height="100" rx="20" fill="#17100d" fill-opacity=".62"/>
  <text id="speaker" x="360" y="1170" text-anchor="middle" fill="#efcf94" font-size="24" font-family="Microsoft YaHei,sans-serif"></text>
  <text id="line" x="360" y="1218" text-anchor="middle" fill="white" stroke="#1d1713" stroke-width="1.5" paint-order="stroke" font-size="34" font-family="Microsoft YaHei,sans-serif"></text>
 </g>
 <g id="qte" hidden fill="none" stroke="#fff4d9" stroke-width="2">
  <circle r="36"/><circle r="25"/><circle r="3" fill="#fff4d9" stroke="none"/>
  <g id="finger" transform="translate(0 0)">
   <path d="M 12 10 L 12 -15 Q 12 -20 17 -20 Q 22 -20 22 -15 L 22 1 L 25 -5 Q 29 -8 32 -3 L 35 1 Q 40 -3 43 3 L 46 9 Q 50 8 52 15 L 53 29 L 44 42 L 22 42 L 5 19 Q 2 13 7 10 Z" fill="#f7efd8" stroke="#574d3d" stroke-width="1.5"/>
  </g>
 </g>
</svg>
</div>
<div class="bar">
 <button id="play" aria-label="播放">▶</button>
 <input id="seek" type="range" min="0" max="20" value="0" step=".05" aria-label="播放进度">
 <span id="clock">0:00 / 0:20</span>
 <button id="mute" aria-label="静音">♪</button>
 <button id="uiToggle" aria-pressed="true">界面 开</button>
</div>
<p>20秒试播 · 配音候选 · QTE等待演示</p>
</main><script id="timelineData" type="application/json">__TIMELINE__</script>
<script>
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
</script></body></html>'''
html=html.replace('__VIDEO__',video).replace('__AUDIO__',audio).replace('__TIMELINE__',json.dumps(timeline,ensure_ascii=False).replace('</','<\\/'))
target=OUT/'先别松手_分层有声预览.html'
target.write_text(html,encoding='utf-8')
# Keep separate source media and a self-contained review player; no iframe/srcdoc.
js=html.rsplit('<script>',1)[1].split('</script>',1)[0]
(OUT/'验证').mkdir(exist_ok=True)
(OUT/'验证/player_syntax.js').write_text(js,encoding='utf-8')
print(str(target))
