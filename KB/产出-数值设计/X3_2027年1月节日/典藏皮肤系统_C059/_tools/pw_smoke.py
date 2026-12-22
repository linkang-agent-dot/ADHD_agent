import os, sys, time, socket, subprocess, urllib.request
from playwright.sync_api import sync_playwright

case_dir = r'C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\典藏皮肤系统_C059'
demo_dir = os.path.join(case_dir, 'demo')
shots_dir = os.path.join(case_dir, 'shots_r1')
os.makedirs(shots_dir, exist_ok=True)

# Pick a guaranteed free local port
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind(('127.0.0.1', 0))
    port = s.getsockname()[1]
print('Using free port:', port)

# Start rangesrv.py
srv = subprocess.Popen(
    [sys.executable, os.path.join(case_dir, '_tools', 'rangesrv.py'), demo_dir, str(port)],
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
)

# Wait for server ready and verify it's OUR demo
url = f'http://127.0.0.1:{port}/index.html'
for _ in range(30):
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

errors = []
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='msedge', headless=True)
        page = browser.new_page(viewport={'width': 1366, 'height': 900}, device_scale_factor=2)
        page.on('pageerror', lambda e: errors.append(f'PAGEERROR: {e}'))
        page.on('console', lambda m: errors.append(f'CONSOLE_ERR: {m.text}') if m.type == 'error' else None)

        page.goto(url, wait_until='networkidle')
        page.wait_for_timeout(400)

        # Check broken images & horizontal overflow & forbidden words inside viewport
        audit = page.evaluate("""() => {
            const imgs = Array.from(document.querySelectorAll('img'));
            const broken = imgs.filter(i => i.offsetParent !== null && (!i.complete || i.naturalWidth === 0)).map(i => i.getAttribute('src'));
            const vp = document.getElementById('gameViewport');
            const vpText = vp ? vp.innerText : '';
            const fullText = document.body.innerText || '';
            const forbidAll = ['终版','全闭环','0 缺陷','0缺陷','实测','通过','{0}'].filter(w => fullText.includes(w));
            const forbidVp = ['占位','测试','demo','Demo','验证'].filter(w => vpText.includes(w));
            const longIds = (vpText.match(/\\d{5,}/g) || []);
            const overflowX = document.documentElement.scrollWidth > window.innerWidth;
            return { broken, forbidAll, forbidVp, longIds, overflowX, scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth };
        }""")
        print('AUDIT_INITIAL:', audit)

        vp = page.locator('#gameViewport')
        def shot_vp(fname):
            box = vp.bounding_box()
            page.screenshot(path=os.path.join(shots_dir, fname), clip=box, animations='disabled')

        # 1. 首屏：0/4 初始空态（整页 + 视口）
        page.screenshot(path=os.path.join(shots_dir, '01_整页_首屏空态0_4.png'), animations='disabled')
        shot_vp('02_首屏_0_4空态.png')

        # 2. 试穿切换：切第 2 款冰蓝 + 近景 + 切姿势
        page.locator('[data-pick="v2"]').click()
        page.wait_for_timeout(200)
        page.locator('#btnSwitchPose').click()
        page.locator('#btnCamClose').click()
        page.wait_for_timeout(420)
        shot_vp('03_试穿_冰蓝近景切姿势.png')
        page.locator('#btnCamWide').click()
        page.wait_for_timeout(380)

        # 3. 打开自选礼盒弹窗
        page.locator('#btnMainAction').click()
        page.wait_for_timeout(250)
        shot_vp('04_弹窗_典藏自选礼盒.png')
        page.locator('#btnConfirmSelect').click()
        page.wait_for_timeout(300)

        # 4. 拿到第 2 款，验证串联 2/4 解锁并切回第 1 款（冰蓝）看「共饮」亮起
        page.locator('#simGetNext').click()
        page.wait_for_timeout(300)
        page.locator('[data-pick="v2"]').click()
        page.wait_for_timeout(250)
        shot_vp('05_串联_2_4共饮点亮对已有款生效.png')

        # 5. 点亮起的共饮互动，看俱乐部互动预览弹窗
        page.locator('[data-syn="drink"]').click()
        page.wait_for_timeout(250)
        shot_vp('06_弹窗_俱乐部共饮互动预览.png')
        page.locator('#btnClubBack').click()
        page.wait_for_timeout(200)

        # 6. 打开典藏收集进度弹窗（2/4 状态）
        page.locator('#btnOpenProgressModal').click()
        page.wait_for_timeout(250)
        shot_vp('07_弹窗_典藏收集进度2_4.png')
        page.locator('#btnCloseModal').click()
        page.wait_for_timeout(200)

        # 7. 一键集齐 4/4 并领取私密皮
        page.locator('#simFillAll').click()
        page.wait_for_timeout(250)
        shot_vp('08_弹窗_集齐4_4可领私密皮.png')
        page.locator('#btnModalClaimPri').click()
        page.wait_for_timeout(350)
        shot_vp('09_私密皮_解锁并穿戴.png')

        # 8. 模拟重复获得 -> 转化典藏星尘弹窗
        page.locator('#simDuplicate').click()
        page.wait_for_timeout(250)
        shot_vp('10_弹窗_重复获得转典藏星尘.png')
        page.locator('#btnDupOk').click()
        page.wait_for_timeout(200)

        # 9. 切换至现役至尊对照 + 至尊套装 0/3 弹窗
        page.locator('#simCompareSupreme').click()
        page.wait_for_timeout(300)
        shot_vp('11_对照_现役至尊同屏对比.png')
        page.locator('#btnOpenSupremeModal').click()
        page.wait_for_timeout(250)
        shot_vp('12_弹窗_现役至尊套装0_3对照.png')
        page.locator('#btnCloseModal').click()
        page.wait_for_timeout(200)

        # 10. 账号层典藏系列总览页
        page.locator('#btnOpenOverview').click()
        page.wait_for_timeout(250)
        shot_vp('13_总览_账号层多期系列墙.png')

        # 11. 切第 3 期凌霜（3 款可配演示）+ 打开凌霜 3 款进度弹窗验证不丢档
        page.locator('[data-enter-series="2"]').click()
        page.wait_for_timeout(300)
        shot_vp('14_多期复用_凌霜3款全集齐.png')
        page.locator('#btnOpenProgressModal').click()
        page.wait_for_timeout(250)
        shot_vp('15_弹窗_凌霜3款收集进度不丢档.png')
        page.locator('#btnCloseModal').click()
        page.wait_for_timeout(200)

        # 12. 切回第 1 期，验证方案对照开关：平铺 4 卡 + 路线 B 专属动作/视角
        page.locator('#btnOpenOverview').click()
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
        shot_vp('18_弹窗_路线B演出预览.png')
        page.locator('#btnClubBack').click()
        page.wait_for_timeout(200)
        page.locator('#toggleSynergyMode [data-val="club"]').click()
        page.wait_for_timeout(200)

        # 13. 响应式断点检查（375 / 768）
        for w in (375, 768):
            page.set_viewport_size({'width': w, 'height': 840})
            page.wait_for_timeout(200)
            ov = page.evaluate("() => ({ w: window.innerWidth, sw: document.documentElement.scrollWidth, overflow: document.documentElement.scrollWidth > window.innerWidth })")
            print(f'BREAKPOINT_{w}:', ov)

        browser.close()
finally:
    srv.terminate()
    try:
        srv.wait(timeout=3)
    except Exception:
        srv.kill()

print('ERRORS:', errors)
if errors:
    sys.exit(1)
