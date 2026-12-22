from pathlib import Path
from playwright.sync_api import sync_playwright
import shutil,json,hashlib
R=Path(__file__).parent;P=R.parents[1];V=Path('D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111/x3-subviews/standalone-check');V.mkdir(parents=True,exist_ok=True);target=V/'index.html';shutil.copyfile(P/'index.html',target);sha=hashlib.sha256(target.read_bytes()).hexdigest();assert sha==hashlib.sha256((P/'index.html').read_bytes()).hexdigest();requests=[];errors=[]
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome',headless=True);p=b.new_page(viewport={'width':720,'height':1280});p.on('request',lambda r:requests.append(r.url));p.on('pageerror',lambda e:errors.append(str(e)));p.goto(target.as_uri());p.wait_for_function("document.body.classList.contains('ready')");p.wait_for_function("[...document.querySelectorAll('img[src]')].every(x=>x.complete&&x.naturalWidth>0)");assert p.evaluate("MASTER_ONLY&&tab==='main'&&document.querySelectorAll('#tabHotspots button').length===1&&motion.complete()");p.screenshot(path=str(R/'standalone-main.png'));b.close()
external=[u for u in requests if not(u==target.as_uri() or u.startswith(('data:','blob:')))];assert not external,external;assert not errors
(R/'standalone-result.json').write_text(json.dumps({'html_sha256':sha,'standalone_copy':str(target),'external_asset_requests':external,'errors':errors,'ready':True,'one_master_tab':True,'all_bound_images_loaded':True},ensure_ascii=False,indent=2),encoding='utf-8');print('Isolated single HTML renders, all bound images loaded, no external asset requests')
