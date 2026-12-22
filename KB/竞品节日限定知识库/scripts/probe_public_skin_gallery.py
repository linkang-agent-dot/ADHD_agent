"""Inspect the public WOS reference gallery structure before assigning any pictures."""
import json,re
from bs4 import BeautifulSoup
from collect_eight_game_assets import CACHE
text=(CACHE/'wos/public_skin_tracker.html').read_text(encoding='utf-8')
soup=BeautifulSoup(text,'html.parser')
print(json.dumps({'bytes':len(text),'tables':len(soup.select('table')),'images':len(soup.select('img')),'samples':[{'alt':i.get('alt'),'src':i.get('src'),'data-src':i.get('data-src')} for i in soup.select('img')[:8]],'scripts':[{'id':s.get('id'),'src':s.get('src'),'type':s.get('type'),'bytes':len(s.get_text())} for s in soup.select('script')[:5]]},ensure_ascii=False))
for row in soup.select('tbody tr')[:3]:print(str(row)[:2000])
print(json.dumps({'numeric_skin_ids':re.findall(r'60[03]\d{4}',text)[:10]},ensure_ascii=False))
p=CACHE/'State_of_Survival/official_skin_guide.html'
if p.is_file():
    doc=BeautifulSoup(p.read_text(encoding='utf-8'),'html.parser')
    print(json.dumps({'SS_official_images':[dict(i.attrs) for i in doc.select('img')[:12]],'title':doc.title.get_text() if doc.title else ''},ensure_ascii=False)[:3000])
