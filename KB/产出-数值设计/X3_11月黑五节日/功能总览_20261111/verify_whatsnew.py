"""11-12 自动播放版自验：拷到隔离目录打开（file://，无外部请求）。
桌面 1440：每张视频卡滚进屏幕自动播放（currentTime 前进）、滚走自动暂停并释放；可暂停；竖屏框高≥600；截图卡左右切+灯箱；协作章不渲染。
手机 390：无横向滚动、抽 4 张视频卡同样验自动播放/滚走暂停；交桌面整页截图 + 手机单卡截图。"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, shutil, tempfile, re
ROOT = Path(__file__).resolve().parent; SRC = ROOT / '黑五全部功能_分类与实机汇总.html'; OUT = ROOT / '验收截图_v3'; OUT.mkdir(exist_ok=True)
iso = Path(tempfile.mkdtemp()) / 'iso.html'; shutil.copy(SRC, iso)
txt = SRC.read_text(encoding='utf-8'); res = {'size': SRC.stat().st_size, 'checks': {}, 'errors': []}
res['checks']['无本机路径'] = not re.search(r'(?:src|href|data-[a-z]+)=["\'](?:file:|[A-Za-z]:\\|[A-Za-z]:/)', txt)
res['checks']['无外链资源'] = not re.search(r'(?:src|href)=["\']https?://', txt)
res['checks']['协作章不渲染'] = not any(f'data-mod="{m}"' in txt for m in ('regatta', 'saving', 'guild', 'serverpack', 'cityfx')) and '协作' not in txt
ST = 'v=>({t:v.currentTime,p:v.paused,src:!!v.getAttribute("src"),h:v.getBoundingClientRect().height,w:v.getBoundingClientRect().width,vw:v.videoWidth,vh:v.videoHeight,poster:(v.poster||"").slice(0,11)})'

def autoplay_check(pg, mids, vw):
    out = {}
    for mid in mids:
        v = pg.locator(f'.ticket[data-mod="{mid}"] .vbox video')
        v.scroll_into_view_if_needed(); pg.evaluate(f'document.querySelector(\'.ticket[data-mod="{mid}"] .vbox video\').scrollIntoView({{block:"center"}})')
        a = None
        for _ in range(40):
            pg.wait_for_timeout(250); a = v.evaluate(ST)
            if a['t'] > 0.3 and not a['p']: break
        pg.wait_for_timeout(600); b = v.evaluate(ST)
        playing = (not b['p']) and b['t'] > a['t'] - 0.01 and b['t'] > 0.3
        v.evaluate('v=>v.pause()'); pg.wait_for_timeout(200); can_pause = v.evaluate('v=>v.paused'); v.evaluate('v=>v.play()')
        v.evaluate('v=>{const y=v.getBoundingClientRect().top+scrollY;scrollTo(0,y>4000?0:document.documentElement.scrollHeight)}'); pg.wait_for_timeout(700); c = v.evaluate(ST)
        out[mid] = {'autoplay': playing, 't': round(b['t'], 2), 'pausable': can_pause, 'scrolled_away_paused': c['p'], 'released': not c['src'],
                    'box': [round(b['w']), round(b['h'])], 'src': [b['vw'], b['vh']], 'poster': a['poster']}
    return out

with sync_playwright() as p:
    br = p.chromium.launch(headless=True, args=['--autoplay-policy=no-user-gesture-required'])
    pg = br.new_page(viewport={'width': 1440, 'height': 1000})
    reqs = []; pg.on('request', lambda r: reqs.append(r.url)); pg.on('pageerror', lambda e: res['errors'].append(str(e)))
    pg.goto(iso.as_uri(), wait_until='load', timeout=180000); pg.wait_for_timeout(800)
    res['checks']['首屏不解码视频'] = pg.evaluate('[...document.querySelectorAll(".vbox video")].filter(v=>v.getAttribute("src")).length') <= 3
    imgs = pg.evaluate('[...document.images].filter(i=>i.closest(".ticket")).map(i=>[i.src.slice(0,22),i.naturalWidth])')
    res['checks']['卡片图全内嵌且解码'] = all(s.startswith('data:image/') and w > 0 for s, w in imgs); res['card_images'] = len(imgs)
    res['cards'] = pg.locator('.ticket').count(); res['checks']['25张卡'] = res['cards'] == 25
    attrs = pg.evaluate('[...document.querySelectorAll(".vbox video")].map(v=>v.muted&&v.loop&&v.hasAttribute("playsinline")&&v.controls&&v.preload==="none")')
    res['checks']['视频muted+loop+playsinline+controls'] = all(attrs) and len(attrs) > 0
    mids = pg.evaluate('[...document.querySelectorAll(".ticket")].filter(t=>t.querySelector(".vbox video")).map(t=>t.dataset.mod)')
    d = autoplay_check(pg, mids, 1440); res['desktop'] = d
    res['checks']['桌面:每卡滚进自动播放'] = all(x['autoplay'] for x in d.values())
    res['checks']['桌面:可暂停'] = all(x['pausable'] for x in d.values())
    res['checks']['桌面:滚走暂停并释放'] = all(x['scrolled_away_paused'] and x['released'] for x in d.values())
    res['checks']['桌面:竖屏框高>=600'] = all(x['box'][1] >= 600 for x in d.values() if x['src'][1] > x['src'][0])
    res['checks']['桌面:框比例=源片'] = all(abs(x['box'][0] / x['box'][1] - x['src'][0] / x['src'][1]) < 0.03 for x in d.values() if x['src'][1])
    res['checks']['同时在播<=屏上可见'] = pg.evaluate('[...document.querySelectorAll(".vbox video")].filter(v=>!v.paused).length') <= 6
    # 截图卡：卡内切图 + 灯箱
    box = pg.locator('.ticket[data-mod="voyagesupport"] .cbox'); box.scroll_into_view_if_needed()
    c1 = box.locator('.count').inner_text(); box.locator('.cnav.next').click(); c2 = box.locator('.count').inner_text()
    box.locator('img').click(); pg.wait_for_timeout(300); lbon = pg.evaluate('document.getElementById("lb").classList.contains("on")')
    res['checks']['截图卡左右切+灯箱'] = c1 != c2 and lbon; pg.keyboard.press('Escape')
    pg.evaluate('scrollTo(0,0)'); pg.wait_for_timeout(500)
    pg.locator('.ticket[data-mod="flashsale"]').scroll_into_view_if_needed(); pg.wait_for_timeout(2500)
    pg.locator('.ticket[data-mod="flashsale"]').screenshot(path=str(OUT / '05_桌面_flashsale卡.png'))
    pg.evaluate('scrollTo(0,0)'); pg.wait_for_timeout(500); pg.screenshot(path=str(OUT / '01_桌面整页.png'), full_page=True)
    res['checks']['外部请求0'] = all(u.startswith(('file:', 'data:', 'blob:')) for u in reqs)
    m = br.new_page(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True); m.on('pageerror', lambda e: res['errors'].append('m:' + str(e)))
    m.goto(iso.as_uri(), wait_until='load', timeout=180000); m.wait_for_timeout(600)
    res['checks']['手机无横向滚动'] = m.evaluate('document.documentElement.scrollWidth') <= 390
    md = autoplay_check(m, [x for x in ('slot', 'coupon', 'box', 'flashsale') if x in mids], 390); res['mobile'] = md
    res['checks']['手机:滚进自动播放+滚走暂停'] = all(x['autoplay'] and x['scrolled_away_paused'] for x in md.values())
    res['checks']['手机:视频占满卡宽'] = all(x['box'][0] >= 300 for x in md.values())
    m.locator('.ticket[data-mod="coupon"]').scroll_into_view_if_needed(); m.wait_for_timeout(2500)
    m.locator('.ticket[data-mod="coupon"]').screenshot(path=str(OUT / '02_手机_coupon卡.png'))
    br.close()
res['pass'] = all(res['checks'].values()) and not res['errors']
(ROOT / 'HTML验收结果_v3.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps({k: res[k] for k in ('pass', 'checks', 'errors', 'size', 'cards')}, ensure_ascii=False))
print(json.dumps({k: (v['autoplay'], v['box'], v['src']) for k, v in res['desktop'].items()}, ensure_ascii=False))
