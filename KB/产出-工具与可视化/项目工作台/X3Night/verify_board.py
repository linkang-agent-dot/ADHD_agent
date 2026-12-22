from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(headless=True)
 for w in (1200,390):
  errors=[];page=b.new_page(viewport={'width':w,'height':820})
  page.on("pageerror",lambda e:errors.append(type(e).__name__))
  page.goto("http://127.0.0.1:18765/")
  card=page.locator('#nightly')
  card.locator('summary').click(timeout=4500)
  print(w,card.locator('a').get_attribute('href'),card.evaluate('(e)=>[e.scrollWidth,e.clientWidth]'),errors)
  card.screenshot(path=f'preflight/card{w}.png')
  assert not errors
 b.close()
