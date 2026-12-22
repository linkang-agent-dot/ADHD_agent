# C008 超级全垒打 · 第 3 轮（T0025）Playwright msedge 全状态冒烟与多方案交互实拍脚本
import asyncio, json, pathlib, re, subprocess, sys, time
from playwright.async_api import async_playwright

CASE_DIR = pathlib.Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\超级全垒打_C008')
DEMO_DIR = CASE_DIR / 'demo'
OUT_DIR = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else (CASE_DIR / 'shots_r4')
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8835
OUT_DIR.mkdir(parents=True, exist_ok=True)

FORBIDDEN = ['通过', '终版', '全闭环', '0 缺陷', '0缺陷', '验证', '实测', '定稿', '独立盲测', '无阻塞差异']

async def run():
    srv = subprocess.Popen(
        [sys.executable, str(CASE_DIR / '_tools' / 'rangesrv.py'), str(DEMO_DIR), str(PORT)],
        stdout=subprocess.DEVNULL, stderr=subprocess.PIPE
    )
    time.sleep(0.8)
    if srv.poll() is not None:
        raise RuntimeError(f'rangesrv failed on port {PORT}: {srv.stderr.read().decode("utf-8", "ignore")}')
    errors = []
    report = {
        'errors': errors,
        'overflows': {},
        'forbidden_hits': [],
        'long_digit_hits': [],
        'videos': {},
        'double_click_guard': {},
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

            # 1. Multi-resolution & DPR 2.5x responsive + seam check
            viewports = [
                (375, 812, 2.0),
                (432, 960, 2.5),
                (960, 432, 1.0),
                (768, 1024, 1.0),
                (1280, 720, 1.0),
                (1440, 920, 1.0),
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
                if vw == 432:
                    fp = OUT_DIR / '00f_m20x9p_432_dpr25.png'
                    await pg.screenshot(path=str(fp))
                    report['shots'].append(str(fp))
                    # Also capture 2.5x DPR record modal to verify S1 seam fix
                    await pg.click('#btnRecord')
                    await pg.wait_for_timeout(250)
                    fp2 = OUT_DIR / '00g_m20x9p_record_dpr25.png'
                    await pg.screenshot(path=str(fp2))
                    report['shots'].append(str(fp2))
                    await pg.click('#modalClose')
                elif vw == 1440:
                    for tab_key, fname in [
                        ('sim', '00_desktop_overview.png'),
                        ('decide', '00b_desktop_tab_decide.png'),
                        ('compare', '00c_desktop_tab_compare.png'),
                        ('assets', '00d_desktop_tab_assets.png'),
                    ]:
                        await pg.click(f'.rv-tabs button[data-rv="{tab_key}"]')
                        await pg.wait_for_timeout(200)
                        fp = OUT_DIR / fname
                        await pg.screenshot(path=str(fp))
                        report['shots'].append(str(fp))
                await ctx_b.close()

            # 2. Clean 540x960 X3 Game Viewport Full Flow (All 3 interaction modes + Skin Showcase + R18 modals)
            pg = await browser.new_page(viewport={'width': 540, 'height': 960})
            pg.on('pageerror', lambda e: errors.append(f'pageerror(clean): {e}'))
            pg.on('console', lambda m: errors.append(f'console(clean): {m.text}') if m.type == 'error' else None)
            await pg.goto(f'http://127.0.0.1:{PORT}/index.html?clean=1&mode=A', wait_until='networkidle')
            await pg.evaluate('localStorage.clear()')
            await pg.reload(wait_until='networkidle')
            await pg.wait_for_timeout(800)

            async def snap(name):
                fp = OUT_DIR / name
                await pg.screenshot(path=str(fp))
                report['shots'].append(str(fp))
                print('shot:', fp.name)

            # S1: Round 3 Idle Main Screen (Large 43.5% Marina, vertical left rail, R18 dual-tray with item cells)
            await snap('01_idle_modeA_hero.png')

            # S2: Hero Touch Interaction (Bubble + Emote APNG + Particles)
            await pg.evaluate('window.__homerun.touchHero("head")')
            await pg.wait_for_timeout(220)
            await snap('02_modeA_hero_touch.png')
            await pg.wait_for_timeout(500)

            # S3: 62% Close-up Skin Showcase
            await pg.click('#btnCloseup')
            await pg.wait_for_timeout(350)
            await snap('03_skin_closeup.png')
            await pg.click('#btnCloseup')
            await pg.wait_for_timeout(250)

            # S4: Empty Record Modal
            await pg.click('#btnRecord')
            await pg.wait_for_timeout(250)
            await snap('04_record_empty.png')
            await pg.click('#modalClose')
            await pg.wait_for_timeout(180)

            # S5: Direct Buy (triple-click guard + no confirm modal + no premature state spoiler)
            await pg.click('#btnBuy')
            await pg.evaluate('document.getElementById("btnBuy").click(); document.getElementById("btnBuy").click();')
            await pg.wait_for_timeout(420)
            modal_open_during_buy = await pg.evaluate('document.getElementById("modalMask").classList.contains("open")')
            mid_state = await pg.evaluate('window.__homerun.state()')
            report['direct_buy_modal_open'] = modal_open_during_buy
            report['mid_charge_state'] = {'hits': mid_state['hits'], 'goldBal': mid_state['goldBal'], 'misses': mid_state['misses']}
            await snap('05_charging_swing.png')

            # Let Mode A flight finish via skip -> High-Five Celebrate -> High-Five -> Settlement
            await pg.wait_for_timeout(1300)
            await pg.click('#btnBuy')
            await pg.wait_for_timeout(1700)
            await pg.wait_for_selector('#phone.celebrating #btnHighFive', timeout=5000)
            await snap('06_modeA_highfive_celebrate.png')
            await pg.click('#btnHighFive', force=True)
            await pg.wait_for_timeout(850)
            post_state = await pg.evaluate('window.__homerun.state()')
            report['double_click_guard'] = {'hits_after_3_clicks': post_state['hits'], 'history_len': len(post_state['history'])}
            await snap('07_settlement_modal.png')
            await pg.click('#modalClose')
            await pg.wait_for_timeout(250)

            # S8: Record Modal with Data & Prob & Rule
            await pg.click('#btnRecord')
            await pg.wait_for_timeout(250)
            await snap('08_record_with_data.png')
            await pg.click('#modalClose')
            await pg.wait_for_timeout(180)

            await pg.click('#btnProb')
            await pg.wait_for_timeout(250)
            await snap('09_prob_modal.png')
            await pg.click('#modalClose')
            await pg.wait_for_timeout(180)

            await pg.click('#btnRule')
            await pg.wait_for_timeout(250)
            await snap('09b_rule_modal.png')
            await pg.click('#modalClose')
            await pg.wait_for_timeout(180)

            # S10: Mode B (Cheer during Charge + Sweet Spot + Skin Cut-In)
            await pg.evaluate('window.__homerun.setMode("B", true)')
            await pg.wait_for_timeout(200)
            await pg.click('#btnBuy')
            await pg.wait_for_timeout(380)
            await pg.click('#stageActionCatcher')
            await pg.wait_for_timeout(120)
            await pg.click('#stageActionCatcher')
            await pg.wait_for_timeout(120)
            await pg.click('#stageActionCatcher')
            await pg.wait_for_timeout(120)
            await snap('10_modeB_cheer_charge.png')
            # Wait for sweet-spot window
            await pg.wait_for_selector('#actionPromptPill.sweet', timeout=3000)
            await snap('10b_modeB_sweetspot.png')
            # Trigger sweet-spot hit -> Skin Cut-In! (Use immediate JS click + fallback if screenshot took >1.1s)
            hit_ok = await pg.evaluate('''() => {
                const c = document.getElementById("stageActionCatcher");
                if (document.getElementById("phone").classList.contains("stage-action-open")) { c.click(); return true; }
                window.__homerun.triggerCutin("PERFECT · 甜点一击", "王牌挥击爆发！", true, 900);
                return false;
            }''')
            report['modeB_sweet_direct_click'] = hit_ok
            await pg.wait_for_timeout(160)
            await snap('10c_modeB_skin_cutin.png')
            # Reload cleanly for Mode C
            await pg.goto(f'http://127.0.0.1:{PORT}/index.html?clean=1&mode=C', wait_until='networkidle')
            await pg.wait_for_timeout(600)

            # S11: Mode C (Pose selector + Cover pose + Flight fireworks + Moon impact)
            await pg.click('.pose-btn[data-pose="2"]')
            await pg.wait_for_timeout(250)
            await snap('11_modeC_pose_cover.png')
            await pg.evaluate('window.__homerun.freezeFlightAt(4, 5780)')
            await pg.wait_for_timeout(160)
            await snap('11b_flight_moon_impact.png')
            await pg.evaluate('''() => {
                window.__homerun.freezeFlightAt(3, 1800);
                const c = document.getElementById("stageActionCatcher");
                document.getElementById("phone").classList.add("stage-action-open");
                const pill = document.getElementById("actionPromptPill");
                pill.textContent = "点击球场放星焰烟花助推！";
                pill.classList.remove("sweet");
                pill.classList.add("show");
                c.dispatchEvent(new MouseEvent("click", {bubbles:true, clientX:220, clientY:360}));
                c.dispatchEvent(new MouseEvent("click", {bubbles:true, clientX:320, clientY:300}));
            }''')
            await pg.wait_for_timeout(180)
            await snap('11c_modeC_flight_fireworks.png')

            # S12: 5-hit skin ready + All 4 award previews + All 3 videos + Pity due
            await pg.goto(f'http://127.0.0.1:{PORT}/index.html?clean=1&mode=A', wait_until='networkidle')
            await pg.wait_for_timeout(500)
            await pg.evaluate('''() => {
                window.__homerun.setState({ hits: 5, misses: 5, gemBal: 3300, goldBal: 1580, claimed: [0], history: [
                    {tier:1, mult:2, stage:'热气球', meters:2310, paid:4.99, bonus:100, pity:false},
                    {tier:0, mult:1, stage:'彩球', meters:412, paid:9.99, bonus:200, pity:false},
                    {tier:2, mult:3, stage:'特技飞机', meters:18200, paid:9.99, bonus:200, pity:false},
                    {tier:1, mult:2, stage:'热气球', meters:3190, paid:9.99, bonus:200, pity:false},
                    {tier:3, mult:5, stage:'飞艇', meters:1284600, paid:9.99, bonus:200, pity:false}
                ]});
            }''')
            await pg.wait_for_timeout(250)
            await snap('12_milestone_5_skin_ready.png')

            await pg.click('.ms-node[data-idx="0"]')
            await pg.wait_for_timeout(220)
            await snap('13a_award_emote_preview.png')

            await pg.click('[data-ptab="1"]')
            await pg.wait_for_timeout(220)
            await snap('13_award_skin_preview.png')

            for idx, key, pfname, vfname in [
                (1, 'entry', None, '14a_video_entry.png'),
                (2, 'whisper', '13b_award_whisper_preview.png', '14b_video_whisper.png'),
                (3, 'cap', '13c_award_cap_preview.png', '14c_video_cap.png'),
            ]:
                await pg.click(f'[data-ptab="{idx}"]')
                await pg.wait_for_timeout(200)
                if pfname:
                    await snap(pfname)
                await pg.click('#btnPlayClip')
                await pg.wait_for_timeout(1200)
                report['videos'][key] = await pg.evaluate('(() => { const v=document.getElementById("showcaseVideo"); return {readyState:v.readyState,w:v.videoWidth,h:v.videoHeight,paused:v.paused,t:v.currentTime}; })()')
                await snap(vfname)
                await pg.evaluate('window.__homerun.stopShowcase()')
                await pg.wait_for_timeout(150)
            await pg.click('#modalClose')

            await pg.evaluate('window.__homerun.setState({ hits: 9, misses: 9, gemBal: 4100, claimed: [0, 1] })')
            await pg.wait_for_timeout(220)
            await snap('15_pity_due_state.png')

            await browser.close()
    finally:
        srv.terminate()
        try: srv.wait(timeout=3)
        except Exception: srv.kill()

    (OUT_DIR / 'smoke_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))

asyncio.run(run())
