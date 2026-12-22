from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.parse import urlparse
import json,re,shutil
from PIL import Image
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
f=root/"X3_UITape_BlackFriday_Review_and_Optimization.html"
s=f.read_text(encoding="utf-8")
ids=re.findall(r'\bid="([^"]+)"',s)
links=re.findall(r'href="#([^"]+)"',s)
assert len(set(ids))==len(ids) and set(links)<=set(ids)
assert s.startswith("<!doctype html>") and '<meta charset="utf-8">' in s and "%%" not in s
assert not re.search(r'\b(?:src|href)="(?!#|data:)[^"]+"',s)
assert s.count('<h1>')==1
record=re.search(r'<script type="application/json" id="report-data">(.*?)</script>',s,re.S)
gt=json.loads((root/"html_ground_truth.json").read_text(encoding="utf-8"))
assert json.loads(record[1])==gt and len(gt["screens"])==155 and len(gt["activities"])==54
assert s.index('id="metrics"')<s.index('id="plan-start"')<s.index('id="method"')
out=root/"html_evidence"
results=[]
with TemporaryDirectory(prefix="uitape-merged-") as temp:
    shutil.copyfile(f,Path(temp)/f.name)
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self,*_):
            pass
    srv=ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=temp))
    t=Thread(target=srv.serve_forever,daemon=True)
    t.start()
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(channel="chrome",headless=True)
            for label,w,h in (("desktop",1440,1040),("mobile",390,844)):
                errors=[]; reqs=[]
                pg=b.new_page(viewport={"width":w,"height":h},is_mobile=label=="mobile",has_touch=label=="mobile")
                pg.on("pageerror",lambda e: errors.append(str(e)))
                pg.on("request",lambda r: reqs.append(r.url))
                pg.goto(f"http://127.0.0.1:{srv.server_port}/{f.name}",wait_until="networkidle")
                pg.add_style_tag(content="html{scroll-behavior:auto!important}")
                assert pg.evaluate("document.documentElement.scrollWidth===innerWidth")
                pg.screenshot(path=str(out/f"combined_{label}.png"))
                pg.locator("#overview a.main-cta").click()
                assert pg.evaluate("location.hash")== "#plan-start"
                assert pg.locator("#wheel").get_by_text("关掉领奖弹窗后再弹 VIP",exact=False).count()==1
                assert pg.locator("#bf-followup tbody tr").count()==5
                pg.locator("#wheel").scroll_into_view_if_needed()
                pg.screenshot(path=str(out/f"combined_plan_{label}.png"))
                pg.locator('nav a[href="#overview"]').click()
                for source,target in (("tape","voyage"),("metrics","book"),("attribution","reuse")):
                    pg.locator(f'.decision-actions a[href="#{target}"]').click()
                    assert pg.evaluate("location.hash")=='#'+target
                    pg.locator(f'#{target} .task-source a').click()
                    assert pg.evaluate("location.hash")=='#'+source
                pg.select_option("#phase","W2")
                pg.select_option("#os","ios")
                pg.select_option("#win","UIActivityFishGame")
                pg.locator('button[data-mode="rage"]').click()
                assert pg.locator("#chart .chartrow").count()==1
                assert pg.locator("#chart .chartrow strong").inner_text()=="4.69%"
                pg.locator("#cfg-query").fill("101051")
                assert pg.locator("#cfg-rows tr[data-cfg]").count()==1
                assert "两路未观测" in pg.locator("#cfg-rows").inner_text()
                pg.locator('nav a[href="#check"]').click()
                assert pg.evaluate("location.hash")== "#check"
                pg.locator('nav a[href="#metrics"]').click()
                assert pg.locator("#phase").input_value()=="W2" and pg.locator("#os").input_value()=="ios"
                assert pg.locator("#cfg-query").input_value()=="101051"
                assert not errors and all(urlparse(u).hostname=="127.0.0.1" for u in reqs)
                results.append({"viewport":label,"all_checks":True,"file_sha256":sha256(f.read_bytes()).hexdigest()})
                pg.close()
            b.close()
    finally:
        srv.shutdown();srv.server_close()
for x in out.glob("combined*.png"):
    with Image.open(x) as im: im.verify()
(out/"combined_audit.json").write_text(json.dumps(results,indent=2),encoding='utf-8')
print("Offline, identical data, all internal links and desktop/mobile walkthrough passed.", len(links), "links.")
