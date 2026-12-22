from pathlib import Path as P
import zipfile
from playwright.sync_api import sync_playwright
r=P("玛琳娜_王牌击球手")
def pic(f):return '<img src="'+P(f).resolve().as_uri()+'">'
with sync_playwright() as p:
 b=p.chromium.launch(channel="chrome")
 t=b.new_page(viewport={"width":1480,"height":960})

 P('marpreview.html').write_text("""<meta charset=utf-8><style>body{margin:40px;background:radial-gradient(ellipse at 25% 50%,#35547a,#162740 55%,#0c1423);color:#fde1a5;font:20px Microsoft YaHei}header{letter-spacing:5px;font-size:18px}h1{font-size:46px;margin:10px 0;color:ivory}aside{float:right}aside img{height:860px;border-radius:18px}section{display:flex;width:970px;height:490px}section>img{width:340px;object-fit:contain}article{display:grid;grid-template-columns:1fr 1fr;gap:10px;padding:12px;text-align:center}article img{width:117px;display:block;margin:auto}article div{background:#ffffff0b;border-radius:10px;padding:6px}footer{display:flex;width:970px;justify-content:space-around;background:#07172566;border-radius:18px;text-align:center;padding:8px}footer img{width:208px;display:block}</style><aside>"""+pic('玛琳娜球场.png')+"</aside><header>MARINA　/　33　　 ★　　 STAR HOME RUN</header><h1>玛琳娜　·　王牌击球手</h1><section>"+pic('cover.png')+pic('cheer.png')+"<article>"+''.join('<div>'+pic(f)+n+'</div>' for f,n in [('玛琳娜_王牌击球手/03_动态表情/表情3.png','3 棒 · 表情'),('玛琳娜_王牌击球手/03_动态表情/表情2.png','全垒打！'),('ear.png','8 棒 · 耳语'),('heart.png','11 棒 · 亲昵')])+"</article></section><footer>"+''.join('<div>'+pic(next((r/'02_击球动作').glob(str(i)+'*.png')))+n+'</div>' for i,n in enumerate(['准备','蓄力','触球','收棒']))+'</footer>',encoding='utf8')
 t.goto(P('marpreview.html').resolve().as_uri())
 t.wait_for_function('[...document.images].every(i=>i.naturalWidth>0)')
 t.screenshot(path='玛琳娜资源预览.jpg',quality=94)
with zipfile.ZipFile('玛琳娜_王牌击球手.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in r.rglob('*'):
  if f.suffix in ['.png','.apng'] and not f.parent.name.startswith('06') and '四帧击球序列' not in f.name:z.write(f)
 z.write('玛琳娜资源预览.jpg')
 print(z.namelist(),z.testzip() if False else '')
with zipfile.ZipFile('玛琳娜_王牌击球手.zip') as z:assert z.testzip()==None

