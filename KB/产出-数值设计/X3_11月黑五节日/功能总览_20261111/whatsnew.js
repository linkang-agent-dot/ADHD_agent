const assets=JSON.parse(document.getElementById('asset-data').textContent),cards=JSON.parse(document.getElementById('card-data').textContent),videos=JSON.parse(document.getElementById('video-data').textContent);
document.querySelectorAll('img[data-asset]').forEach(im=>im.src=assets[im.dataset.asset]);
// —— 卡内视频：滚进屏幕才解码 base64 → blob 自动静音循环播放；滚出暂停并释放（同一时间只解码屏幕上那几段）
const blobs=new Map();
function blobOf(key){const b64=document.getElementById('media-'+key).textContent.trim(),parts=[];
 for(let i=0;i<b64.length;i+=1048576){const s=atob(b64.slice(i,i+1048576)),u=new Uint8Array(s.length);for(let j=0;j<s.length;j++)u[j]=s.charCodeAt(j);parts.push(u)}
 return URL.createObjectURL(new Blob(parts,{type:'video/mp4'}))}
function setPoster(v){if(v.dataset.poster)v.poster=assets[v.dataset.poster]}
function load(v){if(v.dataset.on)return;v.dataset.on='1';const url=blobOf(v.dataset.key);blobs.set(v,url);v.src=url;v.play().catch(()=>{})}
function unload(v){if(!v.dataset.on)return;delete v.dataset.on;v.pause();v.removeAttribute('src');v.load();const u=blobs.get(v);if(u){URL.revokeObjectURL(u);blobs.delete(v)}}
const vs=[...document.querySelectorAll('.vbox video')];vs.forEach(setPoster);
const io=new IntersectionObserver(es=>es.forEach(en=>{en.isIntersecting?load(en.target):unload(en.target)}),{threshold:0.35});
vs.forEach(v=>io.observe(v));
// 点画面（避开底部控制条）放大全屏
document.addEventListener('click',ev=>{const v=ev.target.closest('.vbox video');if(!v)return;const r=v.getBoundingClientRect();
 if(ev.clientY<r.bottom-56&&!document.fullscreenElement){ev.preventDefault();(v.requestFullscreen||v.webkitRequestFullscreen||(()=>{})).call(v)}},true);
// 同卡多段视频切换
document.addEventListener('click',ev=>{const b=ev.target.closest('.vsw');if(!b)return;const card=b.closest('.ticket'),v=card.querySelector('.vbox video'),V=videos[b.dataset.key];
 card.querySelectorAll('.vsw').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));const was=!!v.dataset.on;unload(v);
 v.dataset.key=b.dataset.key;v.dataset.poster=b.dataset.poster;setPoster(v);v.parentElement.style.aspectRatio=V.w+'/'+V.h;if(was)load(v)});
// —— 截图：卡内左右切，点开灯箱
function cardImg(box,i){const c=cards[box.dataset.mod],n=c.imgs.length;i=(i+n)%n;box.dataset.i=i;box.querySelector('img').src=assets[c.imgs[i].a];
 const ct=box.querySelector('.count');if(ct)ct.textContent=`${i+1} / ${n}`;box.querySelector('.cap1').textContent=c.imgs[i].cap}
const lb=document.getElementById('lb'),lbImg=lb.querySelector('img'),cap=lb.querySelector('.cap'),prev=lb.querySelector('.prev'),next=lb.querySelector('.next');
let cur=null,idx=0;
function showImg(){const c=cards[cur],it=c.imgs[idx];lbImg.src=assets[it.a];cap.textContent=`${c.title} · ${it.cap}（${it.kind}）· ${idx+1}/${c.imgs.length}`;
 prev.style.display=next.style.display=c.imgs.length>1?'':'none'}
function openImg(mod,i){cur=mod;idx=i;showImg();lb.classList.add('on')}
function close(){lb.classList.remove('on');cur=null}
function step(d){if(!cur)return;const n=cards[cur].imgs.length;idx=(idx+d+n)%n;showImg()}
document.addEventListener('click',ev=>{
 const cn=ev.target.closest('.cbox .cnav');if(cn){const box=cn.closest('.cbox');cardImg(box,+box.dataset.i+(cn.classList.contains('next')?1:-1));return}
 const cb=ev.target.closest('.cbox[data-mod]');if(cb){openImg(cb.dataset.mod,+cb.dataset.i);return}
 const vi=ev.target.closest('.vimg');if(vi){openImg(vi.dataset.mod,0);return}
 if(ev.target.closest('#lb .prev')){step(-1);return}if(ev.target.closest('#lb .next')){step(1);return}
 if(ev.target.closest('.x')||ev.target===lb){close();return}
});
document.addEventListener('keydown',ev=>{if(!lb.classList.contains('on'))return;if(ev.key==='Escape')close();if(ev.key==='ArrowLeft')step(-1);if(ev.key==='ArrowRight')step(1)});
