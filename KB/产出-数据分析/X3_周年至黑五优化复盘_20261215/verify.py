from playwright.sync_api import sync_playwright
from pathlib import Path
from PIL import Image
with sync_playwright() as p:
 b=p.chromium.launch(channel="msedge",headless=True)
 for w in [1360,390]:
  t=b.new_page(viewport=dict(width=w,height=980))
  t.set_default_timeout(3000)
  t.on("pageerror",lambda e:print(e))
  t.goto(Path("P2与X3节日策略看板.html").resolve().as_uri())
  print(t.evaluate("document.body.scrollWidth"),t.locator("#matrix tbody tr").count())
  t.screenshot(path=f"idea{w}.png")
  im=Image.open(f"idea{w}.png");im.thumbnail((780,550));im.save(f"small{w}.png")
  t.locator("#pick button").nth(1).click()
  assert "3,802" in t.locator("#panel").inner_text()
  t.select_option("#sort","5")
  print(t.locator("#matrix tbody tr").first.inner_text())
 b.close()
