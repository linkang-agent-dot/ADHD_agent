"""Extract the requested existing HTML checklists, excluding embedded media bytes."""
import json,hashlib
from pathlib import Path
from bs4 import BeautifulSoup

ROOT=Path(__file__).parent
ART=Path(r'C:\ADHD_agent\KB\产出-本地化与美术\X3\钓鱼_阿米娜钓鱼大师_20261106')
sources={
 'skin':ART/'资源清单_给程序_20261117/阿米娜皮肤_引用资源清单.html',
 'progress':ART/'钓鱼大师_制作进度与素材预览.html',
}
for name,path in sources.items():
    raw=path.read_bytes(); soup=BeautifulSoup(raw,'html.parser')
    for x in soup(['style','script']):x.decompose()
    tables=[]
    for ti,t in enumerate(soup.find_all('table'),1):
        rows=[]
        for ri,tr in enumerate(t.find_all('tr'),1):
            cells=[c.get_text(' ',strip=True) for c in tr.find_all(['th','td'],recursive=False)]
            if cells:rows.append({'row':ri,'cells':cells,'class':tr.get('class',[])})
        tables.append({'table':ti,'rows':rows})
    data={'source':str(path),'sha256':hashlib.sha256(raw).hexdigest(),'headings':[x.get_text(' ',strip=True) for x in soup.find_all(['h1','h2','h3'])],'tables':tables,'links':[a.get('href') for a in soup.select('a[href]') if not a.get('href','').startswith('data:')]}
    (ROOT/(name+'_checklist.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    text=soup.get_text('\n',strip=True)
    (ROOT/(name+'_text.txt')).write_text(text,encoding='utf-8')
    print(name,'tables',[(t['table'],len(t['rows'])) for t in tables])
    if name=='skin':
        for t in tables:
            print('TABLE',t['table'])
            for r in t['rows']:
                cells=r['cells']
                if len(cells)>1:print(r['row'], ' | '.join(cells[1:3])[:380])
    else:print('HEADINGS',data['headings'])
