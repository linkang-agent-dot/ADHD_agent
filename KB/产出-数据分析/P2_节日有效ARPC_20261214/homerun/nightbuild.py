from pathlib import Path as P
import base64
src=P('game.src')
if not P('UnityNight/pre.src').exists():P('UnityNight/pre.src').write_bytes(src.read_bytes())
s=P('UnityNight/pre.src').read_text(encoding='utf-8-sig')
s=s.replace('</style>',"""
#showcase{padding:0;border:1px solid #ffe5a4;border-radius:12px;overflow:hidden;background:#101c34;width:min(94vw,51svh,520px);max-height:94svh;aspect-ratio:9/16}
#showcase::backdrop{background:#090d19e0}
#showcase video{display:block;width:100%;height:100%;object-fit:contain}
#showcase div{position:absolute;bottom:0;left:0;right:0;background:linear-gradient(transparent,#141023ee);color:#ffe3a1;text-align:center;padding:15% 0 6%;font-size:clamp(17px,5vw,26px);font-weight:700;pointer-events:none}
#showcase button{position:absolute;right:4%;top:3%;padding:7px 16px;background:#111a30bd;border:1px solid #e4b57b;border-radius:24px;color:#fff1c6;font-size:14px}
#display{position:relative}
#watch{position:absolute;bottom:1%;right:2%;font-size:14px;color:#ffeba5;background:#331c16e8;border:1px solid #ffc16a;padding:7px 12px;border-radius:22px}
</style>""")
s=s.replace('<script>',"""<dialog id=showcase><video playsinline muted preload=none></video><div></div><button type=button>跳过</button></dialog>
<script>""",1)
s=s.replace("function preview(i=", """const films=['','@entryClip','@whisperClip','@capClip'];
const cinema=$('showcase'),film=cinema.querySelector('video');
function playFilm(i){
 if(!films[i])return;
 cinema.querySelector('div').textContent='玛琳娜  ·  '+['','王牌击球手','队友暗号','胜利赠帽'][i];
 film.src=films[i];cinema.showModal();film.play().catch(e=>{if(e.name!=='AbortError')console.error(e)})
}
cinema.querySelector('button').onclick=()=>cinema.close();
film.onended=()=>cinema.close();
cinema.onclose=()=>{film.pause();film.removeAttribute('src');film.load()};
function preview(i=""")
s=s.replace("bind($('rail'));","""if(i){let w=document.createElement('button');w.id='watch';w.textContent=claimed.includes(i)?'▶ 重播':i===1?'▶ 预览入场':'▶ 预览互动';w.onclick=()=>playFilm(i);$('display').append(w)}
 bind($('rail'));""")
s=s.replace("tone(880);preview(i)","tone(880);preview(i);if(i)playFilm(i)")
src.write_text(s,encoding='utf8')
b=P('marbuild.py').read_text(encoding='utf8').replace("P('全垒打.html').write_text","""for name in ['entry','whisper','cap']:
 data=data.replace('@'+name+'Clip','data:video/mp4;base64,'+base64.b64encode(P('UnityNight/'+name+'.mp4').read_bytes()).decode())
P('全垒打.html').write_text""")
exec(b)

