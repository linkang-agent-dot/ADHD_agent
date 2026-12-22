from pathlib import Path
import json, sys, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
ROOT=Path(__file__).parent
REF=Path('C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/钓鱼优化_效果图_20261105')
try:
    req=urllib.request.Request('https://demo.tap4fun.com/P2%E4%B8%B0%E6%94%B6%E8%8A%82%E9%83%A8%E5%88%86%E6%96%B0%E6%B4%BB%E5%8A%A8_6b2ec643/',headers={'User-Agent':'Mozilla/5.0'})
    raw=urllib.request.urlopen(req,timeout=25).read()
    (ROOT/'reference.html').write_bytes(raw)
    from bs4 import BeautifulSoup
    doc=BeautifulSoup(raw,'html.parser')
    print('REFERENCE',len(raw),doc.title.get_text() if doc.title else '')
    print(doc.get_text(' ',strip=True)[:5000])
except Exception as e:
    print('REFERENCE FETCH',type(e).__name__,str(e)[:200])
refs=[str(REF/'v2.6_20261110/build_v26.py'),str(REF/'v2.6_20261110/README_目录说明.md')]
if (ROOT/'reference.html').exists(): refs.append(str(ROOT/'reference.html'))
inspection={'references':refs,'targets':[str(ROOT/'index.html')], 'nodes':[
 {'path':'existing-v26/chrome','parent_chain':['720x1280 storyboard','chrome','rank_entry / target_column / side_btns'], 'layout_owner':'build_v26.py chrome / build_v22.py cast_strip', 'layout':{'canvas':[720,1280],'cast':[204,1052,300,84],'multi':[514,1066,54,54],'rank_world':[232,66,150,85],'rank_daily':[432,66,150,85],'target':[606,184,108,465],'tabs_y':1146},'binding_review':'Existing v2.6 is static image composition, no runtime handlers. Adopt exact image as atomic screen + transparent hotspot layer. New interaction state owned by browser-local store, no Unity or game server writes.'},
 {'path':'new-web/app','parent_chain':['body','responsive workspace','phone 9:16','image + hotspots / overlay'], 'layout_owner':'CSS grid for shell; 720x1280 proportional hotspots for existing screen; CSS grid for new dialog content', 'layout':{'phone_aspect':'9/16','fit':'contain','mobile':'single column, controls below','dialogs':'inset 11% 4% 12%; internal scroll','text_floor':'14px desktop, 14px mobile app'},'binding_review':'Actions cover cast -> wait -> bite -> reel -> basket -> receipt; side panels atlas, rods, rank, piggy and tabs exchange, pass, supply, puzzle. Transactions are explicitly simulated. LocalStorage persistence and reset; no production API.'}
]}
(ROOT/'inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
mf=ROOT/'gui-evidence.json'; ledger=json.loads(mf.read_text(encoding='utf-8-sig')); ledger['inspection']=str(ROOT/'inspection.json'); mf.write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8')
