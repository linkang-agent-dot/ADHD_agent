import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
f=Path(sys.argv[1]).resolve(); out=Path(sys.argv[2])
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]; reqs=[]
    for name,w in [('desktop',1440),('mobile',390)]:
        pg=b.new_page(viewport={'width':w,'height':900}); pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.on('request',lambda r:reqs.append(r.url) if not r.url.startswith(('file:','data:')) else None)
        pg.goto(f.as_uri()); pg.screenshot(path=str(out/f'{name}.png'),full_page=True)
        print(name,'overflow', pg.evaluate('document.documentElement.scrollWidth')-w)
    print('errors',errs,'external',reqs)
