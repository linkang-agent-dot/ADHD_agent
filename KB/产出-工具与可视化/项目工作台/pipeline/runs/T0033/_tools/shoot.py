# Demo UI 验收岗 T0033：第3轮独立截图与卫生检查（只读 demo）
import asyncio, json, pathlib, re, subprocess, sys, time
from playwright.async_api import async_playwright
CASE = pathlib.Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\超级全垒打_C008')
OUT = pathlib.Path(r'C:\ADHD_agent\KB\产出-工具与可视化\项目工作台\pipeline\runs\T0033\shots'); OUT.mkdir(parents=True, exist_ok=True)
PORT = 8832
VPS = {
 'd1920': dict(viewport={'width':1920,'height':1080}),
 'd1280': dict(viewport={'width':1280,'height':720}),
 'm20x9p': dict(viewport={'width':432,'height':960}, device_scale_factor=2.5, is_mobile=True, has_touch=True),
 'm20x9l': dict(viewport={'width':960,'height':432}, device_scale_factor=2.5, is_mobile=True, has_touch=True),
}
BAD = ['通过','终版','全闭环','0 缺陷','0缺陷','验证','实测','{0}','xxx','TODO','debug','prefab','Prefab','sprite','mock','PERFECT','暂定','盲测','返工','T00']
async def main():
  srv = subprocess.Popen([sys.executable, str(pathlib.Path(__file__).parent/'srv.py'), str(CASE/'demo'), str(PORT)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
  time.sleep(1.2)
  rep = {'errors':[], 'overflow':{}, 'bad_words':{}, 'long_ids':[], 'texts':{}, 'notes':[]}
  try:
    async with async_playwright() as p:
      br = await p.chromium.launch(channel='msedge', headless=True, args=['--autoplay-policy=no-user-gesture-required'])
      for tag, kw in VPS.items():
        ctx = await br.new_context(**kw); pg = await ctx.new_page()
        pg.on('pageerror', lambda e,t=tag: rep['errors'].append(f'{t} pageerror: {e}'))
        pg.on('console', lambda m,t=tag: rep['errors'].append(f'{t} console.{m.type}: {m.text}') if m.type in ('error','warning') else None)
        pg.on('requestfailed', lambda r,t=tag: rep['errors'].append(f'{t} reqfail: {r.url}'))
        pg.on('response', lambda r,t=tag: rep['errors'].append(f'{t} http{r.status}: {r.url}') if r.status>=400 else None)
        await pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='networkidle')
        await pg.evaluate('localStorage.clear()'); await pg.reload(wait_until='networkidle'); await pg.wait_for_timeout(1000)
        snap = lambda n: pg.screenshot(path=str(OUT/f'{tag}_{n}.png'))
        async def txt(n): rep['texts'][f'{tag}_{n}'] = await pg.evaluate('document.body.innerText')
        async def click(sel, w=400, force=False):
          try: await pg.click(sel, timeout=3000, force=force); await pg.wait_for_timeout(w); return True
          except Exception as e: rep['notes'].append(f'{tag} click {sel} fail: {str(e)[:100]}'); return False
        async def wait_settle(n=40):
          for _ in range(n):
            if await pg.is_visible('#settleOk'): return True
            await pg.wait_for_timeout(400)
          return False
        rep['overflow'][tag] = await pg.evaluate('[document.documentElement.scrollWidth, window.innerWidth]')
        await snap('01_first'); await txt('01_first')
        if tag.startswith('m'):
          try:
            if await pg.is_visible('#mobGameBtn'): await pg.click('#mobGameBtn'); await pg.wait_for_timeout(300); await snap('01b_game'); await txt('01b_game')
          except Exception as e: rep['notes'].append(f'{tag} mobGameBtn {e}')
        rep['notes'].append(f"{tag} hero_box {await pg.evaluate('JSON.stringify(document.querySelector(\"#heroTouchZone\").getBoundingClientRect())')} phone {await pg.evaluate('JSON.stringify(document.querySelector(\"#phone\").getBoundingClientRect())')}")
        await click('#btnRecord'); await snap('02_record_empty'); await click('#modalClose')
        await click('#btnProb'); await snap('03_prob'); await txt('03_prob'); await click('#modalClose')
        await click('#btnRule'); await snap('04_rule'); await txt('04_rule'); await click('#modalClose')
        # Mode A hero touch
        await click('#heroTouchZone', 600, True); await snap('05_touch1')
        await click('#heroTouchZone', 250, True); await click('#heroTouchZone', 700, True); await snap('05_touch3')
        # closeup
        await click('#btnCloseup', 700); await snap('06_closeup'); await txt('06_closeup')
        await click('#btnCloseupPose', 600); await snap('06b_closeup_pose')
        await click('#btnCloseup', 600)
        # Buy flow mode A, burst
        await click('#btnBuy', 300); await txt('07_after_buy')
        rep['notes'].append(f"{tag} modal_open_after_buy={await pg.evaluate('document.querySelector(\"#modalMask\").classList.contains(\"open\")')}")
        st = await pg.evaluate('window.__homerun.state()'); rep['notes'].append(f"{tag} midcharge hits={st.get('hits')} gold={st.get('goldBal')} gem={st.get('gemBal', st.get('gems'))}")
        for i in range(10):
          await snap(f'07_A_flow_{i:02d}')
          if await pg.is_visible('#btnHighFive'):
            await snap('08_A_highfive'); await txt('08_A_highfive'); await click('#btnHighFive', 700); await snap('08b_A_highfive_done'); break
          if await pg.is_visible('#settleOk'): break
          await pg.wait_for_timeout(650)
        await wait_settle(); await snap('09_settle'); await txt('09_settle'); await click('#settleOk')
        await snap('10_after_first'); await txt('10_after_first')
        await click('#btnRecord'); await snap('11_record_data'); await txt('11_record_data'); await click('#modalClose')
        # Mode B
        await pg.evaluate('window.__homerun.setMode("B")'); await pg.wait_for_timeout(700); await snap('12_B_idle')
        await click('#btnBuy', 300)
        for i in range(12):
          try: await pg.click('#stageActionCatcher', timeout=500, force=True)
          except Exception: pass
          await pg.wait_for_timeout(250)
          if i in (2,5,8,11): await snap(f'13_B_flow_{i:02d}')
          if await pg.is_visible('#settleOk'): break
        await wait_settle(); await snap('14_B_settle'); await txt('14_B_settle'); await click('#settleOk')
        # Mode C
        await pg.evaluate('window.__homerun.setMode("C")'); await pg.wait_for_timeout(700); await snap('15_C_idle')
        await click('.pose-btn[data-pose="1"]', 600); await snap('15b_C_pose1')
        await click('.pose-btn[data-pose="2"]', 600); await snap('15c_C_pose2'); await txt('15c_C_pose2')
        await click('#btnBuy', 300)
        for i in range(10):
          await pg.wait_for_timeout(600)
          try: await pg.click('#stageActionCatcher', timeout=400, force=True)
          except Exception: pass
          if i in (1,3,5,7): await snap(f'16_C_flow_{i:02d}')
          if await pg.is_visible('#settleOk'): break
        await wait_settle(); await snap('17_C_settle'); await click('#settleOk')
        await pg.evaluate('window.__homerun.setMode("A")'); await pg.wait_for_timeout(400)
        # milestones
        await pg.evaluate('''() => window.__homerun.setState({ hits: 5, misses: 5, claimed: [0] })'''); await pg.wait_for_timeout(400)
        await snap('18_ms5'); await txt('18_ms5')
        await click('.ms-node[data-idx="1"]'); await snap('19_award_skin'); await txt('19_award_skin')
        if await click('#btnPlayClip', 1500): await snap('20_video'); await click('#videoSkip')
        await click('#modalClose')
        await pg.evaluate('window.__homerun.setState({hits:9, misses:9})'); await pg.wait_for_timeout(400); await snap('21_pity_due')
        # cutin freeze
        try:
          await pg.evaluate('window.__homerun.triggerCutin && window.__homerun.triggerCutin(4)'); await pg.wait_for_timeout(250); await snap('22_cutin')
        except Exception as e: rep['notes'].append(f'{tag} cutin {e}')
        await pg.wait_for_timeout(1200)
        if tag.startswith('d'):
          tabs = await pg.evaluate('[...document.querySelectorAll(".rv-tabs button")].map(b=>b.dataset.rv)')
          rep['notes'].append(f'{tag} tabs {tabs}')
          for k in tabs:
            if await click(f'.rv-tabs button[data-rv="{k}"]', 300): await snap(f'30_panel_{k}'); await txt(f'30_panel_{k}')
        rep['overflow'][tag+'_end'] = await pg.evaluate('[document.documentElement.scrollWidth, window.innerWidth]')
        await ctx.close()
      await br.close()
  finally: srv.kill()
  allt = '\n'.join(rep['texts'].values())
  for w in BAD:
    hits = [k for k,v in rep['texts'].items() if w in v]
    if hits: rep['bad_words'][w] = hits
  rep['long_ids'] = sorted(set(re.findall(r'(?<![\d,.$])\d{5,}(?![\d,.])', allt)))
  (OUT/'_report.json').write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding='utf-8')
  print(json.dumps({k: rep[k] for k in ['errors','overflow','bad_words','long_ids','notes']}, ensure_ascii=False, indent=1))
asyncio.run(main())
