from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from tempfile import TemporaryDirectory
from urllib.parse import urlparse
import json,re,shutil
from playwright.sync_api import sync_playwright
from PIL import Image
root=Path(__file__).resolve().parent
evidence=root/'html_evidence'
evidence.mkdir(exist_ok=True)
report='X3_BlackFriday_UITape_Report.html'
plan='X3_Christmas_W1_UITape_Optimization.html'
gt=json.loads((root/'html_ground_truth.json').read_text(encoding='utf-8'))
for f in (report,plan):
    s=(root/f).read_text(encoding='utf-8')
    assert s.startswith('<!doctype html>') and not re.search(r'%%[A-Z0-9_]+%%|(?:href|src)=["\'](?:https?:|//)',s)
    assert '</html>' in s and '<meta charset="utf-8">' in s
    ids=re.findall(r'\bid="([^"]+)"',s)
    assert len(set(ids))==len(ids),(f,ids)
    assert set(re.findall(r'href="#([^"]+)"',s)) <= set(ids),f
    for ref in re.findall(r'<img\b[^>]*src="([^"]+)"',s):
        assert ref.startswith('data:'),f
data=re.search(r'<script type="application/json" id="report-data">(.*?)</script>',(root/report).read_text(encoding='utf-8'),flags=re.S)
assert json.loads(data[1])==gt
keys={(r["phase"],r["win"],r["os"]):r for r in gt["screens"]}
byteproof={f:sha256((root/f).read_bytes()).hexdigest() for f in (report,plan)}
results=[]
with TemporaryDirectory(prefix="uitape-offline-") as td:
    for f in (report,plan):
        shutil.copyfile(root/f,Path(td)/f)
    class QuietHandler(SimpleHTTPRequestHandler):
        def log_message(self,fmt,*args):
            pass
    srv=ThreadingHTTPServer(("127.0.0.1",0),partial(QuietHandler,directory=td))
    thread=Thread(target=srv.serve_forever,daemon=True)
    thread.start()
    try:
        base=f"http://127.0.0.1:{srv.server_port}"
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel="chrome",headless=True)
            for device in ("desktop","mobile"):
                viewport={"width":1440,"height":1050} if device=="desktop" else {"width":390,"height":844}
                for name in (report,plan):
                    error=[]
                    requests=[]
                    pg=browser.new_page(viewport=viewport,is_mobile=device=="mobile",device_scale_factor=1,has_touch=device=="mobile")
                    pg.on("pageerror",lambda e:error.append(str(e)))
                    pg.on("request",lambda r:requests.append(r.url))
                    pg.goto(base+"/"+name,wait_until="networkidle")
                    pg.screenshot(path=str(evidence/(("report" if name==report else "plan")+"_"+device+".png")),animations="disabled")
                    assert pg.evaluate("document.documentElement.scrollWidth <= innerWidth"),(name,device,pg.evaluate("document.documentElement.scrollWidth"))
                    assert pg.locator('h1').count()==1 and pg.locator('h1').is_visible()
                    if name==report:
                        assert pg.locator("#chart .chartrow").count()==8
                        assert pg.locator("tbody#cfg-rows tr[data-cfg]").count()==54
                        assert "9,027" in pg.locator("#attribution .note").inner_text()
                        pg.select_option("#phase","W1")
                        pg.select_option("#os","android")
                        pg.select_option("#win","UIActvCrafting")
                        pg.locator('[data-mode=dead]').click()
                        a=keys["W1","UIActvCrafting","android"]
                        ch=pg.locator('.chartrow[data-chart-key="W1|UIActvCrafting|android"]')
                        assert ch.get_attribute('data-value')==str(a["dead_tap_pct"])
                        assert "14,876 / 209,419" in ch.inner_text()
                        pg.locator("#metrics-data summary").click()
                        assert pg.locator('tr[data-screen="W1|UIActvCrafting|android"]').is_visible()
                        pg.select_option("#phase","W2")
                        pg.select_option("#os","ios")
                        pg.select_option("#win","UIActivityFishGame")
                        pg.locator('[data-mode=rage]').click()
                        assert '钓鱼主界面（iOS）的连点占比' in pg.locator("#chart-insight").inner_text()
                        assert pg.locator('.chartrow[data-chart-key="W2|UIActivityFishGame|ios"]').get_attribute('data-value')==str(keys["W2","UIActivityFishGame","ios"]["rage_row_pct"])
                        pg.locator("#cfg-query").fill("101051")
                        assert pg.locator("#cfg-rows tr[data-cfg]").count()==1
                        assert "两路未观测" in pg.locator('#cfg-rows').inner_text()
                        pg.locator("#cfg-query").fill("ZZZ不存在")
                        assert "没有与筛选匹配" in pg.locator('#cfg-rows').inner_text()
                        pg.locator("#cfg-query").fill("")
                        pg.select_option("#cfg-state","missing")
                        assert pg.locator("#cfg-rows tr[data-cfg]").count()==1
                        pg.locator('nav a[href="#tape"]').click()
                        assert pg.evaluate("location.hash")=="#tape"
                        pg.locator('#method details summary').click()
                        assert pg.locator('#method details div.tablebox').first.is_visible()
                        if device=="desktop":
                            pg.locator("#metrics").screenshot(path=str(evidence/"report_interactions.png"))
                    else:
                        pg.locator('#priority a[href="#voyage"]').click()
                        assert pg.evaluate("location.hash")=="#voyage"
                        assert "6,219" in pg.locator("#voyage").inner_text()
                        pg.locator('nav a[href="#check"]').click()
                        assert pg.evaluate("location.hash")=="#check"
                        assert pg.locator("#check article").count()==3
                        assert pg.locator("#bf-followup tbody tr").count()==5
                        assert "部署回执" in pg.locator("#bf-followup").inner_text()
                        assert "关掉领奖弹窗后再弹 VIP" in pg.locator("#wheel").inner_text()
                        if device=="desktop":
                            pg.locator('#wheel').screenshot(path=str(evidence/"plan_work_item.png"))
                    assert not error,(name,device,error)
                    assert all(urlparse(u).hostname=="127.0.0.1" for u in requests),(name,requests)
                    results.append(dict(file=name,device=device,view=viewport,browser="Chrome headless",pass_=True,sha256=byteproof[name]))
                    pg.close()
            browser.close()
    finally:
        srv.shutdown()
        srv.server_close()
for p in evidence.glob("*.png"):
    with Image.open(p) as im: im.verify()
(evidence/"audit.json").write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("All offline, ground-truth, anchor, filter, keyboard-focusable table and layout checks passed:",len(results),"browser runs")
