# C008 超级全垒打 · Playwright (msedge) 全状态自动化冒烟与 UX 检查脚本 (R2 / T0019)
import asyncio, json, pathlib, re, subprocess, sys, time
from playwright.async_api import async_playwright

CASE_DIR = pathlib.Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\超级全垒打_C008')
DEMO_DIR = CASE_DIR / 'demo'
OUT_DIR = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else (CASE_DIR / 'shots_r3')
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8829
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
    report = {'errors': errors, 'overflows': {}, 'forbidden_hits': [], 'long_digit_hits': [], 'videos': {}, 'shots': []}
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
            # 1. Responsive & Multi-Resolution Check (including T0018 4 tiers + mobile/tablet)
            for vw, vh in [(375, 812), (432, 960), (960, 432), (768, 1024), (1280, 720), (1440, 920), (1920, 1080)]:
                pg = await browser.new_page(viewport={'width': vw, 'height': vh})
                pg.on('pageerror', lambda e, v=vw: errors.append(f'pageerror({v}): {e}'))
                pg.on('console', lambda m, v=vw: errors.append(f'console({v}): {m.text}') if m.type == 'error' else None)
                await pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='networkidle')
                await pg.evaluate('localStorage.clear()')
                await pg.reload(wait_until='networkidle')
                await pg.wait_for_timeout(500)
                ov = await pg.evaluate('document.documentElement.scrollWidth > window.innerWidth + 1')
                report['overflows'][f'{vw}x{vh}'] = ov
                if vw == 375:
                    fp = OUT_DIR / '00e_mobile_375.png'
                    await pg.screenshot(path=str(fp))
                    report['shots'].append(str(fp))
                elif vw == 432:
                    fp = OUT_DIR / '00f_m20x9p_432.png'
                    await pg.screenshot(path=str(fp))
                    report['shots'].append(str(fp))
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
                await pg.close()

            # 2. Clean 540x960 X3 Game Viewport Full Flow
            pg = await browser.new_page(viewport={'width': 540, 'height': 960})
            pg.on('pageerror', lambda e: errors.append(f'pageerror(clean): {e}'))
            pg.on('console', lambda m: errors.append(f'console(clean): {m.text}') if m.type == 'error' else None)
            await pg.goto(f'http://127.0.0.1:{PORT}/index.html?clean=1', wait_until='networkidle')
            await pg.evaluate('localStorage.clear()')
            await pg.reload(wait_until='networkidle')
            await pg.wait_for_timeout(800)

            async def snap(name):
                fp = OUT_DIR / name
                await pg.screenshot(path=str(fp))
                report['shots'].append(str(fp))
                print('shot:', fp.name)

            # S1: Idle first buy (shows 5 sky targets incl. Moon x10, VIP bonus bar, integral pill)
            await snap('01_idle_first_buy.png')

            # S2: Empty Record Modal (R18 full-height, light title plaque, no bottom button)
            await pg.click('#btnRecord')
            await pg.wait_for_timeout(250)
            await snap('02_record_empty.png')
            await pg.click('#modalClose')
            await pg.wait_for_timeout(180)

            # S3: Direct Buy -> NO confirm modal! Immediately starts auto-charge swing (B1)
            await pg.click('#btnBuy')
            await pg.wait_for_timeout(420)
            modal_open_during_buy = await pg.evaluate('document.getElementById("modalMask").classList.contains("open")')
            mid_state = await pg.evaluate('window.__homerun.state()')
            report['direct_buy_modal_open'] = modal_open_during_buy
            report['mid_charge_state'] = {'hits': mid_state['hits'], 'goldBal': mid_state['goldBal'], 'misses': mid_state['misses']}
            await snap('04_charging_swing.png')

            # Let first hit finish via skip -> capture Settlement Modal (warm gold title + Common_Bg_Rewardtitle)
            await pg.wait_for_timeout(1200)
            await pg.click('#btnBuy')
            await pg.wait_for_timeout(1900)
            await snap('06_settlement_modal.png')
            await pg.click('#modalClose')
            await pg.wait_for_timeout(250)

            # S7: After 1st hit ($9.99 regular + 1-hit progress visible)
            await snap('07_after_first_buy_999.png')

            # S8: Record Modal with data (R18 full-height, per-row tag+price+共得+3 item slots, no bottom btn)
            await pg.click('#btnRecord')
            await pg.wait_for_timeout(250)
            await snap('08_record_with_data.png')
            await pg.click('#modalClose')
            await pg.wait_for_timeout(180)

            # S9a: Probability Modal (R18 full-height, header + 5 item rows + right-aligned %)
            await pg.click('#btnProb')
            await pg.wait_for_timeout(250)
            await snap('09_prob_modal.png')
            await pg.click('#modalClose')
            await pg.wait_for_timeout(180)

            # S9b: Rule Modal (pure player clauses, zero planner remarks)
            await pg.click('#btnRule')
            await pg.wait_for_timeout(250)
            await snap('09b_rule_modal.png')
            await pg.click('#modalClose')
            await pg.wait_for_timeout(180)

            # S5a/S5b: Flight Moon x10 & Airship x5 peak impact
            await pg.evaluate('window.__homerun.freezeFlightAt(4, 5780)')
            await pg.wait_for_timeout(150)
            await snap('05_flight_moon_impact.png')

            await pg.evaluate('window.__homerun.freezeFlightAt(3, 4050)')
            await pg.wait_for_timeout(150)
            await snap('05b_flight_airship_x5.png')

            # Reset out of frozen flight
            await pg.reload(wait_until='networkidle')
            await pg.wait_for_timeout(500)

            # S10: 5 hits -> Skin ready + multi-row Record + All 4 award previews + All 3 videos
            await pg.evaluate('''() => {
                window.__homerun.setState({ hits: 5, misses: 5, goldBal: 1580, claimed: [0], history: [
                    {tier:1, mult:2, stage:'热气球', meters:2310, paid:4.99, pity:false},
                    {tier:0, mult:1, stage:'彩球', meters:412, paid:9.99, pity:false},
                    {tier:2, mult:3, stage:'特技飞机', meters:18200, paid:9.99, pity:false},
                    {tier:1, mult:2, stage:'热气球', meters:3190, paid:9.99, pity:false},
                    {tier:3, mult:5, stage:'飞艇', meters:1284600, paid:9.99, pity:false}
                ]});
            }''')
            await pg.wait_for_timeout(250)
            await snap('10_milestone_5_skin_ready.png')

            # Multi-row Record modal (5 rows matching R18 visual density)
            await pg.click('#btnRecord')
            await pg.wait_for_timeout(250)
            await snap('08b_record_5rows.png')
            await pg.click('#modalClose')
            await pg.wait_for_timeout(180)

            # 3-hit APNG emote preview
            await pg.click('.ms-node[data-idx="0"]')
            await pg.wait_for_timeout(250)
            await snap('11a_award_emote_preview.png')

            # 5-hit Skin preview + entry.mp4
            await pg.click('[data-ptab="1"]')
            await pg.wait_for_timeout(250)
            await snap('11_award_skin_preview.png')
            await pg.click('#btnPlayClip')
            await pg.wait_for_timeout(1300)
            report['videos']['entry'] = await pg.evaluate('(() => { const v=document.getElementById("showcaseVideo"); return {readyState:v.readyState,w:v.videoWidth,h:v.videoHeight,paused:v.paused,t:v.currentTime}; })()')
            await snap('12_video_entry_playing.png')
            await pg.click('#videoSkip')
            await pg.wait_for_timeout(200)

            # 8-hit Whisper preview + whisper.mp4
            await pg.click('[data-ptab="2"]')
            await pg.wait_for_timeout(250)
            await snap('11b_award_whisper_preview.png')
            await pg.click('#btnPlayClip')
            await pg.wait_for_timeout(1300)
            report['videos']['whisper'] = await pg.evaluate('(() => { const v=document.getElementById("showcaseVideo"); return {readyState:v.readyState,w:v.videoWidth,h:v.videoHeight,paused:v.paused,t:v.currentTime}; })()')
            await snap('12b_video_whisper_playing.png')
            await pg.click('#videoSkip')
            await pg.wait_for_timeout(200)

            # 11-hit Cap preview + cap.mp4
            await pg.click('[data-ptab="3"]')
            await pg.wait_for_timeout(250)
            await snap('11c_award_cap_preview.png')
            await pg.click('#btnPlayClip')
            await pg.wait_for_timeout(1300)
            report['videos']['cap'] = await pg.evaluate('(() => { const v=document.getElementById("showcaseVideo"); return {readyState:v.readyState,w:v.videoWidth,h:v.videoHeight,paused:v.paused,t:v.currentTime}; })()')
            await snap('12c_video_cap_playing.png')
            await pg.click('#videoSkip')
            await pg.wait_for_timeout(200)
            await pg.click('#modalClose')
            await pg.wait_for_timeout(180)

            # S13: Pity due state (9 misses)
            await pg.evaluate('window.__homerun.setState({ hits: 9, misses: 9, claimed: [0, 1] })')
            await pg.wait_for_timeout(250)
            await snap('13_pity_due_state.png')

            await browser.close()
    finally:
        srv.terminate()
        try: srv.wait(timeout=3)
        except Exception: srv.kill()

    (OUT_DIR / 'smoke_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))

asyncio.run(run())
