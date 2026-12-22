import os, sys, time, socket, subprocess, urllib.request, json, re
from playwright.sync_api import sync_playwright

case_dir = r'C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\典藏皮肤系统_C059'
demo_dir = os.path.join(case_dir, 'demo')
shots_dir = os.path.join(case_dir, 'shots_r2')
os.makedirs(shots_dir, exist_ok=True)

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind(('127.0.0.1', 0))
    port = s.getsockname()[1]
assert port != 8765
print('Using free port:', port)

srv = subprocess.Popen(
    [sys.executable, os.path.join(case_dir, '_tools', 'rangesrv.py'), demo_dir, str(port)],
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
)

url = f'http://127.0.0.1:{port}/index.html'
for _ in range(40):
    try:
        with urllib.request.urlopen(url, timeout=1) as r:
            body = r.read().decode('utf-8', errors='ignore')
            if r.status == 200 and 'X3 典藏皮肤系统' in body:
                break
    except Exception:
        time.sleep(0.2)
else:
    srv.kill()
    raise RuntimeError('Server did not serve C059 demo!')

FORBID_ALL = ['终版', '全闭环', '0 缺陷', '0缺陷', '实测', '通过', '{0}', 'TODO', 'xxx']
FORBID_VP = ['占位', '测试', 'Demo', 'demo', '验证', '原件', '九宫', 'Prefab', 'UIHero']

errors = []
geo_report = {}

def check_audit(page, tag):
    a = page.evaluate("""([forbidAll, forbidVp]) => {
        const imgs = Array.from(document.querySelectorAll('img'));
        const broken = imgs.filter(i => i.offsetParent !== null && (!i.complete || i.naturalWidth === 0)).map(i => i.getAttribute('src'));
        const vp = document.getElementById('gameViewport');
        const vpText = vp ? vp.innerText : '';
        const fullText = document.body.innerText || '';
        const hitAll = forbidAll.filter(w => fullText.includes(w));
        const hitVp = forbidVp.filter(w => vpText.includes(w));
        const longIds = (vpText.match(/\\d{5,}/g) || []);
        const overflowX = document.documentElement.scrollWidth > window.innerWidth;
        return { broken, hitAll, hitVp, longIds, overflowX, sw: document.documentElement.scrollWidth, iw: window.innerWidth };
    }""", [FORBID_ALL, FORBID_VP])
    if a['broken'] or a['hitAll'] or a['hitVp'] or a['longIds'] or a['overflowX']:
        errors.append(f'AUDIT_FAIL [{tag}]: {a}')
    return a

def check_geometry(page, label):
    g = page.evaluate("""() => {
        const rect = (sel) => {
            const e = document.querySelector(sel);
            if (!e) return null;
            const b = e.getBoundingClientRect();
            return { x: Math.round(b.x), y: Math.round(b.y), r: Math.round(b.right), b: Math.round(b.bottom), w: Math.round(b.width), h: Math.round(b.height) };
        };
        const hitTest = (sel) => {
            const e = document.querySelector(sel);
            if (!e) return 'MISSING';
            e.scrollIntoView({ behavior: 'instant', block: 'center', inline: 'center' });
            const b = e.getBoundingClientRect();
            const top = document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2);
            return top ? (top === e || e.contains(top) ? 'OK' : `BLOCKED_BY:${top.id || top.className}`) : 'OUT_OF_VIEW';
        };
        const safe = rect('#stageSafeArea');
        const bot = rect('#stageBottomZone');
        const syn = rect('#synergyBar');
        const rail = rect('#chromaRail');
        const leftE = rect('#leftEntries');
        const pose = rect('#poseControls');
        const sw = rect('#btnSwitchPose');
        return {
            safe, bot, syn, rail, leftE, pose, sw,
            hitSwitchPose: hitTest('#btnSwitchPose'),
            hitCamWide: hitTest('#btnCamWide'),
            hitCamClose: hitTest('#btnCamClose'),
            railOverflowSafe: (rail && safe) ? (rail.b > safe.b + 1) : false,
            railOverlapBot: (rail && bot) ? (rail.b > bot.y + 1) : false,
            poseOverlapBot: (pose && bot) ? (pose.b > bot.y + 1) : false,
            leftOverlapPose: (leftE && pose) ? (leftE.b > pose.y + 1) : false,
        };
    }""")
    geo_report[label] = g
    for k in ('hitSwitchPose', 'hitCamWide', 'hitCamClose'):
        if g[k] != 'OK':
            errors.append(f'GEO_HIT_FAIL [{label}] {k}={g[k]}')
    for k in ('railOverflowSafe', 'railOverlapBot', 'poseOverlapBot', 'leftOverlapPose'):
        if g[k]:
            errors.append(f'GEO_OVERLAP [{label}] {k}=True | {g}')
    return g

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='msedge', headless=True)

        # ===== A. Desktop 1366x900 @2x full workflow shots =====
        ctx = browser.new_context(viewport={'width': 1366, 'height': 900}, device_scale_factor=2)
        page = ctx.new_page()
        page.on('pageerror', lambda e: errors.append(f'PAGEERROR: {e}'))
        page.on('console', lambda m: errors.append(f'CONSOLE_ERR: {m.text}') if m.type == 'error' else None)
        page.on('requestfailed', lambda r: errors.append(f'REQFAIL: {r.url}'))

        page.goto(url, wait_until='networkidle')
        page.wait_for_timeout(450)
        check_audit(page, 'd1366_init')
        check_geometry(page, 'd1366')

        def shot_vp(fname):
            bb = page.evaluate("()=>{const b=document.getElementById('gameViewport').getBoundingClientRect();return {x:b.x+scrollX,y:b.y+scrollY,width:b.width,height:b.height}}")
            page.screenshot(path=os.path.join(shots_dir, fname), clip=bb, full_page=True, animations='disabled')

        # 01-02 首屏
        page.screenshot(path=os.path.join(shots_dir, '01_整页_首屏空态0_4.png'), animations='disabled')
        shot_vp('02_首屏_0_4空态.png')

        # 03 试穿：冰蓝 + 近景 + 切姿势
        page.locator('[data-pick="v2"]').click()
        page.wait_for_timeout(200)
        page.locator('#btnSwitchPose').click()
        page.locator('#btnCamClose').click()
        page.wait_for_timeout(420)
        shot_vp('03_试穿_冰蓝近景切姿势.png')
        page.locator('#btnCamWide').click()
        page.wait_for_timeout(380)

        # 04 自选礼盒
        page.locator('#btnMainAction').click()
        page.wait_for_timeout(250)
        shot_vp('04_弹窗_典藏自选礼盒.png')
        page.locator('#btnConfirmSelect').click()
        page.wait_for_timeout(300)

        # 05 2/4 串联点亮（切回第1款验证全款生效）
        page.locator('#simGetNext').click()
        page.wait_for_timeout(300)
        page.locator('[data-pick="v2"]').click()
        page.wait_for_timeout(250)
        shot_vp('05_串联_2_4共饮点亮对已有款生效.png')

        # 06 俱乐部整页预览
        page.locator('[data-syn="drink"]').click()
        page.wait_for_timeout(250)
        shot_vp('06_整页_俱乐部共饮互动预览.png')
        page.locator('#btnClubBack').click()
        page.wait_for_timeout(200)

        # 07 进度弹窗 2/4
        page.locator('#btnOpenProgressModal').click()
        page.wait_for_timeout(250)
        shot_vp('07_弹窗_典藏收集进度2_4.png')
        page.locator('#btnCloseModal').click()
        page.wait_for_timeout(200)

        # 08-09 集齐 4/4 并领取私密皮
        page.locator('#simFillAll').click()
        page.wait_for_timeout(250)
        shot_vp('08_弹窗_集齐4_4可领私密皮.png')
        page.locator('#btnModalClaimPri').click()
        page.wait_for_timeout(350)
        shot_vp('09_私密皮_解锁并穿戴.png')

        # 10 重复获得转星尘
        page.locator('#simDuplicate').click()
        page.wait_for_timeout(250)
        shot_vp('10_弹窗_重复获得转典藏星尘.png')
        page.locator('#btnDupOk').click()
        page.wait_for_timeout(200)

        # 11a-11b-12 现役至尊单卡双胶囊（至尊态 + 切传说态 + 0/3 弹窗）
        page.locator('#simCompareSupreme').click()
        page.wait_for_timeout(300)
        shot_vp('11a_对照_现役至尊单卡胶囊_至尊态.png')
        page.locator('#btnAdvLegend').click()
        page.wait_for_timeout(250)
        shot_vp('11b_对照_现役至尊单卡胶囊_传说态.png')
        page.locator('#btnAdvSupreme').click()
        page.wait_for_timeout(250)
        page.locator('#btnOpenSupremeModal').click()
        page.wait_for_timeout(250)
        shot_vp('12_弹窗_现役至尊套装0_3对照.png')
        page.locator('#btnCloseModal').click()
        page.wait_for_timeout(200)

        # 13 账号层典藏系列总览（原生 sup_row + sup_bar）
        page.locator('#btnOpenOverview').click()
        page.wait_for_timeout(250)
        shot_vp('13_总览_账号层多期系列墙.png')

        # 14-15 第3期夜玫瑰（3款可配 + 真私密皮）
        page.locator('[data-enter-series="2"]').click()
        page.wait_for_timeout(300)
        shot_vp('14_多期复用_夜玫瑰3款全集齐.png')
        page.locator('#btnOpenProgressModal').click()
        page.wait_for_timeout(250)
        shot_vp('15_弹窗_夜玫瑰3款收集进度.png')
        page.locator('#btnCloseModal').click()
        page.wait_for_timeout(200)

        # 16-18 平铺4卡 + 路线B + 路线B演出整页
        page.locator('#btnBottomReturn').click()
        page.wait_for_timeout(200)
        page.locator('[data-enter-series="0"]').click()
        page.wait_for_timeout(250)
        page.locator('#toggleListMode [data-val="flat"]').click()
        page.wait_for_timeout(220)
        shot_vp('16_对照_平铺4卡列表.png')
        page.locator('#toggleListMode [data-val="series"]').click()
        page.locator('#toggleSynergyMode [data-val="action"]').click()
        page.wait_for_timeout(220)
        shot_vp('17_对照_路线B专属动作视角.png')
        page.locator('[data-syn="act"]').click()
        page.wait_for_timeout(250)
        shot_vp('18_整页_路线B演出预览.png')
        page.locator('#btnClubBack').click()
        page.wait_for_timeout(200)
        page.locator('#toggleSynergyMode [data-val="club"]').click()
        ctx.close()

        # ===== B. 4-profile strict check (1920, 1280, mP 412x915, mL 915x412, m375) =====
        profiles = [
            ('d1920', dict(viewport={'width': 1920, 'height': 1080}, device_scale_factor=1)),
            ('d1280', dict(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)),
            ('mP412', dict(viewport={'width': 412, 'height': 915}, device_scale_factor=2.625, is_mobile=True, has_touch=True)),
            ('mL915', dict(viewport={'width': 915, 'height': 412}, device_scale_factor=2.625, is_mobile=True, has_touch=True)),
            ('m375',  dict(viewport={'width': 375, 'height': 840}, device_scale_factor=2, is_mobile=True, has_touch=True)),
        ]
        for pname, pcfg in profiles:
            c = browser.new_context(**pcfg)
            pg = c.new_page()
            pg.on('pageerror', lambda e, n=pname: errors.append(f'[{n}] PAGEERROR: {e}'))
            pg.on('console', lambda m, n=pname: errors.append(f'[{n}] CONSOLE_ERR: {m.text}') if m.type == 'error' else None)
            pg.on('requestfailed', lambda r, n=pname: errors.append(f'[{n}] REQFAIL: {r.url}'))
            pg.goto(url, wait_until='networkidle')
            pg.wait_for_timeout(450)
            check_audit(pg, pname)
            check_geometry(pg, pname)

            # Real click test on #btnSwitchPose without force!
            try:
                pg.locator('#btnSwitchPose').click(timeout=2500)
                pg.wait_for_timeout(150)
                txt = pg.locator('#btnSwitchPose').inner_text()
                if '2/2' not in txt:
                    errors.append(f'[{pname}] btnSwitchPose did not toggle: {txt}')
            except Exception as ex:
                errors.append(f'[{pname}] btnSwitchPose CLICK BLOCKED: {ex}')

            if pname == 'mP412':
                bb = pg.evaluate("()=>{const b=document.getElementById('gameViewport').getBoundingClientRect();return {x:b.x+scrollX,y:b.y+scrollY,width:b.width,height:b.height}}")
                pg.screenshot(path=os.path.join(shots_dir, '19_手机竖屏412_首屏与切姿势.png'), clip=bb, full_page=True, animations='disabled')
                pg.locator('#btnOpenProgressModal').click()
                pg.wait_for_timeout(250)
                pg.screenshot(path=os.path.join(shots_dir, '20_手机竖屏412_进度弹窗.png'), clip=bb, full_page=True, animations='disabled')
                pg.locator('#btnCloseModal').click()
                pg.wait_for_timeout(200)
                pg.locator('#simCompareSupreme').click()
                pg.wait_for_timeout(250)
                pg.screenshot(path=os.path.join(shots_dir, '21_手机竖屏412_至尊双胶囊对照.png'), clip=bb, full_page=True, animations='disabled')
            c.close()

        browser.close()
finally:
    srv.terminate()
    try:
        srv.wait(timeout=3)
    except Exception:
        srv.kill()

json.dump(geo_report, open(os.path.join(shots_dir, '_geo_report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('GEO_SUMMARY:')
for k, v in geo_report.items():
    print(f'  {k}: hitPose={v["hitSwitchPose"]} railOverSafe={v["railOverflowSafe"]} railOverBot={v["railOverlapBot"]} poseOverBot={v["poseOverlapBot"]} leftOverPose={v["leftOverlapPose"]}')
print('ERRORS:', errors)
if errors:
    sys.exit(1)
