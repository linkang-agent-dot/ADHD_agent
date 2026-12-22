"""Read the current ballot layout/bindings before scope and deadline changes."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
r=Path(__file__).resolve().parent
url=json.loads((r/'public-tunnel'/'preview-state.json').read_text(encoding='utf-8'))['url']
with sync_playwright() as p:
    b=p.chromium.launch(headless=True);q=b.new_page(viewport={'width':390,'height':844});q.goto(url,wait_until='load')
    nodes=q.locator('.intro,.comparison,#concept-b-title,#survey,#completion,#locale').evaluate_all('els=>els.map(e=>({path:e.id||e.className,parent_chain:["html","body",e.parentElement.tagName],layout_owner:"Existing CSS Flex/Grid with locale and stable option bindings",layout:{display:getComputedStyle(e).display,width:e.getBoundingClientRect().width,height:e.getBoundingClientRect().height},binding_review:"B means interchangeable outfit pieces; top is only the visual example. Keep existing art/buttons and stable b/part IDs. Add five-day deadline banner and closed state; scheduled private API closure plus readback deadline filtering."}))')
    b.close()
inspection={'references':[str(r/'README.md'),str(r/'immersive_survey.py'),str(r/'forms-state.json')],'targets':[str(r/'皮肤偏好调研_Demo.html')],'nodes':nodes}
(r/'inspection-window-parts.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
path=r/'gui-evidence-window-parts.json';data=json.loads(path.read_text(encoding='utf-8'));data['inspection']=str(r/'inspection-window-parts.json');path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');print('Fresh inspection recorded')
