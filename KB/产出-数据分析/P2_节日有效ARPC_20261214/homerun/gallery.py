from pathlib import Path as P
import base64,json
s=P('全垒打.html').read_text(encoding='utf8')
s=s.replace('<b>节日活动 · 试玩</b>','<button id=library>✦ 全部资源</button>')
s=s.replace('</style>',"""#library{font-size:4.4cqw;background:none;color:#ffdf90;font-weight:800;text-shadow:0 2px 2px #32180a}
#gallery{width:min(100vw,490px);max-width:100vw;height:min(100dvh,960px);max-height:100dvh;border:0;padding:0;margin:auto;box-sizing:border-box;background:linear-gradient(#223250,#101a30);color:#fff2ce;overflow:hidden;container-type:inline-size;border-radius:0;box-shadow:0 0 40px #0009;text-align:center}
#gallery[open]{display:flex;flex-direction:column}
#gallery::backdrop{background:#081021ec}
#gallery button,#gallery a{color:inherit;background:none;border:none;cursor:pointer;text-decoration:none;font:600 3.55cqw/1.35 system-ui;padding:0;letter-spacing:0}
#gallery .barTop,#gallery .cmd,#cats{display:flex;align-items:center;justify-content:space-between;padding:0 4%;flex-shrink:0;min-height:min(12cqw,6.8dvh)}
#gallery .barTop{background:linear-gradient(#64462e,#382114);border-bottom:1px solid #dbac66;font:bold 4.5cqw system-ui}
#gallery .barTop button,#gallery a{color:#ffdc92}
#gallery #cats button{padding:2.1cqw 1cqw;border-bottom:2px solid transparent;color:#cbd6eb}
#gallery #cats .active{border-color:#ffd373;color:#ffd373}
#screenBox{position:relative;flex:1;min-height:0;display:grid;place-items:center;overflow:hidden;background:radial-gradient(ellipse at center,#536681,#10192e 78%);border-block:1px solid #475575}
#screenBox img,#screenBox video{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}
#gallery .move{position:absolute;z-index:2;top:45%;width:9cqw;height:9cqw;border-radius:50%;background:#0d1528aa;font-size:6cqw}
#backPic{left:2%}#nextPic{right:2%}
#gallery .cmd{background:#192740;gap:2%;min-height:min(13cqw,7dvh)}
#caption{font:bold 3.9cqw system-ui}
#gallery #playAll{background:linear-gradient(#ffdb88,#dd9e49);padding:1.45cqw 3cqw;color:#4d2c16;border-radius:7px}
#picker{display:grid;grid-auto-rows:max-content;grid-template-columns:repeat(4,minmax(0,1fr));gap:2cqw;padding:3cqw;overflow-y:auto;max-height:24dvh;flex-shrink:0}
#gallery #picker button{border:1px solid #53627a;border-radius:8px;overflow:hidden;background:#263653;padding-bottom:1cqw;font-size:3.1cqw}
#gallery #picker .active{border-color:#ffd07b;box-shadow:inset 0 0 0 1px #ffd07b;color:#ffd07b}
#picker img{height:min(15cqw,7.7dvh);width:100%;object-fit:contain;display:block;background:#151e31;margin-bottom:1cqw}
#gallery .footnote{color:#bfcbe3;font:3.15cqw system-ui;padding:0 0 2.5cqw}
</style>""",1)
s=s.replace('<script>',"""<dialog id=gallery><div class=barTop><button id=exitLib>‹ 球场</button><strong>玛琳娜 · 王牌击球手</strong><a id=saveOne>保存</a></div><div id=cats></div><div id=screenBox><div id=viewOne></div><button class=move id=backPic aria-label=上一个>‹</button><button class=move id=nextPic aria-label=下一个>›</button></div><div class=cmd><span id=caption></span><button id=playAll></button></div><div id=picker></div><div class=footnote id=counter></div></dialog><script>""",1)
def url(f):
 return 'data:image/png;base64,'+base64.b64encode(P(f).read_bytes()).decode()
native=P('UnityNight/native')
extra={p.stem:url(p) for p in native.glob('*.png') if p.stem.startswith(('bat','emote')) or p.stem in 'gold blue panel frame'.split()}
exec(P('timebuild.py').read_text(encoding='utf8').split('field=P')[0])
for name,num in dict(rule=72,close=51,title=47,gift=37).items():extra[name]=url(icons[num])
for name in ['entry','whisper','cap']:extra[name]=url(name+'.png')
js="""
const extras=EXTRAS, lib=$('gallery');
const collection=[
 ['演出',['皮肤入场','队友暗号','胜利赠帽'].map((name,k)=>[name,extras[['entry','whisper','cap'][k]],films[k+1]])],
 ['动作',[['皮肤立绘',$('avatar').src],...['准备','蓄力','触球','收棒'].map((n,i)=>[n,extras['bat'+i]]),['胜利庆祝',$('faces').src],['击球图集',$('hero').src]]],
 ['表情',[['动态表情',$('emoji').src],...['举棒','挥棒','欢呼','眨眼'].map((n,i)=>[n,extras['emote'+i]])]],
 ['奖励',[['耳语信物',$('ear').src],['亲昵信物',$('heart').src],...prizes.map(([n,v,s])=>[n,s])]],
 ['场景',[...['彩球','热气球','特技飞机','飞艇','月球'].map((n,i)=>[n,places[i].src]),...reactions.map((img,i)=>[stageNames[i]+'命中',img.src])]],
 ['界面',Object.entries({gold:'金色按钮',blue:'蓝色按钮',frame:'道具边框',panel:'弹窗底板',rule:'活动规则',close:'关闭按钮',title:'标题底图',gift:'礼包图标'}).map(([k,n])=>[n,extras[k]])]
];
let group=0,cur=0,loopTimer;
function cleanMedia(){
 clearInterval(loopTimer);
 const v=$('viewOne').querySelector('video');if(v){v.onended=null;v.pause();v.removeAttribute('src');v.load()}
 $('viewOne').replaceChildren()
}
function pick(i,all=false){
 cleanMedia();
 const list=collection[group][1];cur=(i+list.length)%list.length;
 const [name,src,clip]=list[cur],v=document.createElement(clip?'video':'img');
 $('viewOne').append(v);
 if(clip){v.controls=true;v.playsInline=true;v.muted=true;v.poster=src;v.src=clip;v.onended=()=>{if(all&&cur+1<list.length)pick(cur+1,true)};v.play().catch(()=>{})}
 else v.src=src;
 $('caption').textContent=name;
 $('counter').textContent=(cur+1)+' / '+list.length+'　·　'+(group===0?['5 棒解锁 · 8 秒','8 棒解锁 · 5 秒','11 棒解锁 · 6 秒'][cur]:group===4?'点击演示可查看实际飞行过程':'预览不消耗棒数，不改变领奖进度');
 $('saveOne').href=clip||src;$('saveOne').download='玛琳娜_'+name+(clip?'.mp4':group===2&&cur===0?'.apng':'.png');
 $('playAll').textContent=['▶ 三段连播','▶ 连续挥棒','▶ 动态表情','查看奖励','▶ 飞行演示','返回球场'][group];
 Array.from($('picker').children).forEach((b,j)=>b.classList.toggle('active',j===cur));
 $('picker').children[cur].scrollIntoView({block:'nearest'});
}
function category(k){
 group=k;
 Array.from($('cats').children).forEach((b,j)=>b.classList.toggle('active',j===k));
 $('picker').replaceChildren(...collection[k][1].map(([name,src],i)=>{let b=document.createElement('button'),im=new Image();im.src=src;b.append(im,name);b.onclick=()=>pick(i);return b}));
 pick(0)
}
for(let [j,[name]] of collection.entries()){let b=document.createElement('button');b.textContent=name;b.onclick=()=>category(j);$('cats').append(b)}
$('library').onclick=()=>{if(!spin&&!shot){lib.showModal();category(0)}};
$('exitLib').onclick=()=>lib.close();
lib.onclose=cleanMedia;
$('backPic').onclick=()=>pick(cur-1);$('nextPic').onclick=()=>pick(cur+1);
$('playAll').onclick=()=>{
 if(!group)return pick(0,true);
 if(group===1){pick(1);$('saveOne').href=$('hero').src;$('saveOne').download='玛琳娜_击球图集.png';let i=0;const pose=[1,2,3,4,5,5,1,1];$('caption').textContent='连续挥棒';loopTimer=setInterval(()=>{$('viewOne').firstChild.src=collection[1][1][pose[++i%pose.length]][1]},230);return}
 if(group===2)return pick(0);
 lib.close();if(group===3){if(cur<2)preview(cur+2);else rewardList()};if(group===4)roll(true,cur<5?cur:cur-5)
};
lib.addEventListener('keydown',e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();pick(cur+(e.key==='ArrowLeft'?-1:1))}e.stopPropagation()});
""".replace('EXTRAS',json.dumps(extra))
s=s.replace('</script></html>',js+'</script></html>')
P('全垒打全资源Demo.html').write_text(s,encoding='utf8')

