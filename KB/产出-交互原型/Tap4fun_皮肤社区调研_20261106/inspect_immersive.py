"""Inspect live provider frame and existing game UI before replacing the question area."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
r=Path(__file__).resolve().parent
with sync_playwright() as p:
    b=p.chromium.launch(headless=True)
    q=b.new_page(viewport={'width':390,'height':844})
    q.goto('https://demo.tap4fun.com/tavern_legend_skin_survey/',wait_until='load')
    nodes=q.locator('header,#google-survey,#google-form,.comparison,#locale').evaluate_all('els=>els.map(e=>({path:e.id||e.tagName,parent_chain:["html","body",e.parentElement.tagName],layout_owner:"CSS Flex/Grid; cross-origin frame owns native form styling",layout:{display:getComputedStyle(e).display,width:e.getBoundingClientRect().width,height:e.getBoundingClientRect().height},binding_review:"Restore existing custom survey controls from survey_content.py and game styling. POST mapped fields to published Google receiver; display actual native confirmation in receipt frame, never infer success from load."}))')
    b.close()
data={'references':[str(r/'README.md'),str(r/'survey_content.py'),str(r/'qa-v5'/'verification.json'),str(r/'custom-post-proof.json')],'targets':[str(r/'皮肤偏好调研_Demo.html')],'nodes':nodes}
(r/'inspection-immersive.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
p=r/'gui-evidence-immersive.json';d=json.loads(p.read_text(encoding='utf-8-sig'));d['inspection']=str(r/'inspection-immersive.json');p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print('Fresh inspection recorded')
