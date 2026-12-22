# C008 超级全垒打 · T0034 返工全状态 Playwright (msedge) 冒烟与修复取证脚本
import asyncio, json, pathlib, re, subprocess, sys, time
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw

CASE_DIR = pathlib.Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\超级全垒打_C008')
DEMO_DIR = CASE_DIR / 'demo'
OUT_DIR = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else (CASE_DIR / 'shots_r5')
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8846
OUT_DIR.mkdir(parents=True, exist_ok=True)

FORBIDDEN = ['通过', '终版', '全闭环', '0 缺陷', '0缺陷', '验证', '实测', '定稿', '独立盲测', '无阻塞差异']


async def run():
    srv = subprocess.Popen(
        [sys.executable, str(CASE_DIR / '_tools' / 'rangesrv.py'), str(DEMO_DIR), str(PORT)],
        stdout=subprocess.DEVNULL, stderr=subprocess.PIPE
    )
    time.sleep(0.9)
    if srv.poll() is not None:
        raise RuntimeError(f'rangesrv failed on port {PORT}: {srv.stderr.read().decode("utf-8", "ignore")}')

    errors = []
    report = {
        'errors': errors,
        'overflows': {},
        'forbidden_hits': [],
        'long_digit_hits': [],
        'checks': {},
        'shots': []
    }
    try:
        raw_html = (DEMO_DIR / 'index.html').read_text(encoding='utf-8')
        vis = re.sub(r'<script[\s\S]*?</script>', '', raw_html)
        vis = re.sub(r'<style[\s\S]*?</style>', '', vis)
        vis_txt = re.sub(r'<[^>]+>', ' ', vis)
        for w in FORBIDDEN:
            if w in vis_txt:
                report['forbidden_hits'].append(w)
        report['long_digit_hits'] = re.findall(r'(?<![\d,.])\d{5,}(?![\d,.])', vis_txt)

        async with async_playwright() as p:
            browser = await p.chromium.launch(
                channel='msedge',
                headless=True,
                args=['--autoplay-policy=no-user-gesture-required']
            )

            # 1. Responsive & DPR checks (incl. 432x960@2.5x, 960x432 landscape, 432x960 clean=1)
            viewports = [
                (375, 812, 2.0),
                (432, 960, 2.5),
                (960, 432, 1.0),
                (1280, 720, 1.0),
                (1920, 1080, 1.0),
            ]
            for vw, vh, dpr in viewports:
                ctx_b = await browser.new_context(viewport={'width': vw, 'height': vh}, device_scale_factor=dpr)
                pg = await ctx_b.new_page()
                pg.on('pageerror', lambda e, v=vw: errors.append(f'pageerror({v}): {e}'))
                pg.on('console', lambda m, v=vw: errors.append(f'console({v}): {m.text}') if m.type == 'error' else None)
                await pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='networkidle')
                await pg.evaluate('localStorage.clear()')
                await pg.reload(wait_until='networkidle')
                await pg.wait_for_timeout(500)
                ov = await pg.evaluate('document.documentElement.scrollWidth > window.innerWidth + 1')
                report['overflows'][f'{vw}x{vh}@{dpr}x'] = ov

                if vw == 432 and vh == 960:
                    # 2.5x DPR main screen + Mode C native pose buttons + Close-up feathered edge + 2.5x Settlement banner seam check
                    fp = OUT_DIR / '01_m20x9p_idle_dpr25.png'
                    await pg.screenshot(path=str(fp))
                    report['shots'].append(str(fp))

                    # Close-up showcase at 2.5x DPR (verify S-1 feathered bottom)
                    await pg.click('#btnCloseup')
                    await pg.wait_for_timeout(350)
                    fp_cu = OUT_DIR / '02_m20x9p_closeup_dpr25.png'
                    await pg.screenshot(path=str(fp_cu))
                    report['shots'].append(str(fp_cu))
                    await pg.click('#btnCloseup')
                    await pg.wait_for_timeout(200)

                    # Mode C pose buttons at 2.5x DPR (verify B-1 X3 native buttons + bounding box size)
                    await pg.evaluate('window.__homerun.setMode("C", true)')
                    await pg.wait_for_timeout(250)
                    await pg.click('.pose-btn[data-pose="2"]')
                    await pg.wait_for_timeout(250)
                    pose_info = await pg.evaluate('''() => {
                        return Array.from(document.querySelectorAll('.pose-btn')).map(b => {
                            const r = b.getBoundingClientRect();
                            const cs = getComputedStyle(b);
                            return { text: b.textContent.trim(), active: b.classList.contains('active'), w: Math.round(r.width), h: Math.round(r.height), bgImg: cs.backgroundImage, borderImg: cs.borderImageSource };
                        });
                    }''')
                    report['checks']['pose_buttons_432'] = pose_info
                    fp_c = OUT_DIR / '03_m20x9p_modeC_pose_dpr25.png'
                    await pg.screenshot(path=str(fp_c))
                    report['shots'].append(str(fp_c))

                    # Trigger realistic 10th-hit Pity Moon settlement at 2.5x DPR (verify S-4 merged banner & realistic pity state)
                    await pg.evaluate('''() => {
                        window.__homerun.setMode("A", true);
                        window.__homerun.setState({ hits: 9, misses: 9, gemBal: 4100, goldBal: 1780, claimed: [0, 1], history: [] });
                    }''')
                    await pg.wait_for_timeout(200)
                    banner_merged = await pg.evaluate('document.body.classList.contains("banner-merged")')
                    report['checks']['banner_merged_432'] = banner_merged
                    await pg.evaluate('window.__homerun.enterHighFiveDemo(4)')
                    await pg.wait_for_timeout(250)
                    await pg.click('#btnHighFive')
                    await pg.wait_for_timeout(850)
                    fp_settle = OUT_DIR / '04_m20x9p_settle_moon_dpr25.png'
                    await pg.screenshot(path=str(fp_settle))
                    report['shots'].append(str(fp_settle))
                    await pg.click('#modalClose')
                    await pg.wait_for_timeout(200)

                    # Clean mode at 432x960 mobile viewport (verify S-5 no right crop)
                    await pg.goto(f'http://127.0.0.1:{PORT}/index.html?clean=1', wait_until='networkidle')
                    await pg.wait_for_timeout(450)
                    clean_box = await pg.evaluate('''() => {
                        const r = document.getElementById('phone').getBoundingClientRect();
                        return { vw: window.innerWidth, vh: window.innerHeight, pw: Math.round(r.width), ph: Math.round(r.height), right: Math.round(r.right), scrollW: document.documentElement.scrollWidth };
                    }''')
                    report['checks']['clean_432'] = clean_box
                    fp_cl = OUT_DIR / '05_m20x9p_clean_432.png'
                    await pg.screenshot(path=str(fp_cl))
                    report['shots'].append(str(fp_cl))

                elif vw == 960 and vh == 432:
                    # Landscape 960x432 check (verify S-5 compact switcher & full buy zone visible)
                    land_info = await pg.evaluate('''() => {
                        const phoneR = document.getElementById('phone').getBoundingClientRect();
                        const buyR = document.getElementById('btnBuy').getBoundingClientRect();
                        const barR = document.querySelector('.mode-shell-bar').getBoundingClientRect();
                        return {
                            vh: window.innerHeight,
                            barH: Math.round(barR.height),
                            phoneBottom: Math.round(phoneR.bottom),
                            buyBottom: Math.round(buyR.bottom)
                        };
                    }''')
                    report['checks']['landscape_960x432'] = land_info
                    fp_l = OUT_DIR / '06_landscape_960x432.png'
                    await pg.screenshot(path=str(fp_l))
                    report['shots'].append(str(fp_l))

                elif vw == 1920 and vh == 1080:
                    await pg.click('.rv-tabs button[data-rv="assets"]')
                    await pg.wait_for_timeout(200)
                    fp_a = OUT_DIR / '07_desktop_1920_assets.png'
                    await pg.screenshot(path=str(fp_a))
                    report['shots'].append(str(fp_a))

                await ctx_b.close()

            # 2. Clean 540x960 Functional & Terminology & Timing Checks
            pg = await browser.new_page(viewport={'width': 540, 'height': 960})
            pg.on('pageerror', lambda e: errors.append(f'pageerror(clean): {e}'))
            pg.on('console', lambda m: errors.append(f'console(clean): {m.text}') if m.type == 'error' else None)
            await pg.goto(f'http://127.0.0.1:{PORT}/index.html?clean=1&mode=A', wait_until='networkidle')
            await pg.evaluate('localStorage.clear()')
            await pg.reload(wait_until='networkidle')
            await pg.wait_for_timeout(600)

            async def snap(name):
                fp = OUT_DIR / name
                await pg.screenshot(path=str(fp))
                report['shots'].append(str(fp))
                print('shot:', fp.name)

            # Empty record modal check
            await pg.click('#btnRecord')
            await pg.wait_for_timeout(220)
            await snap('16a_record_empty.png')
            await pg.click('#modalClose')
            await pg.wait_for_timeout(180)

            # Mode A: Blue tier (tier=1, x2) high-five -> check copy & emote position (verify B-2b & S-2)
            await pg.evaluate('window.__homerun.enterHighFiveDemo(1)')
            await pg.wait_for_timeout(320)
            hf_blue_txt = await pg.evaluate('({ sub: document.getElementById("highFiveTimer").textContent, bubble: document.getElementById("heroBubble").textContent })')
            report['checks']['highfive_blue_tier1'] = hf_blue_txt
            await snap('08_modeA_highfive_blue_x2.png')
            await pg.click('#btnHighFive')
            await pg.wait_for_timeout(850)
            await snap('09_modeA_settle_blue_x2.png')
            await pg.click('#modalClose')
            await pg.wait_for_timeout(200)

            # Mode A: Gold tier (tier=3, x5) high-five -> check copy
            await pg.evaluate('window.__homerun.enterHighFiveDemo(3)')
            await pg.wait_for_timeout(320)
            hf_gold_txt = await pg.evaluate('({ sub: document.getElementById("highFiveTimer").textContent, bubble: document.getElementById("heroBubble").textContent })')
            report['checks']['highfive_gold_tier3'] = hf_gold_txt
            await snap('10_modeA_highfive_gold_x5.png')
            await pg.click('#btnHighFive')
            await pg.wait_for_timeout(850)
            await pg.click('#modalClose')
            await pg.wait_for_timeout(200)

            # Mode A: Red tier (tier=4, x10) high-five -> check copy
            await pg.evaluate('window.__homerun.enterHighFiveDemo(4)')
            await pg.wait_for_timeout(320)
            hf_red_txt = await pg.evaluate('({ sub: document.getElementById("highFiveTimer").textContent, bubble: document.getElementById("heroBubble").textContent })')
            report['checks']['highfive_red_tier4'] = hf_red_txt
            await snap('11_modeA_highfive_red_x10.png')
            await pg.click('#btnHighFive')
            await pg.wait_for_timeout(850)
            await pg.click('#modalClose')
            await pg.wait_for_timeout(200)

            # Mode B: Cheer 3 taps -> verify copy has NO '×3' (B-2a), then Sweet-Spot -> Cut-In -> PiP strictly sequential (S-3)
            await pg.evaluate('window.__homerun.setMode("B", true)')
            await pg.wait_for_timeout(200)
            await pg.click('#btnBuy')
            await pg.wait_for_timeout(300)
            for _ in range(3):
                await pg.click('#stageActionCatcher')
                await pg.wait_for_timeout(100)
            cheer_txt = await pg.evaluate('document.getElementById("actionPromptPill").textContent')
            report['checks']['modeB_cheer_text'] = cheer_txt
            await snap('12_modeB_cheer_3taps.png')

            # Wait for sweet-spot and trigger directly
            await pg.wait_for_selector('#actionPromptPill.sweet', timeout=3000)
            await pg.evaluate('document.getElementById("stageActionCatcher").click()')
            # Capture at +180ms (Cut-In active, NO PiP), +780ms (Cut-In fading out, NO PiP), +1150ms (PiP active, Cut-In gone)
            await pg.wait_for_timeout(180)
            state_180 = await pg.evaluate('({ cutin: document.getElementById("skinCutin").classList.contains("show"), cutinOpen: document.getElementById("phone").classList.contains("cutin-open"), flying: document.getElementById("phone").classList.contains("flying") })')
            await snap('13a_modeB_cutin_only_180ms.png')
            await pg.wait_for_timeout(600)
            state_780 = await pg.evaluate('({ cutin: document.getElementById("skinCutin").classList.contains("show"), cutinOpen: document.getElementById("phone").classList.contains("cutin-open"), flying: document.getElementById("phone").classList.contains("flying") })')
            await snap('13b_modeB_cutin_fade_780ms.png')
            await pg.wait_for_timeout(420)
            state_1200 = await pg.evaluate('({ cutin: document.getElementById("skinCutin").classList.contains("show"), cutinOpen: document.getElementById("phone").classList.contains("cutin-open"), flying: document.getElementById("phone").classList.contains("flying") })')
            await snap('13c_modeB_pip_only_1200ms.png')
            report['checks']['modeB_cutin_pip_sequence'] = {'t180': state_180, 't780': state_780, 't1200': state_1200}

            # Mode C: Fireworks copy check (no ×N)
            await pg.goto(f'http://127.0.0.1:{PORT}/index.html?clean=1&mode=C', wait_until='networkidle')
            await pg.wait_for_timeout(450)
            await pg.click('.pose-btn[data-pose="1"]')
            await pg.wait_for_timeout(200)
            await snap('14_modeC_pose_native.png')
            await pg.evaluate('''() => {
                window.__homerun.freezeFlightAt(3, 1800);
                const c = document.getElementById("stageActionCatcher");
                c.dispatchEvent(new MouseEvent("click", {bubbles:true, clientX:220, clientY:360}));
                c.dispatchEvent(new MouseEvent("click", {bubbles:true, clientX:320, clientY:300}));
            }''')
            await pg.wait_for_timeout(260)
            fw_txt = await pg.evaluate('({ text: document.getElementById("actionPromptPill").textContent, visible: document.getElementById("actionPromptPill").classList.contains("show") })')
            report['checks']['modeC_firework_text'] = fw_txt
            await snap('15_modeC_fireworks_copy.png')

            # Record (with realistic first-buy $4.99 + regular $9.99) / Prob / Rule / Award preview / Pity due regression checks
            await pg.goto(f'http://127.0.0.1:{PORT}/index.html?clean=1&mode=A', wait_until='networkidle')
            await pg.wait_for_timeout(400)
            await pg.click('#btnRecord')
            await pg.wait_for_timeout(220)
            await snap('16_record_with_data.png')
            await pg.click('#modalClose')
            await pg.wait_for_timeout(160)
            await pg.click('#btnProb')
            await pg.wait_for_timeout(220)
            await snap('17_prob_modal.png')
            await pg.click('#modalClose')
            await pg.wait_for_timeout(160)
            await pg.click('#btnRule')
            await pg.wait_for_timeout(220)
            await snap('18_rule_modal.png')
            await pg.click('#modalClose')
            await pg.wait_for_timeout(160)
            await pg.click('.ms-node[data-idx="1"]')
            await pg.wait_for_timeout(220)
            await snap('19_award_skin_preview.png')
            await pg.click('#modalClose')
            await pg.wait_for_timeout(160)
            await pg.evaluate('window.__homerun.setState({ hits: 9, misses: 9, gemBal: 4100, goldBal: 1780, claimed: [0, 1] })')
            await pg.wait_for_timeout(220)
            await snap('20_pity_due_state.png')

            await browser.close()

        # Generate zoomed inspection crops for S-1 (closeup bottom) and S-4 (2.5x settlement banner center seam)
        im_cu = Image.open(OUT_DIR / '02_m20x9p_closeup_dpr25.png')
        w_cu, h_cu = im_cu.size
        im_cu.crop((int(w_cu * 0.04), int(h_cu * 0.56), int(w_cu * 0.96), int(h_cu * 0.78))).save(OUT_DIR / 'zoom_closeup_bottom_25x.png')

        im_st = Image.open(OUT_DIR / '04_m20x9p_settle_moon_dpr25.png')
        w_st, h_st = im_st.size
        im_st.crop((int(w_st * 0.12), int(h_st * 0.20), int(w_st * 0.88), int(h_st * 0.36))).save(OUT_DIR / 'zoom_settle_banner_25x.png')

    finally:
        srv.terminate()
        try:
            srv.wait(timeout=3)
        except Exception:
            srv.kill()

    (OUT_DIR / 'smoke_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors or report['forbidden_hits'] or report['long_digit_hits'] or any(report['overflows'].values()):
        sys.exit(1)

if __name__ == '__main__':
    asyncio.run(run())
