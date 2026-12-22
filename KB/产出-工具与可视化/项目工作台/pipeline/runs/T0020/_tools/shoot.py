# Demo UI 验收岗 T0020：独立截图与卫生检查（只读 demo）
import asyncio, json, pathlib, re, subprocess, sys, time
from playwright.async_api import async_playwright

CASE = pathlib.Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\超级全垒打_C008')
OUT = pathlib.Path(r'C:\ADHD_agent\KB\产出-工具与可视化\项目工作台\pipeline\runs\T0020\shots')
OUT.mkdir(parents=True, exist_ok=True)
PORT = 8812
VPS = {
    'd1920': dict(viewport={'width': 1920, 'height': 1080}),
    'd1280': dict(viewport={'width': 1280, 'height': 720}),
    'm20x9p': dict(viewport={'width': 432, 'height': 960}, device_scale_factor=2.5, is_mobile=True, has_touch=True),
    'm20x9l': dict(viewport={'width': 960, 'height': 432}, device_scale_factor=2.5, is_mobile=True, has_touch=True),
}
BAD = ['通过', '终版', '全闭环', '0 缺陷', '0缺陷', '验证', '实测', '{0}', 'xxx', 'TODO', 'debug', 'prefab', 'Prefab', 'sprite', 'mock']

async def main():
    srv = subprocess.Popen([sys.executable, str(pathlib.Path(__file__).parent / 'srv.py'), str(CASE / 'demo'), str(PORT)],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)
    rep = {'errors': [], 'overflow': {}, 'bad_words': {}, 'long_ids': {}, 'texts': {}, 'notes': []}
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch(channel='msedge', headless=True, args=['--autoplay-policy=no-user-gesture-required'])
            for tag, kw in VPS.items():
                ctx = await br.new_context(**kw)
                pg = await ctx.new_page()
                pg.on('pageerror', lambda e, t=tag: rep['errors'].append(f'{t} pageerror: {e}'))
                pg.on('console', lambda m, t=tag: rep['errors'].append(f'{t} console.{m.type}: {m.text}') if m.type in ('error', 'warning') else None)
                pg.on('requestfailed', lambda r, t=tag: rep['errors'].append(f'{t} reqfail: {r.url}'))
                pg.on('response', lambda r, t=tag: rep['errors'].append(f'{t} http{r.status}: {r.url}') if r.status >= 400 else None)
                await pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='networkidle')
                await pg.evaluate('localStorage.clear()')
                await pg.reload(wait_until='networkidle')
                await pg.wait_for_timeout(900)
                async def snap(n):
                    await pg.screenshot(path=str(OUT / f'{tag}_{n}.png'))
                async def txt(n):
                    t = await pg.evaluate('document.body.innerText')
                    rep['texts'][f'{tag}_{n}'] = t
                rep['overflow'][tag] = await pg.evaluate('[document.documentElement.scrollWidth, window.innerWidth]')
                await snap('01_first'); await txt('01_first')
                # mobile: switch to game view if there is a toggle
                if tag.startswith('m'):
                    try:
                        if await pg.is_visible('#mobGameBtn'):
                            await pg.click('#mobGameBtn'); await pg.wait_for_timeout(300); await snap('01b_game')
                    except Exception as e:
                        rep['notes'].append(f'{tag} mobGameBtn {e}')
                async def click(sel, w=350):
                    try:
                        await pg.click(sel, timeout=3000); await pg.wait_for_timeout(w); return True
                    except Exception as e:
                        rep['notes'].append(f'{tag} click {sel} fail: {str(e)[:120]}'); return False
                await click('#btnRecord'); await snap('02_record_empty'); await click('#modalClose')
                await click('#btnProb'); await snap('03_prob'); await txt('03_prob'); await click('#modalClose')
                st0 = await pg.evaluate('window.__homerun.state()'); rep['notes'].append(f'{tag} init {json.dumps(st0,ensure_ascii=False)[:300]}')
                await click('#btnRule'); await snap('04_rule'); await txt('04_rule'); await click('#modalClose')
                await click('#btnBuy', 500); await snap('05_after_buy_click'); await txt('05_after_buy_click')
                rep['notes'].append(f"{tag} modal_open_after_buy={await pg.evaluate('document.querySelector("#modalMask").classList.contains("open")')}")
                await snap('06_charging')
                st = await pg.evaluate('window.__homerun && window.__homerun.state()')
                rep['notes'].append(f'{tag} mid-charge state {json.dumps(st, ensure_ascii=False)[:300]}')
                await pg.wait_for_timeout(1500); await snap('07_flight_a')
                await pg.wait_for_timeout(1500); await snap('07_flight_b')
                for _ in range(20):
                    if await pg.is_visible('#settleOk'):
                        break
                    await pg.wait_for_timeout(500)
                await snap('08_settle'); await txt('08_settle')
                await click('#settleOk')
                await snap('09_after_first'); await txt('09_after_first')
                await click('#btnRecord'); await snap('10_record_data'); await click('#modalClose')
                # second buy: does confirm show again?
                await click('#btnBuy', 400); await snap('11_regular_buy_click'); await txt('11_regular_buy_click')
                for _ in range(24):
                    if await pg.is_visible('#settleOk'): break
                    await pg.wait_for_timeout(500)
                await snap('11b_settle2'); await click('#settleOk')
                await pg.evaluate('''() => window.__homerun.setState({ hits: 5, misses: 5, goldBal: 1580, claimed: [0], history: [
                    {tier:1, mult:2, stage:'热气球', meters:2310, paid:4.99, pity:false},
                    {tier:0, mult:1, stage:'彩球', meters:412, paid:9.99, pity:false},
                    {tier:2, mult:3, stage:'特技飞机', meters:18200, paid:9.99, pity:false},
                    {tier:1, mult:2, stage:'热气球', meters:3190, paid:9.99, pity:false},
                    {tier:3, mult:5, stage:'飞艇', meters:1284600, paid:9.99, pity:false}]})''')
                await pg.wait_for_timeout(300); await snap('12_ms5'); await txt('12_ms5')
                await click('.ms-node[data-idx="1"]'); await snap('13_award_skin'); await txt('13_award_skin')
                if await click('#btnPlayClip', 1500):
                    await snap('14_video_entry'); await click('#videoSkip')
                await click('#modalClose')
                await pg.evaluate('window.__homerun.setState({hits:9, misses:9})'); await pg.wait_for_timeout(300)
                await snap('15_pity_due')
                # right panel tabs (desktop)
                if tag.startswith('d'):
                    for k in ['decide', 'compare', 'assets']:
                        if await click(f'.rv-tabs button[data-rv="{k}"]', 300):
                            await snap(f'20_panel_{k}'); await txt(f'20_panel_{k}')
                rep['overflow'][tag + '_end'] = await pg.evaluate('[document.documentElement.scrollWidth, window.innerWidth]')
                await ctx.close()
            await br.close()
    finally:
        srv.kill()
    allt = '\n'.join(rep['texts'].values())
    for w in BAD:
        hits = [k for k, v in rep['texts'].items() if w in v]
        if hits: rep['bad_words'][w] = hits
    rep['long_ids'] = sorted(set(re.findall(r'(?<![\d,.$])\d{5,}(?![\d,.])', allt)))
    (OUT / '_report.json').write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: rep[k] for k in ['errors', 'overflow', 'bad_words', 'long_ids', 'notes']}, ensure_ascii=False, indent=1))

asyncio.run(main())
