import os, sys, time, socket, subprocess, urllib.request, json, re
from playwright.sync_api import sync_playwright
case=r'C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\典藏皮肤系统_C059'
demo=os.path.join(case,'demo'); srvpy=os.path.join(case,'_tools','rangesrv.py')
out=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'shots')
with socket.socket() as s: s.bind(('127.0.0.1',0)); port=s.getsockname()[1]
assert port!=8765
srv=subprocess.Popen([sys.executable,srvpy,demo,str(port)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
url=f'http://127.0.0.1:{port}/index.html'
for _ in range(50):
    try: urllib.request.urlopen(url,timeout=1); break
    except Exception: time.sleep(0.2)
PROFILES={'d1920':dict(viewport={'width':1920,'height':1080},device_scale_factor=1),
 'd1280':dict(viewport={'width':1280,'height':720},device_scale_factor=1),
 'mP':dict(viewport={'width':412,'height':915},device_scale_factor=2.625,is_mobile=True,has_touch=True),
 'mL':dict(viewport={'width':915,'height':412},device_scale_factor=2.625,is_mobile=True,has_touch=True)}
only=sys.argv[1:] or list(PROFILES)
FORBID=['通过','终版','全闭环','0 缺陷','0缺陷','验证','实测','{0}','测试','TODO','xxx','盲测','P0','零缺陷']
STEPS=[('shotfull','00_fullpage'),('shot','01_首屏0of4'),
 ('click','[data-pick="v2"]'),('click','#btnSwitchPose'),('click','#btnCamClose'),('wait',400),('shot','02_试穿近景切姿势'),('click','#btnCamWide'),
 ('click','#btnMainAction'),('shot','03_弹窗_自选礼盒'),('click','#btnConfirmSelect'),
 ('click','#simGetNext'),('click','[data-pick="v2"]'),('shot','04_串联2of4'),
 ('click','[data-syn="drink"]'),('shot','05_弹窗_共饮预览'),('click','#btnClubBack'),
 ('click','#btnOpenProgressModal'),('shot','06_弹窗_进度2of4'),('click','#btnCloseModal'),
 ('click','#simFillAll'),('shot','07_弹窗_集齐4of4'),('click','#btnModalClaimPri'),('wait',300),('shot','08_私密皮穿戴'),
 ('click','#simDuplicate'),('shot','09_弹窗_重复转星尘'),('click','#btnDupOk'),
 ('click','#simCompareSupreme'),('shot','10_至尊对照'),('click','#btnAdvLegend'),('shot','10b_至尊对照_传说态'),('click','#btnAdvSupreme'),('click','#btnOpenSupremeModal'),('shot','11_弹窗_至尊0of3'),('click','#btnCloseModal'),
 ('click','#btnOpenOverview'),('shot','12_总览'),
 ('click','[data-enter-series="2"]'),('shot','13_凌霜3款'),('click','#btnOpenProgressModal'),('shot','14_弹窗_凌霜进度'),('click','#btnCloseModal'),
 ('click','#btnOpenOverview'),('click','[data-enter-series="0"]'),
 ('click','#toggleListMode [data-val="flat"]'),('shot','15_平铺4卡'),
 ('click','#toggleListMode [data-val="series"]'),('click','#toggleSynergyMode [data-val="action"]'),('shot','16_路线B'),
 ('click','[data-syn="act"]'),('shot','17_弹窗_路线B演出'),('click','#btnClubBack'),('click','#toggleSynergyMode [data-val="club"]'),
 ('tab','decisions'),('tab','refs'),('tab','scope')]
report={}
try:
  with sync_playwright() as p:
    br=p.chromium.launch(channel='msedge',headless=True)
    for name in only:
        ctx=br.new_context(**PROFILES[name]); pg=ctx.new_page(); errs=[]; rec={'steps':[],'blocked':[],'missing':[]}
        pg.on('pageerror',lambda e: errs.append('PAGEERR '+str(e)))
        pg.on('console',lambda m: errs.append('CONSOLE '+m.text) if m.type=='error' else None)
        pg.on('requestfailed',lambda r: errs.append('REQFAIL '+r.url))
        pg.goto(url,wait_until='networkidle'); pg.wait_for_timeout(600)
        vp=pg.locator('#gameViewport')
        def audit(tag):
            a=pg.evaluate("""(F)=>{const t=document.body.innerText;const v=document.getElementById('gameViewport').innerText;
              const imgs=[...document.querySelectorAll('img')].filter(i=>i.offsetParent&&(!i.complete||i.naturalWidth===0)).map(i=>i.src);
              return {ox:document.documentElement.scrollWidth>window.innerWidth, sw:document.documentElement.scrollWidth, iw:window.innerWidth,
                forbid:F.filter(w=>t.includes(w)), vpForbid:['占位','Demo','demo','原件','九宫','Prefab','UIHero'].filter(w=>v.includes(w)),
                ids:(v.match(/\\d{5,}/g)||[]), broken:imgs}}""",FORBID)
            rec['steps'].append((tag,a))
        for kind,arg in STEPS:
            try:
                if kind=='shotfull': pg.screenshot(path=os.path.join(out,f'{name}_{arg}.png'),full_page=True); audit(arg)
                elif kind=='shot':
                    bb=pg.evaluate("()=>{const b=document.getElementById('gameViewport').getBoundingClientRect();return {x:b.x+scrollX,y:b.y+scrollY,width:b.width,height:b.height}}")
                    pg.screenshot(path=os.path.join(out,f'{name}_{arg}.png'),clip=bb,full_page=True); audit(arg)
                elif kind=='wait': pg.wait_for_timeout(arg)
                elif kind=='tab':
                    pg.locator(f'.rtab[data-tab="{arg}"]').click(timeout=3000); pg.wait_for_timeout(200)
                    pg.screenshot(path=os.path.join(out,f'{name}_20_tab_{arg}.png'))
                elif kind=='click':
                    loc=pg.locator(arg)
                    if not loc.count(): rec['missing'].append(arg); continue
                    try: loc.first.click(timeout=2500)
                    except Exception as e:
                        m=re.search(r'<[^\n]*intercepts pointer events', str(e))
                        rec['blocked'].append((arg, m.group(0)[:200] if m else str(e)[:160]))
                        if loc.count(): loc.first.dispatch_event('click',timeout=3000)
                    pg.wait_for_timeout(320)
            except Exception as e:
                rec.setdefault('stepErr',[]).append((kind,arg,str(e)[:200]))
        rec['errors']=errs; report[name]=rec; ctx.close()
    br.close()
finally:
    srv.terminate()
json.dump(report,open(os.path.join(out,'_audit.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
for n,r in report.items():
    print('==',n,'errors',r['errors'],'\n  BLOCKED',r['blocked'],'\n  MISSING',r['missing'],'\n  STEPERR',r.get('stepErr'))
    bad=[(t,a) for t,a in r['steps'] if a['ox'] or a['forbid'] or a['vpForbid'] or a['ids'] or a['broken']]
    for t,a in bad[:6]: print('  ',t,a)
