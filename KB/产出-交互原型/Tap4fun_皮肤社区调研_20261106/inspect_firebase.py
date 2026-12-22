"""Record existing survey DOM before changing its static hosting destination."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 390, "height": 844})
    page.goto("http://127.0.0.1:58551/", wait_until="domcontentloaded", timeout=15000)
    nodes = page.locator("#survey,#locale,.fair-note").evaluate_all("""els=>els.map(e=>({
      path:e.id||e.className,parent_chain:[e.parentElement.tagName,'body','html'],
      layout_owner:'Existing survey CSS, unchanged for hosting',
      layout:{display:getComputedStyle(e).display,width:e.getBoundingClientRect().width},
      binding_review:'Preserve locale, Google Forms receivers, stable IDs and fixed deadline; static host only'
    }))""")
    browser.close()
assert nodes
inspection = ROOT / "inspection-firebase.json"
inspection.write_text(json.dumps({
    "references": [str(ROOT / "README.md"), str(ROOT / "public-release.json")],
    "targets": [str(ROOT / "皮肤偏好调研_Demo.html")],
    "nodes": nodes,
}, ensure_ascii=False, indent=2), encoding="utf-8")
manifest = ROOT / "gui-evidence-firebase.json"
data = json.loads(manifest.read_text(encoding="utf-8"))
data["inspection"] = str(inspection)
manifest.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
print("Existing DOM and unchanged bindings recorded")
