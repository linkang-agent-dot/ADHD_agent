"""Minimal JSON round-trip reproduction; no page, media or source changes."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from gallery_test_support import load_gallery_payload
R=Path(__file__).resolve().parent.parent;E=R/'美术资产/网页验收_LW后半救回16199_20261120'
d=load_gallery_payload(Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\demo\index.html'))
original=next(r for r in d['records'] if r['id']=='last_war-skin-16199')['original_world_proof']
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True);page=b.new_page();roundtrip=page.evaluate('s=>JSON.parse(JSON.stringify(JSON.parse(s)))',json.dumps(original));b.close()
diff=[]
def compare(a,b,p='proof'):
 if isinstance(a,dict) and isinstance(b,dict):
  for k in set(a)|set(b):compare(a.get(k),b.get(k),p+'.'+k)
 elif isinstance(a,list) and isinstance(b,list):
  assert len(a)==len(b)
  for i,(x,y) in enumerate(zip(a,b)):compare(x,y,p+f'[{i}]')
 elif a!=b:diff.append({'path':p,'original':a,'after_browser_JSON':b,'unsafe_integer':isinstance(a,int) and abs(a)>2**53-1})
compare(original,roundtrip)
result={'reproduced':bool(diff),'differences':diff};(E/'proof-precision-diagnosis.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
