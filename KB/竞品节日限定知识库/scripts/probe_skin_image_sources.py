"""Inspect observed image catalogs without echoing large single-line responses."""
import json
from pathlib import Path
from bs4 import BeautifulSoup

CACHE=Path(r'D:\gamelab_cache\art_inventory_20261117')
data=json.loads((CACHE/'pns_image_index/images.json').read_text(encoding='utf-8'))
print('PNS_SHAPE',type(data).__name__,list(data)[:8] if isinstance(data,dict) else len(data))
records=data if isinstance(data,list) else next((v for v in data.values() if isinstance(v,list)),[])
print('PNS_FIRST',str(records[:1])[:1500])
print('PNS_MATCHES',json.dumps([r for r in records if any(k in str(r) for k in ['ico_chengbao93','ico_xingjunduilie62'])],ensure_ascii=False)[:6000])
atlas=json.loads((CACHE/'pns_image_index/ngui_atlas.json').read_text(encoding='utf-8'))
print('ATLAS_SHAPE',type(atlas).__name__,list(atlas)[:4] if isinstance(atlas,dict) else len(atlas))
ars=atlas if isinstance(atlas,list) else next((v for v in atlas.values() if isinstance(v,list)),[])
print('ATLAS_FIRST',str(ars[:1])[:1800])
for r in ars:
    if any(k in str(r) for k in ['ico_chengbao93','ico_xingjunduilie62']):
        print('ATLAS_MATCH',json.dumps({'atlas':r['atlas'],'out':[v for v in r.get('out',[]) if any(k in v['name'] for k in ['chengbao93','xingjunduilie62'])]},ensure_ascii=False))
print('PNS_MARCH_KEYS',json.dumps([v for r in ars for v in r.get('out',[]) if 'xingjunduilie' in v['name'] and '6' in v['name']],ensure_ascii=False)[:2000])
print('ATLAS4',json.dumps([r for r in ars if 'ItemIcon4' in r['atlas']],ensure_ascii=False)[:2000])
print('TEXTURE4',json.dumps([r for r in records if 'ItemIcon4' in r.get('name','')],ensure_ascii=False)[:2000])
for name in ['wos_public_skin_gallery.html','wos_public_materials.html']:
    p=CACHE/name
    if not p.exists():continue
    soup=BeautifulSoup(p.read_text(encoding='utf-8'),'html.parser')
    print(name,'rows',len(soup.select('tr')))
    for row in soup.select('tr'):
        label=row.get_text(' ',strip=True)
        if any(k.lower() in label.lower() for k in ['Bunny Castle','Gingerbread','Egg Workshop','Easter Egg Workshop','Crystal Christmas','Bunny Special','Nightmare Carriage','Pumpkin Carriage','Santa’s Reindeer','Santa\'s Reindeer','Hymn of the Aurora','Spring Guardian']):
            print(json.dumps({'label':label[:140],'images':[{k:im.get(k) for k in ['src','data-src','alt']} for im in row.select('img')],'links':[a.get('href') for a in row.select('a')]},ensure_ascii=False))
