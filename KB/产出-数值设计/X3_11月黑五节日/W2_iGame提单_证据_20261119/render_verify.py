"""Render the final review HTML and an isolated copy in a headless browser."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / "W2_iGame提单清单_20261119.html"
ISOLATED = ROOT / "isolated_final"
ISOLATED.mkdir(exist_ok=True)
COPY = ISOLATED / SOURCE.name
shutil.copy2(SOURCE, COPY)
assert hashlib.sha256(SOURCE.read_bytes()).digest() == hashlib.sha256(COPY.read_bytes()).digest()
with sync_playwright() as p:
    options = {"headless":True}
    if not Path(p.chromium.executable_path).is_file():
        edge = [Path(os.environ.get("ProgramFiles(x86)", "C:/Program Files (x86)")) / "Microsoft/Edge/Application/msedge.exe",
                Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Microsoft/Edge/Application/msedge.exe"]
        options["executable_path"] = str(next(path for path in edge if path.is_file()))
    browser = p.chromium.launch(**options)
    checks = []
    for label, path in (("final",SOURCE),("isolated",COPY)):
        page = browser.new_page(viewport={"width":1600,"height":1100},device_scale_factor=1)
        errors = []
        page.on("pageerror",lambda error:errors.append(str(error)))
        page.goto(path.as_uri(),wait_until="load")
        page.evaluate("document.fonts.ready")
        info = page.evaluate("""() => ({title:document.title, headings:document.querySelectorAll('h2').length,
            tables:document.querySelectorAll('table').length, imgs:[...document.images].map(x=>x.src),
            bodyWidth:document.body.scrollWidth, viewport:innerWidth, text:document.body.innerText,
            external:[...document.querySelectorAll('script[src],link[href],iframe')].map(x=>x.src||x.href)})""")
        assert not errors and not info["external"] and all(src.startswith("data:image/") for src in info["imgs"])
        assert info["bodyWidth"] <= info["viewport"]
        assert info["headings"] == 9 and info["tables"] >= 9
        for cfg in ("103740","103741","102269","102277","108502","106031","103745","15480"):
            assert cfg in info["text"]
        for required in ("audit-2026-11-18", "A6 跨服竞争分组", "无需等P1结束", "leader确认"):
            assert required in info["text"], required
        assert "GSheet尚未确证" not in info["text"]
        assert "先dev→master，再" not in info["text"]
        assert "12-01 23:59:59" in info["text"] and "原11-28不再结束" in info["text"]
        assert "14/14" in info["text"] and "A1 已批准并执行" in info["text"]
        assert "A3 已补齐" in info["text"] and "5801" in info["text"] and "5808" in info["text"]
        assert "配置MR待完成" not in info["text"] and "尚待执行" not in info["text"]
        assert "全部生产提交仍未获授权" not in info["text"]
        for order_id in range(15565,15579):
            assert str(order_id) in info["text"],order_id
        page.screenshot(path=str(ROOT / f"{label}_top.png"),full_page=False)
        page.screenshot(path=str(ROOT / f"{label}_full.png"),full_page=True)
        page.get_by_role("heading",name="8. 用户决定与剩余前提").scroll_into_view_if_needed()
        page.screenshot(path=str(ROOT / f"{label}_whitelist.png"),full_page=False)
        page.locator(".table-scroll").filter(has=page.get_by_role("columnheader",name="audit-2026-11-18（正式依据）",exact=True)).screenshot(path=str(ROOT / f"{label}_audit_matrix.png"))
        checks.append({k:v for k,v in info.items() if k!="text"} | {"path":str(path),"page_errors":errors})
        page.close()
    browser.close()
result = {"html_sha256":hashlib.sha256(SOURCE.read_bytes()).hexdigest(),"checks":checks,"passed":True}
(ROOT / "render_validation.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(result,ensure_ascii=False,indent=2))
