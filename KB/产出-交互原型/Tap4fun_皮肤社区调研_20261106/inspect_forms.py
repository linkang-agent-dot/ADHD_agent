"""Read-only DOM inspection before changing the collection UI."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
r=Path(__file__).resolve().parent
with sync_playwright() as p:
    b=p.chromium.launch(headless=True)
    page=b.new_page(viewport={'width':390,'height':844})
    page.goto('https://demo.tap4fun.com/tavern_legend_skin_survey/',wait_until='load')
    nodes=page.locator('header,#survey,#completion,.comparison,#locale').evaluate_all('els=>els.map(e=>({path:e.id||e.tagName,parent_chain:["html","body",e.parentElement.tagName],layout_owner:"CSS Flex/Grid and document flow",layout:{display:getComputedStyle(e).display,width:e.getBoundingClientRect().width,height:e.getBoundingClientRect().height},binding_review:"Replace local-only questionnaire and completion with native Google form. Preserve comparison previews and automatic language selection. Google confirmation owns submission success."}))')
    b.close()
inspection={'references':[str(r/'README.md'),str(r/'qa-v5'/'verification.json')],'targets':[str(r/'皮肤偏好调研_Demo.html')],'nodes':nodes}
(r/'inspection-forms.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
path=r/'gui-evidence-forms.json'
data=json.loads(path.read_text(encoding='utf-8-sig'))
data['inspection']=str(r/'inspection-forms.json')
path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print('Fresh read-only inspection recorded')
