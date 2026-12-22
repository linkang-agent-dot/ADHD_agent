"""11-12 版自验：拷到隔离目录打开；查外部请求、本机路径、图片内嵌、灯箱翻页、每段视频可播可拖；桌面 1440 + 手机 390 截图。"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil,tempfile,re
ROOT=Path(__file__).resolve().parent;SRC=ROOT/'黑五全部功能_分类与实机汇总.html';OUT=ROOT/'验收截图_v2';OUT.mkdir(exist_ok=True)
iso=Path(tempfile.mkdtemp())/'iso.html';shutil.copy(SRC,iso)
txt=SRC.read_text(encoding='utf-8');res={'size':SRC.stat().st_size,'checks':{},'errors':[]}
res['checks']['无本机路径']=not re.search(r'(?:src|href|data-[a-z]+)=["\'](?:file:|[A-Za-z]:\\|[A-Za-z]:/)',txt)
res['checks']['无外链资源']=not re.search(r'(?:src|href)=["\']https?://',txt)
with sync_playwright() as p:
    b=p.chromium.launch(headless=True);pg=b.new_page(viewport={'width':1440,'height':1000})
    reqs=[];pg.on('request',lambda r:reqs.append(r.url));pg.on('pageerror',lambda e:res['errors'].append(str(e)))
    pg.goto(iso.as_uri(),wait_until='load',timeout=120000);pg.wait_for_timeout(800)
    res['checks']['外部请求0']=all(u.startswith(('file:','data:','blob:')) for u in reqs)
    imgs=pg.evaluate('[...document.images].filter(i=>i.closest(".ticket")).map(i=>[i.src.slice(0,22),i.naturalWidth])')
    res['checks']['卡片图全内嵌且解码']=all(s.startswith('data:image/') and w>0 for s,w in imgs);res['card_images']=len(imgs)
    res['checks']['29张卡']=pg.locator('.ticket').count()==29
    pg.locator('.ticket .media[data-mod="slot"]').click();pg.wait_for_timeout(300)
    c1=pg.locator('#lb .cap').inner_text();pg.keyboard.press('ArrowRight');pg.wait_for_timeout(300);c2=pg.locator('#lb .cap').inner_text()
    res['checks']['灯箱翻页']=c1!=c2 and '2/' in c2;pg.screenshot(path=str(OUT/'03_灯箱翻页.png'));pg.keyboard.press('Escape')
    vids=pg.evaluate('[...new Set([...document.querySelectorAll("[data-video]")].map(b=>b.dataset.video))]');vr={}
    for k in vids:
        btn=pg.locator(f'[data-video="{k}"]').last;t=float(btn.get_attribute('data-t') or 0);btn.scroll_into_view_if_needed();btn.click()
        pg.wait_for_function('document.querySelector("#lb video").readyState>=2',timeout=60000);pg.wait_for_timeout(1200)
        st=pg.evaluate('(()=>{const v=document.querySelector("#lb video");return {d:v.duration,c:v.currentTime,w:v.videoWidth,p:!v.paused}})()')
        pg.evaluate('(()=>{const v=document.querySelector("#lb video");v.currentTime=v.duration*0.8})()');pg.wait_for_timeout(900)
        sk=pg.evaluate('document.querySelector("#lb video").currentTime')
        vr[k]={'dur':round(st['d'],1),'start_ok':st['c']>=t-1,'w':st['w'],'playing':st['p'],'seek_ok':abs(sk-st['d']*0.8)<2}
        if k=='tour':pg.screenshot(path=str(OUT/'04_导览视频定位播放.png'))
        pg.locator('#lb .x').click();pg.wait_for_timeout(200)
    res['videos']=vr;res['checks']['全部视频可播可拖']=all(v['w']>0 and v['seek_ok'] and v['start_ok'] for v in vr.values())
    res['checks']['卡片只留功能+内容']=pg.locator('.ticket .gap, .ticket .chips, table.gaps').count()==0 and pg.locator('.ticket .txt p').count()==58
    pg.evaluate('scrollTo(0,0)');pg.screenshot(path=str(OUT/'01_桌面首屏.png'))
    m=b.new_page(viewport={'width':390,'height':844});m.goto(iso.as_uri(),wait_until='load',timeout=120000);m.wait_for_timeout(600)
    res['checks']['手机无横向滚动']=m.evaluate('document.documentElement.scrollWidth')<=390;m.screenshot(path=str(OUT/'02_手机首屏.png'))
    b.close()
res['pass']=all(res['checks'].values()) and not res['errors']
(ROOT/'HTML验收结果_v2.json').write_text(json.dumps(res,ensure_ascii=False,indent=1),encoding='utf-8')
print(json.dumps({k:res[k] for k in ('pass','checks','errors','size','card_images')},ensure_ascii=False));print(json.dumps(res['videos'],ensure_ascii=False))
