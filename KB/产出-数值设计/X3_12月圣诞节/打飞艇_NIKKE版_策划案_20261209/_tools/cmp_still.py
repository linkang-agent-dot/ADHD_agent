# 静帧对比：NIKKE 蹲 / 我们蹲 / NIKKE 瞄 / 我们瞄，统一 540x960，画 10% 网格
import asyncio,sys
from playwright.async_api import async_playwright
from PIL import Image,ImageDraw
url=sys.argv[1];out=sys.argv[2];nk=sys.argv[3]
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1300,'height':1000})
    await pg.goto(url);await pg.wait_for_timeout(2500)
    bb=await (await pg.query_selector('#phone')).bounding_box();clip=dict(x=bb['x'],y=bb['y'],width=bb['width'],height=bb['height'])
    for st in ['cover','aim']:
      await pg.evaluate(f"__dbg.pose('{st}',{1 if st=='aim' else 0})")
      await pg.screenshot(path=f'{out}_{st}.png',clip=clip)
    await b.close()
asyncio.run(main())
ims=[Image.open(f'{nk}/rb_400.5.png'),Image.open(f'{out}_cover.png'),Image.open(f'{nk}/rb_393.9.png'),Image.open(f'{nk}/rb_464.png'),Image.open(f'{out}_aim.png')]
ims=[i.convert('RGB').resize((540,960)) for i in ims]
s=Image.new('RGB',(540*len(ims),960));d=ImageDraw.Draw(s)
for i,im in enumerate(ims):s.paste(im,(i*540,0))
for k in range(1,10):d.line([(0,k*96),(2700,k*96)],fill=(0,255,255),width=1);d.text((2,k*96+2),f'{k*10}%',fill=(0,255,255))
for k in range(1,5):d.line([(k*540,0),(k*540,960)],fill=(255,255,0),width=3)
for i in range(5):d.line([(i*540+270,0),(i*540+270,960)],fill=(255,0,255),width=1)
s.resize((1800,640)).save(out+'_cmp.jpg')
