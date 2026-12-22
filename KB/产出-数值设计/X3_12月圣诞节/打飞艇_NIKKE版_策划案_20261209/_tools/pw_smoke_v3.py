import sys,asyncio
from playwright.async_api import async_playwright
route=sys.argv[1];out=sys.argv[2]
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1300,'height':1000})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and errs.append(m.text))
    pg.on('response',lambda r:r.status>=400 and errs.append(f'{r.status} {r.url}'))
    await pg.goto(f'http://localhost:8793/?route={route}');await pg.wait_for_timeout(2500)
    bb=await (await pg.query_selector('#phone')).bounding_box()
    clip=dict(x=bb['x'],y=bb['y'],width=bb['width'],height=bb['height'])
    
    fs=[0,.15,.3,.45,.55,.7,.85,1]
    for k,f in enumerate(fs):
      await pg.evaluate(f"__dbg.pose({f}>=1?'aim':({f}<=0?'cover':'rise'),{f})")
      await pg.screenshot(path=f'{out}_{k}.png',clip=clip)
    [await (pg.evaluate(f"__dbg.pose('duck',{d})")) for d in [0]]
    for k,d in enumerate([.75,.4,.1]):
      await pg.evaluate(f"__dbg.pose('duck',{d})");await pg.screenshot(path=f'{out}_9duck{k}.png',clip=clip)
    await pg.evaluate("__dbg.resume()")
    await pg.mouse.move(clip['x']+300,clip['y']+230);await pg.mouse.down()
    for k in range(3):
      await pg.wait_for_timeout(450);await pg.screenshot(path=f'{out}_zfire{k}.png',clip=clip)
    await pg.mouse.up()
    print('ERR',errs[:6]);await b.close()
asyncio.run(main())
